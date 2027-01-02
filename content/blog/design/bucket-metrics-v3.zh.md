---
title: "桶流量看哪一端，扫描年龄用什么单位？"
linkTitle: "桶流量与扫描年龄"
date: 2027-01-01
lastmod: 2027-01-01
author: "PGSTY SILO 维护团队"
description: "一次 8,192 字节的上传和一次 37 字节的下载，能发现总流量图里看不到的方向错误。扫描年龄还要单独验证时间单位。"
summary: "一次 8,192 字节的上传和一次 37 字节的下载，能发现总流量图里看不到的方向错误。扫描年龄还要单独验证时间单位。"
tags: [监控, Prometheus, Metrics V3]
weight: 10
draft: false
url: "/zh/blog/design/bucket-metrics-v3/"
---

同一个桶收到 8,192 字节，发出 37 字节。无论收发方向是否颠倒，两个计数器的和都是 8,229。按总流量核对账单时，这个错误很容易被忽略。分别对比两个方向才会发现，旧版把上传记作发出，下载记作收到。

[#461](https://github.com/pgsty/silo/issues/461) 的修复随 [#456](https://github.com/pgsty/silo/pull/456) 在 2027 年 1 月 1 日合入主线。下表给出同一份样本在修复前后的读数。判断部署是否需要调整时，请按所用构建是否包含 [`1ac94e7d6`](https://github.com/pgsty/silo/commit/1ac94e7d6788a36d1bb267180d354ea567c7fb4d) 或等效修复区分。

| Metrics V3 指标                                         |            旧读数 | 修复后的读数 |
| ------------------------------------------------------- | ----------------: | -----------: |
| `minio_bucket_api_traffic_received_bytes`               |                37 |        8,192 |
| `minio_bucket_api_traffic_sent_bytes`                   |             8,192 |           37 |
| `minio_cluster_usage_buckets_since_last_update_seconds` | 约 90,500,000,000 |      约 90.5 |
{.wide .expand}

## 方向由服务端定义 {#direction}

[桶采集器](https://github.com/pgsty/silo/blob/1ac94e7d6788a36d1bb267180d354ea567c7fb4d/cmd/metrics-v3-api.go#L149-L190)从服务端看流量。入站计数 `In` 对应 `received`，出站计数 `Out` 对应 `sent`。旧的 HELP 文本也跟着写反了，所以只比较说明和样本，两者仍然一致。

回归测试给同一个桶注入相差很大的入站和出站字节数，注册实际采集器，再按完整指标名读取 Prometheus 样本。这样能覆盖计数器到导出名之间的映射。这里的改动限于桶维度，聚合端点 `/api/requests` 的方向没有变化。

## 扫描完成后过了多久 {#age}

[桶用量采集器](https://github.com/pgsty/silo/blob/1ac94e7d6788a36d1bb267180d354ea567c7fb4d/cmd/metrics-v3-cluster-usage.go#L144-L157)把上次用量更新以来的时长转成秒。Go 的 `time.Duration` 直接转浮点数会保留纳秒计数，造成十亿倍偏差。调用 `Seconds()` 后能保留小数，短于一秒的间隔也有意义。

[时间测试](https://github.com/pgsty/silo/blob/1ac94e7d6788a36d1bb267180d354ea567c7fb4d/cmd/metrics-v3-cluster-usage_test.go#L27-L53)将上次更新时间设在约 90.5 秒前，在采集动作前后各读一次过去的秒数。样本只需要落在这两个值之间，慢机器也不依赖固定误差窗口。

## 仪表盘迁移 {#dashboards}

1. 保留[指标名和标签](/zh/operations/monitoring/metrics-and-alerts/#bucket-api)。按服务实例核实构建，先单独查看一个桶的两个方向。
2. 对已修复的采集源，取消查询中人为交换的收发方向，以及为扫描年龄额外除以 `1e9` 的表达式。原本按指标名和秒数配置的查询无需换算。
3. 标注升级时间。历史样本仍保留旧含义。比较趋势时，分别选取升级前后的完整时间窗，避免跨越切换点求速率。

## 健康指标的零值和缺失 {#health}

采集器没有返回样本时，无法判断磁盘是否在线。包含 [#489](https://github.com/pgsty/silo/issues/489)、[#508](https://github.com/pgsty/silo/pull/508) 修正的构建会为离线盘或不健康的纠删集上报健康值 `0`，读写余量保留零值和负值。拿不到纠删集数据时仍然没有对应样本。使用 `absent()` 的告警应把采集缺失和已知故障分开处理。

另一个边界是写入余量。[底层健康检查](https://github.com/pgsty/silo/blob/aa2418c1f894151e88a41a7a16dcfe139c992bf6/cmd/erasure-server-pool.go#L3697-L3705)的在线数已包括正在修复的盘。若 4 盘中只有 2 盘在线，其中 1 盘正在修复，写入要求 3 盘，余量应为 `2 − 3 = −1`。[旧公式](https://github.com/pgsty/silo/blob/aa2418c1f894151e88a41a7a16dcfe139c992bf6/cmd/metrics-v3-cluster-erasure-set.go#L107-L113)又计入 1 盘，得出 0。修正后的采集器直接使用纠删集的写健康判定。若 3 盘在线，其中 1 盘正在修复，则恰好满足写仲裁，余量为 0。

[纠删集采集器](https://github.com/pgsty/silo/blob/5ad681572269b65cf8e0263dda765ee4a7ef7fb4/cmd/metrics-v3-cache.go#L103-L117)会缓存一分钟的健康结果。磁盘重新上线后，集群健康接口可能已恢复正常，指标仍需等缓存刷新。

## 指标回归入口 {#tests}

```bash
go test -tags kqueue,dev ./cmd -run '^Test(BucketAPITrafficDirection|BucketUsageAgeSeconds|ErasureSetHealthMetricsReportZero|DriveHealthMetricReportsOffline)$' -count=1
```
