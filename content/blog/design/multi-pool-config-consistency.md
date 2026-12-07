---
title: "Multi-Pool Internal Configuration Consistency: Proving Absence Before Reads and Rewrites"
linkTitle: "Multi-pool config consistency"
date: 2026-12-05
author: "PGSTY SILO Maintainers"
description: "Why multi-pool reads and rewrites in .minio.sys need pre-quorum per-drive absence proofs, newest-pool rewrite placement, and strict decommissioning isolation."
tags: [Design, Storage, Multi-Pool, Consistency, SILO]
weight: 10
url: "/blog/design/multi-pool-config-consistency/"
---

**Shipped in [SILO Server 20261207](/release/silo-20261207/) ([`d156ce55b`](https://github.com/pgsty/silo/commit/d156ce55b), [PR #384](https://github.com/pgsty/silo/pull/384) [`02abeb806`](https://github.com/pgsty/silo/commit/02abeb806), and [PR #387](https://github.com/pgsty/silo/pull/387) [`84fd5f8ad`](https://github.com/pgsty/silo/commit/84fd5f8ad)).**

Internal cluster metadata — IAM records, bucket configurations, replication state, and usage caches — is stored as objects inside the `.minio.sys` metadata bucket across the same erasure pools that hold user data. In multi-pool deployments, a configuration key can reside on one pool while other pools hold either nothing or an older copy left by an earlier write or pool migration. When a read or rewrite misclassifies an unreachable or corrupt pool as empty, SILO can silently reset configuration to defaults or create split copies across pools.

## Root causes found during review {#root-causes}

Review of the initial multi-pool config rewrite safeguard (`d156ce55b`) identified six concrete failure paths:

1. **Even-set quorum failure mistaken for absence:** When every drive in an even-width erasure set answered a lookup, but no single version reached read quorum (for example, due to corrupt metadata on some drives), the set lookup collapsed the drives holding a version into a "missing" result. A pool holding the newest revision could therefore appear empty.
2. **Double reads and UUID-version blind spot on odd sets:** Confirming absence on an odd-width set by issuing a second lookup for the `null` version doubled metadata read I/O and missed newer UUID-versioned entries.
3. **Unchecked pre-mutation paths:** Conditional write preconditions (`checkCurrentPreconditions`), decommission move checks, and write-pool placement did not require proof of absence on `.minio.sys` lookups before acting.
4. **Body read returning `NotFound` after lookup succeeded:** Even when `GetObjectInfo` located a metadata object, a subsequent body read on `.minio.sys` could fail quorum and surface `ObjectNotFound`, causing configuration loaders to fall back to factory defaults.
5. **General write lookup divergence:** Routing configuration rewrites through the general object write lookup ordered equal-timestamp ties differently from reads, ignored copies residing on decommissioning pools, and could assign a rewrite timestamp earlier than the copy it replaced.
6. **Stale-copy retirement blocking healthy rewrites:** A rewrite failed if an older copy on another pool could not be deleted (for instance, with half of that other pool's set offline), even though the pool holding the active copy was healthy.

## Proving absence before quorum resolution {#absence-proof}

In `cmd/erasure-server-pool-consistency.go` and `cmd/erasure-server-pool.go` (`02abeb806`), multi-pool metadata-bucket lookups record raw per-drive replies in `metaEvidence` **before** quorum resolution and disable the fast-path lookup (`FastGetObjInfo = false`) so every drive in the set is queried:

- **Threshold:** A pool proves the requested version is absent only when at least `ceil(N/2)` drives in the set explicitly report the requested version missing (`errFileNotFound` or `errFileVersionNotFound`). Because `.minio.sys` writes use `MaxParity` and commit on at least `floor(N/2)+1` drives, a committed copy cannot be absent on `ceil(N/2)` drives.
- **Interrupted leftovers do not deadlock outages:** Drives that still hold a leftover copy from an interrupted write or delete do not turn another pool's absence into a read block when a drive goes offline.
- **Parity boundaries preserved:** An even erasure set with half of its drives offline can still satisfy reads; an odd set (or even set) with a majority of drives offline cannot prove absence and returns a read quorum error (`metaAbsenceUnproven`).
- **Unified across all paths:** Metadata lookups (`poolLookups`), conditional write prechecks, decommission move checks, and `.minio.sys` body reads all apply the same `metaEvidence.provesAbsence()` rule without issuing a second lookup. A newer delete marker also terminates a version-addressed read.

A walk of `.minio.sys` uses the configured drive count in each erasure set. A partial listing fails with a read quorum error if a reported object has neither a readable quorum nor enough evidence of absence, or if too few disk walks complete. IAM keeps its previous cache after a failed refresh. Token revocation reports the error so the caller can retry after the drives recover.

## Rewrite placement, retirement, and timestamp ordering {#rewrite-rules}

When rewriting an object in `.minio.sys`, SILO selects the destination pool using the same absence-verified multi-pool view:

| Cluster state for the metadata key                                                            | Write target and retirement rule                                                                                                                                                                                                                                                               |
| --------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Live copy exists on one or more active (non-decommissioning) pools                            | Rewrite in the pool holding the newest live copy (ties broken by lowest pool index, matching reads). Retire older live copies on other active pools first on a best-effort basis; an undeletable older copy does not block the rewrite because the rewrite carries a strictly newer timestamp. |
| Active pools are healthy and no active copy exists, while a decommissioning pool holds a copy | Do **not** write to or retire the decommissioning pool. Place the new write by capacity (or into the first unanswered non-decommissioning pool if one cannot answer).                                                                                                                          |
| No active copy is seen, and one or more active pools cannot answer                            | An unanswered active pool may hold the object; direct the write to the first such pool so it requires that pool's write quorum instead of silently forking a second copy elsewhere.                                                                                                            |
| All pools answer and prove absence                                                            | Place by capacity, restoring the single-pool capacity check on the general write path.                                                                                                                                                                                                         |
{.wide .expand}

Two additional invariants protect ordering and pool-local state:

- **Monotonic rewrite timestamps:** A plain configuration rewrite sets its `ModTime` strictly after every observed copy across all pools, including copies on decommissioning pools and delete markers. Moves, replication writes, and writes that preserve an explicit version or ETag retain their own timestamps.
- **Exact scanner cache isolation:** Moving a per-set scanner usage cache matches its exact filename so caches belonging to other pools remain untouched.

## Bounded namespace lock waits during voter outages {#lock-quorum}

Multi-pool `.minio.sys` namespace locks remain anchored on Pool 0 (`erasureServerPools.NewNSLock`). Previously, when Pool 0 (or a majority of lock voters in any erasure set) was disconnected, `dsync` treated missing voters identically to active lock contention and retried until the 10-minute lock timeout expired ([#386](https://github.com/pgsty/silo/issues/386)).

[PR #387](https://github.com/pgsty/silo/pull/387) (`84fd5f8ad`) separates disconnected voter quorum loss from active lock contention:

- **Three-second reconnect grace, then retryable `503`:** When connected lock voters are insufficient to reach quorum (`errLockNoQuorum`), `dsync` waits up to a bounded three-second reconnect grace and makes one final lock attempt before returning a retryable quorum error (`InsufficientReadQuorum` -> `503 SlowDownRead`, `InsufficientWriteQuorum` -> `503 SlowDownWrite`, or `XMinioAdminConfigNoQuorum` on Admin configuration writes).
- **Separated from storage replication fallbacks and adaptive contention:** Lock quorum errors do not trigger active-active replication proxy fallbacks (which rely on storage evidence) and do not inflate adaptive lock-contention timeouts; configuration bootstrap and queued native restore ownership retry cleanly across transient lock outages.

## Known limits {#limits}

- **Missed-drive write followed by drive loss:** If some drives miss a copy during initial write and another drive subsequently loses its file before healing repairs the set, the remaining drives can satisfy the `ceil(N/2)` missing threshold and treat the copy as absent.
- **Split copies while an authoritative pool is unreachable:** A key can still exist on two pools (from an earlier release, or when a rewrite occurred while a decommissioning pool holding the sole copy could not answer). If the unreachable pool holds a copy whose clock-skewed timestamp sorts ahead of the writer's clock, that copy becomes visible again once the pool returns — and if it resides on a decommissioning pool, a subsequent move copies it over the rewrite. Restore pool availability before editing or deleting multi-pool configuration and verify stored values afterward.

## Regression coverage {#verification}

`cmd/erasure-server-pool-config-edge_test.go`, `cmd/erasure-server-pool-config-rewrite_test.go`, and the `dsync` lock-quorum suites in [PR #387](https://github.com/pgsty/silo/pull/387) cover 25+ targeted scenarios, including `TestConfigCorruptHoldersAreNotAbsence`, `TestSinglePoolConfigAbsenceProof`, `TestConfigOfflineHoldersAreNotAbsence`, `TestConfigPrechecksProveAbsence`, `TestConfigBodyReadFailureIsNotAbsence`, `TestConfigAbsenceNeedsNoSecondRead`, `TestConfigTieKeepsServedCopy`, `TestConfigRewriteSortsAfterReplacedCopy`, `TestConfigRewriteSortsAfterSuspendedCopy`, `TestConfigMoveRetiresOlderCopies`, `TestConfigWriteWithPoolDown`, `TestConfigDeleteAcrossPools`, `TestConfigDeleteLeftoverIsAbsence`, and `TestConfigMoveCacheNameIsExact`.

[PR #384](https://github.com/pgsty/silo/pull/384) · [PR #387](https://github.com/pgsty/silo/pull/387) · [Issue #386](https://github.com/pgsty/silo/issues/386) · [SILO 20261207 Release Notes](/release/silo-20261207/)
