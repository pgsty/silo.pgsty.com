---
title: "When Can Replication Purge a Source Version?"
linkTitle: "Multi-Target Delete Receipts"
date: 2026-12-12
lastmod: 2026-12-12
author: "PGSTY SILO Maintainers"
description: "A has deleted the version and B is offline. After a restart, how does the source know whom to wait for?"
summary: "A premature purge explains why SILO records receipts per target, how a retry repairs partial writes across pools, and what happens to outstanding deletes when rules change."
tags: [Replication, Multi-Pool, S3 API]
weight: 10
draft: false
url: "/blog/design/multi-target-delete-replication/"
---

**The source can purge a version only after every target required for that delete has confirmed it.** Confirmations can arrive in different attempts. If A succeeds today and B succeeds tomorrow, the source can restart in between. A and B never need to be online at the same time.

This decision covers [#400](https://github.com/pgsty/silo/issues/400). [PR #404](https://github.com/pgsty/silo/pull/404) merged the fix into the server’s `main` branch. This record describes [`cda7600b7`](https://github.com/pgsty/silo/commit/cda7600b79c55a4d891ea4dbcf94f531ab1f738f). As of December 12, 2026, the fix had yet to ship in a release.

## One receipt, two possible decisions {#failure}

The source bucket and two destination buckets hold an older version V0 and a newer version V1. A client deletes `versionId=V1`. The source marks V1 for purge, sends the delete to the destinations and waits for replication to finish before reclaiming V1.

Suppose a worker reports just one success from A. The correct action depends on what the source recorded when it accepted the delete.

| Required | Receipt     | Decision   |
| -------- | ----------- | ---------- |
| A only   | A succeeded | Purge V1   |
| A and B  | A succeeded | Wait for B |
{.wide .expand}

The [old worker](https://github.com/pgsty/silo/blob/323c11b83fbe8723e80a36ead56ab006f37a2e7b/cmd/bucket-replication.go#L495-L581) rebuilt the entire state from the results of one attempt. An explicit failure from B left B in that list and could prevent the purge. A resync scoped to A or a temporarily missing client for B could leave B out entirely. The two rows then looked identical to the worker.

[The zero-result guard in #391](/blog/design/replication-reliability/#pending-delete-marker) stops an empty list from reaching storage. A single result passes that guard. In a three-server test, A succeeded and a legal hold blocked B. After B's rule was removed and the source restarted, a GET by version ID on the source went from 405 to 404. B still served V1. **The source had lost the record it needed to finish the delete.**

## Which operations need independent progress? {#scope}

The decision covers replicated deletes in versioned buckets. The examples use ordinary UUID versions. Applicable rules select the required destinations for each operation. Configuring two destinations on a bucket does not require every delete to reach both.

- **Create marker M.** A delete without a version ID creates M. Once every target records creation as `COMPLETED`, the source keeps M and ordinary reads return 404.
- **Purge marker M.** A delete specifying M's ID can remove M once every target's purge status is `COMPLETE`. The next version may become visible again.
- **Purge data version V1.** A delete specifying V1's ID can remove V1 once every target's purge status is `COMPLETE`. V0 and other versions remain intact.

A can confirm creating M long before anyone asks it to remove M. Creation receipts prove nothing about the subsequent purge. A partial purge update therefore preserves the creation record, replica metadata and other targets' resync identifiers.

A separate question arises when a user issues a **new delete without a version ID** while V1 is awaiting purge. [#399](https://github.com/pgsty/silo/issues/399) covers whether that request must create another marker. The decision here also leaves ordinary data PUT replication unchanged.

## Merge receipts under the source object write lock {#decision}

Each receipt belongs to a bucket, object key, version, operation and target ARN. The ARN identifies the target registration. The source uses existing per-target version metadata so it can recover progress from `xl.meta` after restart.

1. **Register the delete.** The foreground request selects targets using the rules and object metadata. Even a target with a temporarily missing client starts as `PENDING`. A replicated retry for the same version can add targets while retaining outstanding work and committed successes.
2. **Dispatch requests.** The worker rechecks current rules. Ordinary healing resumes recorded work. A targeted resync requests a fresh receipt for the specified ARN. A previous success cannot establish that this reset succeeded. The worker also checks the `ResetID` before recording the reset.
3. **Merge results.** After the remote calls finish, the storage layer reads the current version under the source object write lock. It checks the version ID, original modification time when available, and operation state. A queued snapshot can add obligations. Only validated results can add new successes. A late failure cannot reverse a committed success. Zero results cause no writeback.
4. **Commit.** A purge becomes eligible for physical removal only when all required targets have confirmed it. If source writeback fails, the operation remains retryable and the targeted resync counts a failure. The worker emits completion only after a successful source commit that moves the aggregate state to complete.

Two workers can start from the same `PENDING/PENDING` snapshot. Even when each handles a different target, the second writer sees the first writer's committed result under the lock.

| Result       | Target A   | Target B   |
| ------------ | ---------- | ---------- |
| Registered   | `PENDING`  | `PENDING`  |
| A succeeds   | `COMPLETE` | `PENDING`  |
| A fails late | `COMPLETE` | `PENDING`  |
| B fails      | `COMPLETE` | `FAILED`   |
| B recovers   | `COMPLETE` | `COMPLETE` |
{.wide .expand}

V1 survives the first four rows. Only the final row permits cleanup. It shows the decision under the lock. After successful removal there is no V1 record on disk. A duplicate receipt cannot count for another target. The worker rejects stale updates if V1 is gone or the same version ID now has a different modification time. An old creation task cannot resurrect a marker that is already being purged.

See [dispatch and writeback](https://github.com/pgsty/silo/blob/cda7600b79c55a4d891ea4dbcf94f531ab1f738f/cmd/bucket-replication.go#L513-L675), [receipt merging and version checks](https://github.com/pgsty/silo/blob/cda7600b79c55a4d891ea4dbcf94f531ab1f738f/cmd/replication-delete-progress.go#L105-L286) and the [physical purge decision](https://github.com/pgsty/silo/blob/cda7600b79c55a4d891ea4dbcf94f531ab1f738f/cmd/erasure-server-pool-consistency.go#L654-L676).

## Trade-offs and sufficient conditions {#tradeoffs}

**How should we count confirmations?** Counting the results in one attempt is simple, but loses B when B is absent. A cumulative counter also fails because two successes from A still cover just one target. Requiring every target to succeed in a single attempt avoids merging progress, but alternating outages can prevent completion forever and force redundant requests.

**Which targets still owe a response?** Rebuilding the entire target set from current rules would free space immediately when a rule is removed. A policy change could then make the source forget data that still exists at an old destination. SILO keeps the original obligations with the version and uses current rules to decide where it can dispatch work now.

**When should the source take the lock?** Writing a queued snapshot under a short lock lets the last writer erase an earlier receipt. Holding the source object write lock throughout remote calls would serialize the work, but a slow destination would stall foreground writes. Recovery would still require durable state.

SILO reuses the source object write lock and per-target metadata. Remote calls run outside that write lock. Even when replication workers execute serially, a foreground request can retry the delete or change the version. The final check and mutation must therefore share the same object write lock.

Let R be the set of targets required for this delete, and C the set with valid success receipts after the locked merge. A registered purge passes the replication check only when R is nonempty and `R − C` is empty. Version identity, Object Lock and storage quorum checks still apply.

**Why is this sufficient to prevent early purges?** Suppose B was registered and has yet to confirm. Empty results leave the disk untouched. Every nonempty update starts from the locked state, and A's result can change only A's entry. A stale snapshot, rule removal or restart cannot manufacture B's success. As long as each write preserves that property, the purge condition remains false. If A alone was selected, A's success satisfies it.

**When can the operation finish?** Each outstanding target must become eligible for dispatch again, the remote operation must eventually succeed, and the source must be able to commit. Under those assumptions, successes accumulate across attempts and the last confirmation permits cleanup. There is no fixed deadline or guarantee of progress for a permanently unreachable destination.

## Recovering from a partial write across pools {#pools}

Suppose two source pools hold copies of V1. A confirms the delete. The source records its receipt in pool 1, then the write to pool 0 fails. Pool 0 still shows A and B pending. Pool 1 shows A complete and B pending.

Trusting pool 1 alone would promote a partial write to a committed success. Requiring all copies to agree before accepting another result would prevent a retry from repairing the discrepancy. The [pool reconciliation code](https://github.com/pgsty/silo/blob/cda7600b79c55a4d891ea4dbcf94f531ab1f738f/cmd/replication-delete-progress.go#L205-L226) takes the **union of required targets** and the **intersection of prior successes** across copies, then applies fresh receipts. If B confirms next, both copies retain A as pending. Confirming A again permits cleanup. The cost can be one more idempotent remote delete.

The recovery path depends on which write failed.

- **Initial registration reached only some pools.** The foreground DELETE returns an error. The caller must retry so the source can check Object Lock and retention again. A background worker cannot enroll a still-live copy in a purge.
- **Progress writeback failed after registration.** A subsequent valid receipt or heal can advance all copies using the reconciliation rule above.
- **Final physical removal succeeded in only some pools.** [Multi-pool delete ordering](/blog/design/multi-pool-delete-safety/) keeps the authoritative copy until the other copies have been removed. A retry verifies absence in missing pools before removing the remaining copies.

## Pausing, removing and replacing a target {#target-changes}

**For temporary maintenance on B, disable and re-enable its existing rule to keep the ARN.** Matching the endpoint, bucket name and rule ID alone cannot establish that a registration survived.

### Offline destinations and missing clients {#unavailable}

When B is offline, the worker can record an explicit `FAILED` result and request a retry. When only B remains and its client is temporarily unavailable, the worker emits `NotTracked`. Zero results leave the source untouched, but the worker still requests a retry. Resyncing A alone can update A's reset record while preserving B's progress.

### Paused rules and replacement targets {#registration}

Disabling or removing B's rule pauses dispatch to B. The outstanding entry stays with the version. Work can resume once the same ARN has a matching rule again. If C replaces B, ordinary healing does not add C to this delete. A fresh explicit delete may register C, but C's confirmation cannot settle B's obligation.

In tests, `mcli replicate update --state disable` followed by `--state enable` preserved the ARN. Using `mcli replicate remove` and adding the same target again produced a new ARN even with the same rule ID. If the old ARN cannot be restored, a pending version can occupy space indefinitely.

### A new local delete {#local-delete}

When no current rule selects any target for version deletion, background recovery preserves the old obligation. A fresh explicit version-specific DELETE acts locally and may leave remote data in place. This holds both when all rules are removed and when the rules remain but version deletion is disabled on every one of them. **Repeating a DELETE has side effects. Do not use it to probe replication progress.**

### Tag filters {#tags}

A marker does not retain the data version's tags. The configuration API rejected a single `Filter.Tag` with marker replication enabled but accepted `Filter.And` with a prefix and tag. The latter can match during creation and fail against empty tags after restart. The [rule check](https://github.com/pgsty/silo/blob/cda7600b79c55a4d891ea4dbcf94f531ab1f738f/cmd/bucket-replication.go#L346-L419) therefore lets a recorded marker target resume under an enabled marker rule matching the prefix. A higher-priority unconditional rule can still disable dispatch. The marker alone cannot recover the original tags.

## Cost and limits {#limits}

- **Resources.** Memory and serialization work grow linearly with the number of targets. With P pool copies and up to T targets per copy, merging costs `O(P × T)`. Rule evaluation scans the configuration. A tag-filtered purge can add one source metadata read. There are no new disk fields or separate transaction log.
- **Recovery.** The [MRF retry queue](/blog/design/replication-reliability/#mrf) has bounded capacity and a limit of three retries. Scans and reads can still trigger healing afterward. The on-disk record holds the complete progress needed across restarts.
- **Compatibility.** A legacy single-target status must have an unambiguous `RoleArn` mapping. Truncated, duplicate or ambiguous entries block cleanup. A worker cannot initiate a purge of live data with no purge record. A legacy marker without a purge record on disk requires a queued purge registration and a matching creation time. Source replication and replica receipt timestamps are decoded independently, accepting historical HTTP dates and RFC 3339 timestamps with nanoseconds. This also affects status evaluation for objects under bidirectional replication.
- **Guarantees.** The change cannot recover source records already purged by older software or distinguish replacements with identical version IDs and modification times. Each site's writes still depend on local Object Lock and storage quorum checks. There is no atomic commit across sites or exactly-once event delivery guarantee.

## How to verify the decision {#verification}

Check the source version, destination histories and disk records together. A 405 response to a version-specific GET means the version is presented as deleted. It cannot distinguish a marker from a data version awaiting purge.

1. Create versioned buckets on the source, A and B. Verify the IDs and contents of V0 and V1 on both destinations. Stop B, delete V1 by ID and wait for A to confirm.
2. Resync A alone, then abruptly stop and restart the source. With B still offline, GET for V1 should return 405. Decode V1 in `xl.meta`. A should be `COMPLETE`, B should be `FAILED` and only A should carry the new reset ID.
3. Restore B and verify that B still has V1. Trigger healing with a read. Eventually all three peers should return 404 for V1 and list only V0 with its original contents.

These checks passed on three local servers with one drive each and again with four drives each. Separate fault injection covered a missing client and refused pool writes. See the [per-target regression tests](https://github.com/pgsty/silo/blob/cda7600b79c55a4d891ea4dbcf94f531ab1f738f/cmd/replication-delete-progress_test.go#L244-L784), [pool failure tests](https://github.com/pgsty/silo/blob/cda7600b79c55a4d891ea4dbcf94f531ab1f738f/cmd/replication-delete-progress_test.go#L142-L225) and [issue verification record](https://github.com/pgsty/silo/issues/400#issuecomment-7649911999).
