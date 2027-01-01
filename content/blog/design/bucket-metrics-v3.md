---
title: "Which way do bucket bytes flow, and how old is the scan?"
linkTitle: "Bucket traffic and scan age"
date: 2027-01-01
lastmod: 2027-01-01
author: "PGSTY SILO Maintainers"
description: "An 8,192-byte upload and a 37-byte download expose an error that a total hides. The age of the last usage update needs an independent unit check."
summary: "An 8,192-byte upload and a 37-byte download expose an error that a total hides. The age of the last usage update needs an independent unit check."
tags: [Monitoring, Prometheus, Metrics V3]
weight: 10
draft: false
url: "/blog/design/bucket-metrics-v3/"
---

A bucket receives 8,192 bytes and sends 37. The sum is 8,229 either way, so reconciling total traffic misses a direction error. Check each direction separately and the old mapping shows uploads under sent bytes and downloads under received bytes.

The fix for [#461](https://github.com/pgsty/silo/issues/461) reached main in [#456](https://github.com/pgsty/silo/pull/456) on January 1, 2027. The table shows the same inputs on either side of the change. Check whether the deployed build includes [`1ac94e7d6`](https://github.com/pgsty/silo/commit/1ac94e7d6788a36d1bb267180d354ea567c7fb4d) or an equivalent fix before adjusting a dashboard.

| Metrics V3 series                                       |          Old reading | Corrected reading |
| ------------------------------------------------------- | -------------------: | ----------------: |
| `minio_bucket_api_traffic_received_bytes`               |                   37 |             8,192 |
| `minio_bucket_api_traffic_sent_bytes`                   |                8,192 |                37 |
| `minio_cluster_usage_buckets_since_last_update_seconds` | about 90,500,000,000 |        about 90.5 |
{.wide .expand}

## Direction follows the server {#direction}

The [bucket collector](https://github.com/pgsty/silo/blob/1ac94e7d6788a36d1bb267180d354ea567c7fb4d/cmd/metrics-v3-api.go#L149-L190) takes the server's perspective. `In` feeds `received` and `Out` feeds `sent`. The old HELP text reversed the directions too, so the descriptions and samples agreed with each other.

The regression test injects very different input and output counts for the same bucket, registers the actual collector and reads the Prometheus samples by their full metric names. That exercises the mapping between counters and exported series. The aggregate `/api/requests` endpoint retains its existing direction.

## Time since the last usage update {#age}

The [bucket usage collector](https://github.com/pgsty/silo/blob/1ac94e7d6788a36d1bb267180d354ea567c7fb4d/cmd/metrics-v3-cluster-usage.go#L144-L157) reports elapsed seconds. Converting a Go `time.Duration` directly to a float preserves its nanosecond count, a factor of one billion. Calling `Seconds()` also preserves fractional seconds.

The [age test](https://github.com/pgsty/silo/blob/1ac94e7d6788a36d1bb267180d354ea567c7fb4d/cmd/metrics-v3-cluster-usage_test.go#L27-L53) sets the update time about 90.5 seconds in the past. It measures elapsed seconds immediately before and after collection. The sample must fall between those readings, so the test needs no fixed timing tolerance on slower machines.

## Adjusting dashboards {#dashboards}

1. Keep the [metric names and labels](/operations/monitoring/metrics-and-alerts/#bucket-api). Check the build on each instance and inspect each direction for one bucket.
2. For corrected sources, remove any manual direction swap and any extra division by `1e9` for scan age. Queries already using the documented directions and seconds need no conversion.
3. Mark the upgrade time. Historical samples retain the old meaning. Compare complete windows on either side of the change so a rate calculation never spans the switch.

## Health metrics still need separate checks {#health}

The fix covers the three series above. [#489](https://github.com/pgsty/silo/issues/489) separately tracks omitted zero values in health metrics. Treat missing samples as unknown until the underlying state is established.

Write tolerance needs a separate check. The [underlying online count](https://github.com/pgsty/silo/blob/aa2418c1f894151e88a41a7a16dcfe139c992bf6/cmd/erasure-server-pool.go#L3697-L3705) already includes healing drives. With two of four drives online, one of them healing, and a write quorum of three, the margin is `2 − 3 = −1`. The [old calculation](https://github.com/pgsty/silo/blob/aa2418c1f894151e88a41a7a16dcfe139c992bf6/cmd/metrics-v3-cluster-erasure-set.go#L107-L113) counts one drive twice and gets zero. A change that exports zeros also needs to count each drive once and agree with the underlying write-health decision.

## Bucket metric regression tests {#tests}

```bash
go test -tags kqueue,dev ./cmd -run '^Test(BucketAPITrafficDirection|BucketUsageAgeSeconds)$' -count=1
```
