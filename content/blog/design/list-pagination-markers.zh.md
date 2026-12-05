---
title: "S3 列表分页：完整游标、目录对象冲突与精确前缀匹配"
linkTitle: "S3 列表分页修复"
date: 2026-12-05
author: "PGSTY SILO 维护团队"
description: "解析 ListObjectsV2 start-after、ListObjectsV1 marker、max-keys=1 与目录对象同名冲突为何会提前结束列表，以及 SILO PR #376 如何恢复精确分页。"
tags: [设计, S3, 列表, 分页, SILO]
weight: 10
url: "/zh/blog/design/list-pagination-markers/"
---

**已合入 `pgsty/silo` `main` 分支（[PR #376](https://github.com/pgsty/silo/pull/376)，提交 [`17390407e`](https://github.com/pgsty/silo/commit/17390407e) .. [`0fadd74c8`](https://github.com/pgsty/silo/commit/0fadd74c8)），解决 [#363](https://github.com/pgsty/silo/issues/363) 与 [#373](https://github.com/pgsty/silo/issues/373)；计划随 [SILO Server 20261206](/zh/release/silo-20261206/) 发布。**

正确的 S3 分页语义要求：使用 `ListObjectsV2`（`start-after` / `continuation-token`）、`ListObjectsV1`（`marker`）或 `ListObjectVersions`（`key-marker` / `version-id-marker`）遍历桶或前缀时，必须按字典序不遗漏地返回每个可见键，直到 `IsTruncated=false`。社区报告的两个问题（`@sagiba` 提交的 [#363](https://github.com/pgsty/silo/issues/363) 与 [#373](https://github.com/pgsty/silo/issues/373)）揭示了冷盘遍历、metacache 缓存流和单条分页之间相互叠加的六处缺陷——它们会让列表在仍有后续键时提前以 `IsTruncated=false` 结束。

## 六类分页失效路径 {#failure-modes}

1. **磁盘遍历中的截断游标剪枝（`17390407e`）**：冷盘遍历在裁剪子树时未保留完整的相对逻辑 marker，并把解析后早于 marker 的 XL 目录叶节点计入了遍历限额。带 `marker` 或 `start-after` 的冷分页可能在抵达 marker 之后首个键前就耗尽限额，返回空页且 `IsTruncated=false`。
2. **`ListObjects` 中的目录对象与隐式前缀冲突（`c63d2b5eb`）**：使用 `/` 分隔符时，显式零字节目录对象 `P/` 与隐式前缀 `P/` 共享同一名称。由于内部下界包含 marker 本身，这两个条目会占满 `max-keys=1` 续传页的两个槽位，随后双双被当作已返回键过滤掉，导致空页提前结束并丢弃全部后续条目。
3. **`max-keys=1` 下的精确前缀短路（`b6264d5f1`）**：把精确匹配 `prefix` 的单个对象直接视为遍历终点，会忽略共享同一字节前缀的兄弟键（如 `foo` 与 `foobar`）以及显式目录对象下的子键（如 `P/` 与 `P/child`）。
4. **无 `version-id-marker` 时的版本列表下界（`1215b92ae`）**：`ListObjectVersions` 在未指定 `version-id-marker` 时仍将 key marker 作为闭区间并预留额外槽位，在每页 1 键的场景下复现了同样的目录对象碰撞提前截断问题。
5. **受限磁盘遍历在子目录满额后越界读取（`d24fd332c`）**：`WalkDir` 仅在弹出待扫描目录前检查限额，而不是在扫描完该目录后立即检查。当某个子目录已耗尽限额时，下一条目录项仍会被读出并发送，跳过该目录剩余未列条目，只能依赖调用方多读后丢弃。
6. **目录前缀重复计数与缓存末页误判（`0fadd74c8`）**：显式目录对象与其同名隐式目录在去重前可能按两条计入 `max-keys`；同时缓存分页跨块读取时缺少“满页后再前瞻一条合格条目”的逻辑，无法准确区分刚好满页的末页（`IsTruncated=false`）与后续仍有条目的截断页（`IsTruncated=true`）。

## 精确下界与单条前瞻设计 {#design}

PR #376 在 `cmd/metacache-walk.go`、`cmd/metacache-set.go`、`cmd/metacache-stream.go`、`cmd/metacache-entries.go`、`cmd/metacache-server-pool.go` 与 `cmd/erasure-server-pool.go` 中一并修复上述六条路径，不改变磁盘格式、游标编码或 S3 请求参数：

| 列表层次                                           | 强制维持的不变量                                                                                                                                                                                                                      |
| -------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 磁盘遍历下界（`17390407e`）                        | 子树剪枝时保留完整相对逻辑 marker；在将条目计入磁盘遍历限额前，对解析出的逻辑对象名再次与 marker 比较；仅在同键版本续传时包含等值。                                                                                                   |
| 开区间与闭区间下界分离（`c63d2b5eb`、`1215b92ae`） | 对 `ListObjects`（V1/V2 及缓存续传）和未携带 `version-id-marker` 的 `ListObjectVersions`，在应用页大小限制前直接将内部下界推进到解码后 marker 的字节序直接后继；仅在携带 `version-id-marker` 需在同一键内续传时保留闭区间和额外槽位。 |
| 精确前缀走常规遍历（`b6264d5f1`）                  | 取消精确匹配的单对象短路，统一走常规前缀遍历，从而在 `max-keys=1` 时正确检测兄弟键与子键并设置 `IsTruncated`。                                                                                                                        |
| 受限遍历及时止步（`d24fd332c`）                    | 每弹出并扫描一个目录达到限额后立即停止，保证任意受限遍历结果都是完整字典序遍历的严格前缀。                                                                                                                                            |
| 前缀去重与缓存前瞻（`0fadd74c8`）                  | 应用 `max-keys` 前将显式目录对象与其隐式目录合并计作一个公共前缀；跨缓存块传递上一可见条目，并在凑满一页后再读取一条合格条目以判定 `IsTruncated`；`max-keys=0` 的版本列表即使在同键内续传也保持返回空页。                             |
{.wide .expand}

## 运维边界与限制 {#limits}

- **无需数据迁移或新增开关**：既有桶、目录对象与客户端续传令牌完全兼容，随节点升级直接生效。
- **不改变快照语义**：与 S3 规范及既有 SILO 版本一致，分页遍历不对并发写入提供跨页一致性快照。
- **分段上传列表独立追踪**：`ListMultipartUploads` 的前缀与分页限制仍独立记录于 [#79](https://github.com/pgsty/silo/issues/79) 与 [ListMultipartUploads 设计记录](/zh/blog/design/list-multipart-uploads/#implementation)。

## 回归验证 {#verification}

`cmd/metacache-walk-forward_test.go` 与 `cmd/metacache-stream_test.go` 覆盖了冷 V1/V2 分页、连续目录对象碰撞下的显式 marker 与服务端游标续传、带兄弟键与子键的精确前缀匹配、单盘全限额 `WalkDir` 遍历、每页 1/2 键的多版本续传以及跨块缓存分页（`TestWalkDirForwardTo`、`TestWalkDirLimit`、`TestListObjectsForwardPagination`、`TestListObjectVersionsForwardIncludesMarker`、`TestListObjectVersionsForwardPagination` 与 `TestMetacachePageAcrossBlocks`）。

[PR #376](https://github.com/pgsty/silo/pull/376) · [Issue #363](https://github.com/pgsty/silo/issues/363) · [Issue #373](https://github.com/pgsty/silo/issues/373) · [SILO 20261206 发布准备](/zh/release/silo-20261206/)
