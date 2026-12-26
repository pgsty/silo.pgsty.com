---
title: "IAM 升级与恢复"
description: "协调 IAM 撤销机制升级，保留完整删除历史，并演练备份恢复。"
url: "/zh/operations/replication/iam-upgrade/"
weight: 25
icon: fa-solid fa-user-shield
---

> [!WARNING]
> [#217](https://github.com/pgsty/silo/issues/217) · 跨站点按版本 ID 精确清理删除标记的部署请**暂缓升级**。迟到的删除标记可能使各站点持续读到不同结果。请逐站核对当前读取、历史版本和复制状态。回退程序不保证消除分歧。参见[复制限制和核对步骤](/zh/release/silo/20261226/#replication)。

**准备升级到 [Server 20261216](/zh/release/silo/20261216/#operations)。** 添加站点前请比较各站点的内置策略定义、本地覆盖与重置历史。冲突可能阻止加入。对账期间保留原状态，统一切换后重新核对普通用户访问。下方旧版本的升级要求仍然适用。

**已发布的基线版本为 [SILO 20261216](/zh/release/silo/20261216/)。** 下述 20260916、20261018、20261026、20261109 与 20261112 的撤销历史及授权要求继续适用。20261216 选用 [silo-pkg v3.17.5](/zh/release/pkg/3.17.5/)。

自 [SILO 20261207](/zh/release/silo/20261207/#upgrade) 起，KMS 密钥管理动作强制执行密钥 ARN 字面范围鉴权（`1dfbdd27a`、`silo-pkg v3.17.3`），桶级策略统一处理裸桶 `Resource`/`NotResource` 匹配，且多池 `.minio.sys` 配置读写一致性与受控分布式锁法定多数共同避免配置脑裂（[#384](https://github.com/pgsty/silo/pull/384)、[#387](https://github.com/pgsty/silo/pull/387)）。

在 [SILO 20261112](/zh/release/silo/20261112/) 中，不传策略的服务账号元数据编辑会保留内联会话策略（`SN-2026-021`），IAM 导入会恢复已禁用服务账号与组的状态（`SN-2026-025`），策略写入强制执行严格 JSON 解码（`silo-pkg v3.16.1`）。

在 [SILO 20261109](/zh/release/silo/20261109/) 中，IAM 拒绝不完整的策略加载（[#316](https://github.com/pgsty/silo/issues/316)），在惰性加载期间保持缓存认证可用（[#317](https://github.com/pgsty/silo/issues/317)），并直接基于持久化记录执行 IAM 编辑、LDAP 组刷新与服务账户创建，使陈旧对等节点无法恢复旧凭据或复活已删除身份（[#321](https://github.com/pgsty/silo/issues/321)–[#323](https://github.com/pgsty/silo/issues/323)）。从 `20261109` 之前版本升级前，请按[批处理清单](/zh/administration/batch-framework/#upgrade-20261109)排空或取消未完成作业，并按[组件矩阵](/zh/compatibility/versions/)协调所有参与节点。

**STS 撤销验证：**20261018 同时补齐[持久枚举与撤销传播](/zh/blog/design/iam-revocations/#scoped-sts-20261018)。用实际父身份／令牌类型撤销后，逐个节点与站点确认旧令牌被拒绝、新令牌仍可用，并覆盖离线节点重连。请求集群未曾收到的孤立站点令牌不在撤销快照中；不要据一次成功响应推断分区中的全局瞬时失效。


**20261018 补充：** 本流程中的 20260916 撤销历史要求继续适用；本次另增加 [IAM 管理凭据授权修复](/zh/blog/design/iam-admin-authorization/)。维护窗口前验证自助 Deny、会话限制、root 目标和批量查询别名，历史密钥不会自动重写。版本与发布状态见 [20261018 发布说明](/zh/release/silo/20261018/)。

[Server #191](https://github.com/pgsty/silo/pull/191) 与
[#192](https://github.com/pgsty/silo/pull/192) 持久化删除修订及父身份撤销边界，防止延迟的站点事件恢复已撤销身份和旧授权。
所有参与服务器必须协调升级，包括没有配置站点复制、但共享 IAM 后端的节点。不支持共享后端的新旧节点混用，也不支持滚动降级。

**发布状态：** 基础撤销历史修复随 [Server 20260916](/zh/release/silo/20260916/) 发布（Server 20260903 不包含），内置策略覆盖删除修复随 [Server 20261026](/zh/release/silo/20261026/#server-20261026) 发布，基于持久化记录的 IAM 编辑与不完整策略加载保护随 [SILO 20261109](/zh/release/silo/20261109/) 发布，服务账号内联策略保留与 IAM 导入状态恢复随 [SILO 20261112](/zh/release/silo/20261112/) 发布，KMS 密钥范围鉴权及多池 `.minio.sys` 配置与锁法定多数保护随 [SILO 20261207](/zh/release/silo/20261207/) 发布。
本页说明这些版本的协调升级与恢复流程。隔离升级与恢复的观察结果、剩余恢复检查由
[#200](https://github.com/pgsty/silo/issues/200) 跟踪，参阅[验证范围](#validation)；文档发布不代表生产升级验收通过。

## 准备维护窗口 {#prepare}

列出所有节点、站点、共享 IAM 后端、离线节点和备份。记录原版本与目标版本的 Server SHA、二进制校验值或镜像摘要、
部署配置、root 凭据来源、外部身份提供方设置及 KMS 依赖。按[组件版本表](/zh/compatibility/versions/)选择维护组件组合；
升级独立 Console 不会替换 Server 内嵌的 Console。

使用已安全配置的 `mcli` 别名。以下命令只读取状态，应逐站点执行并私下保存输出，使用实际别名替换 `site-a`。
共享验收材料中不得包含凭据，也不要开启 HTTP 调试日志。

```bash
umask 077
mkdir -p iam-upgrade-evidence
mcli --version > iam-upgrade-evidence/client.txt
mcli --json admin info site-a > iam-upgrade-evidence/site-a-info.jsonl
mcli --json admin replicate status site-a > iam-upgrade-evidence/site-a-replication.jsonl
mcli ready site-a
```

复制状态命令适用于已配置站点复制的部署。就绪检查本身不能证明 IAM 正确。
逐节点检查时钟同步，例如在由 chrony 管理的 Linux 主机执行 `chronyc tracking`，并检查 IAM 加载和复制错误。
升级前先解决时钟漂移：修订排序使用时间戳，受信节点发来的未来时间戳删除可能使后续较旧更新被拒绝，直到使用更新的修订。

暂停 IAM 管理、凭据签发及相关自动化。隔离状态不明的离线节点，防止旧二进制自动重启，为协调停机排空应用流量。
准备已撤销身份、曾重建的父身份及需重新签发凭据的清单。用户记录缺失不能帮助系统重建已经丢失的删除历史。

**停止条件：** 任何参与节点、后端、备份、必要密钥、未知离线节点或回滚流程尚未核实。
不要为了查看旧快照内容，就把它接回正在运行的复制集群。

升级前按[密码策略迁移指南](/zh/compatibility/password-permissions/)检查所有原有 `Deny admin:CreateUser`：
若其意图包含禁止修改自身密码，在保留原 scope 与条件的同一 Deny 中加入 `admin:ChangeMyPassword`，并贯穿回滚窗口。
[SILO 20261109](/zh/release/silo/20261109/)（与自 Server 20260916 以来的各版本一致）的分段上传列表默认仍为 `legacy`；普通升级不要求切换为严格模式。只有主动启用严格模式时才执行
[分段上传预检与排空流程](/zh/blog/design/list-multipart-uploads/#implementation-20260916)。

## 保存完整恢复点 {#backup}

最终备份前，停止共享各后端的所有 SILO 进程。systemd 部署使用实际服务单元，并逐节点确认已停止；
由 Operator 管理的部署应使用经过演练的维护流程，阻止控制器自动重启旧 Pod。

```bash
SILO_UNIT='silo.service' # 替换为实际安装的服务单元名
sudo systemctl stop "$SILO_UNIT"
systemctl is-active "$SILO_UNIT" # 预期 inactive；此时非零退出码正常
```

| 后端         | 必须保存的恢复材料                                                                                                                    | 继续前的核验                                                                            |
| ------------ | ------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------- |
| 对象存储     | 一致、可恢复的完整 IAM 存储，包含修订、删除记录和父身份撤销边界。使用经过演练的完整存储快照或备份流程，保留所需 pool、set、磁盘映射。 | 在拓扑匹配的隔离克隆中恢复并确认 IAM 加载正常。仅复制可见用户目录或一块纠删码磁盘不够。 |
| etcd         | 完整 etcd 快照、成员和拓扑配置、证书与认证材料，以及 SILO 的 endpoint、prefix 和加密配置。                                            | 校验快照，按对应 etcd 版本的流程恢复到隔离集群。不要覆盖承载其他工作负载的共享 etcd。   |
| 两者共同要求 | 精确二进制或镜像、部署配置、root 密钥引用、KMS/密钥恢复材料，以及备份后的撤销和变更记录。                                             | 独立验证所需密钥可用，不依赖即将替换的集群。机密材料与评审日志分开保管。                |
{.wide .expand}

etcd 示例使用部署已有的 TLS 认证配置，以及适配该版本的 `etcdctl`/`etcdutl`，参阅 [etcd 恢复指南](https://etcd.io/docs/v3.6/op-guide/recovery/)。这里只执行备份和校验，不恢复运行中的集群：

```bash
etcdctl --endpoints="$ETCD_ENDPOINT" snapshot save iam-upgrade-evidence/etcd.db
etcdutl snapshot status iam-upgrade-evidence/etcd.db --write-out=json
```

在线 `mcli admin cluster iam export` 导出可用的活跃记录，但遗漏删除历史，**不能**作为此次升级的恢复点。
快照校验值只证明文件身份，不能证明恢复与撤销检查有效。分别记录备份时间、范围、校验值及克隆恢复成功的证据。

## 升级与核验 {#upgrade}

1. 替换每个共享后端上**所有已停止节点**的二进制或镜像，只启动已升级节点。
   保持旧节点和未知节点隔离，完成所有站点的协调升级后，才能依赖新的撤销保证。
2. 重新执行 `mcli --json admin info site-a`、`mcli ready site-a` 和
   `mcli --json admin replicate status site-a`，确认每个进程实际版本、IAM 加载及站点通信正常。
   写就绪检查应覆盖每一个进程的 endpoint，不能只检查负载均衡入口。对分布式节点，逐进程核对本次启动日志中的
   `IAM load(startup) finished.`；配置站点复制时，还应确认 `Cluster replication initialized`。
   `/minio/health/ready` 及 root 请求成功可能早于这些后台初始化，签发 STS 前应等待两者完成。
   这些启动消息仍不能替代下面的凭据检查。
3. 检查 IAM 修订数量、修复失败和最近成功修复时间等指标。错误计数没有增加，不能单独证明凭据已撤销。
   后台修复定期执行，其间隔不是收敛时间承诺。
4. 在每个站点，使用专用验证别名读取同一个已存在对象。旧撤销凭据必须被授权检查拒绝；刻意重新签发且具备所需权限的凭据必须成功。
   超时、5xx 或对象不存在均不能视为有效验证。记录错误码、站点和凭据标签，不记录密钥。

   ```bash
   mcli --json stat --no-list revoked-canary/upgrade-canary/probe
   mcli --json stat --no-list reissued-canary/upgrade-canary/probe
   ```

5. 为重建的父身份重新签发服务账户和 STS 凭据。旧凭据缺少父身份撤销后要求的签名边界；
   没有保留撤销历史的父身份维持既有凭据行为。只授予当前明确需要的权限。
6. 对仍持有旧记录的站点显式调和升级前已知的删除。使用已确认的状态重建陈旧离线节点，再接回集群。
   节点重启、复制追平后，重复凭据检查。

在 [SILO 20261109](/zh/release/silo/20261109/) 中，IAM 拒绝不完整的策略加载（[#316](https://github.com/pgsty/silo/issues/316)），在惰性加载期间保持缓存认证可用（[#317](https://github.com/pgsty/silo/issues/317)），并直接对持久化记录执行编辑、LDAP 组刷新与服务账户创建，使陈旧对等节点无法恢复旧凭据或复活已删除身份（[#321](https://github.com/pgsty/silo/issues/321)–[#323](https://github.com/pgsty/silo/issues/323)）。自 [Server 20261026](/zh/release/silo/20261026/#server-20261026) 起，删除对内置策略的显式覆盖内容会立即恢复原生内置定义，同时保留删除版本以拒绝旧覆盖回放（Server 20261018 不包含此修复）。升级后应逐个节点验证内置策略 Reset、凭据编辑、LDAP 组刷新与已删除身份拒绝，并在重启及复制追平后复查，同时确认在用策略拒绝删除与自定义策略删除行为符合预期。离线期间对旧式组成员关系的普通删除，仍不在父身份持久化删除保证的覆盖范围内。

只有版本身份、后端恢复、IAM 加载、复制和两类凭据检查都通过后，才恢复访问。
如果陈旧凭据仍能成功，保持相关站点隔离并调查；反复重启直到健康检查变绿不能解决授权问题。

## 错误与可观测性 {#observability}

撤销记录持久化后，依赖清理仍可能失败，返回带 `IAM revocation committed; cleanup failed` 的 HTTP 500。
这不意味着撤销已回滚。保持 IAM 写入暂停，检查对应身份与日志后重试清理；不要在同名身份已经重建后盲目重复删除。
该路径会通知本地兄弟节点重载，但可能跳过即时跨站钩子，后续站点调和仍需验证。
STS 在无法读取父身份撤销边界时 fail closed，可返回 `STSInternalError`，不是成功签发或已证实的凭据无效。

从每个进程的 `/minio/metrics/v3/cluster/iam` 收集：

| 指标                                                               | 含义                         |
| ------------------------------------------------------------------ | ---------------------------- |
| `minio_cluster_iam_revocation_records`                             | 当前进程看到的持久撤销记录数 |
| `minio_cluster_iam_revocation_heal_failures`                       | IAM 调和失败计数             |
| `minio_cluster_iam_revocation_heal_duration_millis`                | 最近调和耗时                 |
| `minio_cluster_iam_revocation_heal_last_success_timestamp_seconds` | 最近成功调和的 Unix 时间     |
{.wide .expand}

这些是进程指标，不能直接求和当作唯一撤销数。三个 `heal_*` 指标只在启用站点复制并持有 leader lease 的节点推进；
未启用站点复制、仅共享后端的部署不会运行该调和，不应把零值当作故障。撤销墓碑没有 TTL 或自动压缩，需计入持久容量与启动读取成本。
初次调和还可能为缺少修订的记录补写时间戳，造成写入突增。间隔与指标均不提供收敛 SLA。

已删除 access key 的验证请求通常应返回 `403 InvalidAccessKeyId`；其他撤销方式应按其预期授权错误判断，不能强制所有场景同一码。
5xx、超时和对象不存在都不能证明撤销生效。live-record export/import 不保存删除历史；仅靠它恢复无法维持过去撤销的保证。
完整排序与限制见 [IAM 设计](/zh/blog/design/iam-revocations/)。

## 回滚与恢复 {#rollback}

先停止并隔离受影响站点，记录选定恢复点之后的所有 IAM 变更和撤销。
将完整且兼容的后端恢复到隔离环境，配套恢复配置、密钥和二进制；不要让旧软件直接启动在已被新版修改的后端上。

较旧备份可能恢复备份后已撤销的凭据。重新开放恢复后的系统之前，重放撤销清单，或轮换受影响身份的密钥。
如果变更记录不完整，在受影响范围调和完毕前保持隔离。不要删除墓碑、截断修订历史或只导入活跃记录来使旧版启动。

恢复后，重新逐进程检查 IAM 和站点复制初始化，再签发凭据。临时会话应与普通用户、服务账户分别验证。
启动完成后重新签发所需 STS 凭据，并检查每一个预期访问的站点；旧会话在某个站点失败，不能证明其父身份已在所有站点安全撤销。

### 调和已知恢复组 {#reconcile}

一种有明确边界的恢复策略是：保持退役父身份禁用，删除其清单内的服务账户密钥，解除已撤销授权，并使用不同身份名称签发替代凭据。
按经过核对的变更清单选择用户、密钥和策略；所有已知站点均须在隔离恢复组内在线，陈旧或状态不明的节点保持隔离。
对象存储与 etcd 隔离演练均已在通过下面的凭据检查后验证这一策略；实际恢复组仍须通过同样检查才能开放访问。

对**每个恢复站点**分别核对并应用调和操作。一个站点的命令成功，不代表其他站点已经生效。
使用旧二进制恢复对象存储旧快照后，不应仅依赖站点复制传播撤销。
已删除的服务密钥须确认为缺失，替代身份与凭据须在恢复组内保持一致，再通过下述逐进程凭据检查，才能开放访问。

以下命令以一个已安全配置的恢复别名为例，将大写名称替换为清单中核实的条目。
创建用户时会提示输入密钥，创建服务账户会输出凭据；这些凭据应进入指定密钥存储，不应写入演练日志。

```bash
mcli admin user disable recovery-a RETIRED_USER
mcli admin user svcacct rm recovery-a RETIRED_SERVICE_KEY
mcli admin policy detach recovery-a RETIRED_POLICY --user RETIRED_MAPPING_USER
mcli admin user add recovery-a RECOVERED_USER
mcli admin policy attach recovery-a CURRENT_POLICY --user RECOVERED_USER
mcli admin user svcacct add recovery-a RECOVERED_USER
```

启动完成后，通过应用正常的认证流程签发专用 STS 验证凭据，并检查每个新会话在所有预期进程上的访问。
签发或跨站点读取失败时保持恢复组隔离，保留失败记录并调查；可在计划维护窗口内重新签发验证会话，但不能仅凭等待时间到期就开放访问。
逐进程检查退役用户、清单内服务密钥、已撤销授权，以及退役父身份在恢复前和恢复后签发的会话，
均应被拒绝；替代用户、服务账户和新签发的 STS 应可用。将调和后的备份完整恢复，再重复这些检查。
任一检查失败就保持隔离；该策略不允许重新接入陈旧旧节点，也不允许在旧软件上重新启用退役父身份。

## 必须保留的演练记录 {#rehearsal}

对**每一种**支持的后端，使用隔离的新旧版本、多进程站点，记录精确二进制身份和实际备份、恢复命令。
覆盖节点断连期间删除、旧事件延迟重放、同名身份有意重建与凭据重签；重启、完整恢复后重复验证，
并测试回滚到删除发生之前的恢复点。调和后，旧凭据应保持拒绝，预期的新凭据应可用。

[#192](https://github.com/pgsty/silo/pull/192) 中的源码回归证据支持协议实现；本演练补充部署拓扑、备份完整性、重启与操作恢复证据。
将脱敏观察结果关联到 [#200](https://github.com/pgsty/silo/issues/200)，最终制品验收和真实生产升级分别记录。

## 验证范围 {#validation}

2026-09-16 在隔离环境中，将 Server 20260903（`9b11dc9469e6`）协调升级到构建 `70c7ec4a9fbf`；
后者的运行时代码与基线 `40220bd836cb` 相同，仅变更日志不同。对象存储与 etcd 3.6.13 两类后端均通过演练。
每次使用三个站点，每站点两个 Server 进程、四块磁盘；etcd 演练每站点使用一个独立 etcd 进程。

协调升级后，未撤销的用户、服务账户和 STS 凭据继续可用。一个站点停机期间执行的撤销，在该站点返回后收敛。
冷启动及撤销后完整备份恢复后，旧凭据和已解除的授权仍被拒绝，明确重建并重新签发的凭据可以访问。
同键重建的服务账户保留新密钥、拒绝旧密钥。拒绝检查使用对已知对象的签名读取，并以 root 成功读取作为对照，
没有把任意请求失败当作撤销生效。

将升级前备份与旧二进制一起恢复后，备份后已撤销的凭据重新可用，证实了上述回滚风险。
后续演练执行[上述有明确边界的调和策略](#reconcile)，再使用配套旧二进制完整恢复调和后的备份：

| 后端        | 调和及完整恢复后的观察结果                                                                                                                                     |
| ----------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| etcd 3.6.13 | 六个进程均拒绝退役用户、服务密钥、已撤销授权及退役父身份的会话；替代用户、服务账户和新签发 STS 可用，隔离客户端访问检查通过。                                  |
| 对象存储    | 从同一份升级前备份完成的后续演练中，调和及完整恢复后，退役用户、服务密钥、已撤销授权和退役父身份的 STS 均被拒绝；替代用户、服务账户和新 STS 在六个进程均可用。 |
{.wide .expand}

对象存储实验也曾在启动检查通过后观察到暂时的 STS 写入和跨站点认证失败；仅使用 Server 20260903 的对照也在冷启动后遇到 STS 写入失败，
不能据此判断是新构建引入的回归，具体原因尚未隔离。在未改变二进制或配置的同一现场，稍后新签发的 STS 通过了检查，
后续完整恢复演练将这些端到端检查作为继续条件。启动消息或固定等待时间都不够；恢复前 STS 会话的持续可用性不在本次接受的恢复范围内。

实验环境为共享时钟、没有外部节点的单个隔离 Linux ARM64 容器，etcd 使用单成员后端。
尚未验证生产存储快照、etcd 高可用集群、外部身份提供方或 KMS、时钟偏差。
这些部署相关检查、启动观察结果及精确制品身份仍由 [#200](https://github.com/pgsty/silo/issues/200) 跟踪。
