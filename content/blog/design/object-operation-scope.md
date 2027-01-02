---
title: "Which objects qualify for deletion or replication?"
linkTitle: "Scope of deletion and replication"
date: 2027-01-01
lastmod: 2027-01-01
author: "PGSTY SILO Maintainers"
description: "Directory boundaries, per-entry ETags, expiration dates and tag filters determine which objects qualify. Four regressions also check the objects that should stay untouched."
summary: "Directory boundaries, per-entry ETags, expiration dates and tag filters determine which objects qualify. Four regressions also check the objects that should stay untouched."
tags: [S3 API, Lifecycle, Replication]
weight: 10
draft: false
url: "/blog/design/object-operation-scope/"
---

A batch can succeed on every selected key and still select the wrong keys. A useful regression test puts a second object beside the intended target, changes one condition, and then verifies that the second object survives or never appears at the replication destination.

Check each linked change against the deployed build. Upgrading corrects future decisions. Previously deleted objects and extra replicas still need separate review.

## The slash belongs to the directory boundary {#directory}

FTP and SFTP model directories over object keys. A recursive removal of `photos` with a bare prefix matches `photos`, `photos/a.jpg`, `photos.txt` and `photos-2024/a.jpg`. Only `photos/a.jpg` is inside that directory.

For [#467](https://github.com/pgsty/silo/issues/467), [#477](https://github.com/pgsty/silo/pull/477) makes [removeFTPDirectory](https://github.com/pgsty/silo/blob/ada7ee76c4aaed06187f18ea99a59aa60d86ee2c/cmd/ftp-server-driver.go#L481-L519), shared by both drivers, list `photos/`. The directory marker `photos/` itself is in scope. An independent object named `photos` survives. If the ordinary object alone exists, the operation returns an error. A listing failure partway through must also reach the caller. Earlier deletions do not roll back automatically.

OpenSSH checks the destination with SFTP before uploading. For [#476](https://github.com/pgsty/silo/issues/476), the corrected SFTP `Stat` checks the exact key first. Only a missing key triggers a lookup for a marker or a child under `new.txt/`. Without either, `put a.txt new.txt` writes `new.txt`. A listing error reaches the client. A trailing slash can be stripped from a new path, so create the directory first if you want `new.txt/a.txt`.

## Each batch entry owns its condition {#etag}

A client reads ETag A for `report` and includes it in a `DeleteObjects` entry. Another writer stores B before the request arrives. The old request model discarded the XML `ETag` element, so deletion could remove B unconditionally.

For [#509](https://github.com/pgsty/silo/issues/509), [#510](https://github.com/pgsty/silo/pull/510) preserves each condition and uses the locked check from [single-object deletion](/blog/design/conditional-delete/) for conditional entries. Checking at listing time or at the start of the batch would still leave room for a replacement between the check and the delete.

| Entry                 | Current state      | Result for that entry                    |
| --------------------- | ------------------ | ---------------------------------------- |
| Supplies A            | Current value is B | `PreconditionFailed`, B remains readable |
| Supplies A            | Key absent         | `NoSuchKey`                              |
| Omits ETag            | Key absent         | Existing idempotent delete behavior      |
| Explicitly empty ETag | Key present        | `PreconditionFailed`, object retained    |
{.wide .expand}

A key can occur more than once in a batch. Grouping by key alone would collapse distinct conditions. Clients should inspect per-entry results. Versioning, retention and replication apply their own constraints. See the [regression cases](https://github.com/pgsty/silo/blob/51059cd7d11dfe7b00ef454bfb430c4956f63b7a/cmd/object-handlers-conditional-delete_test.go#L188-L398).

## Expiration uses calendar arithmetic {#expiry}

Converting a long retention period to nanoseconds can wrap the deadline into the past. The calculation includes one additional UTC day boundary, so `106751` days can already trigger overflow. For [#487](https://github.com/pgsty/silo/issues/487), [#492](https://github.com/pgsty/silo/pull/492) switches to [calendar arithmetic](https://github.com/pgsty/silo/blob/5bac2e8a899adbf24327d742699c112364e726c8/internal/bucket/lifecycle/lifecycle.go#L541-L550).

For a positive interval, start at midnight UTC on the modification date and add the configured days plus one. The result saturates at `9999-12-31 00:00:00 UTC`. Zero days still returns the original timestamp. Tests check both the deadline and the lifecycle decision so an object due far in the future stays out of today's deletion set.

## Every required replication tag must match {#tags}

Suppose a rule's `And` requires both `team=red` and `class=archive`. An object with only `team=red` does not qualify under this rule. The old check succeeded on the first matching tag. For [#488](https://github.com/pgsty/silo/issues/488), [#493](https://github.com/pgsty/silo/pull/493) checks each required key and value and stops at the first mismatch.

The [matcher](https://github.com/pgsty/silo/blob/7f4a92783217df614005b653aadd28ed2a502620/internal/bucket/replication/filter.go#L95-L116) treats the rule as read-only. Copies of a structure can share the backing array of a slice. Appending tags to a temporary copy could therefore affect another match. Review past replicas at the destination against all applicable rules and retention requirements.

## What should the index contain after a version is deleted? {#notifications}

Two limitations remain open. [#468](https://github.com/pgsty/silo/issues/468) concerns the event emitted when a single DELETE removes a delete marker. [#470](https://github.com/pgsty/silo/issues/470) concerns the current object list kept by notification targets. The [format definitions](https://github.com/pgsty/silo/blob/aa2418c1f894151e88a41a7a16dcfe139c992bf6/internal/config/notify/help.go#L25-L27) distinguish the `access` journal, which records operations, from the `namespace` index, which tracks visible keys.

Write V1, create delete marker M, write V2, then remove the old M. V2 remains visible. Repeat the sequence without writing V2. Removing M should now reveal V1. [Deleting the index entry by key](https://github.com/pgsty/silo/blob/aa2418c1f894151e88a41a7a16dcfe139c992bf6/internal/event/target/redis.go#L187-L207) cannot distinguish those outcomes. A regression test should feed each sequence into one persistent index, compare the final entry with the readable version and check that delayed replay cannot remove a newer entry.

## Regression tests {#tests}

```bash
go test -tags kqueue,dev ./cmd -run '^Test(FTPObjectsToRemove|SFTPRequestServerObjectOperations|BulkDeleteETagCondition.*)$' -count=1
go test ./internal/bucket/lifecycle -run '^Test(ExpectedExpiryTime|EvalLongDays)$' -count=1
go test -race ./internal/bucket/replication -run '^TestReplicateTagFilters' -count=1
```
