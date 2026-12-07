---
title: "多存储池内部配置一致性：在读取与重写前证明缺失"
linkTitle: "多池配置一致性"
date: 2026-12-05
author: "PGSTY SILO 维护团队"
description: "说明多存储池下 .minio.sys 内部配置的读取与重写为何必须在仲裁前按盘证明缺失、按最新活跃池定向重写，并严格隔离退役存储池。"
tags: [设计, 存储, 多存储池, 一致性, SILO]
weight: 10
url: "/zh/blog/design/multi-pool-config-consistency/"
---

**已随 [SILO Server 20261207](/zh/release/silo-20261207/) 正式发布（[`d156ce55b`](https://github.com/pgsty/silo/commit/d156ce55b)、[PR #384](https://github.com/pgsty/silo/pull/384) [`02abeb806`](https://github.com/pgsty/silo/commit/02abeb806) 与 [PR #387](https://github.com/pgsty/silo/pull/387) [`84fd5f8ad`](https://github.com/pgsty/silo/commit/84fd5f8ad)）。**

集群内部元数据（IAM 记录、存储桶配置、复制状态与用量缓存等）以对象形式保存在 `.minio.sys` 元数据桶中，分布在承载业务数据的同一组纠删码存储池里。在多存储池部署中，同一个配置键可能位于某个存储池，而其他存储池要么没有副本，要么残留历史写入或池迁移留下的旧副本。一旦读取或重写把失联或元数据损坏的存储池误判为“空”，SILO 就可能静默回退到默认配置，或在多个池间分裂出冲突副本。

## 复核发现的六类缺陷 {#root-causes}

对初版多池配置重写保护（`d156ce55b`）的深度复核暴露出六个具体缺口：

1. **偶数盘组仲裁失败被误判为缺失**：在偶数盘宽的纠删码集合中，当所有磁盘都返回了响应但没有任何单一版本达到读仲裁时（例如部分盘元数据损坏），集合查找会把持有旧/新版本的磁盘统计进缺失集合，从而让持有最新配置的存储池看起来为空。
2. **奇数盘组二次读取与 UUID 版本盲区**：通过二次查找 `null` 版本来确认奇数盘组缺失，不仅使元数据读 I/O 翻倍，还会漏掉较新的 UUID 版本。
3. **变更前置检查缺少缺失证明**：条件写前置检查（`checkCurrentPreconditions`）、退役迁移前检查以及写池选择路径在操作 `.minio.sys` 前未要求缺失证明。
4. **正文读取在定位成功后仍返回缺失**：即使 `GetObjectInfo` 找到了元数据对象，随后对 `.minio.sys` 的正文读取在失去读仲裁时仍可能向上返回 `ObjectNotFound`，导致配置加载器从默认配置重新初始化。
5. **通用写入查找与读取语义分裂**：配置重写走通用写入查找时，同时间戳平局顺序与读取不一致、会忽略正在退役存储池上的副本，甚至可能给新重写分配早于被替换副本的时间戳。
6. **旧副本无法删除阻塞健康池重写**：当持有旧副本的另一存储池有半数磁盘离线导致无法删除旧副本时，即使当前活跃副本所在的存储池完全健康，配置重写也会失败。

## 在仲裁归约前证明缺失 {#absence-proof}

`cmd/erasure-server-pool-consistency.go` 与 `cmd/erasure-server-pool.go`（`02abeb806`）在多池 `.minio.sys` 查找中引入 `metaEvidence`，于仲裁归约**之前**记录每块盘的原始应答，并关闭快速路径（`FastGetObjInfo = false`）以等待集合内所有磁盘应答：

- **判定阈值**：只有当集合中至少 `ceil(N/2)` 块盘明确回报所请求版本不存在（`errFileNotFound` 或 `errFileVersionNotFound`）时，才证明该存储池确实没有该副本。因为 `.minio.sys` 写入使用 `MaxParity`，已提交的副本至少落在 `floor(N/2)+1` 块盘上，不可能在 `ceil(N/2)` 块盘上同时缺失。
- **中断残留不阻塞正常故障容忍**：中断删除或写入留下的零星残留副本不会在另一块盘离线时阻塞读取。
- **严格守住奇偶冗余边界**：偶数盘组在一半磁盘离线时仍可读取；奇数或偶数盘组在过半磁盘离线时无法证明缺失，统一返回读仲裁错误（`metaAbsenceUnproven`）。
- **全路径统一语义**：元数据查找（`poolLookups`）、条件写前置检查、退役迁移检查与 `.minio.sys` 正文读取共享同一套 `metaEvidence.provesAbsence()` 判定，无需二次读取。同时，更新的删除标记也会终止指定版本读取。

枚举 `.minio.sys` 时，每个纠删集以配置盘数计算仲裁。即使部分盘在线，某个对象仍可能缺少足够的可读副本或缺失证据。此时或足够多的磁盘遍历失败时，枚举返回读仲裁错误。IAM 刷新保留之前的缓存，令牌撤销也会报错，操作方可在磁盘恢复后重试。

## 重写选池、旧副本清理与时间戳排序 {#rewrite-rules}

重写 `.minio.sys` 对象时，SILO 基于同一套经缺失证明的多池视图选择目标存储池：

| 元数据键的多池状态                         | 写入目标与清理规则                                                                                                                                                                           |
| ------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 一个或多个活跃（非退役）池持有有效副本     | 在持有最新有效副本的活跃池内原地重写（时间戳相同时取索引最小的池，与读取一致）。先尽力清理其他活跃池上的旧有效副本；若旧副本因对端故障无法删除，由于新重写时间戳严格更晚，不再阻塞本次重写。 |
| 活跃池均健康且无副本，仅退役池持有副本     | **绝不**向退役池写入或清理退役池。按容量选择活跃池（若存在无法应答的活跃池，则转入下一条规则）。                                                                                             |
| 未在活跃池看到副本，但存在无法应答的活跃池 | 无法应答的活跃池可能持有现有副本；将写入定向到首个无法应答的活跃池并要求其写仲裁，避免在其他池静默分裂出第二份副本。                                                                         |
| 所有存储池均应答并证明缺失                 | 按容量放置，并恢复单存储池场景的容量校验。                                                                                                                                                   |
{.wide .expand}

另加两条不变量保护时序与池内本地状态：

- **单调重写时间戳**：普通配置重写的 `ModTime` 严格晚于所有可见副本（包括退役池上的副本与删除标记）。迁移、复制以及显式指定版本或保留 ETag 的写入维持各自原有时间戳。
- **按精确文件名隔离扫描缓存**：迁移单集合扫描用量缓存时按精确文件名匹配，不误删其他存储池的缓存文件。

## 投票节点断连时的命名空间锁有界等待 {#lock-quorum}

多存储池下 `.minio.sys` 的命名空间锁仍锚定在 Pool 0（`erasureServerPools.NewNSLock`）。此前当 Pool 0（或任一纠删集中的过半锁投票节点）离线时，`dsync` 将投票节点失联与正常锁竞争同等对待，持续重试直至耗尽 10 分钟锁超时预算（[#386](https://github.com/pgsty/silo/issues/386)）。

[PR #387](https://github.com/pgsty/silo/pull/387)（`84fd5f8ad`）将投票节点断连导致的仲裁不足与锁竞争显式分离：

- **3 秒重连宽限后返回可重试 `503`**：当已连接的锁投票节点不足以达成仲裁（`errLockNoQuorum`）时，`dsync` 最多等待 3 秒重连宽限并执行最后一次取锁尝试，随后立即返回可重试的仲裁错误（`InsufficientReadQuorum` → `503 SlowDownRead`、`InsufficientWriteQuorum` → `503 SlowDownWrite`，或管理写接口上的 `XMinioAdminConfigNoQuorum`）。
- **与存储复制回退及自适应竞争退避解耦**：锁仲裁错误不会误触发依赖存储层证据的双活复制代理回退，也不会推高自适应锁竞争超时；配置启动引导与排队中的原生归档恢复所有权接管可在短暂锁失联后安全重试。

## 已知边界 {#limits}

- **部分写漏盘叠加后续丢盘**：若初始写入时已有部分盘未落盘，随后在 heal 修复前又有另一块盘丢失文件，剩余盘数可能满足 `ceil(N/2)` 缺失条件而被判为缺失。
- **权威池失联期间的双池分裂**：早期版本遗留，或退役池持有唯一副本且失联期间发生重写，都可能造成一个键同时存在于两个池。若失联池上的副本因时钟偏差排序晚于写入端时钟，在该池恢复后旧副本会重新胜出；若其位于退役池，后续迁移还会将其覆盖到新重写之上。修改或删除多池配置前请先恢复存储池可用性，并在恢复后核对落盘配置值。

## 回归验证 {#verification}

`cmd/erasure-server-pool-config-edge_test.go`、`cmd/erasure-server-pool-config-rewrite_test.go` 以及 [PR #387](https://github.com/pgsty/silo/pull/387) 的 `dsync` 锁仲裁测试覆盖了 25+ 项边界场景，包括 `TestConfigCorruptHoldersAreNotAbsence`、`TestSinglePoolConfigAbsenceProof`、`TestConfigOfflineHoldersAreNotAbsence`、`TestConfigPrechecksProveAbsence`、`TestConfigBodyReadFailureIsNotAbsence`、`TestConfigAbsenceNeedsNoSecondRead`、`TestConfigTieKeepsServedCopy`、`TestConfigRewriteSortsAfterReplacedCopy`、`TestConfigRewriteSortsAfterSuspendedCopy`、`TestConfigMoveRetiresOlderCopies`、`TestConfigWriteWithPoolDown`、`TestConfigDeleteAcrossPools`、`TestConfigDeleteLeftoverIsAbsence` 与 `TestConfigMoveCacheNameIsExact`。

[PR #384](https://github.com/pgsty/silo/pull/384) · [PR #387](https://github.com/pgsty/silo/pull/387) · [Issue #386](https://github.com/pgsty/silo/issues/386) · [SILO 20261207 发布说明](/zh/release/silo-20261207/)
