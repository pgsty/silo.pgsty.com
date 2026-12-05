---
title: "Healing an object left by two partial writes"
linkTitle: "Split overwrite recovery"
date: 2026-12-03
author: "PGSTY SILO Maintainers"
summary: "How SILO can verify and recover an object across two write timestamps while preserving its source shards and the accuracy of prefix listings."
description: "How SILO verifies and recovers an object split across two partial writes while preserving source shards and prefix-listing accuracy."
tags: [Design, Healing, Migration, Erasure Coding]
weight: 10
url: "/blog/design/split-overwrite-heal/"
---

The December maintenance candidate merged in [PR #377](https://github.com/pgsty/silo/pull/377) (slated for [SILO 20261206](/release/silo-20261206/)) changes object healing, with follow-up bucket dry-run drive-state reporting in [`be8f3a90d`](https://github.com/pgsty/silo/commit/be8f3a90d). On the November 12 release, a targeted heal could already recover the reported inline object. An external object with the same layout exposed a separate error in how heal opened surviving parts. The empty `CheckParts` response fixed by #360 can interrupt healing independently. [Migration report #361](https://github.com/pgsty/silo/issues/361) · [November 12 release](/release/silo-20261112/) · [PR #360](https://github.com/pgsty/silo/pull/360) · [PR #377](https://github.com/pgsty/silo/pull/377)

## Why a prefix stalls {#listing}

On ten EC 6+4 drives, three shards of an unversioned key recorded the first write, four recorded an overwrite 61 seconds later, and three drives lacked the key. Resolving the version header requires five matching votes. Reconstructing the bytes requires six distinct shard positions. Neither write meets either threshold on its own.

LIST returns earlier pages successfully and stops with `503 SlowDownRead` when it reaches the disputed key. Repeating that request sees the same disk state. The June 2024 MinIO listing could finish with the key missing. A deletion-propagating sync could then remove a good copy at its destination. Keeping the error makes an interrupted inventory visible. Starting repair from every LIST retry would make client traffic drive recovery I/O. The maintenance change keeps data verification in the existing heal operation. [Listing recovery design](/blog/design/listing-recovery-lock-cost/)

## When shards may be combined {#identity}

For this recovery path, a plain, single-part PUT must have a verifiable content MD5. The readable metadata must agree on the version, attributes, part description, ETag and erasure layout. Each shard must occupy its declared position. Local and RPC readers can represent the same instant with different time zones or an empty map in different ways. The comparison preserves timestamp values and map entries, including replication and retention settings.

Cross-timestamp recovery needs a metadata reply from every drive in the set. A drive can confirm that the version is missing. An unreachable drive could hold a copy with a different content type or retention setting, even when six other shards decode successfully. Heal waits for that drive to return before publishing. Ordinary healing with a commit-time quorum keeps its existing quorum rules.

Heal opens each shard using that drive's own directory and bitrot information. It reads every available source for each stripe, reconstructs missing shards, checks the Reed–Solomon parity, and hashes the reconstructed object. The MD5 and any supported stored object checksum must match. At exactly six shards there is no independent parity witness in EC 6+4, so the full-object digest matters even if decoding succeeds. The recorded MD5 detects reconstruction errors. An original or SHA-256 kept by the application also establishes which file the operator intended to recover. A seventh shard that passes its own disk checksum can still disagree with the other six. Dry-run applies the same tests and writes nothing. Its online count includes verified source shards. Its detail reports that the metadata still needs repair, even when all ten shards are readable.

Conflicting bytes or attributes, too few readable shards, opaque ETags, and unsupported checksum encodings leave the object for recovery from a trusted copy. The fallback also declines multipart, encrypted, compressed or transitioned data and configurations that enforce FIPS-only algorithms. These preservation rules apply when the drives show competing copies. A real heal of a single dangling generation follows the existing cleanup rules. [Dry-run safety](/blog/design/heal-dry-run-safety/)

Successful recovery uses the latest observed timestamp among matching copies for `Last-Modified`. Establishing which PUT received a successful response requires the write history.

## Publishing across drives {#publication}

Replacing a live external data directory before the replacement is installed can consume the sixth surviving shard if staging fails. The candidate stages the reconstructed external parts in a fresh directory and verifies the content before publishing any drive's metadata. It updates drives already carrying the selected timestamp first. By the time that timestamp reaches data quorum, a quorum points at the same rebuilt directory. A later heal can finish after a partial publication or a lost reply. Old source directories can occupy space until abandoned-data cleanup. Operators should preserve their snapshot throughout acceptance.

In normal scan mode, for a 2 MiB object with seven surviving directories, dry-run read 2,447,130 shard bytes. The repair read the same amount and staged 3,495,900 bytes across ten drives. These counts include shard checksums. Deep scans read the files again for drive-level verification. Acceptance GETs, metadata and network overhead are additional. Verification streams one stripe at a time. The extra object reads belong to cross-timestamp healing, which normally holds the object's write lock. Requests for the same key may wait longer on a large object. The measurements give an I/O budget for this layout. Elapsed time depends on the storage and network.

## What establishes recovery {#acceptance}

The regression tests `TestHealSplitObject` and `TestSplitHealMixedStorageMetadata` cover positive and conflicting inputs, storage RPC encoding and interrupted publication. Acceptance on ten-drive copies also checks the client-facing result. A fresh deep scan must report the expected drive states, a complete GET must match a trusted original or independent digest, and every page of the prefix must match the expected inventory through `IsTruncated=false`. HEAD can return either 404 or 200 before repair. An mcli result marked `success` can carry a quorum failure in its detail. Verify the endpoint that will serve the sync job. [Migration recovery procedure](/compatibility/migration/#listing-read-quorum)
