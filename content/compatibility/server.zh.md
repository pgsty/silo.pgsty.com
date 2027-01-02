---
title: "Silo 与 MinIO 服务端兼容性"
linkTitle: "服务端 Silo"
description: "经过源码验证的 Silo 服务端分叉兼容性审计：二进制、配置、S3 与管理行为、存储内部协议、软件包、容器与 Helm。"
url: "/zh/compatibility/server/"
weight: 10
type: docs
icon: fa-solid fa-server
---

**先看[三档兼容性总览](/zh/compatibility/)：12 类兼容或改进、4 类轻微差异、8 类按条件检查。** 本页提供服务端细节，保留 2026-08-06 审计的固定基线，并分别记录[后续已发布变化](#since-20260806)与[9 月 16 日源码变化](#september-2026)。历史审计基线与[最初分叉基线](/zh/compatibility/#scope)分开记录。

> [!WARNING]
> **替换 MinIO 部署前请先阅读本页。** 二进制、软件包、服务账号、systemd 单元、默认本地配置目录、容器路径、Helm 资源名、内嵌控制台、更新行为、若干授权判定及部分错误响应已经改变；数据盘和 `MINIO_*` 配置命名空间没有随产品改名。

## Server 20270101 升级检查 {#maintenance-20270101}

[跨站点按版本清理删除标记](/zh/release/silo/20270101/#replication)的部署请暂缓升级。暂停受影响的批量过期与密钥轮换任务，按原始 YAML 复核已保存的筛选条件，[重建缺失条件的任务](/zh/release/silo/20270101/#batch)后再恢复执行。

核对[队列目录与目标表结构](/zh/release/silo/20270101/#notifications)。批量删除返回 HTTP 200 后仍要检查逐项错误。整组重启后复核 [S3 Select 报表](/zh/release/silo/20270101/#select)、流量方向和[仲裁告警](/zh/release/silo/20270101/#monitoring)。

## Server 20261226 升级检查 {#maintenance-20261226}

跨站点按版本精确清理删除标记的部署应暂缓升级。迟到的标记可能导致当前读取持续分歧。请逐站核对，[回退不能保证修复](/zh/release/silo/20261226/#replication)。

[启动恢复](/zh/release/silo/20261226/#notifications)会重新加载通知规则。Webhook 仍需持久队列、容量告警、幂等接收与业务对账。切换前请复验[未完成分片列举与 Mint 限制](/zh/release/silo/20261226/#compatibility)、副本保留、历史读取和加密。保存旧程序、备份、配置与 KES 历史密钥，分布式集群整组停机切换。详见[升级清单](/zh/release/silo/20261226/#upgrade)。

## Server 20261216 升级检查 {#maintenance-20261216}

切换镜像任一端之前，请先完成[服务端升级检查](/zh/release/silo/20261216/#upgrade)。分布式集群需要统一停机，所有节点使用同一构建重新启动。

- **清单与过期。** 普通对象和同名目录前缀可同时出现在结果中。已有过期规则、复制、计量和递归任务可能触及先前漏列的键。请从第一页重新盘点，并单独检查按前缀清理未完成上传的规则。
- **读写结果。** 无法确认最新版本或分段时，可能返回可重试错误。写入超时后先核对对象和版本，重复请求可能再写入一个版本。详见[降级读取与写入前置条件](/zh/release/silo/20261216/#degraded-reads)。
- **运维检查。** 逐台确认[节点就绪](/zh/operations/monitoring/healthcheck-probe/#startup-readiness-window)，通过业务入口验证签名请求，下一次停机前检查剩余冗余。关注目录分支较多时的 LIST 延迟，以及单键历史版本较多时的写入成本。
- **应用适配。** 核对[条件复制、导入时间戳、扇出结果和 POST 重试](/zh/release/silo/20261216/#operations)。使用 OpenID UserInfo 时检查两个主体标识一致。分别验证实时镜像与删除复制的回执。

## Server 20261207 升级检查 {#maintenance-20261207}

[Server 20261207 正式版](/zh/release/silo/20261207/)（`RELEASE.2026-12-07T07-00-00Z`，包版本 `20261207070000.0.0`，源码 [`ce33110a0f5b`](https://github.com/pgsty/silo/commit/ce33110a0f5b7a16a162846ade0e1b07117266c8)）已正式发布，基于 Go `1.27.4` 构建，内嵌 [Console v2.8.2](/zh/release/console/2.8.2/)、[mcli 20261207](/zh/release/mc/20261207/)、[silo-pkg v3.17.3](/zh/release/pkg/3.17.3/)，配套 Helm chart `7.3.0` 与可选外部 [KES 20261207](/zh/release/kes/20261207/)。单独升级独立 Console 或 `mcli` 不会把这些服务端修复带入旧版 Server 二进制：

- **KMS 密钥级鉴权（`1dfbdd27a`，[silo-pkg v3.17.3](/zh/release/pkg/3.17.3/)）：** `kms:CreateKey`、`kms:KeyStatus`、`admin:KMSCreateKey` 与 `admin:KMSKeyStatus`（含默认密钥状态查询）在调用 KMS 前一律按不做路径规整的字面密钥名强制评估 `arn:minio:kms:::<key>` 资源与排除（支持 `*` 与 `?` 通配符，拒绝含 `/` 的资源）。升级前请审计现有 KMS 策略，见[KMS 密钥范围与 IAM 匹配设计记录](/zh/blog/design/kms-key-scope-and-iam-matching/)。
- **IAM 桶级匹配与 SSE-KMS 上传条件（[PR #381](https://github.com/pgsty/silo/pull/381)，`silo-pkg v3.17.3`）：** 桶级 `Resource` 与 `NotResource` 在保留 `SN-2026-004` 受保护写限制及 `MINIO_API_LEGACY_BUCKET_RESOURCE_MATCH=on` 开关的前提下按裸桶名匹配；SSE-KMS 上传条件键从显式请求头或已签名分段 `POST` 表单字段单次读取并规整一次字面 `arn:aws:kms:` 前缀。
- **多存储池 `.minio.sys` 一致性与分布式锁仲裁收敛（[PR #384](https://github.com/pgsty/silo/pull/384) `02abeb806`、[PR #387](https://github.com/pgsty/silo/pull/387) `84fd5f8ad`）：** 元数据桶查找、条件写前置检查、退役检查与正文读取须满足 `ceil(N/2)` 块盘明确缺失才判定存储池为空，配置重写定向到最新活跃池、保证单调时间戳并隔离退役池（[设计记录](/zh/blog/design/multi-pool-config-consistency/)）；当已连接的分布式锁投票节点不足仲裁多数（包括锚定 `.minio.sys` 锁的 Pool 0 离线）时，`dsync` 仅保留最多 3 秒重连宽限后即返回可重试的 `503 SlowDownRead` / `SlowDownWrite` / `XMinioAdminConfigNoQuorum`，不再耗尽 10 分钟锁竞争预算（[#386](https://github.com/pgsty/silo/issues/386)）。
- **覆盖写入分歧恢复与 `CheckParts` 防护（[PR #360](https://github.com/pgsty/silo/pull/360)、[#377](https://github.com/pgsty/silo/pull/377)，`be8f3a90d`）：** 修复断连空 `CheckParts` 流引发的空指针崩溃，支持定点 heal 跨写代核验并重建分片（[设计记录](/zh/blog/design/split-overwrite-heal/)），并在桶级 dry-run 中保留观测盘状态。
- **S3 列表分页与重复 Object Lock `CreateBucket`（[PR #376](https://github.com/pgsty/silo/pull/376)、[#375](https://github.com/pgsty/silo/pull/375)）：** 修复冷盘游标、`max-keys=1` 目录对象同名冲突、精确前缀匹配与缓存末页判断（[设计记录](/zh/blog/design/list-pagination-markers/)）；带 Object Lock 重复建桶核查持久化锁与全桶版本控制配置（`0c28e14a8`，[#355](https://github.com/pgsty/silo/issues/355)）。
- **存储、传输、内嵌 Console TLS 与 Helm `7.3.0`：** 持久化 `CleanAbandonedData` 内联清理（`#364`）、按 RFC 9110 去除空白并大小写不敏感匹配 `aws-chunked` `Content-Encoding`（`#365`）、在 Snowball `PutObjectExtract` 强制校验 `replicationHeadersSigned` 并修复 `isActionExplicitlyDenied` 失败关闭（`#378`）、升级 `gobwas/ws` 至 `v1.5.0` 并约束 32 KiB Grid 读缓冲预留（`GO-2026-6940`，`#358`）、刷新 UBI 9 基础镜像摘要（`#352`）、修复 32 位原子对齐（`#356`）、停机时约束 Webhook 内存队列交接（`cb5207ae3`）、在内嵌 Console 入站 HTTPS 监听器启用 Go 默认 TLS 密钥交换组（`silo-console#104`），并将 `helm/silo` 升级至 `7.3.0` 增加可选 Kubernetes 探针与 `commonLabels`（`#351`、`#357`、`#372`；以 `--reuse-values` 升级时显式传入 `--set-string image.tag=RELEASE.2026-12-07T07-00-00Z` 与 `--set-string mcImage.tag=RELEASE.2026-12-07T07-00-00Z`）。

<a id="candidate-after-20261109"></a>

## Server 20261112 升级检查 {#maintenance-20261112}

[Server 20261112 正式版](/zh/release/silo/20261112/)（`RELEASE.2026-11-12T00-00-00Z`，包版本 `20261112000000.0.0`，源码 [`44e848fedf8c`](https://github.com/pgsty/silo/commit/44e848fedf8cec3d8c0da4b1aa8422390a2b7a8b)）已正式发布，基于 Go `1.27.4` 构建，内嵌 [Console v2.7.2](/zh/release/console/2.7.2/)、[mcli 20261112](/zh/release/mc/20261112/)、[silo-pkg v3.16.1](/zh/release/pkg/3.16.1/) 并配套 Helm chart `7.0.5`（KES 保持 `20261026`）。单独升级独立 Console 或 `mcli` 不会把这些服务端修复带入旧版 Server 二进制。

- **读写标签与版本鉴权：** `GetObjectAttributes` 使用目标版本的实际标签，同时检查 Attributes 与 GetObject 权限；`GetObject`/`HeadObject` 在带标签条件读取未达读仲裁时保留 `5xx` 存储错误（[#293](https://github.com/pgsty/silo/issues/293)、[#294](https://github.com/pgsty/silo/pull/294)）。`GET`/`HEAD` 响应（含指定版本读取、STS 会话、预签名/匿名请求与双活复制代理）仅在调用方具备未被显式拒绝的 `s3:GetObjectTagging` / `s3:GetObjectVersionTagging` 或已签名 `s3:ReplicateTags` 权限时才返回 `x-amz-tagging-count` 与 `X-Amz-Tagging`（`X-Amz-Tagging-Directive: ACCESS`），否则均予以省略。`CopyObject`、`UploadPartCopy` 与 `SelectObjectContent` 按源对象的实际标签鉴权；`CopyObject` 使用 `COPY` 标签指令时，目的端请求标签条件以实际复制的标签为准。标签接口将鉴权绑定到存储标签和请求版本。普通元数据列举检查当前对象权限，版本列举逐版本检查。GET 与标签操作显式提供 `versionId` 时，版本动作的显式拒绝优先；没有此类拒绝时，SILO 保留历史基础动作授权。这一兼容行为不同于 AWS 要求单独授予版本动作的规则。对象锁变更继续检查保留期／法律保留权限及已有锁状态。对象不存在时仍依据 `s3:ListBucket` 决定错误掩码。
- **ZIP 读取：** GET、HEAD 与成员列举均按 ZIP 对象的实际标签授权。列举成员同时要求桶上的 `s3:ListBucket` 和 ZIP 上的 `s3:GetObject`。缺失的索引只在内存中构建，不再回写索引或改变 ZIP 元数据，因此读取不需要额外写权限。归档成员视图仅支持 GET、HEAD 和列举，不提供修改或删除 ZIP 内成员的操作；已获授权的 ZIP 文件上传仍可通过 `x-minio-extract: true` 显式要求持久化索引。
- **对象锁与请求认证：** 副本写入和复制会核对目标版本的锁与标签状态，在 `renameData` 提交前校验暂存副本正文哈希、SSE-C 状态与压缩前 `ActualSize`，阻止对端时间戳清除或缩短未到期的 `COMPLIANCE` 合规保留期，要求 `X-Minio-Replication-*` 请求头纳入 SigV4 `SignedHeaders`，并在 `x-minio-force-delete` 读取桶锁元数据报错时失败关闭。暂停版本控制或前缀排除的桶在单池与多池部署下均保护受锁的存量 `null` 版本，拦截普通覆写、删除标记及被未加锁 UUID 版本遮蔽的无版本 `DELETE`。标签代理（`GET`、`PUT` 与 `DELETE`）校验每个实际存在的副本，对不可读目标失败关闭，并在复制延迟导致部分副本缺失时跳过缺失副本（仅当所有目标均不存在时返回不存在）；双活复制 `GET` 与 `HEAD` 代理在调用方缺乏 `s3:GetObjectRetention` 或 `s3:GetObjectLegalHold` 权限时同步过滤对端返回的规范大小写 `X-Amz-Object-Lock-*` 响应头。SigV4 请求拒绝凭据作用域日期与签名时间戳不一致、负数 `X-Amz-Decoded-Content-Length` 及截断或超长（`> 64 KiB`）的流式尾标；已认证的 unsigned-trailer 上传校验 15 分钟时间窗与 `checkUnsignedHeaders` 覆盖，桶策略允许的匿名上传继续受支持。
- **批量删除成本：** `DeleteObjects` 中每个显式版本删除都走逐项执行的单对象路径，包括未启用 Object Lock 的桶，大批版本清理可能变慢。可能替换受锁 null 版本的无版本删除也走单对象路径，其余未指定版本 ID 的条目继续使用批量路径。
- **存储池、压缩加密区间读取、元数据缓存与恢复：** 历史版本自身复制可以在源与目标位于不同池时创建可读的新版本，覆盖加密及压缩对象并保留多块 S2 寻址索引（[#343](https://github.com/pgsty/silo/issues/343)）。对同时启用压缩与服务端加密（`SSE-S3`、`SSE-KMS`、`SSE-C`）的对象执行带索引 `Range` 读取时，即使目标压缩块起始位置落在首个 64 KiB 加密帧内部（`decryptSkip > 0`）也可正常返回区间数据，无需重写存量对象。原地副本元数据更新会保留权威正文，包括该副本所在池正在退役或再平衡时；需要加密或重算校验和的复制使用活动池。生命周期与恢复历史统一规范化 `2024-04-28` 前的部分自愈旧 `xl.meta` 头部（[#332](https://github.com/pgsty/silo/pull/332)）并清除随时间变化的 `xlFlagUsesDataDir` 标志位（[#344](https://github.com/pgsty/silo/issues/344)），避免拆散版本仲裁；`BucketMetadataSys.GetConfig` 防止旧缓存覆盖新配置。退役扫描无物理进展时停止、取消时返回错误、重新扫描此前被父键遮蔽的子键（[#334](https://github.com/pgsty/silo/issues/334)），并在核验源端清理时容忍纠删集读仲裁范围内的离线磁盘；详见[存储池退役流程](/zh/operations/deployments/baremetal-decommission-server-pool/)。
- **IAM、严格策略 JSON 与站点复制：** IAM 命名策略、服务账号会话策略、STS `Policy` 参数与桶策略统一启用严格 JSON 解析（拒绝未知字段、尾部多余载荷及非对象输入）。更新服务账号时，策略省略或为 null 则保留 inline policy（含 `20261111` 前历史全拒绝空 `embedded-policy` 账号）；显式 `{}` 或 `{"Statement":[]}` 清除它并恢复继承；非空策略缺少 Version 时补默认值。IAM 导入及复制拒绝未知策略字段，同时保留受支持的历史策略语义；导入前先校验整个策略文件，已有 IAM 策略的落盘读取保持兼容。桶策略复制中的显式 null 仍表示删除。导入保留账号和组的禁用状态，并报告组失败；导出及复制的凭据移除派生策略声明，桶与元数据 healing、状态采集及复制 hook 均先获取站点拓扑快照并释放状态锁，再执行存储读写与对端 RPC。配套 [Console](/zh/compatibility/console/) 和 [mcli](/zh/compatibility/mcli/) 修复独立交付。
- **SSE-KMS 加密上下文与批处理：** `PutObject`、`CopyObject`、`CreateMultipartUpload` 与浏览器表单 `POST` 上传收到空值、畸形 Base64/UTF-8/JSON、尾部多余 token 或非字符串/非 `null` 成员值的 `X-Amz-Server-Side-Encryption-Context` 请求头时，统一返回 `400 InvalidArgument`（不再返回 `500 InternalError`）。批处理[密钥轮换](/zh/administration/batch-framework-job-keyrotate/)在执行、重试与重新加载时保留配置的 KMS 上下文（更改对象密钥前拒绝非法 UTF-8），将历史 `XLV1` 对象流式重写为带明文 MD5 密封 ETag 且保留标签/过期时间的 `XLV2` 对象，并在 `SSE-S3` 转 `SSE-KMS` 时保留内部分片与分层元数据头。变量预检与当前固定版本的策略 evaluator 一致：不支持的 `${...}` 序列保持字面量，真正缺失的请求上下文仍然限制作业。这不意味着实现了 AWS 特殊变量的转义展开。

从 `20261026` 及更早版本升级时，下方 20261109 升级检查继续适用；Server 20261112 不会放宽既有的锁域、restore 或批处理清单升级要求。协调重启全部节点前，请先确认 `.minio.sys` 在各纠删集具备健康读仲裁；多存储池集群升级切换窗口内建议排空或暂停并发 S3 写入，使跨池锁顺序与 `null` 版本对象锁检查在全部节点一致生效。多站点分批切换窗口内避免在旧站编辑服务账号：仅修改备注也可能在旧站清除内联限制。全部站点升级后，应按明确复核过的目标策略校正账号；盲目 resync 可能传播旧站已经放宽的状态。以 `--reuse-values` 升级 Helm chart `7.0.5` 时，须显式传入 `--set image.tag=RELEASE.2026-11-12T00-00-00Z`。

<span id="maintenance-20261025"></span>
<span id="post-20261026"></span>

## Server 20261109 升级检查 {#maintenance-20261109}

[Server 20261109 正式版](/zh/release/silo/20261109/)（`RELEASE.2026-11-09T00-00-00Z`，包版本 `20261109000000.0.0`，源码 [`d998292387cc`](https://github.com/pgsty/silo/commit/d998292387ccf1d2907749e0fb1575ef5fb93fda)）已正式发布，内嵌 Console `v2.7.0`、`mcli 20261109`、`silo-pkg v3.16.0` 并配套 Helm chart `7.0.4`（KES 保持 `20261026`）。单独升级独立 Console 或 `mcli` 不会把这些服务端修复带入旧版 Server 二进制。

- **锁域迁移：** 单池各纠删集未共享完全相同主机集合时（自动布局通常为 18 台及以上主机），升级前必须先排空流量并确认全部旧进程完全退出后再启动新进程，避免重启交错期出现新旧锁域混跑。
- **归档恢复与多池：** 存在旧版本或不可达对端节点时，新节点的 `POST ?restore` 返回 `503`；全部服务节点升级到 `20261109` 后才具备完整的多池生命周期过期与批量删除保护。
- **Object Lock：** S3 `DeleteObjects` 中的物理版本删除在修改锁内复查跨池保留期与 legal hold（[`6ef3a52fc`](https://github.com/pgsty/silo/commit/6ef3a52fc)），受保护桶的大批量版本清除改为顺序执行，耗时增加；目标端复制 `DELETE` 严格遵循目的端保留期，拒绝后进入重试。
- **Batch 格式：** 切换版本前暂停提交 batch 作业，并排空或取消未完成任务。旧格式未完成任务须在全部节点升级后重新提交；`20261026` 拒绝绑定提交者的 v2 清单与报告。见 [Batch 升级与回滚](/zh/administration/batch-framework/#upgrade-20261109)。
- **S3 数据面验收与 Helm：** `ready` 与 `cluster` 探针不能替代逐节点有界签名 S3 写读验证。保留启动期对端发现；以 `--reuse-values` 升级 Helm chart `7.0.4` 时，须显式指定 `image.tag=RELEASE.2026-11-09T00-00-00Z`。

完整步骤见[升级与回滚流程](/zh/release/silo/20261109/#upgrade)。下表设计记录保留各自的原始验证范围。

| 范围                     | 设计与升级说明                                                                                                                                                                                                                           |
| ------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 生命周期、整键删除与恢复 | [多池生命周期](/zh/blog/design/multi-pool-lifecycle-expiry/)、[精确 key 删除](/zh/blog/design/ilm-delete-all-exact-key/)、[恢复副本过期](/zh/blog/design/restored-copy-expiry/)、[两阶段恢复](/zh/blog/design/native-restore-two-phase/) |
| 锁、读取与修复           | [单池锁域](/zh/blog/design/single-pool-lock-domains/)、[局部视图读取](/zh/blog/design/partial-view-read-404/)、[Heal 演练](/zh/blog/design/heal-dry-run-safety/)、[失败写入清理](/zh/blog/design/failed-rename-empty-prefix/)            |
| Batch 与配置重载         | [Batch 授权及重试](/zh/administration/batch-framework/#silo-lifecycle)、[Webhook peer 重载](/zh/blog/design/audit-webhook-peer-reload/)、[IAM 撤销](/zh/blog/design/iam-revocations/)                                                    |
| 容器                     | [健康检查与 distroless 镜像](/zh/compatibility/feature/healthcheck/#distroless)                                                                                                                                                          |
{.wide .expand}

## Server 20261026 升级检查 {#maintenance-20261026}

本节对应 [Server 20261026 正式版](/zh/release/silo/20261026/#server-20261026)，源码为 [`c3ad836aed0d`](https://github.com/pgsty/silo/commit/c3ad836aed0d8a7d23c2e44a5eaa3009d08525e3)。

| 使用场景                | 行为变化与升级要求                                                                                                                                                                                                                                    |
| ----------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| LDAP 规范化长 DN        | ASCII 文件名分量超过 255 字节的缺失可选 IAM 记录不再阻断组策略登录；不可读撤销记录与真实存储故障继续按 Fail-Closed 报错，对象后端仍不支持写入超长路径记录。见 [LDAP 指南](/zh/administration/identity-access-management/ad-ldap-access-management/)。 |
| 内置策略覆盖            | Reset 删除覆盖内容后立即恢复原生内置定义，并继续执行策略在用检查；延迟到达的对端/etcd 通知重新加载已提交状态，自定义策略仍执行真正删除。见 [Console 策略管理](/zh/administration/console/security-and-access/#minio-console-admin-policies)。         |
| Console 创建/删除存储桶 | `account-info` 接口改为读取实时存储桶清单（旧版 Server 刷新后可能返回旧缓存）；用量统计仍由后台扫描器更新。                                                                                                                                           |
| 存储超时与回滚          | 保留磁盘与节点间 RPC 的超时及取消传播，并在覆盖写回滚时透传内部删除控制项（草稿阶段的 mutation guard 和无界完成等待未纳入本版）。                                                                                                                     |
| 多池删除                | 普通与批量删除先清理非权威旧副本再删除权威副本，并保护共享远端分层引用；若中途遇到存储故障，恢复后重试即可。                                                                                                                                          |
| 版本化远端分层过期      | 生命周期过期仅生成删除标记时保留上一版本的远端分层对象（含已暂停版本控制桶中的非 `null` 版本）；升级前已误删的历史远端数据需从备份恢复。                                                                                                              |
| 分片上传复制            | 为可合并的 CRC 校验和算法透传 `FULL_OBJECT` 校验和类型；需升级发送端 Server 并核对待复制队列。                                                                                                                                                        |
| 构建与制品              | 基于 Go 1.27.3 构建，集成 Console v2.5.1、mcli 20261026、pkg v3.15.2 与固定提交的上游 `minio-go`；Windows 归档改用 ZIP。见[组件版本矩阵](/zh/compatibility/versions/#server-20261026)。                                                               |
{.wide .expand}

**读取与故障边界：** 超时不证明 I/O 已停止，延迟回滚仍可能发生。租约失效或网络分区仍可能产生迟到提交，部分元数据更新仍可能暴露旧值或旧标签。既有读仲裁与自愈规则保持不变（更严格的 fencing、回滚与读取恢复诊断保留在 `consistency_strict` 构建标签下），升级不提供分布式 fencing，也不会自动修复存量不一致对象。下方 20261018 的 Object Lock、IAM 与 strict 分片模式退役要求继续适用。

## Server 20261018 升级检查 {#october-2026}

本节针对 [20261018 正式版](/zh/release/silo/20261018/)，现已正式发布；下文旧审计与 20260916 章节保留各自历史范围。

| 使用场景                    | 本版变化与操作                                                                                                                   |
| --------------------------- | -------------------------------------------------------------------------------------------------------------------------------- |
| Object Lock / 指定版本写入  | 保留期必须满足基本权限和适用的绕过权限；指定写入版本要求可信复制；目录与旧分片完成在写锁内复查保护，失败关闭。升级全部写入站点。 |
| 服务账户 / STS / 管理自动化 | 显式自助 Deny 和会话限制生效；受限凭据不能委派更宽权限，非 root 不能修改 root 派生凭据。核对实际管理身份与外部插件。             |
| 对象清单与备份同步          | 符合条件的不确定 LIST 条目被重新确认，无法确认则返回错误。读取完整分页，不将错误当成空清单；不保证跨页快照。                     |
| 分片列表与取消              | 默认仍为缓存／精确 key；strict 开关忽略并警告。原 strict 用户失去持久枚举与严格取消；重启遗漏、前缀／分页边界和延迟创建仍存在。  |
| 错误处理 / OIDC             | 暂存提交元数据丢失返回 `503 SlowDownWrite`；校验和消息可能变化。JOSE 拒绝超过 4096 位的 RSA JWK，升级前验证登录。                |
{.wide .expand}

详细契约见 [IAM 设计](/zh/blog/design/iam-admin-authorization/)、[LIST 恢复](/zh/blog/design/listing-recovery-lock-cost/)、[分片决策](/zh/blog/design/list-multipart-uploads/#implementation)与[安全更新](/zh/blog/security/20261018-release-hardening/)。#79 和 #217 仍未解决；磁盘格式与既有配置命名不变。正式支持 PGSTY 四组件组合，上游兼容尽最大努力。


## 审计范围与方法 {#scope}

| 边界       | 审计值                                                                                                                                               |
| :--------- | :--------------------------------------------------------------------------------------------------------------------------------------------------- |
| 上游基线   | [`minio/minio@7aac2a2c5b7c882e68c1ce017d8256be2feea27f`](https://github.com/minio/minio/commit/7aac2a2c5b7c882e68c1ce017d8256be2feea27f)，2026-02-11 |
| Silo 快照  | `pgsty/silo@219670d3176a5b27ded60914390d5ee7e763cf58`，2026-08-06                                                                                    |
| 提交集合   | `7aac2a2c..219670d3`：共 96 个可达提交；审计时其中 93 个位于 `origin/main`，最后 3 个已在本地提交                                                    |
| 源码净差异 | 523 个文件，新增 36,715 行，删除 21,450 行                                                                                                           |
| 解释口径   | 记录最终快照的行为；后来被替换或删除的中间状态，不会被写成当前行为                                                                                   |
{.wide .expand}

范围内每个提交都对照最终实现、测试、依赖图、构建配方、软件包载荷、容器入口和渲染后的 Helm 清单逐项核实。[完整提交覆盖账本](#ledger)跟踪范围内的全部提交（含文档与 CI 更新）。

该范围按 Git 可达性定义，包含 `d4cd4b433`（作者日期为 2025 年 12 月，后续合入基线后的提交图）。

已打标签的 [`RELEASE.2026-08-04T00-00-00Z`](https://github.com/pgsty/silo/releases/tag/RELEASE.2026-08-04T00-00-00Z) 停在 `d88f46cce`，比本次 2026-08-06 审计 HEAD 少 18 个提交（这 18 个提交随后随 [Server 20260806](/zh/release/silo/20260806/) 发布）。

## 兼容性总览 {#matrix}

| 表面               | 状态                                               | 实际结论                                                                                                                                                      |
| :----------------- | :------------------------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| S3 线协议          | 除明确列出的例外外保持兼容                         | 路由、XML/JSON 模式、SigV4、S3 头、端口与常规错误码沿用 MinIO 契约；下列安全与正确性修复会有意拒绝部分旧代码曾接受的请求                                      |
| 数据盘             | 兼容                                               | `.minio.sys`、纠删码元数据、桶/对象布局、修复、复制和加密格式保留原名与模式；被污染或不可用的元数据会更早被拒绝                                               |
| 配置               | 基本兼容                                           | 既有 `MINIO_*` 变量、配置键、KMS/KES、IAM、通知与存储设置都保留；用户级默认目录变为 `~/.silo`，并带有确定性的 `~/.minio` 回退                                 |
| 指标与自动化 API   | 兼容                                               | `minio_*` Prometheus 指标、`/minio/*` 路由、`x-minio-*` 头、管理/S3 错误标识及 release tag 语法不变                                                           |
| 二进制与分发       | 已改名                                             | `minio` 变为 `silo`；软件包、单元、镜像、Chart、归档、校验文件及路径改用 Silo 身份；服务端二进制没有安装兼容别名                                              |
| 运行时身份         | 已改变                                             | CLI 文本、启动横幅、HTTP `Server`、User-Agent 应用名、FTP 横幅、日志名、支持链接以及部分人类可读错误改为 Silo                                                 |
| 上游网络服务       | 已禁用                                             | 原地更新、更新轮询、callhome、SUBNET 注册与诊断上传不会联系 MinIO 服务                                                                                        |
| 授权与安全         | 有意收紧                                           | OIDC HMAC token、不安全 LDAP 失败、伪造复制元数据、对象资源对受保护桶写操作的越权、策略输入遮蔽、歧义版本 ID 以及若干畸形节点间请求均改变行为                 |
| 内嵌 UI 与 Go 依赖 | Console 与 MCLI 走兼容 import path，pkg 走自有路径 | Silo Console 与 MCLI 由 `replace` 选中，同时保留 `github.com/minio/console` / `github.com/minio/mc` 路径；Silo Pkg 以 `github.com/pgsty/silo-pkg/v3` 直接消费 |
| 混合版本集群       | 不支持                                             | 分布式启动本身校验各节点二进制校验和，且私有 `ReadMultiple` storage-REST 操作已删除却未提升 storage REST v63；所有节点必须作为同一构建整体升级并同时重启      |
{.wide .expand}

## 明确保留的兼容契约 {#same}

### 协议、存储与配置名称 {#stable-contract}

下列 MinIO 标识属于兼容性标识，并非尚未完成的品牌替换，必须继续可见：

- Go 模块路径 `github.com/minio/minio` 及继承的 `github.com/minio/...` import；
- `MINIO_*` 环境变量命名空间，包括 `MINIO_ROOT_USER`、`MINIO_ROOT_PASSWORD`、`MINIO_VOLUMES`、`MINIO_OPTS` 和通知变量；
- `/minio/*` 下的 S3/管理路由、`x-minio-*` 头、MinIO 特有 S3 扩展及既有 API 错误码；
- `minio_*` Prometheus 指标名称；
- `.minio.sys` 内部卷及所有既有磁盘元数据名称；
- 默认 S3 端口 `9000`、既有 `--address` / `--console-address` 参数，以及 `RELEASE.YYYY-MM-DDTHH-MM-SSZ` 标签格式；
- 配置 KV 格式、IAM 数据、KMS/KES 配置、加密元数据、桶元数据、复制状态与修复状态。

rebrand guard 检查显式标识清单。归档的 `219670d3` 清单包含 137 个 import、436 个环境变量名、19 个指标命名空间、84 个头、330 条路由、1 个根目录、3 个 Grid 命名空间、15 个存储标识、58 个策略标识和 9,014 个导出符号。[当前源码清单](https://github.com/pgsty/silo/blob/f99ed829b5eba549160725f035156c9e020b6a07/buildscripts/rebrand-guard/compat-baseline.json)为版本 4，已不再跟踪导出符号。可在实际源码版本运行 `make rebrand-guard` 以核对有意的清单变化。

同一组数据盘从 MinIO 切到 Silo 时不需要复制数据或重写元数据。但这并不意味着一切畸形历史对象都会继续被接受：下文的存储加固会拒绝不安全路径、非法纠删码几何、负 part size 以及过去可能继续向下传播的污染元数据。

### 源码兼容性 {#source-compatibility}

服务端模块仍为 `github.com/minio/minio`；Console 与客户端库通过 replace 选择维护中的分叉，不强迫调用方改写 import：

```go
replace github.com/minio/console => github.com/pgsty/silo-console ...
replace github.com/minio/mc      => github.com/pgsty/mc ...
```

Server 20261216、Console v2.8.5 和 mcli 20261216 都直接依赖 [silo-pkg v3.17.5](/zh/release/pkg/3.17.5/)。该包从 [v3.13.0](/zh/release/pkg/3.13.0/) 开始使用自有模块路径。Server 20261207 使用 v3.17.3，Server 20261112 使用 v3.16.1。

```go
require github.com/pgsty/silo-pkg/v3 v3.17.5
```

历史的 `replace github.com/minio/pkg/v3 => ...` 安排已退役；`github.com/minio/pkg/v3` 现在仅作为遗留的*间接*依赖出现（经 `colorjson`/`dperf`），与维护中的策略实现相互独立。上游 SDK `github.com/minio/minio-go/v7` 是另一个明确例外：以经过验证的 commit 直接消费上游，退役的 `silo-go` 分叉不属于维护依赖图。

这保留了大部分源码兼容性，但不表示所有私有或导出 Go 符号永久冻结。内部 `ReadMultiple` 存储接口已删除，所选 `silo-pkg` 版本也包含[依赖章节](#dependencies)所述的开发者可见变化。

维护中的源码 remote 是 `github.com/pgsty/silo`，默认分支为 `main`；原 `minio` 分支已归档。`go install github.com/minio/minio@...` 仍会解析到上游项目，而不是 Silo，因此需要 clone Silo 仓库或使用显式 module `replace`。贡献不再要求 MinIO CLA，但提交必须带 DCO sign-off（`git commit -s`）。

## 身份、二进制与外联服务变化 {#identity}

| 表面             | 上游基线                                           | Silo 快照                                                                                | 兼容性影响                                                                     |
| :--------------- | :------------------------------------------------- | :--------------------------------------------------------------------------------------- | :----------------------------------------------------------------------------- |
| 服务端可执行文件 | `minio` / `minio.exe`                              | `silo` / `silo.exe`                                                                      | 脚本及绝对路径必须修改；归档、软件包和镜像不会安装 `/usr/bin/minio` 服务端别名 |
| 版本输出         | MinIO 身份                                         | Silo release/commit/runtime、AGPL、上游版权、PGSTY 修改版权与 MinIO 技术沿革             | 解析器应依赖稳定字段，不能 grep `MinIO` 文案                                   |
| 本地配置主目录   | `~/.minio`                                         | 新用户主目录默认 `~/.silo`                                                               | 见下述回退规则；与数据盘无关                                                   |
| HTTP 身份        | `Server: MinIO` 与 MinIO 应用 UA                   | `Server: Silo`；内部 batch/fan-out/perf UA 使用 `silo-*` / Silo 名称                     | `x-minio-*` 等协议头保持不变；按产品身份匹配的监控需要调整                     |
| 人类可读文本     | MinIO 横幅、帮助、错误、样例、FTP 欢迎语、支持链接 | Silo 身份；样例优先 `mysilo`                                                             | 精确匹配文本的日志解析器和快照会变化；除另行列出外，状态码/错误码不变          |
| 集成可见标签     | MinIO NATS/Redis 连接名与 Veeam model              | NATS 名 `Silo Notification`、Redis `CLIENT SETNAME Silo`、Veeam model `"Silo <release>"` | Broker 看板、连接名过滤器及 Veeam Inventory 展示会改变                         |
| KMS 校验文案     | 带 MinIO 品牌的冲突错误                            | 中性的“同时存在 KMS/KES/static-key 配置”错误                                             | 配置规则不变；精确匹配文本的自动化会改变                                       |
| 更新器           | release 轮询与原地更新路径                         | 永久禁用                                                                                 | `MINIO_UPDATE` 会被解析但无法重新开启；管理更新路由保留并稳定失败，而不是消失  |
| Callhome/SUBNET  | 注册、callhome、支持上传、内嵌 MinIO 支持公钥      | 为迁移保留配置解析但强制关闭；不注册/上传/POST；没有兜底加密公钥                         | 删除依赖 MinIO 运营服务的自动化；请求方公钥的 inspect 加密仍可用               |
| 内嵌控制台       | 上游快照已移除 Console                             | Silo Console v2.1.1，中英双语、Metrics V3、无 SUBNET UI                                  | 浏览器行为和资源发生变化；S3/Admin API 仍由服务端契约约束                      |
| OCI 内置客户端   | 没有维护分叉契约                                   | `/usr/bin/mcli` 与 `/usr/bin/mc -> mcli`                                                 | 这里的 `mc` 只是客户端兼容别名，从来不是服务端别名                             |
| 温层探针         | 临时对象内容为 `MinIO`                             | 同长度探针内容为 `Silo!`                                                                 | 只可能通过后端检查或清理失败残留观察到；协议语义不变                           |
| 日志轮转默认名   | `minio-*.log`                                      | `silo-*.log`                                                                             | 按文件名匹配的采集器需要修改                                                   |
{.wide .expand}

被删除的 `/api/health/upload` 引用是一个 **出站 SUBNET URL 路径**，并不是 Silo 本地 HTTP 路由。正确的兼容性描述是“Silo 不再发起该 POST”，不能写成“删除了服务端 API”。

### 默认配置目录选择 {#config-dir}

未显式给出 `--config-dir` 时，Silo 会在启动时作一次选择：

| 用户主目录状态  | 选择目录   | 提示                         |
| :-------------- | :--------- | :--------------------------- |
| 两者都不存在    | `~/.silo`  | 无                           |
| 只有 `~/.silo`  | `~/.silo`  | 无                           |
| 只有 `~/.minio` | `~/.minio` | 旧目录提示；不会移动任何文件 |
| 两者都存在      | `~/.silo`  | 歧义警告                     |
{.wide .expand}

`--config-dir` 始终优先。除非同时指定 `--certs-dir`，证书目录跟随所选配置目录。自动化应明确传入 `--config-dir`，不要依赖文件系统探测。

分叉只新增了三个会实质改变兼容行为的服务端配置控制项；不存在一套并行的 `SILO_*` 替换命名空间：

| 设置                                                                       | 用途                             | 默认值                              |
| :------------------------------------------------------------------------- | :------------------------------- | :---------------------------------- |
| `MINIO_API_TRUSTED_PROXIES`                                                | 通用来源地址信任边界             | 未设置：精确保留历史 trust-any 行为 |
| `MINIO_IDENTITY_LDAP_STS_TRUSTED_PROXIES` / LDAP key `sts_trusted_proxies` | LDAP STS 失败限流的来源分桶      | 不信任代理；使用 socket peer        |
| `MINIO_API_LEGACY_BUCKET_RESOURCE_MATCH`                                   | 受保护桶/对象 IAM 边界的临时回滚 | off                                 |
{.wide .expand}

通知 KV 注册修复不会重命名既有环境变量。`MINIO_UPDATE`、SUBNET 与 callhome 输入仅作为被忽略/迁移兼容的输入保留，详见下一节。`SILO_OPTS` 只出现在自动生成的 inspect helper 内，不是 `MINIO_OPTS` 的通用替代品。

### 更新器、callhome、SUBNET 与 inspect {#offline-services}

- 启动过程不再轮询 `dl.min.io`；release URL 与上游 minisign 根公钥已移除。
- 要求开启更新的 `MINIO_UPDATE` 值会产生警告并被忽略。公开及节点间管理更新 handler 仍然注册，返回 `MethodNotAllowed` 或稳定的“原地更新已禁用”错误。
- 旧 `subnet` 与 `callhome` 键仍可解析，让旧配置能够启动；注册状态恒为 false，Console 的 SUBNET 变量被清空，callhome 强制关闭，不上传诊断或许可证负载。
- Inspect 只会用请求方提供的公钥加密，不再回退到 MinIO 内置支持公钥。帮助脚本名为 `start-silo.sh`、执行 `silo`，`cluster.info` 只出现在请求方公钥流程中。
- 请通过包管理器、容器镜像或编排器发布新版本并协调重启；不要把针对 Silo 的 `mc admin update` / `mcli admin update` 当作升级方案。

## 安装与部署兼容性 {#delivery}

### RPM、DEB 与 APK {#packages}

Linux amd64/arm64 软件包名为 `silo`，关键载荷如下：

```text
/usr/bin/silo
/usr/lib/systemd/system/silo.service
/etc/default/silo                 (config, noreplace)
/usr/lib/sysusers.d/silo.conf
/usr/share/doc/silo/LICENSE
/usr/share/doc/silo/NOTICE
```

软件包会创建无 home 的系统账号 `silo:silo`。它 **不会** chown 既有数据、迁移所有权、在安装时停止运行中的 MinIO 服务，也不会在包管理器层面对 `minio` 声明 `Provides`、`Obsoletes`、`Replaces` 或 `Conflicts`。因此两个包可以同时安装，但使用随附 unit 时两个服务不能同时运行。

`silo.service` 声明 `Conflicts=minio.service`，以 `silo:silo` 运行，先读 `/etc/default/minio`，再读 `/etc/default/silo`。随包的 Silo 文件没有有效赋值，所以管理员在后一个文件显式覆盖前，旧文件仍然生效。启动命令为：

```text
/usr/bin/silo server $MINIO_OPTS $MINIO_VOLUMES
```

切换 unit 前，必须确保 `silo` 可读取所有数据、证书、KMS 凭据和环境文件，并可写所有应写路径。由 `minio:minio` 持有的旧部署否则会启动失败。真正卸载软件包时会停止/禁用 `silo.service`；升级时 pre-remove 不会有意停掉运行中的服务。

### 容器镜像 {#container}

源码仓库是 `github.com/pgsty/silo`，预期镜像名是 `docker.io/pgsty/silo`；不存在 `pgsty/minio` 在 Registry 层必然重定向到它的承诺。

- 服务端只存在于 `/usr/bin/silo`；显式执行 `/usr/bin/minio ...` 会失败。
- entrypoint 会把 argv 第一个词 `minio` 翻译为 `silo`；当 argv 以 `server`、`fmt-gen` 或选项开头时前置 `silo`。因此常见的 `command: minio server /data` 形式仍然可用。
- 显式指定的 shell 或其他工具保持原样。
- 所有降权路径最终都使用 `exec`，服务端成为 PID 1 并收到 `SIGTERM` 完成优雅退出，不会再隔着 entrypoint 超时。
- 镜像默认 `HOME=/tmp`；任意 UID 或旧 `MINIO_USERNAME` 降权流程也会把 HOME 归一到可写目录。
- 端口 `9000`、`/data` 与 `MINIO_*` 接口不变。amd64/arm64 镜像 manifest 还包含经过校验的 MCLI `RELEASE.2026-08-06T00-00-00Z`（在本审计头之后的发布提交中提升）和只面向客户端的 `mc` 符号链接。
- OCI 法律材料位于 `/licenses/{LICENSE,NOTICE,CREDITS}`。

### Helm Chart {#helm}

继承的 `helm/minio` Chart、`helm-releases`、根 Chart 索引与重建脚本已删除。维护中的 Chart 为 `helm/silo`；20260806 发布的 Chart 版本为 `7.0.1`（审计头当时仍是 `7.0.0`）。

大多数 values 刻意保留原名，包括 `minioAPIPort`、`minioConsolePort` 及所有 `MINIO_*` 环境设置。迁移时需要关注：

- 服务端使用 `pgsty/silo`，建桶任务使用 `pgsty/mc`。使用 [Chart 7.3.7](/zh/compatibility/versions/#helm-737) 时，请按下方示例分别设置两个标签。
- 生成的资源名和 label 跟随 Chart 名 `silo`；
- 默认服务账号改为 `silo-sa`；
- 证书/客户端挂载路径从 `/etc/minio/{certs,mc}` 改为 `/etc/silo/{certs,mc}`；
- 默认不再创建不安全的 `console/console123` 用户（`users: []`）；
- post-job 样例优先使用别名 `mysilo`，同时注册 `myminio`，让继承的 `customCommands` 仍能解析；
- 新 Chart 执行 `silo`，因此只把镜像回滚到旧 MinIO 镜像并不安全。

使用新 Chart 且需要保留旧 Kubernetes 对象身份时，应从完整旧 values 开始，至少设置：

```yaml
nameOverride: minio
fullnameOverride: <旧的完整 release 名>   # 例如 my-release-minio
serviceAccount:
  name: minio-sa
image:
  repository: pgsty/silo
  tag: RELEASE.2027-01-01T00-00-00Z
mcImage:
  repository: pgsty/mc
  tag: RELEASE.2026-12-16T00-00-00Z
```

应用前分别渲染新旧 Chart，比较 Service、selector、StatefulSet/Deployment、PVC 模板、Secret、服务账号、存储挂载、环境变量和端口。回滚时必须把 **Chart 与镜像一起回滚**。

### 归档、来源证明与法律文件 {#artifacts}

Release 归档命名为 `silo_<version>_<os>_<arch>`，包含可执行文件、README、LICENSE 和 NOTICE。校验清单名为 `silo_<version>_checksums.txt`；每个归档带有 SPDX JSON SBOM，校验集合配有无密钥 Sigstore bundle。静态、禁用 CGO、带 `kqueue` tag 的二进制只发布 Linux、macOS、Windows 的 amd64/arm64 组合；过去只做编译检查但从不分发的架构不再作为 release gate。RPM/DEB/APK 目标为 Linux amd64/arm64，使用 `YYYYMMDDHHMMSS.0.0` 形式的时间戳包版本（RPM release `1`），并有独立软件包校验清单。常规构建不再把构建机 GOPATH/GOROOT 写入二进制，提高了可复现性并消除路径泄漏。

上游基线 Docker 配方会下载并验证 `dl.min.io` 的预编译服务端；Silo release 镜像则消费所选 tag 上由源码构建、带 attestation 的精确归档。镜像发布是 GitHub Release 之后显式 dispatch 的独立流程；构建成功本身不会发布镜像。

`CREDITS` 根据实际链接进服务端的模块重新生成，并由 CI guard 保护。OCI 镜像包含它；考虑到约 1.8 MB 的体积，软件包与归档有意省略。上游 AGPL 与版权声明保留，同时加入 PGSTY 修改声明。

## 运行时与安全行为变化 {#runtime}

即使是漏洞修复，只要用户可感知，也属于兼容性变化。下文的“收紧”表示过去可能成功、或以另一种方式失败的请求、策略、token、配置或损坏内部消息，现在会被拒绝。

### 认证、IAM 与请求身份 {#auth-iam}

| 变化                                                                | 最终行为                                                                                                                                                                                  | 谁需要处理                                                                                                                   |
| :------------------------------------------------------------------ | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :--------------------------------------------------------------------------------------------------------------------------- |
| OIDC JWT 校验（`d24f449e0`）                                        | client secret 不再作为验签 key。只接受非对称 JWKS 算法 `RS256/384/512`、`ES256/384/512`、`RS3256/3384/3512`、`ES3256/3384/3512`。`HS256/384/512` 失败；未知 `kid` 仍走既有 JWKS 刷新/重试 | 使用 HMAC 为 Silo token 签名的 IdP 必须迁移到非对称 JWKS key                                                                 |
| LDAP STS 错误（`3b950f8fa`）                                        | 未知用户与错误密码共享同一个外部 `InvalidParameterValue` 认证失败；LDAP 基础设施错误仍是服务端错误并记日志                                                                                | 客户端不能再从响应文本判断账号是否存在                                                                                       |
| LDAP STS 限流（`18b712d49`、`9e10f6d9a`、`f44110890`、`5e40665ac`） | 每来源、每节点内存桶：突发 10 次，每 6 秒补 1 个 token，空闲 TTL 15 分钟。只有认证失败消耗 token，成功与基础设施失败会退回。耗尽返回 HTTP 429、`ThrottlingException`、`Retry-After: 6`    | 代理应配置独立的 `MINIO_IDENTITY_LDAP_STS_TRUSTED_PROXIES`                                                                   |
| LDAP 可信代理来源                                                   | socket peer 在允许列表中时，优先干净的 `X-Real-IP`；否则从右向左遍历 XFF 并跳过可信 hop。忽略 RFC 7239 `Forwarded`。代理 **必须覆盖** X-Real-IP                                           | 审核 Ingress 头部清洗；该限流不是分布式账号锁                                                                                |
| LDAP service-account 查找                                           | 对“User DN not found”的匹配改为大小写不敏感，依赖消息大小写变化时仍能得到预期 Admin no-such-user / login-name 错误分类                                                                    | 只有依赖偶然错误分类的脆弱客户端会观察到变化                                                                                 |
| 桶/对象 IAM 边界（`97b7d2804`）                                     | 12 个受保护桶写操作不再仅因 `arn:aws:s3:::bucket/*` Allow 而获准，必须有裸桶 ARN。Deny/NotResource 与内置 `*` 策略语义不变                                                                | 自定义策略中确实需要桶写操作时加入 `arn:aws:s3:::bucket`；或临时使用全局逃生开关 `MINIO_API_LEGACY_BUCKET_RESOURCE_MATCH=on` |
| 受保护操作                                                          | 删除/强删桶；写/删桶策略；写复制、生命周期、对象锁、版本、CORS；删 CORS；写桶 QoS 或 Inventory 配置                                                                                       | 读/list、创建桶、标签、加密与通知仍沿用历史匹配行为                                                                          |
| 有效策略输入（`2f55347f7`）                                         | 服务端派生条件不能被同名 header/query 遮蔽；策略包中精确 key 优先。已有/请求标签、存储类、content/copy/checksum、对象锁、签名年龄与 list 参数均来自操作实际消费的值                       | 误依赖攻击者可控遮蔽值的策略不再匹配                                                                                         |
| 请求标签                                                            | PutObject、CreateMultipartUpload、PutObjectTagging 把 `s3:RequestObjectTag/*` 绑定到已解析输入；ExistingObjectTag 只来自已存元数据；其他操作路径保留旧 header 回退                        | 重新测试带标签条件的写策略                                                                                                   |
| `s3:signatureAge`                                                   | 只在已经验证的 presigned SigV4 请求中出现                                                                                                                                                 | 注入原始 `x-amz-signature-age` 不再产生该条件                                                                                |
| `s3:versionid`（`744a9dcd7`）                                       | 缺失就真正缺失；空白被归一；DeleteObject/MultiDelete 使用每个对象的有效版本。URL version 不能诱骗不同 XML version                                                                         | 重测基于版本的删除策略及依赖 Null 的策略                                                                                     |
| 复制元数据（`56fa63bfd`）                                           | 普通 PUT/COPY 不能注入内部复制状态/时间元数据；经认证的 replica 请求必须拥有 `ReplicateObjectAction`；multipart 与 Snowball 的合法复制流程保留                                            | 自定义复制调用方必须走受授权的复制路径                                                                                       |
{.wide .expand}

桶边界逃生开关在启动时全局生效，而且是全有或全无；它用于迁移，不是长期混合策略模式。空或无法解析的 LDAP 来源不会被放入一个共享限流桶；在能派生出可用来源前不对它限流。

### 通用来源地址信任 {#trusted-proxies}

`fe6dc4780` 新增 `MINIO_API_TRUSTED_PROXIES`，因为所选客户端地址会进入 `aws:SourceIp`、审计 `remotehost`、事件 `Host`、管理 trace 及节点间转发。

| 值              | 结果                                                                                                                            |
| :-------------- | :------------------------------------------------------------------------------------------------------------------------------ |
| 未设置          | 精确保留历史行为：相信任何 peer 提供的来源头；依次选择最左 XFF、X-Real-IP、`Forwarded`                                          |
| `none` 或 `off` | 忽略三种来源地址头，使用 TCP peer                                                                                               |
| IP/CIDR 列表    | 只有 TCP peer 在列表中时才相信头；XFF 从右向左越过可信 hop（最多 100 个），随后取最后一行 X-Real-IP，再从右向左遍历 `Forwarded` |
{.wide .expand}

畸形配置、非空但没有任何代理的列表，或远程 `env://` 读取失败都会 fail closed 并阻止启动，而不是回退到 trust-any。收到的链中无效值会跳过；没有可用地址时回退 peer。只在 FTP/SFTP peer bridge 中隐式信任 loopback，不会把链内任意 loopback 当成可跳过 hop。

继承的 `_MINIO_API_XFF_HEADER=off` 保持旧语义和初始化时点：它只关闭 XFF 解析，不影响 X-Real-IP 或 `Forwarded`，因而不是安全边界。需要把所有合法转发请求的集群节点加入列表，并确保边缘代理覆盖或剥离客户端提供的三种来源头。

### S3 请求与响应行为 {#s3-behavior}

| 范围                      | 变化与兼容性影响                                                                                                                                                                                                                                                                                                                                                      |
| :------------------------ | :-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Presigned 流式认证        | query/presigned SigV4 请求声明 `STREAMING-UNSIGNED-PAYLOAD-TRAILER` 时返回 `SignatureVersionNotSupported`，不能降级为匿名授权；header SigV4 会在读取 body 前验证                                                                                                                                                                                                      |
| Snowball                  | 先授权后解包 tar；流式 trailer 绕过无法在后续失败前写入对象                                                                                                                                                                                                                                                                                                           |
| S3 Select 记录限制        | CSV 输入、JSON Lines 输入和输出记录超过 1 MiB 时返回 `OverMaxRecordSize` 事件。JSON Lines 始终使用有界 reader（在支持 SIMD 的 CPU 上可能变慢），JSON 解析错误为 `JSONParsingError`，已完成记录可先于终止错误送达                                                                                                                                                      |
| 流式响应                  | tracking writer 实现 `Flush`；Write/Flush 会记录隐式 HTTP 200。ListenBucketNotification/watch 流及 S3 Select keepalive 能及时送达，审计/状态指标也能记录已提交状态                                                                                                                                                                                                    |
| Multipart 整对象 checksum | FULL_OBJECT CRC32/CRC32C/CRC64NVME 完成时可完全省略每 part checksum；只要提供任意一个仍会校验；COMPOSITE 仍要求每个 part。即使不提供对象 checksum value，显式 completion type 仍会校验：不匹配返回 `BadDigest`，未知 type 返回 `InvalidArgument`。后续 #93/#96 已拒绝 CRC64NVME + COMPOSITE，修复包含在 Server 20260903 中。零字节 multipart 对象 checksum 会正确保存 |
| CopyObject checksum 响应  | CopyObject XML 与 HTTP header 使用目标加密上下文报告已提交 checksum。SSE-C 源 key A 与目标 key B 严格分开；同对象换钥会用新 key 返回 checksum 字段。存储数据与 checksum format 均不改变                                                                                                                                                                               |
| Multipart part 顺序       | 重复或非递增 part number 在组装前以 `InvalidPartOrder` 失败；允许空洞及不从 1 开始；upload 保留供重试                                                                                                                                                                                                                                                                 |
| 纠删码读缓冲池            | 恢复正确 shard buffer 所有权，避免池失效以及可能造成卡死、损坏或严重性能下降的错误缓冲关联                                                                                                                                                                                                                                                                            |
| 更新缓冲                  | 返回的下载 buffer 具有正确所有权；公开更新器随后已禁用，所以当前受支持升级路径不会运行该代码                                                                                                                                                                                                                                                                          |
{.wide .expand}

### 分布式存储与私有 API {#storage-rest}

这些变化通常对 S3 客户端不可见，但会影响混合版本集群、自定义内部调用方、损坏磁盘及恶意 peer。

- `ReadMultiple` 及私有 storage-REST `/rmpl` endpoint、客户端方法、导出 Go 类型和指标均已删除。外部 S3 List/Get 不变。`storageRESTVersion` 仍为 v63，不能据此推断混合节点兼容。
- 每个远程 StorageAPI 路径字段、嵌套元数据名和原始 volume sink 都在存储边界验证，包括 peer-S3 Grid 消息；拒绝词法遍历、volume root alias 及 Windows 分隔符/盘符形式。
- 所有解码 sink 及 CheckParts/VerifyFile 都会拒绝非法纠删码几何、非正 block、负 part size 及不可用已存纠删码元数据。
- 节点间分配声明受限：AppendFile 预分配最多 1 MiB 但仍接受 body；DeleteVersions 边解码边增长并拒绝负声明；旧 ReadFile 上限为 5 GiB。
- 有 deadline 的工作会把 worker panic 转成错误并记录有界堆栈，不再让进程崩溃。
- `ReadParts` 会跨 keepalive frame 保留真实后端错误；空 part 列表成功返回空结果，不触发 trace panic 或 goroutine 泄漏。
- `ReadMultiple` 删除后遗留的 HTTP stream helper 随后被清理；该清理没有额外公开行为变化。

该 containment 是词法层面的，不解析文件系统符号链接；审计也没有原生 Windows 服务端 CI。应整体升级所有节点，即使节点间端口有 root 凭据与输入验证，也不要向不可信客户端暴露。

### 通知配置与审计输出 {#notify-audit}

- NATS 现在注册解析器实际读取的 `user_credentials`、`nkey_seed`、`tls_handshake_first`；AMQP 注册 `immediate`；既有环境变量名不变。
- 旧字面量 `MINIO_NOTIFY_NATS_USER_CREDENTIALS` 仍只对 NATS 接受；优先级为环境变量、新 key、旧迁移 key。
- AMQP 旧配置迁移会正确映射 `immediate`。非法通知配置错误只标识名称，不再回显凭据值。
- PostgreSQL 与 MySQL 通知配置使用规范 `connection_string` 或 `dsn_string`，显式连接串原样透传。保留的 PostgreSQL 内部 fallback builder 会正确引用参数并使用 `user` 关键字，但离散字段不是受支持的 KV 输入。
- dangling object 删除审计重新在 `merrs` 中包含每块盘的错误。

提交 `f1ba68358` 已关闭继承的数据库通知迁移风险：迁移不再写入未注册的离散连接 key。缺少 `connection_string` 或 `dsn_string` 的已启用 pre-KV target 现在会以不含凭据的错误中止启动。升级前必须转换、禁用或删除这类 target；修复前导出的诊断包可能含有历史明文数据库密码，应据此处置。

## 工具链、依赖与内嵌组件 {#dependencies}

构建声明从 Go 1.24 + 1.24.8 toolchain 迁移到 `go 1.26.5`。即便没有修改 Silo 源码，这也可能改变 TLS、HTTP、DNS、调度器、GC 及标准库边缘行为。Go-Jose、OpenTelemetry、Go crypto/network 模块、云 SDK、etcd、NATS 与压缩库等安全敏感依赖也已升级。

这些升级带来的可观察边缘修正包括：Go TLS/X.509/URL/archive、MQTT 超长 UTF-8 packet 编码、畸形 Azure NTLM challenge、Thrift framed transport 与 32 位编译、NATS 认证/授权/身份/拒绝服务，以及 Prometheus remote-read/write 与 UI 加固。jsonparser 的 CVE-2026-32285 调查没有产生补丁：解析到的 v1.1.2 已包含修复，也没有发现可达的脆弱符号，所以本范围内没有相应兼容性差异。

重要的有意依赖决策如下：

| 组件       | 最终选择                                                                                        | 兼容性理由/影响                                                                                                                                       |
| :--------- | :---------------------------------------------------------------------------------------------- | :---------------------------------------------------------------------------------------------------------------------------------------------------- |
| Console    | `pgsty/silo-console` v2.1.1，保持 `github.com/minio/console` 路径                               | 恢复内嵌 UI，应用 Silo 品牌和双语文本，加入 Metrics V3，移除 SUBNET 流程并修复指标图例未翻译问题                                                      |
| 客户端库   | `pgsty/mc`，保持 `github.com/minio/mc` 路径                                                     | Console import path 不变，同时使用维护中的 MCLI 分叉                                                                                                  |
| 公共包     | `pgsty/silo-pkg/v3`，以自有模块路径直接消费（v3.14.1；v3.12.x 及之前经 `minio/pkg/v3` replace） | [v3.13.0](/zh/release/pkg/3.13.0/) 的破坏性模块路径迁移；提供 IAM 精确匹配的一半、LDAP TLS/StartTLS/deadline/close 修复、证书 watcher 清理和 RNG 修复 |
| Kafka      | Sarama 1.45.1                                                                                   | 固定以避免破坏性的 broker 协商漂移                                                                                                                    |
| PostgreSQL | lib/pq 1.10.9                                                                                   | 固定以避免 nil `[]byte` / PostgreSQL 14 以前版本的行为回归；自动 DSN 引用在服务端代码中修复                                                           |
| 压缩       | klauspost/compress 1.18.7                                                                       | 显式安全/正确性升级                                                                                                                                   |
| Thrift     | 0.24.0                                                                                          | 修复 32 位构建                                                                                                                                        |
| systemd 库 | require 22.7，replace 为 22.6                                                                   | 在上游修复单调时钟回归前保留 NetBSD 编译能力                                                                                                          |
{.wide .expand}

LDAP 包现在会在 `ldaps://` 中使用 TLS 字段；即便开启 `server_insecure`，StartTLS 仍保持启用；还修复了 nil TLS panic、StartTLS deadline 以及失败后连接关闭。证书 watcher 停止时不再泄漏；Windows 上轮询可能让 reload 最多延迟约十秒。RNG subkey 熵/reset 行为也已修正，不过服务端不会走 reset 路径。

对外部 `silo-pkg` Go 使用者，有两项变化比服务端自身调用路径更宽：`xtime.Duration` JSON 从整数纳秒变为 duration 字符串；部分 AIStor action 词汇/受保护 action helper 与上游不同。特别是 `Policy.IsAllowedActions` 可能在受保护 action 上产生不同结论，但服务端并不调用它。服务端通过 YAML/msgp 保存相关状态，也没有调用这些有差异的 AIStor/action helper 路径，因此没有发现由这些库变化引起的服务端数据迁移或授权变化。

新工具链重新生成了 `String()` 文件。合法枚举输出不变；差异来自生成器来源与非法值格式化机制，不单独宣称为 S3 行为变化。

## 2026-08-06 审计之后的变更 {#since-20260806}

上文各节描述的是 `219670d3` 快照。下表记录此后合并进 `main`、并在 20260903 版本中统一交付的行为变更。

| 领域         | 变更                                                                                                                                                                                                        | 出处                                                                                                                                       |
| :----------- | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :----------------------------------------------------------------------------------------------------------------------------------------- |
| 授权         | 显式删除版本按 `s3:DeleteObjectVersion` 授权，`DeleteObjects` 逐条目授权；用户与组状态变更要求与目标状态匹配的动作；策略写入拒绝裸 ARN 前缀                                                                 | [#104](https://github.com/pgsty/silo/pull/104)、`58735ee38`、`229fe2b3c`、`eee05a17c`（SN-2026-005、-009、-010）                           |
| 复制信任     | 仅当精确标记与 `s3:ReplicateObject` / `s3:ReplicateDelete` 同时成立，复制专用 header 才获得复制语义；否则在签名验证后被移除                                                                                 | [#101](https://github.com/pgsty/silo/pull/101)（SN-2026-008）                                                                              |
| SSE-C        | 零字节对象与 `GetObjectAttributes` 校验客户密钥；null 版本与原地换钥复制不再把对象重写成不可读密文；CopyObject 以目标密钥报告校验和                                                                         | `b73581b05`、`474cd5801`、`05df6e70d`、`ffb70eb37`、`e73436c99`（SN-2026-006、-007）                                                       |
| 校验和       | 服务端计算分片校验和、联邦 `UploadPartCopy`、`CompleteMultipartUpload` 返回 `ChecksumType`、与 AWS 对齐的完成错误码、拒绝未知算法与 `CRC64NVME` + `COMPOSITE`                                               | `7fea6d5a5`、`8d76a255c`、`d014a12cf`、`5d152416d`、`7c103389f`、`d28885d0e`                                                               |
| 列表         | 对不存在的桶，`ListObjects` 在原先返回空列表的捷径路径上改为返回 `NoSuchBucket`                                                                                                                             | `e9c5340be`                                                                                                                                |
| 桶级 CORS    | 真实的 `?cors` API；桶配置覆盖全局策略；预鉴权查找只读驻留元数据，否则应用全局策略；站点复制以 last-writer-wins 寄存器收敛 CORS                                                                             | [#71](https://github.com/pgsty/silo/pull/71)、[#80](https://github.com/pgsty/silo/pull/80)、[#101](https://github.com/pgsty/silo/pull/101) |
| 桶元数据     | `metadata.lock` 串行化所有桶配置写入；`ForceCreate` 与站点 adoption 保留既有配置；启用 lock 的桶始终使用纯 Enabled 版本控制                                                                                 | [#103](https://github.com/pgsty/silo/pull/103)、`dd3bdb808`                                                                                |
| 站点复制     | Object Lock 配置以独立字段复制（仍接受旧的 `Tags` 载体）；按站点统计状态；有效性探针在规则前缀下校验权限                                                                                                    | `3861f33cb`、`fb406fdc9`、`c9ad74673`、`5db7be4ee`                                                                                         |
| 配置         | 旧版数据库通知目标必须有 DSN；`MINIO_CONFIG_ENV_FILE` 使用保留命名目标的专用解析器                                                                                                                          | `f1ba68358`、`6b0998157`、`2aea7fe9c`                                                                                                      |
| 工具链与组件 | Go 1.27.1；上游 `minio-go` 固定到 `0e78d3f18efe`（`silo-go` 分叉已退役）；`silo-pkg` v3.13.2；Console v2.3.0（见 [Console 页](/zh/compatibility/console/)）；捆绑 [mcli 20260903](/zh/release/mc/20260903/) | `43f4bb7ed`、`4d6e1ea8e`、最终依赖刷新                                                                                                     |
{.wide .expand}

公共包迁往自有模块路径（[v3.13.0](/zh/release/pkg/3.13.0/)，对 Go 消费者是**破坏性**变更）已被正式发布的 Server 20260903 采纳：该标签直接 require `github.com/pgsty/silo-pkg/v3 v3.13.2`。9 月 13 日刷新把维护中的栈升级到 v3.14.0，Server 20260916 则要求 v3.14.1；两者都不是 Server 首次采用新路径。各构建的状态见[组件版本矩阵](/zh/compatibility/versions/)。

## Server 20260916 发布的变化 {#september-2026}

以下变化已随 [Server 20260916](/zh/release/silo/20260916/) 发布，**不在 Server 20260903 中**。逐项修复范围及配套组件见[版本矩阵](/zh/compatibility/versions/#source-review)，用户影响按总览编号查阅。

| 范围              | 用户可见变化                                                                                                                                                  | 对应分类与详情                                                                                                                                                                                                                            |
| ----------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 新增管理 API      | `GET /minio/admin/v3/multipart-preflight` 只读检查分片迁移准备；站点间新增 `GET/PUT /minio/admin/v3/site-replication/peer/iam-revisions` 同步修订与撤销状态。 | [O06](/zh/compatibility/#o06) / [分片预检](/zh/blog/design/list-multipart-uploads/#implementation-20260916)；[O07](/zh/compatibility/#o07) / [IAM 协议](/zh/blog/design/iam-revocations/#upgrade)                                         |
| S3 条件与分片列表 | 多池条件写入、分片完成及版本删除更严格地核实元数据；strict 分片分页上限为 1,000，必须显式启用并完成准备。默认仍为 legacy，其缓存路径仍可能超过请求的页长。    | [O04](/zh/compatibility/#o04)、[O06](/zh/compatibility/#o06) / [多池一致性](/zh/blog/design/multi-pool-object-consistency/)、[分片模式](/zh/blog/design/list-multipart-uploads/#implementation-20260916)                                  |
| 权限与持久状态    | 自助改密与创建用户使用独立权限；IAM 持久撤销和桶配置删除状态影响协调升级与恢复，通用桶配置墓碑导出默认关闭。                                                  | [O02](/zh/compatibility/#o02)、[O07](/zh/compatibility/#o07) / [密码迁移](/zh/compatibility/password-permissions/)、[IAM 升级](/zh/operations/replication/iam-upgrade/)、[配置收敛](/zh/blog/design/bucket-metadata-convergence/#rollout) |
| 数据与复制        | 继续修复多池副本、标签与 Object Lock 排序、删除标记恢复、SSE-C 与联邦复制；不自动重建已丢失的历史状态。                                                       | [G07–G10](/zh/compatibility/#g07) / [复制状态检查](/zh/operations/replication/replica-metadata-audit/)、[版本说明](/zh/compatibility/versions/#source-review)                                                                             |
| HTTP 与 TLS       | 请求头使用绝对读取期限；TLS 默认选择与旧代理、IdP 的互操作需要核对，正文仍使用既有滚动空闲超时。                                                              | [O03](/zh/compatibility/#o03) / [请求头超时](/zh/blog/design/request-header-timeouts/)、[TLS/OIDC](/zh/blog/design/go127-tls-oidc-discovery/)                                                                                             |
{.wide .expand}

API 新增、删除和行为变化需要分开理解：桶级 CORS 是[既有占位接口的实质启用](#since-20260806)，`ReadMultiple` 是[私有存储接口删除](#storage-rest)，在线更新是[保留入口但停用功能](#offline-services)。`silo healthcheck` 与 `mcli checksum verify` 是新增命令，分别调用既有健康端点、读取对象做本地审计。

### 运行与观测变化 {#observability}

对应 [G12](/zh/compatibility/#g12)、[B03](/zh/compatibility/#b03)。`minio_*` 命名空间与既有指标路径保留，但指标集合和数值含义并未冻结：

- [MRF 丢弃计数](/zh/blog/design/replication-reliability/#mrf)进入管理统计及 Prometheus v2/v3。它统计队列条目，同一对象可对应多个条目，不能当成丢失对象数。
- [IAM 撤销指标](/zh/blog/design/iam-revocations/#errors)反映删除记录、协调失败、耗时与最近成功时间，需按各节点的采集语义解释。
- 桶配额指标改为报告实际有效配额；CPU 指标采集增加并发保护。它们分别影响监控数值与运行稳定性，不代表统一性能提升。

升级时请同步核对受影响的仪表盘和告警规则。

## 已知残余风险与未修复项 {#limits}

1. **默认来源 IP 仍可伪造。** 未设置 `MINIO_API_TRUSTED_PROXIES` 时刻意保留上游 trust-any 行为。直连部署设为 `none`，代理部署使用精确 allowlist。
2. **版本条件的后续修复。** #104 已在 Server 20260903 中修复 governance bypass 的逐条目版本授权。Snowball PAX 版本的授权时序是另一条路径；部分身份条件仍保留“存在但为空”的语义。
3. **Multipart parser 防御尚未完整。** Handler 已修复顺序，但 object layer 没有独立 uniqueness 防线；XML root 验证和继承的非数字 part 错误映射未修改。
4. **旧通知迁移仍有风险。** 按上文说明审核。
5. **存储路径校验为词法层面。** 不解析符号链接；未独立覆盖原生 Windows 执行。
6. **私有 API 不是稳定兼容承诺。** `ReadMultiple` 表明即便 storage REST 协议号不变，操作仍可能消失；叠加启动期二进制校验和检查，分布式集群应始终作为同一构建整体切换。
7. **信息性 HTTP 响应的跟踪仍不完整。** response tracking 层会把 1xx 当成最终响应；Flush/隐式 200 修复没有引入该行为，也没有声称修复它。
8. **条件删除存在明确的版本边界。** Server 20260903 忽略 `DeleteObject` 的 `If-Match`；Server 20260916 通过 #145/#178 实现该条件，并在显式指定版本时比较该版本。`DeleteObjects` 仍忽略逐项 `<ETag>`，也未额外引入 `s3:GetObject` 条件权限。详见[已实现的契约](/zh/blog/design/conditional-delete/)。
9. **多站点删除桶配置的历史收敛限制。** 在 [PR #180](https://github.com/pgsty/silo/pull/180)（随 [Server 20260916](/zh/release/silo/20260916/) 发布）之前的版本中，在一个站点删除桶策略、SSE、标签或配额配置后，仍持有该配置的对端可能把它恢复回来（[#77](https://github.com/pgsty/silo/issues/77)）；当时只有桶级 CORS 使用带 tombstone 的寄存器。完整删除收敛要求全部节点升级并统一开启删除导出（`MINIO_SITE_REPLICATION_METADATA_TOMBSTONES`），详见[桶配置收敛设计记录](/zh/blog/design/bucket-metadata-convergence/)。

## 迁移检查清单 {#migration}

从 MinIO 切换到 Silo 时，建议按此顺序执行：

1. 记录精确 MinIO 二进制/tag、Chart 与 values、镜像 digest、包载荷、service unit、环境文件、配置目录、数据所有权、IAM 策略、OIDC/LDAP 设置、通知 target 与代理拓扑。
2. 备份配置与 IAM 元数据。Silo 原地读取旧磁盘，但回滚仍需要旧可执行文件/配置/Chart，以及可用的原所有权。
3. 把服务端执行名改为 `silo`，不要假设 `/usr/bin/minio` 存在。容器可翻译 argv 层的 `minio server`，不能翻译绝对路径。
4. 明确决定配置目录：用 `--config-dir ~/.minio` 复用，或让“只有旧目录”回退选中它。不要意外创建空 `~/.silo`，再误以为旧配置丢失。
5. 使用软件包时，授予 `silo:silo` 对数据、证书、secret 和日志的权限。把有意覆盖移入 `/etc/default/silo`，并理解它会覆盖 `/etc/default/minio`。
6. 使用 Helm 时，以完整旧 values 分别渲染新旧 Chart；需要时用 `nameOverride` / `fullnameOverride` / `serviceAccount.name` 保留名称；Chart 与镜像原子切换。
7. 删除 updater、callhome、SUBNET 注册和支持上传自动化，改用软件包/镜像/编排器发布及自己的诊断传输渠道。
8. 把 HMAC OIDC token 改为非对称 JWKS。分别测试 LDAP 成功、错密码、未知用户、后端故障和限流路径。
9. 审核自定义 IAM 策略：受保护桶写操作需具备裸桶 ARN（除非启用 `MINIO_API_LEGACY_BUCKET_RESOURCE_MATCH=on`），显式版本删除需 `s3:DeleteObjectVersion`，用户/组启停动作已拆分，并核对[密码权限拆分](/zh/compatibility/password-permissions/#migration)。
10. 设置 `MINIO_API_TRUSTED_PROXIES=none` 或精确列表，清洗三种来源地址头，并加入会转发认证请求的集群 peer。
11. 测试超大 S3 Select 记录、流式通知、unsigned trailer 拒绝、multipart 整对象 checksum、重复 part、复制、修复、KMS、每个通知 target、审计摄取及容器优雅关停。
12. 把分布式集群所有节点作为同一构建升级。回滚时旧 Chart 与旧镜像成对使用，绝不能只回滚一个。
{.steps}

## 验证证据 {#verification}

在 2026-08-06 审计快照上完成的验证：

| 检查               | 结果/边界                                                                                                                                                                          |
| :----------------- | :--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 提交枚举           | 下方账本对 96/96 个提交完成分类；`origin/main` 93 个，本地准备态 HEAD 另 3 个                                                                                                      |
| 净差异审查         | 523 个变化路径全部归入服务端运行时、内部协议、依赖、分发、文档、测试或被替代变化                                                                                                   |
| Rebrand 兼容 guard | 通过；兼容 manifest、分发/运行时断言及 Docker argv 测试保持稳定                                                                                                                    |
| Go 测试            | 在 `219670d31` 上完整 `go test ./...` 通过，包括 `cmd`、OIDC、LDAP、notify、event target、Grid、handler、hash 与全部 S3 Select 包                                                  |
| Helm 迁移          | `buildscripts/verify-helm-migration.sh` 通过：lint、render、旧版升级、归档及 7 个渲染资源的身份比较                                                                                |
| 软件包生命周期     | `buildscripts/package/lifecycle_test.sh` 通过；包载荷/provenance 断言覆盖空 DEB conflict 元数据、unit/default 路径与法律文件                                                       |
| 站点               | 严格 `make check` 通过：模块校验、warning-fatal Hugo 渲染（617 EN / 615 ZH 页）以及 1,084 个 HTML 文件中的 388,962 个内部引用；`git diff --check`、双语锚点及 96/96 提交覆盖也通过 |
{.wide .expand}

Security 文章提供更深入的威胁模型和测试向量，但其中历史性的“已发布/未发布”状态只描述写作当日。与最终快照冲突时，以本页审计边界为准。

## 完整提交覆盖账本 {#ledger}

哈希按图顺序排列。Merge、文档、测试和 CI 提交也全部列入，因为分发行为和兼容性主张的证据强度同样会影响用户；“无独立运行时差异”只表示这一点，不表示没有审查。

| 分类                               | 提交                                                                                                                                                                                                                                                               | 验证后的净效果                                                                                                                                                                                                                |
| :--------------------------------- | :----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 初始分叉、Console、CI 与依赖基线   | `d4cd4b433`、`8630937e7`、`68521b37f`、`00f3cf74f`、`5abd9a80f`、`377fc616d`、`f2f9a40dc`、`ee55e5391`、`ce1c537eb`、`68e0ba997`、`1869bd30b`、`ff58df949`、`e4fa06394`                                                                                            | Go/SDK 演进；恢复/分叉内嵌 Console；OCI 内加入 MCLI；替换 CI；修复 LDAP TLS 回归；升级安全依赖。两个 merge 提交没有超出父提交的额外差异                                                                                       |
| 四月安全系列                       | `d24f449e0`、`3b950f8fa`、`56fa63bfd`、`3252d5b7f`、`f444b6f37`、`efb6e5b00`、`db4c0fd5e`、`18b712d49`、`9e10f6d9a`、`f44110890`、`f48dbe777`                                                                                                                      | OIDC、LDAP STS、复制元数据、S3 Select、unsigned trailer/Snowball、Go 1.26.2、限流计数/来源加固及安全文档                                                                                                                      |
| 五至六月可靠性与私有 API           | `65795ee1f`、`5e40665ac`、`fd69c89d0`、`73ac52472`、`df627ff89`、`3e61b1d3a`、`d495d30d5`                                                                                                                                                                          | HTTP Flush、最终 LDAP 分桶、完整 S3 Select 边界、删除 ReadMultiple、Go 1.26.4/依赖更新及文档链接变化                                                                                                                          |
| 八月前的组件集成                   | `ce01ccbdc`、`4dfc27ce3`、`b7f52ca43`、`7babc0c39`、`c1aec0518`、`15fcc3c8a`、`3f192f3f0`                                                                                                                                                                          | 历史 Chart 镜像切换、安全依赖更新、通知流 merge、可移植依赖 pin、压缩库、MCLI replace、Console v2.0                                                                                                                           |
| 八月运行时正确性/安全              | `c8590413f`、`3e14733f1`、`924717926`、`89d346bf5`、`8069a32ac`、`a36fd8fff`、`ca7baa670`、`80e8eaa42`、`b6f70ab08`、`1af351a70`、`38366f654`、`22c1e41fd`、`97b7d2804`、`2f55347f7`、`744a9dcd7`、`fe6dc4780`、`162ded343`、`0c14d8151`、`9dd1dc172`、`2602177ef` | Multipart、纠删码 buffer、响应提交、panic containment、路径/元数据/分配/ReadParts containment、遗留清理、IAM/有效值/version ID/source trust、通知/libpq 与审计细节                                                            |
| Chart 加固与审计文档               | `dfe669862`、`5f4513fd4`、`b42ee4e8a`、`8eae745ab`                                                                                                                                                                                                                 | 安全的 Chart 用户默认值、门户/文档路由、维护者 ignore 规则与 advisory；只有 Chart 默认值直接改变运行时分发行为                                                                                                                |
| 到 20260804 标签的发布工程         | `9c799f42d`、`10c7670b8`、`cf7df097b`、`32863c852`、`632ade111`、`1814ae52f`、`475236c79`、`11d79fddc`、`3b8a55dee`、`ca674a696`、`4c185d5a6`、`2ca4971d9`、`e064b5555`、`aa5139369`、`021110b45`、`d88f46cce`                                                     | RPM/DEB/APK、provenance、OCI 发布 gate、固定 lint/generation、修复 S3 Select 测试竞态、广泛 CI、PID 1 信号、已发布目标交叉构建、安全 release dispatch、可复现性、删除陈旧配置、systemd 路径、真实失败 gate 与运行镜像关停断言 |
| Silo 切换与 2026-08-06 准备态 HEAD | `15def34dc`、`77bdc4c0c`、`15ab10833`、`30749911b`、`e071bb77e`、`bd8df5166`、`6613c2a3c`、`fd2ca1c6d`、`c46b16ec6`、`c47733abc`、`f1c77d5a2`、`62717d7bf`、`6740e6978`、`b57275be3`、`05be686b8`、`a6d6d9b02`、`6bd9cf77e`、`219670d31`                           | 清理未发布 MinIO 分发残留；Silo 运行身份/离线边界；改名软件包、OCI、Helm 与迁移 guard；固定 fixture；文档/仓库切换；Console 2.1.0→2.1.1；Node 24 action；DCO/法律/文档完善；重生成 CREDITS；交付 LICENSE/NOTICE               |
{.wide .expand}

账本共 96 个唯一提交。范围内被替换的变化——例如 Console 2.0 → 2.1.0 → 2.1.1、历史 `pgsty/minio` 镜像/Chart 状态，以及更新器禁用后的下载 buffer 代码——只在留下最终兼容性影响时描述。

## 参见 {#see-also}

- [MCLI](/zh/compatibility/mcli/) —— 客户端制品、配置目录、更新、SUBNET 与命令兼容性
- [Silo 20260804 Release Note](/zh/release/silo/20260804/) —— 更早的已打标签边界，不是完整 2026-08-06 审计 HEAD
- [Silo Pkg 3.11.0](/zh/release/pkg/3.11.0/) —— 公共 IAM、LDAP、watcher、RNG 与开发者可见变化
- [OIDC JWT 加固](/zh/blog/security/cve-2026-33322/)、[LDAP STS 加固](/zh/blog/security/cve-2026-33419/)、[复制元数据](/zh/blog/security/cve-2026-34204/)、[S3 Select 限制](/zh/blog/security/cve-2026-39414/)与 [ReadMultiple 删除](/zh/blog/security/cve-2026-42600/)
- [Unsigned-trailer query 认证](/zh/blog/security/cve-2026-41145/)、[Snowball 认证](/zh/blog/security/cve-2026-40344/)与 [jsonparser 无需改动结论](/zh/blog/security/cve-2026-32285/)
- [节点间路径 containment](/zh/blog/security/internode-path-containment/)、[重复 multipart part](/zh/blog/security/duplicate-part-numbers/)、[桶/对象 IAM 边界](/zh/blog/security/object-grant-bucket-reach/)、[version-ID 条件](/zh/blog/security/s3-versionid-conditions/)、[来源地址信任](/zh/blog/security/source-address-trust/)与[通知 key 注册](/zh/blog/security/notify-keyspace-registration/)
