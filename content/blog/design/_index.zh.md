---
title: 设计归档
linkTitle: 设计
description: PGSTY SILO 的架构设计、S3 兼容性契约、复制不变量与工程决策记录。
weight: 40
icon: fa-solid fa-pen-ruler
sidebar_expanded: true
blog_index: list
cascade:
  images: [/images/blog/silo-design.webp]
---

设计归档记录 PGSTY SILO 的核心工程决策：缺陷根因、S3 与 IAM 协议不变量、备选方案取舍、运维边界与回归测试索引。

## 2027-01-01 服务端行为与回归测试 {#january-2027}

以下记录以服务端主线为准。各篇列出对应实现和仍然存在的限制，便于对照部署版本。

- [S3 Select 怎样处理空输入、缺字段和 NULL](/zh/blog/design/select-record-semantics/)用四条记录解释聚合与条件判断，再看嵌套对象怎样写入 CSV 的一列。
- [一次 S3 请求的结果，下一次请求能用吗？](/zh/blog/design/s3-response-values/)通过回读核对加密 POST 的 ETag、复制后的缓存日期和稀疏分片的字节范围。
- [桶流量与扫描年龄](/zh/blog/design/bucket-metrics-v3/)说明 Metrics V3 修正了哪些方向和单位，以及旧仪表盘如何撤掉补偿。
- [条件创建与并发列表](/zh/blog/design/conditional-create-and-list/)分别讨论创建同一个键所需的仲裁，以及顺序日志的读者何时可以推进检查点。
- [删除或复制之前，怎样确定哪些对象符合条件？](/zh/blog/design/object-operation-scope/)讨论目录边界、逐项 ETag、超长过期时间和多标签过滤。

## 2026-12-12 删除复制的完成条件 {#delete-replication}

- [重复 DELETE 与待复制的删除标记](/zh/blog/design/replication-reliability/#pending-delete-marker)解释了为什么缺少目标结果的任务不能写回源端进度（[#391](https://github.com/pgsty/silo/issues/391)）。
- [多目标删除复制何时可以清理源版本](/zh/blog/design/multi-target-delete-replication/)讨论只收到部分回执时，如何保留其他目标的待办，以及为什么跨池写入失败后仍能重试（[#400](https://github.com/pgsty/silo/issues/400)）。

<span id="maintenance-candidates"></span>

## 2026 年 12 月：联合发布工程设计记录 {#december-2026-release}

本节汇总随 2026 年 12 月联合发布（[SILO Server 20261207](/zh/release/silo/20261207/)、[Console 2.8.2](/zh/release/console/2.8.2/)、[mcli 20261207](/zh/release/mc/20261207/) 与 [silo-pkg v3.17.3](/zh/release/pkg/3.17.3/)）正式交付的核心工程设计记录：

- [多存储池内部配置一致性：在读取与重写前证明缺失](/zh/blog/design/multi-pool-config-consistency/)（`d156ce55b`、[PR #384](https://github.com/pgsty/silo/pull/384)、[PR #387](https://github.com/pgsty/silo/pull/387)）：为何 `.minio.sys` 的查找、条件写、正文读取与重写必须在仲裁归约前按盘证明缺失（`ceil(N/2)` 块盘明确缺失），并在最新活跃池原地重写、保证单调时间戳、隔离退役池，以及在投票节点断连时对命名空间锁等待执行有界快速失败（`#386`）。
- [KMS 密钥级鉴权、IAM 桶资源匹配与 SSE-KMS 上传条件绑定](/zh/blog/design/kms-key-scope-and-iam-matching/)（[silo-pkg v3.17.3](/zh/release/pkg/3.17.3/)、[PR #381](https://github.com/pgsty/silo/pull/381)、`1dfbdd27a`）：为何 KMS 密钥创建与状态路由按不做路径规整的字面名强制评估 `arn:minio:kms:::<key>` 资源、IAM 与桶策略如何拦截无前缀通配资源并隔离 `NotAction` 命名空间、桶级 `Resource`/`NotResource` 匹配如何守住 `SN-2026-004`，以及 SSE-KMS 上传条件如何绑定到显式请求头或已签名 `POST` 表单字段。
- [S3 列表分页：完整游标、目录对象冲突与精确前缀匹配](/zh/blog/design/list-pagination-markers/)（[#363](https://github.com/pgsty/silo/issues/363)、[#373](https://github.com/pgsty/silo/issues/373)、[PR #376](https://github.com/pgsty/silo/pull/376)）：冷盘游标、`max-keys=1` 目录对象同名冲突、精确前缀匹配与缓存跨块边界为何会提前结束列表，以及字节序后继开区间下界与单条前瞻如何闭合全部六条路径。
- [覆盖写入分歧后的恢复](/zh/blog/design/split-overwrite-heal/)（[#361](https://github.com/pgsty/silo/issues/361)、[PR #360](https://github.com/pgsty/silo/pull/360)、[PR #377](https://github.com/pgsty/silo/pull/377)）：两次部分覆盖写入各留下一部分分片时，定点 heal 如何在校验完整内容与属性后再暂存并发布修复，同时保持前缀 `LIST` 异常可见。
- [mcli 安全删除、镜像对账与本地暂存替换边界](/zh/blog/design/mcli-mirror-and-removal-safety/)（[mc#83](https://github.com/pgsty/mc/pull/83)、[mc#87](https://github.com/pgsty/mc/pull/87)、[mc#88](https://github.com/pgsty/mc/pull/88)、[mc#90](https://github.com/pgsty/mc/issues/90)、[mc#91](https://github.com/pgsty/mc/pull/91)、[mc#93](https://github.com/pgsty/mc/pull/93)）：普通 `rb` 为何采用带全目标预检与 `./<alias>` 本地路径保护的非递归删除、递归 `rm` 如何保留逐对象 WORM 失败并排干已确认删除，以及 `mirror --remove` 如何先完成完整对账并在已签名恢复锁下暂存本地下载。
- [mcli support perf 的失败判定与报告保存](/zh/blog/design/mcli-support-perf-results/)（[mc#87](https://github.com/pgsty/mc/pull/87)）：`mcli support perf` 如何区分 501/Darwin 跳过与真实失败、按操作绑定凭据与传输截止时间、处理交互取消，并写出防冲突的 `0600` 本地归档。

## 2026-11-11 发布前审查修复 {#november-11-pre-release-audit}

本节所有服务端设计记录对应的修复均已随 [SILO Server 20261112](/zh/release/silo/20261112/)（`RELEASE.2026-11-12T00-00-00Z`）发布。

- [站点复制 IAM 自愈：以锁内快照替代重入读锁，消除 RWMutex 永久死锁](/zh/blog/design/site-replication-lock-snapshots/)（[#341](https://github.com/pgsty/silo/issues/341)）：解释 `healIAMSystem` 在持有 `siteReplicationSys.Lock.RLock()` 期间跨越六条路径重入获取同一读锁，为何一旦遇上排队的配置写者就会触发 Go `sync.RWMutex` 永久互锁，以及先拷贝内存对端快照、释放锁后再访问底层存储为何既必要又充分。
- [存储池退役：物理单调进度统计、纠删容错离线盘放行与损坏元数据拦截](/zh/blog/design/pool-decommission-physical-progress/)（[#334](https://github.com/pgsty/silo/issues/334)、[PR #335](https://github.com/pgsty/silo/pull/335)、[#340](https://github.com/pgsty/silo/issues/340)）：解释同名父对象（`a/b`）遮蔽子键（`a/b/c`）为何导致退役收尾卡住、并发删除同键兄弟版本为何遗留已迁出版本的源端残片，以及 `checkAfterDecomBucket` 如何在容忍纠删读仲裁范围内离线盘的同时，严守在线盘残留与损坏 `xl.meta` 元数据的安全门禁。
- [多存储池 CopyObject：跨池历史版本回滚复制、迁移池权威副本绑定与压缩索引保留](/zh/blog/design/multi-pool-copy-placement/)（[#343](https://github.com/pgsty/silo/issues/343)）：解释将跨池历史版本复制回同一键名为何会误报 `404 NoSuchVersion`，为什么必须在加密与压缩变换前通过 `prepareCopyObject` 严格区分迁移池原地权威更新与活跃池流式重写，以及跨池重写如何透传 S2 压缩寻址回调 `IndexCB`。
- [批处理密钥轮换：持久化恢复 KMS 加密上下文与 UTF-8 往返完整性防护](/zh/blog/design/batch-keyrotate-kms-context/)（[#346](https://github.com/pgsty/silo/issues/346)）：解释值接收者 `Validate()` 与非持久化 `msg:"-"` 字段为何让自 2023 年以来的所有 SSE-KMS 批量密钥轮换静默丢失 `encryption.context`，无状态解码为何能跨重试与重启生效，以及为何必须在生成 KMS 密钥前拦截非法 UTF-8 字节。

## 2026-11-10 发布复查中发现 {#november-10-found-in-release-review}

- [生命周期版本历史：同一个版本，两个发行版写的头部](/zh/blog/design/lifecycle-history-old-headers/)（[#332](https://github.com/pgsty/silo/pull/332)）：2024-04-28 之前的 MinIO 写入的数据，在纠删集里换过一部分盘之后，生命周期过期为什么会被永久拒绝，以及为什么把两个随写入版本而变的头部字段从修订标识里拿掉就是最小而完整的修复。

## 2026-11-09 Console 多语言 {#november-9-console-languages}

- [为 SILO 提供多语言支持](/zh/blog/design/console-languages/)：随 [Console 2.7.0](/zh/release/console/2.7.0/) 发布并内嵌于 [SILO Server 20261109](/zh/release/silo/20261109/) 的十语言界面（[Console 2.6.0](/zh/release/console/2.6.0/) 仅含中英文；涵盖 [#83](https://github.com/pgsty/silo-console/pull/83) 葡语贡献与 [silo#277](https://github.com/pgsty/silo/issues/277) 土耳其语需求），记录维护分级、英文回退与阿拉伯语 RTL，以及支持逐语言分包、全量加载决策的 gzip 和缓存实测。

## 2026-11-06 发布验收中发现 {#november-6-found-in-release}

- [局部视图不能把存在的对象报成不存在](/zh/blog/design/partial-view-read-404/)（已随 [SILO Server 20261109](/zh/release/silo/20261109/) 发布）：只能连上部分盘的节点，为什么会对存在的对象返回 404，以及为什么判定“不存在”必须要求每块盘都应答。
- [Multipart 提交失败可能让上传卡死](/zh/blog/design/multipart-complete-retry/)（推迟至 [SILO Server 20261109](/zh/release/silo/20261109/) 之后）：未达到写 quorum 的提交为什么会让上传一直卡到过期清理，以及为什么修复推迟至 `SILO Server 20261109` 之后的版本与存储 RPC fencing 一并交付。

## 2026-11-04 发布阻塞的生命周期修复 {#november-4-release-blocking-lifecycle}

本节所有服务端设计记录对应的修复已随 [SILO Server 20261109](/zh/release/silo/20261109/) 发布；Console 配额校验修复已随独立版 [Console 2.6.0](/zh/release/console/2.6.0/) 与 [Console 2.7.0](/zh/release/console/2.7.0/) 发布，并内嵌于 [SILO Server 20261109](/zh/release/silo/20261109/)。

- [多池生命周期过期：按整个对象决策](/zh/blog/design/multi-pool-lifecycle-expiry/)（[#278](https://github.com/pgsty/silo/issues/278)、[#279](https://github.com/pgsty/silo/pull/279)）：解释只按单个池内版本做出的过期判断，为何会隐藏、删除或复活另一个池中的版本，以及为什么在对象锁内按合并版本列表复核是最小而完整的修复。
- [恢复副本：过期的是副本，不是对象](/zh/blog/design/restored-copy-expiry/)（[#281](https://github.com/pgsty/silo/issues/281)、[#282](https://github.com/pgsty/silo/pull/282)）：解释当前版本的恢复副本过期为何会隐藏对象或抹掉更早的 null 版本，以及哪些存储层与原生恢复防护要与精确版本修复一起交付。
- [两阶段原生恢复](/zh/blog/design/native-restore-two-phase/)（[#284](https://github.com/pgsty/silo/issues/284)）：解释原生恢复为何在整个 tier 下载期间持有对象锁，#281 的第一版防护为何还会让失败的普通上传卡住，以及在锁外暂存、再做一次短暂且经过核验的提交，如何取代私有 upload。
- [Peer 重载后的审计 Webhook](/zh/blog/design/audit-webhook-peer-reload/)（[#259](https://github.com/pgsty/silo/issues/259)）：解释运行时修改 audit_webhook 为何会让除处理请求的服务器外其他所有服务器上的目标停止工作，哪些日志子系统存在同样问题，以及为什么用服务器上下文构建日志目标、并先打开队列存储是最小而完整的修复。
- [失败写入与幽灵空前缀](/zh/blog/design/failed-rename-empty-prefix/)（[#285](https://github.com/pgsty/silo/issues/285)、[#286](https://github.com/pgsty/silo/pull/286)）：解释暂存数据在远端 rename 之前消失的写入，为何会留下空对象目录并在之后被列为空前缀，以及为什么在两条 rename 失败路径上清理它就足够。
- [Heal 演练不能删除数据](/zh/blog/design/heal-dry-run-safety/)（源自 [#280](https://github.com/pgsty/silo/pull/280)）：解释 heal 演练为何会删掉 dangling 对象最后的元数据副本，并在远端节点上执行真实的桶 heal，以及为什么提前返回加上把演练标志传给 peer 能同时关闭这两条路径。
- [生命周期"删除全部版本"只能作用于一个 key](/zh/blog/design/ilm-delete-all-exact-key/)（在审查 [#278](https://github.com/pgsty/silo/issues/278) 修复时发现）：解释 ExpiredObjectAllVersions、DelMarkerExpiration 和批量过期的默认 purge 为何会删除过期 key 名下的所有其他 key，以及为什么在复核后按版本 ID 只清理该 key 自身的版本，是最小而安全的修复。
- [Console 的桶配额：列表显示与数值校验](/zh/blog/design/console-quota-numeric-validation/)（[silo-console#72](https://github.com/pgsty/silo-console/issues/72)、[silo-console#73](https://github.com/pgsty/silo-console/issues/73)）：解释 Console 设置的配额为何在桶列表中显示为"-"、创建桶时为何会把超大配额变成 1 字节、两者的来源，以及随独立版 [Console 2.6.0](/zh/release/console/2.6.0/) 与 [Console 2.7.0](/zh/release/console/2.7.0/) 发布并内嵌于 [SILO Server 20261109](/zh/release/silo/20261109/) 的修复范围。
- [大型单池集群的锁域](/zh/blog/design/single-pool-lock-domains/)：解释在 18 台及以上主机的单池集群中，DELETE 与 CopyObject 为何无法与同一 key 上的 PUT 互斥，哪些布局受影响，以及关闭它的路由改动。

## 2026-11-01 存储池迁移完整性审查 {#november-1-pool-migration-integrity}

本节所有存储池迁移与分层清理修复已随 [SILO Server 20261109](/zh/release/silo/20261109/) 发布。

- [存储池迁移完整性审查：#261、#263 与 #265](/zh/blog/design/pool-migration-integrity-review/)：维护者对三个问题及其修复的审查，记录 #266 的贡献合并、#276 的维护者后续修复、验证证据与合并顺序。
- [混合 EC 布局与迁移列表](/zh/blog/design/mixed-ec-migration-listing/)（[#261](https://github.com/pgsty/silo/issues/261)、[#262](https://github.com/pgsty/silo/pull/262)）：解释一次未完成的降级覆写为何会让可读对象从 decommission/rebalance 列表中消失，以及 #262 为何以最小范围解决问题。
- [Tier free version 是内部清理记录](/zh/blog/design/tier-free-version-semantics/)（[#263](https://github.com/pgsty/silo/issues/263)、[#264](https://github.com/pgsty/silo/pull/264)）：解释 free version 为何必须继续供 healing 使用，但不能作为用户可见的删除标记或迁移版本。
- [ILM 过期与存储池迁移顺序](/zh/blog/design/ilm-migration-ordering/)（[#265](https://github.com/pgsty/silo/issues/265)、[#266](https://github.com/pgsty/silo/pull/266)、[#276](https://github.com/pgsty/silo/pull/276)）：解释版本桶的 Expiration 删除标记为何不能让当前版本被跳过，以及维护者后续修复如何保留 tier 清理和完成语义。

## 2026-10-24 FULL_OBJECT 校验和复制 {#october-24-full-object-checksum}

- [FULL_OBJECT 校验和复制：在初始化上传时保留类型](/zh/blog/design/replication-full-object-checksum/)（`#254`、`#255`）：解释遗漏类型为何让有效的分片 CRC 对象复制失败，共享请求头的一处修复如何同时恢复已有 CopyObject 路径，以及发送端升级与验收边界。

## 2026-10-24 多池删除与放置决策 {#october-24-multi-pool-deletion}

- [多池删除：失败时保住最新副本](/zh/blog/design/multi-pool-delete-safety/)（`#256`、`#257`）：解释在线磁盘预检查为何挡不住执行中的 I/O 故障，分阶段清理如何保住每项的权威副本，以及已合并修复的重试、分层引用、性能和兼容性边界。

- [多池覆盖亲和：为何最终没有采纳 #245](/zh/blog/design/overwrite-pool-affinity/)（`#245`）：记录原始放置问题、请求级 quorum 与健康判断改进、仅限普通无版本覆盖的收窄设计、两轮 m3 性能实测，以及小对象覆盖仍未达标后的停止决定。实验修改没有合并。

## 2026-10-23 Alias 区域 {#october-23-alias-regions}

- [Alias 区域：小配置改动的兼容性边界](/zh/blog/design/alias-region/)：按 alias 保存区域、客户端缓存隔离，以及升级、降级和凭据轮换的边界；已按 mcli 20261109 复核。

## 2026-10-23 IAM 与 KMS 设计记录 {#october-23-iam-kms-design}

- [LDAP 长 DN：恢复登录可用性并守住 IAM 撤销安全边界](/zh/blog/design/ldap-long-dn/)（`#250`）：解析 `NormalizeDN` 的 `\xx` 十六进制转义为何触发对象 IAM 后端的单路径分量 255 字节上限，以及为何仅将物理上无法落盘的纯 ASCII 超长分量归类为 `errConfigNotFound`。
- [IAM 策略重载：锁粒度、请求取消与超时预算隔离](/zh/blog/design/iam-policy-cancellation/)（`#251`）：在保留 `writeMu` 写串行锁的前提下将慢速策略加载与 KMS 解密移出内存鉴权缓存锁，将取消信号贯通至 `KES.Decrypt`，并将 `etcd` 单步读取超时与整批解密预算解耦。

## Server 20261018 核心设计记录 {#server-20261018-key-design-notes}

围绕 [Server 20261018 正式版](/zh/release/silo/20261018/)的核心架构改动，请参阅：

- [Object Lock 治理保留期与覆写防护](/zh/blog/design/governance-retention-bypass-repair/)（`SN-2026-015`、`SN-2026-016`）
- [IAM Admin 凭据授权边界](/zh/blog/design/iam-admin-authorization/)（`SN-2026-017`）
- [持久化 IAM 撤销与按范围撤销 STS](/zh/blog/design/iam-revocations/#scoped-sts-20261018)（`SN-2026-013`）
- [LIST 恢复锁开销优化](/zh/blog/design/listing-recovery-lock-cost/)
- [ListMultipartUploads 回退决策与容量边界](/zh/blog/design/list-multipart-uploads/#implementation)
- [多池对象一致性与迁移保护](/zh/blog/design/multi-pool-object-consistency/#migration-20261018)
- [KES 与 OpenBao 集成](/zh/blog/design/kes-openbao/)
