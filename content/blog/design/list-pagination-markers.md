---
title: "S3 Listing Pagination: Full Markers, Directory-Object Collisions, and Exact Prefix Matches"
linkTitle: "S3 listing pagination"
date: 2026-12-05
author: "PGSTY SILO Maintainers"
description: "Why ListObjectsV2 start-after, ListObjectsV1 marker, max-keys=1, and folder-marker collisions could end listings prematurely, and how SILO PR #376 restores exact pagination."
tags: [Design, S3, Listing, Pagination, SILO]
weight: 10
url: "/blog/design/list-pagination-markers/"
---

**Merged on `pgsty/silo` `main` in [PR #376](https://github.com/pgsty/silo/pull/376) ([`17390407e`](https://github.com/pgsty/silo/commit/17390407e) .. [`0fadd74c8`](https://github.com/pgsty/silo/commit/0fadd74c8)), resolving [#363](https://github.com/pgsty/silo/issues/363) and [#373](https://github.com/pgsty/silo/issues/373); slated for [SILO Server 20261206](/release/silo-20261206/).**

Reliable S3 pagination guarantees that walking a bucket or prefix with `ListObjectsV2` (`start-after` / `continuation-token`), `ListObjectsV1` (`marker`), or `ListObjectVersions` (`key-marker` / `version-id-marker`) visits every visible key in lexicographical order until `IsTruncated=false`. Two community bug reports ([#363](https://github.com/pgsty/silo/issues/363), [#373](https://github.com/pgsty/silo/issues/373) by `@sagiba`) exposed six interacting defects across cold disk walks, metacache streams, and single-item page limits that could terminate a listing early with `IsTruncated=false` while additional keys remained.

## Six pagination failure modes {#failure-modes}

1. **Truncated marker pruning in disk walks (`17390407e`):** Cold disk listing pruned entries without retaining the full relative marker, and counted XL directory entries that resolved to a leaf before the marker toward the disk walk limit. Cold V1/V2 pagination with `marker` or `start-after` could exhaust the walk limit before reaching the first key past the marker and return an empty page with `IsTruncated=false`.
2. **Directory-object and synthetic-prefix collision on `ListObjects` (`c63d2b5eb`):** With a `/` delimiter, an explicit zero-byte folder object `P/` and its implicit synthetic directory prefix `P/` share the same name. Because the internal lower bound was inclusive of the marker, both entries could fill the two internal slots of a `max-keys=1` resume page, both were filtered out as already returned, and the listing terminated early with every later key omitted.
3. **Exact prefix match short-circuit on `max-keys=1` (`b6264d5f1`):** Treating an exact object match for `prefix` as a terminal one-item result ignored sibling keys sharing the same byte prefix (such as `foo` vs. `foobar`) and child keys under an explicit directory object (`P/` vs. `P/child`).
4. **Version listing without a `version-id-marker` (`1215b92ae`):** `ListObjectVersions` kept the key marker inclusive with one extra slot even when no `version-id-marker` was provided, reproducing the same directory-object/synthetic-prefix exhaustion on one-key pages.
5. **Disk walk over-reading past a saturated subdirectory (`d24fd332c`):** `WalkDir` checked its entry limit before popping pending directories rather than after scanning each popped directory. Once one subdirectory saturated the limit, the next directory entry was still read and emitted out of prefix order, relying on callers to over-read and discard.
6. **Double-counted folder prefixes and cached final-page detection (`0fadd74c8`):** An explicit folder object and its implicit directory could be counted twice against `max-keys` before deduplication, and cached metacache pagination lacked a one-entry eligible lookahead across cache blocks to distinguish a full final page (`IsTruncated=false`) from a page followed by more entries (`IsTruncated=true`).

## Exact-marker and lookahead design {#design}

PR #376 fixes all six paths across `cmd/metacache-walk.go`, `cmd/metacache-set.go`, `cmd/metacache-stream.go`, `cmd/metacache-entries.go`, `cmd/metacache-server-pool.go`, and `cmd/erasure-server-pool.go` without changing disk formats, cursor wire encoding, or S3 parameters:

| Listing layer                                                  | Invariant enforced                                                                                                                                                                                                                                                                                                                                     |
| -------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Disk walk lower bound (`17390407e`)                            | Preserve the full relative logical marker during subtree pruning; compare the resolved logical object name against the marker before counting the entry toward the disk walk limit. Keep equality only for same-key version continuation.                                                                                                              |
| Exclusive vs. inclusive lower bound (`c63d2b5eb`, `1215b92ae`) | For `ListObjects` (V1/V2, including cached continuations) and `ListObjectVersions` without a `version-id-marker`, advance the internal lower bound to the immediate bytewise successor of the decoded marker before applying page limits. Retain the inclusive lower bound and extra slot only when a `version-id-marker` resumes inside the same key. |
| Exact prefix walk (`b6264d5f1`)                                | Use the regular prefix walk instead of a single-object short-circuit so a one-item page accurately checks for siblings and children and sets `IsTruncated` accordingly.                                                                                                                                                                                |
| Bounded disk walk (`d24fd332c`)                                | Re-check the walk limit immediately after scanning each popped directory so every limited walk returns a strict prefix of the full lexicographical walk.                                                                                                                                                                                               |
| Prefix deduplication & cached lookahead (`0fadd74c8`)          | Count an explicit folder object and its matching implicit directory once as a single common prefix before applying `max-keys`. Carry the last visible entry across cache blocks and read one eligible entry past a full page to set `IsTruncated` accurately; keep `max-keys=0` version pages empty even when resuming inside a key.                   |
{.wide .expand}

## Operational scope and limits {#limits}

- **No storage migration or flag changes:** Existing buckets, directory objects, and S3 client cursors continue to work unchanged; rolling upgrades benefit as each serving node updates.
- **Snapshot semantics unchanged:** Consistent with S3 and earlier SILO releases, paginated listing does not take a cross-page point-in-time snapshot across concurrent writes.
- **Unresolved multipart listing separate:** `ListMultipartUploads` pagination limits remain tracked separately in [#79](https://github.com/pgsty/silo/issues/79) and [ListMultipartUploads design](/blog/design/list-multipart-uploads/#implementation).

## Regression coverage {#verification}

`cmd/metacache-walk-forward_test.go` and `cmd/metacache-stream_test.go` exercise cold V1/V2 pagination, explicit markers and server-issued continuation tokens across successive directory-object collisions, exact prefix leaves with siblings, single-drive `WalkDir` across every limit value, multi-version key resumption at one and two keys per page, and cross-block cached pagination (`TestWalkDirForwardTo`, `TestWalkDirLimit`, `TestListObjectsForwardPagination`, `TestListObjectVersionsForwardIncludesMarker`, `TestListObjectVersionsForwardPagination`, and `TestMetacachePageAcrossBlocks`).

[PR #376](https://github.com/pgsty/silo/pull/376) · [Issue #363](https://github.com/pgsty/silo/issues/363) · [Issue #373](https://github.com/pgsty/silo/issues/373) · [SILO 20261206 Release Preparation](/release/silo-20261206/)
