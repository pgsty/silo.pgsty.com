---
title: "Why can LIST show a gap after conditional writes?"
linkTitle: "Conditional writes and concurrent LIST"
date: 2027-01-01
lastmod: 2027-01-01
author: "PGSTY SILO Maintainers"
description: "An append-only log needs a single winner for each key and a safe checkpoint across keys. Each property requires its own evidence."
summary: "An append-only log needs a single winner for each key and a safe checkpoint across keys. Each property requires its own evidence."
tags: [S3 API, Erasure Coding, Listing]
weight: 10
draft: false
url: "/blog/design/conditional-create-and-list/"
---

Consider an append-only log. A writer creates `log/000006` with `If-None-Match: *` and waits for success before creating `log/000007`. A reader uses `ListObjectsV2` to find entries after its checkpoint.

The writer needs to know whether two clients can both create entry 6. The reader needs to know whether seeing entry 7 lets it advance its checkpoint to 7. **Serializing writes to one key and taking a snapshot across keys are separate properties.** As of January 1, 2027, [#522](https://github.com/pgsty/silo/pull/522) has fixed [#521](https://github.com/pgsty/silo/issues/521) on main. The concurrent listing behavior in [#463](https://github.com/pgsty/silo/issues/463) remains observable.

## How a writer establishes absence under the lock {#create}

The set of reachable drives can change during a cold start. Consider three drives and one parity shard. Both requests checked the key before reading their bodies. The second reaches its commit step later.

| Step                               | Reachable drives | Observation                                                                      |
| ---------------------------------- | ---------------- | -------------------------------------------------------------------------------- |
| The first request commits          | B and C          | Both writes succeed and the client receives success.                             |
| The second rechecks under the lock | A and B          | A lacks the key, B holds the committed version and C is temporarily unreachable. |
| The client retries after recovery  | A, B and C       | The existing object is visible. Conditional creation returns 412.                |
{.wide .expand}

The initial metadata reduction used `floor(N/2)` as the minimum read threshold. On three drives, A's lone missing reply could let the second writer conclude that the object was absent. Even with writers taking the lock in turn, the second create could overwrite the first.

The [fix](https://github.com/pgsty/silo/blob/5060e7900d18596d12a78961b7a8625f92899434/cmd/erasure-metadata.go#L569-L590) uses `ceil(N/2)` for the initial threshold. That requires two replies on three drives and three on five. Any such set intersects the committed majority. The second step above has insufficient evidence of absence and returns a retryable read-quorum error. A retry must retain the original condition.

Even-sized sets keep their threshold. Zero parity still requires every drive. Subsequent quorum selection based on the object's layout stays unchanged. The [three- and five-drive regression](https://github.com/pgsty/silo/blob/5060e7900d18596d12a78961b7a8625f92899434/cmd/erasure-server-pool-put-conditional_test.go#L684-L734) also reads back the first writer's bytes and ETag.

## How a sorted page can have a gap {#list}

The [listing merger](https://github.com/pgsty/silo/blob/aa2418c1f894151e88a41a7a16dcfe139c992bf6/cmd/metacache-server-pool.go#L436-L480) scans erasure sets concurrently and merges the streams in key order. The scans can pass the same key range at different times.

1. LIST starts. Set A's scan passes the position of entry 6 before the writer commits it.
2. The writer commits 6 to A, receives success, then commits 7 to B.
3. Set B's scan reaches entry 7. The merger receives 7 and never receives 6.

This single page can be correctly sorted and have `IsTruncated=false` while omitting 6. Increasing the page size or reinterpreting a continuation token cannot revisit the position that A already scanned.

A single-node test with two four-drive sets reproduced gaps on a single page. Once writes stopped, a fresh traversal returned the complete sequence. We also checked the last two acknowledged entries at the start of each request and observed no omissions among them. That bounds the observation. If a LIST started after a successful write omits that key, preserve the ordering of the requests and responses for separate investigation.

## Where a reader checkpoints {#checkpoint}

For a gap-free append-only log that retains its entries, checkpoint the **last contiguous entry processed successfully**. If the checkpoint is 5 and only 7 appears, buffer 7 if useful, keep the checkpoint at 5 and repeat the listing with `StartAfter=log/000005`. Process 6 before 7. Saving 7 immediately would explicitly exclude 6 from the next query.

If permanent gaps or pruning are allowed, the writer needs to publish committed ranges or a manifest. Repeated listing alone cannot tell the reader whether a gap will ever close. See also the [pagination design](/blog/design/list-pagination-markers/) for cursor handling.
