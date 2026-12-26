---
title: "MCLI 客户端兼容性注记"
linkTitle: "客户端 MC"
description: "pgsty/mc 的兼容性、行为变化、安装方式与当前版本"
url: "/zh/compatibility/mcli/"
weight: 20
type: docs
icon: fa-solid fa-terminal
---

`mcli` 是 Silo 构建的 MinIO 客户端（`mc`）。本页记录二者在哪些地方可以互换使用，在哪些地方存在差异。

[`pgsty/mc`](https://github.com/pgsty/mc) 从上游项目 [`minio/mc`](https://github.com/minio/mc) 的最终提交 [`77f82e18`](https://github.com/minio/mc/commit/77f82e18b5401a65958f1619df6ebb994634bd88)（2025-11-06）分叉而来。上游仓库已于 2026 年 7 月归档，且从未发布过包含该提交的版本 —— 因此每一个 `mcli` 版本都比历史上任何官方 `mc` 二进制更新。本站记录的分支版本包括：[20260313]、[20260321]、[20260417]、[20260804](/zh/release/mc/20260804/)、[20260806](/zh/release/mc/20260806/)、[20260903](/zh/release/mc/20260903/)、[20260913](/zh/release/mc/20260913/)、[20260916](/zh/release/mc/20260916/)、[20261018](/zh/release/mc/20261018/)、[20261026](/zh/release/silo/20261026/#mcli)、[20261109](/zh/release/mc/20261109/)、[20261112](/zh/release/mc/20261112/)、[20261207](/zh/release/mc/20261207/) 与 [20261216](/zh/release/mc/20261216/), [20261226](/zh/release/mc/20261226/)；历史说明保留各自比较基线。

> [!TIP]
> 当前[可下载的制品](/zh/download/#client)与固定标签的 Docker 镜像对应 [mcli 20261226](/zh/release/mc/20261226/)（`RELEASE.2026-12-26T00-00-00Z`，软件包版本 `20261226000000.0.0`）。

<span id="next-release"></span>

<span id="current-release"></span>

## mcli 20261226 {#release-20261226}

复制会同时保留同名的 HTTP 头与用户元数据。跨别名操作请使用 `cp -a`，在删除源对象前核对标签。普通复制和移动可能不保留标签。详见[复制与镜像检查](/zh/release/mc/20261226/#metadata)。标准 Server 镜像和 Helm 7.3.6 的建桶任务仍使用 mcli 20261216。

## mcli 20261216 变更 {#release-20261216}

[mcli 20261216](/zh/release/mc/20261216/) 会复核仅在源端或目标端列出的键。升级任一端前，暂停普通镜像和带 `--remove` 的任务。更新两端服务及任务实际调用的客户端。按[镜像清单检查](/zh/reference/minio-mc/mc-mirror/#inventory-checks)重新盘点，预览时使用原任务的过滤条件和覆盖策略。

- 整站删除预览可能包含历史版本、删除标记和桶本身。请逐项检查，包括零字节的记录。预览后仍有其他写入者更改对象的可能。
- 同时检查输出与退出码。`diff` 发现普通差异时可以返回 0，未完成的比较可能在输出部分结果后失败。`event rm`、`ilm`、`du` 和 `find` 等命令见[脚本变化](/zh/release/mc/20261216/#scripting)。
- 节点订阅中断后，只有[完成指定协商的单向监听模式](/zh/release/mc/20261216/#watch)可自动重新扫描。其他模式需要独立对账。

## 20261207 正式版变化 {#release-20261207}

[mcli 20261207](/zh/release/mc/20261207/)（`RELEASE.2026-12-07T07-00-00Z`，Go `1.27.4`，[silo-pkg v3.17.3](/zh/release/pkg/3.17.3/)，上游 `minio-go` `e5ff8843d678`）独立提供安装包并内嵌于 [SILO Server 20261207](/zh/release/silo/20261207/)，配套 [Console 2.8.2](/zh/release/console/2.8.2/)。相比 `20261112` 的主要脚本与行为变更如下：

- **JSON 脚本输出与错误保留：** 重定向标准输出时，全局 `--json` 适用于嵌套子命令。对 `support perf`、`ls` 等逐条输出记录的命令，脚本应逐行读取并检查进程退出码；策略导出保持多行 JSON 文档、`batch generate` 输出 YAML 模板、结构化 JSON 错误保留数值类型，致命错误附带失败目标（[PR #87](https://github.com/pgsty/mc/pull/87)）。脚本可省略 `--api-key` 与 `_MC_SUBNET_API_KEY`，二者仍保持兼容接收，本地诊断直接使用已配置的部署凭据。
- **排序列举与批处理监控：** `ls --sort=size` 按字节大小降序列举单个目标（`#85`、`#86`，按目标缓存；分页失败时可能输出已排序部分行后退出 `1`）。`batch status` 在持久化运行中状态晚于旧终态更新时继续观察，并在实时监听期间定期复核活跃任务定义使已取消任务正常退出，同时核验携带锁跳过计数的终态指标（`f76e0834`、`3713ca1e`）。
- **安全删除、镜像对账与 TLS／代理校验：** 普通 `rb`（不带 `--force`）采用非递归空桶/空目录删除（`#87`），并在执行任何删除前预检全部目标客户端，使非法别名、S3 对象／前缀路径（`alias/bucket/prefix`）或根级安全护栏提前终止，同时确保 `./<alias>` 等相对本地目录按本地路径处理（`#89`、[PR #93](https://github.com/pgsty/mc/pull/93)、`3713ca1e`）；递归 `rm` 在单对象 WORM 或权限拒绝后继续删除其余独立键、遇到整批请求失败立即止步、排干已确认回执并原样保留 S3 键名（`#91`）；`mirror` 保留空目录（`#83`），在 `mirror` 与 `cp -r` 中原样保留 S3 相对对象键，保护不可读源符号链接，在 `--remove` 修改备份前完成完整比对，将 `--watch` 排除屏障与连续快速改写串行化扩展至未传 `--remove` 的监听运行，通过已签名 `restore-target` 锁暂存普通本地下载（兼容 NFS 读写 `flock`、`v2-nolock` 中断回收及 exFAT 上的 `Lstat` 原子重命名回退，`#90`、`3713ca1e`），并在直连与 HTTP/HTTPS `CONNECT` 代理链路上统一强制目标自定义 CA、最低 `TLS 1.2`、连接读写截止时间及按别名隔离的对端证书信任。详见[删除与镜像安全设计](/zh/blog/design/mcli-mirror-and-removal-safety/)与[测速结果与退出码](/zh/reference/minio-mc/mc-support-perf/#results)。

<a id="candidate-policy-edit" data-td-print-local></a>

## 继承自 20261112 的变化 {#release-20261112}

[mcli 20261112](/zh/release/mc/20261112/)（`a37a9f054fba`，Go `1.27.4`，[silo-pkg v3.16.1](/zh/release/pkg/3.16.1/)）的 `admin user svcacct edit --policy`、`admin accesskey edit --policy`、`idp ldap accesskey edit --policy` 与 `idp openid accesskey edit --policy` 均接受显式空策略文档，例如 `{}` 或 `{"Statement":[]}`（[#78](https://github.com/pgsty/mc/issues/78)；`admin user svcacct set` 此前已支持空策略文档），并对客户端侧 IAM 与桶策略命令启用严格 JSON 解码（拒绝未知字段、尾部多余载荷、空 `Principal: {}` 及未实现的 `NotPrincipal`）。配合 [SILO Server 20261112](/zh/compatibility/server/#maintenance-20261112) 后，显式空策略会清除 inline policy 并恢复继承，省略 `--policy` 则保留已有策略；创建账号与写入命名策略仍拒绝空策略。

[SILO Server 20261112](/zh/release/silo/20261112/)、[Console 2.7.2](/zh/release/console/2.7.2/) 与 [Console 2.7.1](/zh/release/console/2.7.1/) 均直接采用该正式提交（`v0.0.0-20261111180825-a37a9f054fba`），经典 `pgsty/silo:RELEASE.2026-11-12T00-00-00Z` 镜像内置 `mcli 20261112`；只替换客户端二进制无法修改旧版 Server（`20261109` 及更早版本）的服务端行为。

## 继承自 20261109 的变化 {#release-20261109}

[20261109 发布说明](/zh/release/mc/20261109/) 覆盖 [pgsty/mc#74](https://github.com/pgsty/mc/pull/74)、[#76](https://github.com/pgsty/mc/pull/76) 和 [#77](https://github.com/pgsty/mc/pull/77) 的修复。完整变更见源码的[更新日志](https://github.com/pgsty/mc/blob/RELEASE.2026-11-09T00-00-00Z/CHANGELOG.md)。[SILO Server 20261109](/zh/release/silo/20261109/) 与 [Console 2.7.0](/zh/release/console/2.7.0/) 均直接链接该正式版本（`v0.0.0-20261109021353-e1d4cc5abfe0`）；经典 `pgsty/silo:RELEASE.2026-11-09T00-00-00Z` 镜像内置 `mcli 20261109` 并在 `/licenses/mcli` 下包含其法律声明（经典与 `-distroless` 服务端镜像均在 `/licenses/` 下附带服务端法律声明）。

- `cp` 和 `mv` 在准备某个源失败后继续处理其他独立源，整体返回非零。参数列表中后面的源仍可能被复制或移动；成功移动的源会被删除。成功操作不会回滚。
- 逐对象 JSON 开始记录中的 `totalCount`、`totalSize` 分别是累计准备好的对象数与字节数，会随源列举继续增长。它们不是最终任务总量，也不能用作完成百分比的分母。请检查最终退出码、错误记录与最终字节汇总。
- `share upload` 生成 POSIX shell 命令，完整参数使用单引号引用，文本字段使用 `--form-string`。正确引用并替换占位符后，在 POSIX shell 中执行；若命令保存在 `upload` 变量中，使用 `sh -c "$upload"`，直接执行 `$upload` 不会解释其中的引号。Windows 上使用 Git Bash 或 WSL，而不是 `cmd.exe`。
- 非法 `--attr` 会使 `cp`、`mv` 在传输前失败。键值对之间用分号分隔，例如 `--attr 'key=value;other=value'`。`cp`、`mv`、`mirror`、`pipe` 会忽略空条目，包括末尾和连续分号；不含任何键值条目的输入仍然报错。
- 删除权限或 WORM 保护错误、IAM 或桶元数据导入的逐项失败都会返回非零，并保留详细报告。IAM 只有收到 `NotImplemented` 或 `XMinioAdminVersionMismatch` 才会回退旧 API。
- `mv` 拒绝已识别的自身搬移，也拒绝桶和对象路径相同、协议和端口相同且 IP 重叠的端点间搬移，包括 `--resolve` 映射。同 IP 上的虚拟主机也可能被拒绝；先确认它们的存储实际独立，才能分步复制、核验、显式删除，仅通过两个别名读到相同字节不能证明存储独立。不同地址、端口、代理路由、虚拟主机寻址或 DNS 变化仍可能隐藏同一后端；同一存储的别名应使用一致的端点 URL，不能仅靠 DNS 推断任意后端的身份。经传输层规则选定的 HTTP 代理访问的端点，不会仅因本地 DNS 失败而被拒绝；无法解析的直连端点仍然失败。代理选择遵循 `NO_PROXY`。
- 容器镜像预先创建权限为 `1777` 的 `/.mc` 目录（供无 passwd 条目且 `HOME=/` 的非 root UID 使用），并在 `/licenses/` 下包含法律声明文件（[#77](https://github.com/pgsty/mc/pull/77)）；`--config-dir` 与 `MC_CONFIG_DIR` 仍优先生效。

## 继承自 20261026 的变化 {#release-20261026}

<span id="release-20261018"></span>

基于 Go 1.27.3、silo-pkg 3.15.2 与固定提交的上游 SDK（`320af050c445`）构建。相比 20261018，本版修复了身份与连接配置缓存隔离、`admin replicate resync` 的 JSON 输出与终态判定、吞吐量及 batch IOPs 计数溢出、无实时指标时的任务状态轮询、部分操作失败的退出码、别名区域配置以及 SDK 分片上传/读取/批量删除行为。自动化脚本需适配新增的 `pending` 状态，以及部分 resync 变更操作失败时的非零退出码（查询已处于失败状态的任务仍返回退出码 `0`）。别名 region 支持未引入新 CLI 参数，原有配置可直接沿用。

20261026 对应的模块版本为 `github.com/pgsty/mc v0.0.0-20261026120214-0ceb298cdcd0`。客户端升级不涉及服务端协议变更，以 SILO 作为正式维护目标。详见[完整变更](/zh/release/silo/20261026/#mcli)与[组件矩阵](/zh/compatibility/versions/)。

## 继承自 20260916 的变化 {#release-20260916}

20260916 使用 pkg v3.14.1、上游 SDK `32e1f32cb176`、JWX v3.3.0 和 Go 1.27.1。
SDK 会重试并报告单次 `CopyObject` HTTP 200 响应内嵌的 S3 错误（适用于小于 64 MiB 的对象或显式 `--disable-multipart`，更大对象默认走 `ComposeObject`），避免复制失败后触发 `mv` 删除源对象。
JWX 更新修复输出 JSON 字段名的转义，pkg v3.14.0 的密码权限语义保持不变。

- `mirror` 逐对象权限错误会报告并累计失败，继续处理后续对象；有限任务最终返回 1。本地目标删除失败不再被吞掉。无需 `--skip-errors` 即可继续处理这些权限错误；watch 的列举/监听错误仍保留原有取消重试。
- 失败的 mirror 普通模式不再输出成功结束统计。显式 `--summary` 仍输出统计，JSON 的 `status` 为 `failure`；文本错误在 stderr、统计在 stdout。
- legalhold set/clear、递归 retention 部分失败，以及 `mv` 复制成功但源删除失败都会返回非零；成功对象不回滚。retention 每个失败对象只输出一次诊断。
- 空 retention 时长和非法 find regex 正常报错，不再 panic；极短传输的 JSON 速度统计不再产生 Inf。

**脚本升级注意：** 上述失败曾返回 0 的路径现在返回 1，请检查最终退出码与错误记录。配置格式、别名和 `MC_*` 变量不变。详见[本次发布说明](/zh/release/mc/20260916/)。

## 继承自 20260913 的变化 {#release-20260913}

20260913 使用 pkg v3.14.0、上游 SDK `60bd07042d49` 和 Go 1.27.1，刷新 Go x/* 依赖。
它保留 mirror 目标历史版本，修复重启 dry run、非交互行为、传输/SQL 错误退出、空上传显式校验和及 quiet JSON 输出，布尔环境变量支持 on/off。
策略 Deny/NotResource 与有界通配匹配修复会保留原先可能丢失的拒绝语句；已丢失语句需从原始策略恢复。
[密码权限拆分](/zh/compatibility/password-permissions/)配套 Console v2.4.1 与对应 Server；协调升级时需检查现有策略中的 Deny。

## 继承自 20260903 的变化 {#previous-release}

20260903 客户端保留上游命令、配置、协议与 JSON 契约；相对 20260806 有以下明确新增与收紧：

- **只读校验和审计：** [`mc checksum verify`](/zh/reference/minio-mc/mc-checksum-verify/#command-mc.checksum.verify) 流式读取对象，并比对存储的 `FULL_OBJECT` CRC32、CRC32C、CRC64NVME、SHA1 或 SHA256。它支持单对象、递归前缀、精确或全部版本、JSON Lines 清单、dry run、受限 worker、大小/时间过滤、SSE-C、机器可读输出、私有权限报告文件与显式失败策略；绝不修复或改写对象。
- **凭据输出 fail-closed：** `--debug`、`admin trace`、错误、跳转、trailer、JSON 文档、SSE-C 路径、自定义 header 与运行时登记密钥都会在显示前清洗。支持包与集群导出产物（包括轮转副本）在 POSIX 系统上以 `0600` 创建。
- **正确性修复：** JSON Prometheus metrics 不再 panic；`pipe` 空输入使用普通零字节 PUT；S3 Select 在打印有效结果后不再重复关闭响应；app 层格式错误的全局参数不再被忽略；服务账号策略可再次被清除。
- **严格写入、宽松读取：** 命名策略与服务账号写入路径拒绝空或畸形策略、裸 ARN 命名空间，以及混合 S3/admin action 的 statement。既有存储策略仍可读取；服务账号空策略仍表示“清除内联策略”。
- **依赖与工具链下限：** 源码构建要求 Go 1.27.1，并直接使用 `github.com/pgsty/silo-pkg/v3` v3.13.2。`minio-go` 钉在上游 master 提交 `0e78d3f18efe`，gRPC 为 1.83.2，`x/crypto` 为 0.56.0。Darwin 二进制要求 macOS 13 或更高版本。
- **可验证交付：** 公开 Release 不可变，包含 19 个通过校验和核验的资产；归档与 DEB/APK 通过 Sigstore 证明绑定到签名标签和精确源码，RPM 携带 PGSTY GPG 签名。版本标签与 `latest` 容器均发布相同的 linux/amd64、linux/arm64 manifest。

专门场景需要留意两项底层兼容变化：JWX 3.2 会更严格地拒绝不符合标准的 JWT `crit` 处理；Unicode 宽度实现更新可能轻微改变 Indic 或大量 ZWJ 字符在表格/进度条中的对齐。

## 兼容原则 {#principles}

本分支只遵循一条规则：**改名的是交付物与渠道，不是你手里的工具。**

- **改名 / 更换** —— 磁盘上的制品名（`mcli`）、`--version` 与 `--help` 中的产品身份、分发渠道（GitHub `pgsty/mc`、Pigsty 软件仓库、`docker.io/pgsty/mc`），以及制品签名密钥。命令语法没有改 —— 而且取决于你怎么安装，连你敲的名字都可以不变。
- **保留的接口** —— 熟悉的命令语法、S3/admin 协议与 `x-minio-*` 标识；输出、授权与错误处理的具体变化以上述版本说明为准；配置文件格式与别名语义；`MC_*` 环境变量（含 `MC_HOST_<alias>`）；`.part.minio` 断点续传后缀；以及 Go 模块路径 `github.com/minio/mc`。
- **切断** —— 所有连向 MinIO 运营服务的通道：发布/更新源、SUBNET 支持与许可门户、遥测，以及预置的 `play` 演示别名。受影响的命令为保持脚本兼容而保留，以稳定错误快速失败，而不是直接消失。
- **保留** —— 上游版权与 AGPL-3.0 许可证。运行时输出同时致谢 MinIO, Inc. 与 PGSTY。

上游 `mc` 写出的配置文件 `mcli` 原样可读，反之亦然。SILO 发布以 Silo 服务端作为 mcli 的正式验收对象；对上游 MinIO 与其他 S3 兼容端点的支持属于尽最大努力，使用时应联测实际版本组合。

## 差异区别 {#changed}

按「影响到你的可能性」从高到低排列。

### 1. 名字 —— 你敲的是什么，配置就在哪 {#naming}

对许多用户来说这里其实什么都没变：容器镜像的入口仍然是 `mc`，以 `mc` 名安装的二进制与上游行为完全一致。变的是我们 **交付** 的东西 —— 归档包与 Linux 软件包把二进制装为 **`/usr/local/bin/mcli`**（软件包名 `mcli`）。

两个名字都没有被硬编码在任何地方。上游客户端自 2016 年起就根据被调用的名字派生运行时身份，而 `mcli` 正是上游自己的 `CONFLICT.md` 为解决与 Midnight Commander 的冲突所推荐的改名方案（[issue #873](https://github.com/minio/mc/issues/873#issuecomment-267583013)）—— 本分支只是把这个建议扶正为官方发行名，**代码零改动**。这套机制的实际含义如下：

| 跟随调用名                                                                  | 与名字无关、恒定不变                                  |
| :-------------------------------------------------------------------------- | :---------------------------------------------------- |
| 配置目录：`~/.mc` vs `~/.mcli`（Windows：`%USERPROFILE%\mc\` vs `…\mcli\`） | 环境变量：恒为 `MC_*` —— **不存在** `MCLI_CONFIG_DIR` |
| 帮助与用法文本中显示的程序名                                                | `config.json` 格式 —— 双向完全一致、可互换            |
| shell 自动补全的注册名                                                      | 全部命令、参数、JSON 输出、退出码                     |
| User-Agent 应用后缀（`mc/…` vs `mcli/…`）                                   | `--config-dir` 与 `MC_CONFIG_DIR` 覆盖                |
{.wide .expand}

唯一真正的坑：**第一次运行 `mcli` 时，你已有的 `mc` 别名不会出现** —— 它从空的 `~/.mcli` 开始。两种解法：继续以 `mc` 名调用它（一个符号链接即可 —— 起作用的是 argv[0]），或用 `cp -a ~/.mc ~/.mcli` 一次性搬运状态。自动化与配置模板则应显式设置 `MC_CONFIG_DIR`：环境变量前缀不跟随名字，一套模板即可通吃两个名字。详见[迁移指南](#migration)。

获取渠道：[GitHub Releases](https://github.com/pgsty/mc/releases)（SHA-256 校验文件 `mcli_<version>_checksums.txt`）、[Pigsty 软件仓库](https://pigsty.cc/docs/repo/infra/list/#object-storage)（RPM 经 GPG 签名，密钥指纹 `9592A7BC7A682E7333376E09E7935D8DB9BD8B20`），或 `docker.io/pgsty/mc`。上游的 minisign 公钥不为这些制品签名，`dl.min.io` 永远不会被访问。发布标签（`RELEASE.YYYY-MM-DDTHH-MM-SSZ`）与软件包版本（`YYYYMMDDHHMMSS.0.0`）沿用上游方案。

<span id="docker-nonroot"></span>

容器镜像以 root 运行时，别名保存在 `/root/.mc`。自 `20261109` 起，`pgsty/mc` 预先创建权限为 `1777` 的 `/.mc` 目录（[#77](https://github.com/pgsty/mc/pull/77)），因此在可写容器文件系统上，任意非 root UID（`--user`、Kubernetes `runAsNonRoot`）均可开箱即用。若使用只读根文件系统（`--read-only`，可配合可写 `/tmp` 设置 `-e MC_CONFIG_DIR=/tmp/.mc`）或需要让别名在容器退出后持久保留，请将 `MC_CONFIG_DIR` 指向 `emptyDir` 或挂载数据卷：

```bash
docker run --rm --user "$(id -u):$(id -g)" -e MC_CONFIG_DIR=/config -v "$HOME/.mcli:/config" pgsty/mc:RELEASE.2026-12-26T00-00-00Z alias list
```

### 2. `mcli update` 恒定失败 —— 这是有意的 {#self-update}

自更新已移除。`mcli update` 不联网、不替换自身二进制，打印明确提示并 **恒定以退出码 `1` 结束**。上游 `mc update` 在已是最新版时返回 `0`，因此 **任何调用它并把非零退出码视为失败的 cron 任务或脚本都会开始报错** —— 请删除该调用，改用软件包管理器或 GitHub Releases 升级。每次执行时向上游发布源的版本探测也已移除，`MC_UPDATE` / `MINIO_UPDATE` 不再被读取。

（`mcli admin update ALIAS` —— 升级 *服务端* —— 命令仍在，但 Silo 服务端会在服务侧拒绝就地升级。）

### 3. SUBNET、许可与遥测命令 {#subnet}

所有连向 MinIO SUBNET 的路径均在构建期关闭。受影响的命令保留名称与参数，打印稳定提示 —— *"MinIO SUBNET services (registration, licensing, uploads) are disabled in this Silo build of mc; diagnostics remain available locally."* —— 并以退出码 `1` 结束：

| 命令                                    | 现在的行为       | 替代方式                                                |
| :-------------------------------------- | :--------------- | :------------------------------------------------------ |
| `mcli license register`                 | 提示后退出码 `1` | ——                                                      |
| `mcli license update ALIAS`（在线续期） | 提示后退出码 `1` | `mcli license update ALIAS license.key`（离线，仍可用） |
| `mcli support upload`                   | 提示后退出码 `1` | 通过自有渠道传递文件                                    |
| `mcli support proxy set`                | 提示后退出码 `1` | `proxy remove` 仍可清除遗留配置                         |
| `mcli support callhome enable`          | 提示后退出码 `1` | `disable` / `status` 照常工作                           |
{.wide .expand}

`mcli support diag`、`perf`、`profile` 和 `inspect` 直接对目标部署运行，无需 SUBNET 账号。`perf client` 将测速数据上传到该部署。`support perf` 的文本模式保存本地 ZIP，`--json` 将结果写到标准输出。自 `mcli 20261207` 起，`support perf` 会保留部分测量并在任一项测速失败时退出 `1`（而 `mcli 20261112` 及更早版本在测速失败后仍可能退出 `0`）。[测速结果与退出码](/zh/reference/minio-mc/mc-support-perf/#results)

`inspect` 不再回退到用内置的 MinIO 公钥加密输出（你的归档始终由你自己解密）；自 20260804 起 `--debug` 输出对 SUBNET 凭证脱敏 —— 如果你分享过旧版本的调试日志，请轮换其中的密钥。`mcli license info` 与 `unregister` 在本地照常工作。

### 4. `play` 演示别名不再预置 {#aliases}

全新配置只预置 `local`、`s3`、`gcs`，不含 `play`。假定演示别名存在的教程与冒烟脚本需要显式添加：`mcli alias set play https://play.min.io <access-key> <secret-key>` 即可恢复旧行为 —— 主动连接任何 S3 端点都不受限制。已有配置文件永远不会被修改。

### 5. 输出文案携带 Silo 身份 {#identity}

`mcli --version` 保留机器可读的首行，新增身份行与双版权行；`--help` 显示 "Silo client"，示例使用 `mysilo`。命令语法分毫未动 —— 只有 grep 上游身份字样（如 "MinIO Client"）的脚本需要调整。

### 6. 面向开发者 {#source}

模块路径保持 `github.com/minio/mc`，现有 import 无需修改即可编译 —— 但 `go install github.com/minio/mc@latest` 安装的是 **已归档的上游版本**，不是本分支。请从源码构建（`git clone https://github.com/pgsty/mc && cd mc && make`）或通过 `replace` 指令引用。贡献无需 CLA，但每个提交必须携带 DCO 签署（`git commit -s`）。上游已归档也意味着继承的缺陷只会在本分支修复 —— 最需要注意的是 [minio/mc#5139](https://github.com/minio/mc/issues/5139)（版本化桶上的 `mirror --remove --watch`）。

## 迁移指南 {#migration}

从官方 `mc` 二进制迁移到 `mcli`：

1. **安装 `mcli`**，任选一条分支渠道（校验方式见 [§1](#naming)）：GitHub Releases 归档包、Pigsty 软件仓库的 `yum install mcli` / `apt install mcli`，或 `docker pull pgsty/mc`。
2. **决定用什么名字调用它** —— 这决定它读取哪份配置：
   - *保留 `mc` 名称（摩擦最小）*：确认系统中已无上游二进制（`command -v mc`）后，以 `mc` 名安装 —— 例如 `ln -s /usr/local/bin/mcli /usr/local/bin/mc`。以 `mc` 调用时它原样读取你现有的 `~/.mc`，无需迁移任何东西。
   - *改用 `mcli` 名称*：用 `cp -a ~/.mc ~/.mcli` 一次性搬运状态，或设置 `MC_CONFIG_DIR=~/.mc`。两个客户端也可以并存，各用各的目录。
3. **清理自动化脚本**：
   - 移除 `mc update` 调用 —— 现在恒定退出码 `1`；
   - 移除 `license register`、`support upload`、`support callhome enable`、`support proxy set` —— 同样是稳定失败；
   - 删除依赖 `support diag`、`perf`、`profile` 或 `inspect` 向 SUBNET 上传报告的步骤。在 `mcli 20261207` 及后续版本中无人值守运行 `support perf` 时，既可使用 `--json`（每项测试输出一条 JSON 记录，失败退出 `1`），也可在输出重定向或 `--quiet` 的文本模式下直接保存 `0600` 本地 ZIP（`mcli 20261112` 的文本模式磁盘测速需要控制终端）。
   - 检查所有解析 `--version` 首行之外内容的逻辑。
4. **复查 `play` 依赖**（见 [§4](#aliases)）。
5. **验证**：`mcli --version`、`mcli alias ls`，然后对你的服务器执行 `mcli ls <alias>` 与 `mcli ping <alias>`。
6. **回退** 始终是平凡操作：配置格式双向一致，保留旧的 `mc` 二进制即可随时切回。
{.steps}

## 参考阅读 {#see-also}

- [Silo 与 MinIO](/zh/compatibility/server/) —— `silo` 服务端与 `minio` 的对比

[20260313]: https://github.com/pgsty/mc/releases/tag/RELEASE.2026-03-13T08-57-32Z
[20260321]: https://github.com/pgsty/mc/releases/tag/RELEASE.2026-03-21T00-00-00Z
[20260417]: https://github.com/pgsty/mc/releases/tag/RELEASE.2026-04-17T00-00-00Z
