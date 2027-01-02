---
title: "删除或复制之前，怎样确定哪些对象符合条件？"
linkTitle: "删除与复制的作用范围"
date: 2027-01-01
lastmod: 2027-01-01
author: "PGSTY SILO 维护团队"
description: "目录边界、逐项 ETag、到期日和多标签规则决定一次操作能触及哪些对象。四个回归用例也检查哪些对象应留在原处。"
summary: "目录边界、逐项 ETag、到期日和多标签规则决定一次操作能触及哪些对象。四个回归用例也检查哪些对象应留在原处。"
tags: [S3 API, 生命周期, 复制]
weight: 10
draft: false
url: "/zh/blog/design/object-operation-scope/"
---

一次批量操作可能对每个选中的键都执行成功，却选错了键。最有用的回归检查，是在目标旁边放一个只差一个条件的对象，操作完成后确认它仍在原处，或者从未出现在复制目标端。

部署时请核对各项变更是否已包含在所用构建中。升级可以纠正后续判定，已经删除或复制的历史数据仍需单独检查。

## 目录边界必须包含斜杠 {#directory}

FTP 和 SFTP 在对象键上模拟目录。对 `photos` 做递归目录删除，裸前缀会同时匹配 `photos`、`photos/a.jpg`、`photos.txt` 和 `photos-2024/a.jpg`。真正位于该目录内的只有 `photos/a.jpg`。

[#467](https://github.com/pgsty/silo/issues/467)、[#477](https://github.com/pgsty/silo/pull/477) 让两个驱动共用的 [removeFTPDirectory](https://github.com/pgsty/silo/blob/ada7ee76c4aaed06187f18ea99a59aa60d86ee2c/cmd/ftp-server-driver.go#L481-L519) 用 `photos/` 列举。目录标记 `photos/` 本身也在范围内。同名独立对象 `photos` 要保留。只有同名普通对象时，应返回错误。列表中途失败也要让调用者知道，已经完成的删除不会自动回滚。

OpenSSH 上传也依赖这条边界。包含 [#476](https://github.com/pgsty/silo/issues/476) 修正的 SFTP `Stat` 先查精确键。只有键不存在时，才检查 `new.txt/` 下是否有目录标记或子对象。两者都没有时，`put a.txt new.txt` 写入 `new.txt`。列举错误会返回给客户端。新路径的尾斜杠可能被清理，若希望写入 `new.txt/a.txt`，请先创建目录。

## 条件属于批删中的每一项 {#etag}

客户端读到键 `report` 的 ETag A，把它放进 `DeleteObjects` 的一个条目。发送之前另一个写者已经写入 B。早期的请求模型忽略了 XML 中的 `ETag`，B 会被无条件删除。

[#509](https://github.com/pgsty/silo/issues/509)、[#510](https://github.com/pgsty/silo/pull/510) 保留每一项的条件，带条件的条目复用[单对象删除](/zh/blog/design/conditional-delete/)的锁内检查。如果只在列举时或批处理开始时比较，另一个写者仍可在比较和删除之间替换对象。

| 条目        | 当前状态   | 该项的结果                     |
| ----------- | ---------- | ------------------------------ |
| 带 A        | 当前值为 B | `PreconditionFailed`，B 可读   |
| 带 A        | 键不存在   | `NoSuchKey`                    |
| 未提供 ETag | 键不存在   | 沿用幂等删除语义               |
| 显式空 ETag | 键存在     | `PreconditionFailed`，对象保留 |
{.wide .expand}

同一键可以在一批中出现多次。不能只按键名合并不同条件。调用方应检查响应中的逐项结果。带版本的对象、保留策略和复制还各有自己的约束，见[回归测试](https://github.com/pgsty/silo/blob/51059cd7d11dfe7b00ef454bfb430c4956f63b7a/cmd/object-handlers-conditional-delete_test.go#L188-L398)。

## 到期日要按日历计算 {#expiry}

规则要求长期保留时，先把天数换算成纳秒可能让日期回绕到过去。原算法还要额外跨过一天的 UTC 边界，`106751` 天已能触发溢出。[#487](https://github.com/pgsty/silo/issues/487)、[#492](https://github.com/pgsty/silo/pull/492) 改用[日历加法](https://github.com/pgsty/silo/blob/5bac2e8a899adbf24327d742699c112364e726c8/internal/bucket/lifecycle/lifecycle.go#L541-L550)。

对正天数，先取修改日的 UTC 零点，再加规则天数和一天。超过可表达范围时停在 `9999-12-31 00:00:00 UTC`。传入零天仍返回原时间。测试要同时验证到期日和实际生命周期判定，确保原本未来才到期的对象今天没有进入删除集合。

## 多个复制标签要全部匹配 {#tags}

假设一条规则的 `And` 同时要求 `team=red` 和 `class=archive`。只有 `team=red` 的对象不符合这条规则。之前的判断在找到任意匹配项时就返回成功。[#488](https://github.com/pgsty/silo/issues/488)、[#493](https://github.com/pgsty/silo/pull/493) 改为逐对核实键和值，任何一个不符就停止。

[匹配函数](https://github.com/pgsty/silo/blob/7f4a92783217df614005b653aadd28ed2a502620/internal/bucket/replication/filter.go#L95-L116)只读规则。复制结构体时切片仍可能共享底层数组，向临时副本追加标签也可能干扰另一次匹配。历史上多复制的对象应在目标端对照所有适用规则和保留要求核查。

## 删除一个版本后，索引应该保留什么 {#notifications}

这里还有两项待解决的限制。[#468](https://github.com/pgsty/silo/issues/468) 涉及单删对删除标记的事件分类，[#470](https://github.com/pgsty/silo/issues/470) 涉及通知目标维护的当前对象列表。操作日志 `access` 要保留发生过的事件，`namespace` 索引则要反映操作后仍然可见的键。两者的[用途不同](https://github.com/pgsty/silo/blob/aa2418c1f894151e88a41a7a16dcfe139c992bf6/internal/config/notify/help.go#L25-L27)。

一个测试就能看出区别。写入版本 V1，创建删除标记 M，再写入 V2，最后移除旧标记 M。此时 V2 仍可见。再做一组对照，跳过写入 V2 的步骤，移除 M 后应重新看到 V1。[按键删除索引](https://github.com/pgsty/silo/blob/aa2418c1f894151e88a41a7a16dcfe139c992bf6/internal/event/target/redis.go#L187-L207)无法区分这两种结果。验证修复时应让同一索引连续处理整组事件，再与实际可读版本比较。还要验证旧事件延迟重放不会清掉更新的记录。

## 回归入口 {#tests}

```bash
go test -tags kqueue,dev ./cmd -run '^Test(FTPObjectsToRemove|SFTPRequestServerObjectOperations|BulkDeleteETagCondition.*)$' -count=1
go test ./internal/bucket/lifecycle -run '^Test(ExpectedExpiryTime|EvalLongDays)$' -count=1
go test -race ./internal/bucket/replication -run '^TestReplicateTagFilters' -count=1
```
