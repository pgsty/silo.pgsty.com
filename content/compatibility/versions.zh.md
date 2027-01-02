---
title: "组件版本"
linkTitle: "组件版本"
description: "SILO 20270101 组件版本、内嵌与独立程序的差异、镜像摘要、Helm 7.3.7 和升级指引。"
url: "/zh/compatibility/versions/"
weight: 5
type: docs
page_width: wide
icon: fa-solid fa-code-branch
---

当前版本为 **[SILO 20270101](/zh/release/silo/20270101/)**。[下载页](/zh/download/)提供 Linux 软件包和 Linux、macOS、Windows 归档。正式支持的组合为 SILO Server、Console、mcli 和 silo-pkg。KES 独立部署。上游 MinIO 和 MC 的兼容性按尽力而为原则维护。

## Server 20270101 {#server-20270101}

<span id="published"></span>

服务端包版本为 `20270101000000.0.0`。独立 mcli 和 KES 仍为 `20261226000000.0.0`。五个组件均使用 Go 1.27.5。

| 组件                                       | GitHub Release                                                                                            | 签名标签指向的提交                                                                                                                  |
| ------------------------------------------ | --------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------- |
| [SILO Server](/zh/release/silo/20270101/)  | [`RELEASE.2027-01-01T00-00-00Z`](https://github.com/pgsty/silo/releases/tag/RELEASE.2027-01-01T00-00-00Z) | [`7bb08e92798f5791f46b73438bec43c2e942e445`](https://github.com/pgsty/silo/commit/7bb08e92798f5791f46b73438bec43c2e942e445)         |
| [mcli](/zh/release/mc/20261226/)           | [`RELEASE.2026-12-26T00-00-00Z`](https://github.com/pgsty/mc/releases/tag/RELEASE.2026-12-26T00-00-00Z)   | [`d0f8ffa4ded599b5fd24fd71214b788909e64df6`](https://github.com/pgsty/mc/commit/d0f8ffa4ded599b5fd24fd71214b788909e64df6)           |
| [独立 Console](/zh/release/console/2.8.8/) | [`v2.8.8`](https://github.com/pgsty/silo-console/releases/tag/v2.8.8)                                     | [`f8b2b297e2cb193062a037c371ff9f21d9d602a8`](https://github.com/pgsty/silo-console/commit/f8b2b297e2cb193062a037c371ff9f21d9d602a8) |
| [KES](/zh/release/kes/20261226/)           | [`RELEASE.2026-12-26T00-00-00Z`](https://github.com/pgsty/kes/releases/tag/RELEASE.2026-12-26T00-00-00Z)  | [`cd8a37a3d54bfb0033c76a1cf7c7af7789ff2d3d`](https://github.com/pgsty/kes/commit/cd8a37a3d54bfb0033c76a1cf7c7af7789ff2d3d)          |
| [silo-pkg](/zh/release/pkg/3.17.6/)        | [`v3.17.6`](https://github.com/pgsty/silo-pkg/releases/tag/v3.17.6)                                       | [`ee7ff87f1f34d4d9d07b2735caf4907c19711900`](https://github.com/pgsty/silo-pkg/commit/ee7ff87f1f34d4d9d07b2735caf4907c19711900)     |
{.wide .expand}

**内嵌与独立版本有差异。** Server 内嵌 [Console 2.8.7](https://github.com/pgsty/silo-console/tree/v2.8.7)、mc 20261216 和 silo-pkg v3.17.6。标准镜像随附 mcli 20261216，distroless 镜像直接运行 Server。独立 Console 2.8.8 使用的 mc `d0f8ffa4ded5` 与 mcli 20261226 源码一致。

用 `go version -m` 核对 Server 中的模块版本。

```text
github.com/pgsty/silo-console v0.0.0-20261225165934-2ed884b48846
github.com/pgsty/mc v0.0.0-20261215195441-7b509c194670
github.com/pgsty/silo-pkg/v3 v3.17.6
github.com/minio/minio-go/v7 v7.4.2-0.20261224194505-a625da073cc5
```

**升级前**先读[服务端清单](/zh/release/silo/20270101/#upgrade)。跨站点按版本精确清理删除标记的部署请暂缓，[逐站核对](/zh/release/silo/20270101/#replication)，为 Webhook 持久队列预留容量，并保留 KES 后端和旧安装包。暂停受影响的批量过期与密钥轮换任务，按原始 YAML 复核已保存的筛选条件，[重建缺失条件的任务](/zh/release/silo/20270101/#batch)后再恢复执行。

### 容器镜像 {#images-20270101}

所有镜像均支持 Linux amd64 和 arm64。两种服务端镜像已于 2027 年 1 月 2 日核对固定标签和浮动标签，其余组件沿用各自发布时的摘要。需要可复现部署时请固定索引摘要。

| Docker Hub                                                               | 版本标签                                  | 浮动标签     | 索引摘要                                                                  |
| ------------------------------------------------------------------------ | ----------------------------------------- | ------------ | ------------------------------------------------------------------------- |
| [`pgsty/kes`](https://hub.docker.com/r/pgsty/kes/tags)                   | `RELEASE.2026-12-26T00-00-00Z`            | `latest`     | `sha256:070324a15e00b454061f9e3c845614ba88e94d8e1e6a9b267f9bf57a01608797` |
| [`pgsty/mc`](https://hub.docker.com/r/pgsty/mc/tags)                     | `RELEASE.2026-12-26T00-00-00Z`            | `latest`     | `sha256:20164e69395ae07edfb81e9a5160cda33e36e86cdfabba6f11b7c3b8e5b5c8af` |
| [`pgsty/silo-console`](https://hub.docker.com/r/pgsty/silo-console/tags) | `v2.8.8`                                  | `latest`     | `sha256:5c54b5074489138d01d9d28e425caf0f7253ea04dfecaf9dce1fff4a9fb9a128` |
| [`pgsty/silo`](https://hub.docker.com/r/pgsty/silo/tags)                 | `RELEASE.2027-01-01T00-00-00Z`            | `latest`     | `sha256:8e9482e9d4f6164cfeff8c6a7d4cc220445ffd22c33befdd5f9f7688d356b0dd` |
| [`pgsty/silo`](https://hub.docker.com/r/pgsty/silo/tags)                 | `RELEASE.2027-01-01T00-00-00Z-distroless` | `distroless` | `sha256:e480a3b7bdbf3dff4a105016bb584dfe654c425cef6d431f323cb1b3f872e75c` |
{.wide .expand}

### Helm Chart 7.3.7 {#helm-737}

从 `oci://ghcr.io/pgsty/charts/silo` 使用 `--version 7.3.7` 拉取。Server 固定为 20270101，`mcImage` 保留 20261216。分布式集群按 [OnDelete 整组切换步骤](/zh/operations/deployments/k8s-upgrade-minio-tenant-on-kubernetes/#cutover-20270101)升级与回退。

[`chart-7.3.7`](https://github.com/pgsty/silo/tree/chart-7.3.7/helm/silo) · OCI `sha256:f5142a66fae82f58281630a0c388c16c84dc8b9d49a5eaeb2c6f1eb5174f0c2c`

`silo-7.3.7.tgz` SHA-256 `230a73e97b09bef30e3e157f942d4672e7b4c8c0e9557a5a4669ff6e597be3ed`

## Server 20261226 {#server-20261226}

Server、mcli 与 KES 的软件包版本为 `20261226000000.0.0`。五个组件均使用 Go 1.27.5。

| 组件                                       | GitHub Release                                                                                            | 签名标签指向的提交                                                                                                                  |
| ------------------------------------------ | --------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------- |
| [SILO Server](/zh/release/silo/20261226/)  | [`RELEASE.2026-12-26T00-00-00Z`](https://github.com/pgsty/silo/releases/tag/RELEASE.2026-12-26T00-00-00Z) | [`a5b4d63c3efe730caec33d0293b0bcc2d9197385`](https://github.com/pgsty/silo/commit/a5b4d63c3efe730caec33d0293b0bcc2d9197385)         |
| [mcli](/zh/release/mc/20261226/)           | [`RELEASE.2026-12-26T00-00-00Z`](https://github.com/pgsty/mc/releases/tag/RELEASE.2026-12-26T00-00-00Z)   | [`d0f8ffa4ded599b5fd24fd71214b788909e64df6`](https://github.com/pgsty/mc/commit/d0f8ffa4ded599b5fd24fd71214b788909e64df6)           |
| [独立 Console](/zh/release/console/2.8.8/) | [`v2.8.8`](https://github.com/pgsty/silo-console/releases/tag/v2.8.8)                                     | [`f8b2b297e2cb193062a037c371ff9f21d9d602a8`](https://github.com/pgsty/silo-console/commit/f8b2b297e2cb193062a037c371ff9f21d9d602a8) |
| [KES](/zh/release/kes/20261226/)           | [`RELEASE.2026-12-26T00-00-00Z`](https://github.com/pgsty/kes/releases/tag/RELEASE.2026-12-26T00-00-00Z)  | [`cd8a37a3d54bfb0033c76a1cf7c7af7789ff2d3d`](https://github.com/pgsty/kes/commit/cd8a37a3d54bfb0033c76a1cf7c7af7789ff2d3d)          |
| [silo-pkg](/zh/release/pkg/3.17.6/)        | [`v3.17.6`](https://github.com/pgsty/silo-pkg/releases/tag/v3.17.6)                                       | [`ee7ff87f1f34d4d9d07b2735caf4907c19711900`](https://github.com/pgsty/silo-pkg/commit/ee7ff87f1f34d4d9d07b2735caf4907c19711900)     |
{.wide .expand}

**内嵌与独立版本有差异。** Server 内嵌 [Console 2.8.7](https://github.com/pgsty/silo-console/tree/v2.8.7)、mc 20261216 和 silo-pkg v3.17.6。标准镜像随附 mcli 20261216，distroless 镜像直接运行 Server。独立 Console 2.8.8 使用的 mc `d0f8ffa4ded5` 与 mcli 20261226 源码一致。

用 `go version -m` 核对 Server 中的模块版本。

```text
github.com/pgsty/silo-console v0.0.0-20261225165934-2ed884b48846
github.com/pgsty/mc v0.0.0-20261215195441-7b509c194670
github.com/pgsty/silo-pkg/v3 v3.17.6
github.com/minio/minio-go/v7 v7.4.2-0.20261224194505-a625da073cc5
```

**升级前**先读[服务端清单](/zh/release/silo/20261226/#upgrade)。跨站点按版本精确清理删除标记的部署请暂缓，[逐站核对](/zh/release/silo/20261226/#replication)，为 Webhook 持久队列预留容量，并保留 KES 后端和旧安装包。

### 容器镜像 {#images-20261226}

所有镜像均支持 Linux amd64 和 arm64。表中浮动标签在发布时已核对。固定部署时请使用索引摘要。

| Docker Hub                                                               | 版本标签                                  | 浮动标签     | 索引摘要                                                                  |
| ------------------------------------------------------------------------ | ----------------------------------------- | ------------ | ------------------------------------------------------------------------- |
| [`pgsty/kes`](https://hub.docker.com/r/pgsty/kes/tags)                   | `RELEASE.2026-12-26T00-00-00Z`            | `latest`     | `sha256:070324a15e00b454061f9e3c845614ba88e94d8e1e6a9b267f9bf57a01608797` |
| [`pgsty/mc`](https://hub.docker.com/r/pgsty/mc/tags)                     | `RELEASE.2026-12-26T00-00-00Z`            | `latest`     | `sha256:20164e69395ae07edfb81e9a5160cda33e36e86cdfabba6f11b7c3b8e5b5c8af` |
| [`pgsty/silo-console`](https://hub.docker.com/r/pgsty/silo-console/tags) | `v2.8.8`                                  | `latest`     | `sha256:5c54b5074489138d01d9d28e425caf0f7253ea04dfecaf9dce1fff4a9fb9a128` |
| [`pgsty/silo`](https://hub.docker.com/r/pgsty/silo/tags)                 | `RELEASE.2026-12-26T00-00-00Z`            | `latest`     | `sha256:4689ceceda2aa0fd266c3c25036442a5c3af47abff78598a29c6df567c0942b8` |
| [`pgsty/silo`](https://hub.docker.com/r/pgsty/silo/tags)                 | `RELEASE.2026-12-26T00-00-00Z-distroless` | `distroless` | `sha256:f776d5f69aa1aac18668845bbf4c507f4b421c0cfcd9ccbe614d182a5e33ac4a` |
{.wide .expand}

### Helm Chart 7.3.6 {#helm-736}

从 `oci://ghcr.io/pgsty/charts/silo` 使用 `--version 7.3.6` 拉取。Server 固定为 20261226，`mcImage` 保留 20261216。分布式集群按 [OnDelete 整组切换步骤](/zh/operations/deployments/k8s-upgrade-minio-tenant-on-kubernetes/#cutover-20261226)升级与回退。

签名标签 `chart-7.3.6` 的源码和 OCI 包里，README 仍列出 7.3.5 的命令。使用 7.3.6 时，请按[安装指南](/zh/operations/deployments/k8s-deploy-minio-tenant-helm-on-kubernetes/#silo-chart)和[整组升级步骤](/zh/operations/deployments/k8s-upgrade-minio-tenant-on-kubernetes/#cutover-20261226)操作，核对渲染结果中的 Server 20261226 与建桶镜像 20261216。

[`chart-7.3.6`](https://github.com/pgsty/silo/tree/chart-7.3.6/helm/silo) · OCI `sha256:5cac56bbd8d6e518dec21e88d0bee76241147103f381b41d46f48eeda86b33f6`

`silo-7.3.6.tgz` SHA-256 `6a31c051db67bb61f644d7c9c851ac7881dc2fd9ebe5c96aac079a6d98172cb2`

## Server 20261216 {#server-20261216}

Server、mcli 和 KES 的软件包版本均为 `20261216000000.0.0`。表中组件名称指向各自的升级说明，版本号指向对应的 GitHub Release。

| 组件                                      | 正式版本                                                                                                  | 源码提交                                                                                                                            |
| ----------------------------------------- | --------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------- |
| [SILO Server](/zh/release/silo/20261216/) | [`RELEASE.2026-12-16T00-00-00Z`](https://github.com/pgsty/silo/releases/tag/RELEASE.2026-12-16T00-00-00Z) | [`863e1f307ed264f79dbb4a54f49e31d99c9c9e2e`](https://github.com/pgsty/silo/commit/863e1f307ed264f79dbb4a54f49e31d99c9c9e2e)         |
| [Console](/zh/release/console/2.8.5/)     | [`v2.8.5`](https://github.com/pgsty/silo-console/releases/tag/v2.8.5)                                     | [`3d4dd70b50a6d21316ca5df0c6a3026c05826071`](https://github.com/pgsty/silo-console/commit/3d4dd70b50a6d21316ca5df0c6a3026c05826071) |
| [mcli](/zh/release/mc/20261216/)          | [`RELEASE.2026-12-16T00-00-00Z`](https://github.com/pgsty/mc/releases/tag/RELEASE.2026-12-16T00-00-00Z)   | [`7b509c194670952f3635c6a5985f3d2368388a0b`](https://github.com/pgsty/mc/commit/7b509c194670952f3635c6a5985f3d2368388a0b)           |
| [silo-pkg](/zh/release/pkg/3.17.5/)       | [`v3.17.5`](https://github.com/pgsty/silo-pkg/releases/tag/v3.17.5)                                       | [`9f986555c937113bfa7a7f08af8b09a6ae064dab`](https://github.com/pgsty/silo-pkg/commit/9f986555c937113bfa7a7f08af8b09a6ae064dab)     |
| [KES](/zh/release/kes/20261216/)          | [`RELEASE.2026-12-16T00-00-00Z`](https://github.com/pgsty/kes/releases/tag/RELEASE.2026-12-16T00-00-00Z)  | [`06faf065b5a9a718d1f19a73a9b77d8adc32bfdc`](https://github.com/pgsty/kes/commit/06faf065b5a9a718d1f19a73a9b77d8adc32bfdc)          |
{.wide .expand}

标准服务端镜像内置 Console `v2.8.5` 和同版 mcli。独立部署的控制台、定时任务及 KES 需要单独升级。

**切换顺序。** 先检查[过期规则、未完成上传与配额](/zh/release/silo/20261216/#before-upgrade)。暂停镜像任务，安排每个集群在同一维护窗口内统一切换，再[从头盘点两端](/zh/release/mc/20261216/#upgrade)。检查[用量扫描的完成时间](/zh/release/console/2.8.5/#usage)，使用 KES 时还需验证[新加密写入](/zh/release/kes/20261216/#upgrade)。

**Go 模块。** 五个仓库的源码均选用 Go `1.27.5`。可用服务端 `go.mod` 或 `go version -m` 输出核对以下依赖版本。

```text
github.com/pgsty/silo-console v0.0.0-20261215200819-3d4dd70b50a6
github.com/pgsty/mc v0.0.0-20261215195441-7b509c194670
github.com/pgsty/silo-pkg/v3 v3.17.5
github.com/minio/minio-go/v7 v7.4.2-0.20261201125331-e5ff8843d678
```

### 容器镜像 {#images-20261216}

以下镜像均支持 `linux/amd64` 和 `linux/arm64`。滚动标签记录发布时的指向，后续会变动。生产部署可按表中的版本标签或多架构摘要固定镜像。

| Docker Hub 镜像                                                          | 版本标签                                  | 滚动标签     | 多架构索引摘要                                                            |
| ------------------------------------------------------------------------ | ----------------------------------------- | ------------ | ------------------------------------------------------------------------- |
| [`pgsty/silo`](https://hub.docker.com/r/pgsty/silo/tags)                 | `RELEASE.2026-12-16T00-00-00Z`            | `latest`     | `sha256:e4c99e238f95c277084ff4ea3d1767cda5cd53739d1405d86f5bb6cfa5022d8f` |
| [`pgsty/silo`](https://hub.docker.com/r/pgsty/silo/tags)                 | `RELEASE.2026-12-16T00-00-00Z-distroless` | `distroless` | `sha256:48f08ae4e9e666cd609b71261c87d339b7f7b05ca9678296f5e19f954cc03cbb` |
| [`pgsty/mc`](https://hub.docker.com/r/pgsty/mc/tags)                     | `RELEASE.2026-12-16T00-00-00Z`            | `latest`     | `sha256:6dbd022bd3c11bad8242646240b8fcd28f6facc1121b3616f6d0a49771f05080` |
| [`pgsty/silo-console`](https://hub.docker.com/r/pgsty/silo-console/tags) | `v2.8.5`                                  | `latest`     | `sha256:577dbd70ea0c42a52870e0f7477a9dedd14d626b5e38e6b4f03047e3e97bd9ca` |
| [`pgsty/kes`](https://hub.docker.com/r/pgsty/kes/tags)                   | `RELEASE.2026-12-16T00-00-00Z`            | `latest`     | `sha256:bfa16885a0555fe480854eef9432fb9c2e10cb7ade902ed326015d6d01e1baea` |
{.wide .expand}

### Helm Chart 7.3.5 {#helm-735}

从 `oci://ghcr.io/pgsty/charts/silo` 安装 [Chart 7.3.5](https://github.com/pgsty/silo/tree/chart-7.3.5/helm/silo)。`appVersion`、`image.tag` 和 `mcImage.tag` 均为 `RELEASE.2026-12-16T00-00-00Z`。复用旧配置时需要显式更新两处镜像标签，详见[安装与升级](/zh/release/silo/20261216/#helm)。

Chart 的 OCI 清单摘要为 `sha256:c05baae872cc9796ae2a6c812261f214aeb0172b97cff1fd304e1d8719d34012`。

通过 Helm 拉取的 `silo-7.3.5.tgz` 文件的 SHA-256 为 `3af766b27087d852e58a48a7829a2222a75a91602dfbe856eab7e8029afa5bef`。本地文件用这个值校验，`helm pull` 的输出则与上面的清单摘要对照。[GitHub 源码归档](/zh/operations/deployments/k8s-deploy-minio-tenant-helm-on-kubernetes/#silo-chart)的目录结构与校验值均不同。

## Server 20261207 {#server-20261207}

2026 年 12 月 7 日发布的组合为 **[SILO Server 20261207](/zh/release/silo/20261207/)**（`RELEASE.2026-12-07T07-00-00Z`，包版本 `20261207070000.0.0`），配套 **[Console 2.8.2](/zh/release/console/2.8.2/)**、**[mcli 20261207](/zh/release/mc/20261207/)**（`20261207070000.0.0`）、**[silo-pkg 3.17.3](/zh/release/pkg/3.17.3/)**、Helm Chart **`7.3.0`** 与可选 **[KES 20261207](/zh/release/kes/20261207/)**（`20261207070000.0.0`）。正式支持维护的 PGSTY 组件组合，对原厂 MinIO/MC 尽最大努力兼容。

| 组件               | 正式版本 / Go 模块                                                                                                         | 说明 / 源码                                                                 |
| ------------------ | -------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------- |
| Server             | [`RELEASE.2026-12-07T07-00-00Z`](/zh/release/silo/20261207/)（包版本 `20261207070000.0.0`，发布于 `2026-12-07T03:15:28Z`） | `ce33110a0f5b7a16a162846ade0e1b07117266c8`                                  |
| 内嵌与独立 Console | [`v2.8.2`](/zh/release/console/2.8.2/)（`v0.0.0-20261207000234-2e9e7c17f5ef`）                                             | `2e9e7c17f5efe584b9119f51d498b7284eaa2f5e`                                  |
| mcli / MC 模块     | [`RELEASE.2026-12-07T07-00-00Z`](/zh/release/mc/20261207/)（包版本 `20261207070000.0.0`）                                  | `3713ca1e713edd143c588bc6d97167fe07b00e99`                                  |
| 公共包             | [`github.com/pgsty/silo-pkg/v3 v3.17.3`](/zh/release/pkg/3.17.3/)                                                          | `69d06355f82ba891824278f25721edfa9e29d69f`                                  |
| 上游 S3 SDK        | `github.com/minio/minio-go/v7 v7.4.2-0.20261201125331-e5ff8843d678`                                                        | `e5ff8843d678`（已核验上游提交）                                            |
| 可选 KES           | [`RELEASE.2026-12-07T07-00-00Z`](/zh/release/kes/20261207/)（包版本 `20261207070000.0.0`）                                 | `227f3239e0d13592ab7cced8f31c8e455e38aaf9`                                  |
| Helm chart         | `helm/silo 7.3.0`                                                                                                          | 可选 Kubernetes 探针（`#372`），`appVersion` `RELEASE.2026-12-07T07-00-00Z` |
| Go / 平台归档      | **Go 1.27.4**                                                                                                              | Windows ZIP；Linux/macOS tar.gz（Console Windows 仅含 amd64）               |
{.wide .expand}

| Docker Hub 镜像                      | 已发布标签                                | 多架构清单摘要（Digest）                                                  |
| ------------------------------------ | ----------------------------------------- | ------------------------------------------------------------------------- |
| `docker.io/pgsty/silo`               | `RELEASE.2026-12-07T07-00-00Z`            | `sha256:03a0c8c46c8d171499b7a7765aaea4e868b1efa6c2706b792f863ceffcf3a293` |
| `docker.io/pgsty/silo`（distroless） | `RELEASE.2026-12-07T07-00-00Z-distroless` | `sha256:f9785ef1b41589d4fb2363e4d2a1923c4349006b1cdcc842365374d64fdbfb3a` |
| `docker.io/pgsty/silo-console`       | `v2.8.2`                                  | `sha256:5b7bd823e4997e6a4f030f80937b98ee73564858b502ffc45cdbf7271e2df411` |
| `docker.io/pgsty/mc`                 | `RELEASE.2026-12-07T07-00-00Z`            | `sha256:a06865b0188e26e91e710f38ade6025c71de209a90035607822f1518f949e6b9` |
| `docker.io/pgsty/kes`                | `RELEASE.2026-12-07T07-00-00Z`            | `sha256:5aed8e915f13888637f3a558f6c218cc2cddbbe700f08520df2f3c5d0833c44e` |
{.wide .expand}

## Server 20261112 {#server-20261112}

| 组件               | 版本 / Go 模块                                                                                      | 固定源码                                                      |
| ------------------ | --------------------------------------------------------------------------------------------------- | ------------------------------------------------------------- |
| Server             | `RELEASE.2026-11-12T00-00-00Z`（包版本 `20261112000000.0.0`，发布于 `2026-11-12T05:17:26Z`）        | `44e848fedf8cec3d8c0da4b1aa8422390a2b7a8b`                    |
| 内嵌与独立 Console | `v2.7.2`（`v0.0.0-20261112031746-0e7953ff59c4`）                                                    | `0e7953ff59c4a1eb77c7d203b265e6783ff18d01`                    |
| mcli / MC 模块     | `RELEASE.2026-11-12T00-00-00Z`（`v0.0.0-20261111180825-a37a9f054fba`，包版本 `20261112000000.0.0`） | `a37a9f054fba828a0bbbceb4e9ff247ccf09c28d`                    |
| 公共包             | `github.com/pgsty/silo-pkg/v3 v3.16.1`                                                              | `433f7eefa714a30b72ca70c4dffcd5faca25804f`                    |
| 上游 S3 SDK        | `github.com/minio/minio-go/v7 v7.4.2-0.20261025165926-320af050c445`                                 | `320af050c445`（已核验上游提交）                              |
| 可选 KES           | `RELEASE.2026-10-26T00-00-00Z`（包版本 `20261026000000.0.0`）                                       | `e9b4f1acebc11d61b42f876da8df48f548750cc9`                    |
| Helm chart         | `helm/silo 7.0.5`                                                                                   | `44e848fedf8cec3d8c0da4b1aa8422390a2b7a8b`                    |
| Go / 平台归档      | **Go 1.27.4**                                                                                       | Windows ZIP；Linux/macOS tar.gz（Console Windows 仅含 amd64） |
{.wide .expand}

| Docker Hub 镜像                      | 20261112 历史标签                                                                               | 多架构清单摘要（Digest）                                                  |
| ------------------------------------ | ----------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------- |
| `docker.io/pgsty/silo`               | `RELEASE.2026-11-12T00-00-00Z`                                                                  | `sha256:c20d112390b9a9ce8c11b8af95ad35bcaa62f4759663c09c936cd8d2b511f329` |
| `docker.io/pgsty/silo`（distroless） | `RELEASE.2026-11-12T00-00-00Z-distroless`                                                       | `sha256:a72e17773bdeb151999f9bf9d3bd842fb03850a577b730ab8c63343bb1f468fd` |
| `docker.io/pgsty/silo-console`       | `v2.7.2`（`v2.7.1`：`sha256:2afef06f8505eadb24d657acd0f68c78bce8b148b1d9b74981454560fa3b055f`） | `sha256:41ea21e782475e230fc19f59da6c96373387da2974c3cffea0bd4eebf604cb47` |
| `docker.io/pgsty/mc`                 | `RELEASE.2026-11-12T00-00-00Z`                                                                  | `sha256:b532278b7a3747dbab6fe45eebb40a653efa704e6758e24e9d9ec54fc96c1800` |
| `docker.io/pgsty/kes`                | `RELEASE.2026-10-26T00-00-00Z`                                                                  | `sha256:ea36fcdd260c606eb89e693b0949aea73b149359605273a98fcf13c8433049cd` |
{.wide .expand}

KES 不内嵌于 Server，独立维护版本节奏。[20261112 发布与升级说明](/zh/release/silo/20261112/)与 [Server 20261112 升级检查](/zh/compatibility/server/#maintenance-20261112)记录 `.minio.sys` 仲裁校验、多存储池切换写排空、多站点服务账号编辑冻结、严格策略 JSON 解析与逐节点 S3 就绪检查；从 `20261026` 及更早版本升级时，[20261109 升级边界](/zh/release/silo/20261109/#upgrade)继续适用。

## Server 20261109 {#server-20261109}

| 组件               | 版本 / Go 模块                                                                                      | 固定源码                                                      |
| ------------------ | --------------------------------------------------------------------------------------------------- | ------------------------------------------------------------- |
| Server             | `RELEASE.2026-11-09T00-00-00Z`（包版本 `20261109000000.0.0`，发布于 `2026-11-09T17:01:27Z`）        | `d998292387ccf1d2907749e0fb1575ef5fb93fda`                    |
| 内嵌与独立 Console | `v2.7.0`（`v0.0.0-20261109114619-4e91ae506e70`）                                                    | `4e91ae506e706ccdecb512b1d8b5ab4d9871d505`                    |
| mcli / MC 模块     | `RELEASE.2026-11-09T00-00-00Z`（`v0.0.0-20261109021353-e1d4cc5abfe0`，包版本 `20261109000000.0.0`） | `e1d4cc5abfe00b674eb36347399e7398990be467`                    |
| 公共包             | `github.com/pgsty/silo-pkg/v3 v3.16.0`                                                              | `b7aeea85e84e8888d6ab424c7123a1297711bc3f`                    |
| 上游 S3 SDK        | `github.com/minio/minio-go/v7 v7.4.2-0.20261025165926-320af050c445`                                 | `320af050c445`（已核验上游提交）                              |
| 可选 KES           | `RELEASE.2026-10-26T00-00-00Z`（包版本 `20261026000000.0.0`）                                       | `e9b4f1acebc11d61b42f876da8df48f548750cc9`                    |
| Helm chart         | `helm/silo 7.0.4`                                                                                   | `d998292387ccf1d2907749e0fb1575ef5fb93fda`                    |
| Go / 平台归档      | **Go 1.27.3**                                                                                       | Windows ZIP；Linux/macOS tar.gz（Console Windows 仅含 amd64） |
{.wide .expand}

20261109 历史 Docker Hub 摘要：`pgsty/silo:RELEASE.2026-11-09T00-00-00Z`（`sha256:08ce1505b5eacefbad1ca07159b242b9ce045a11c2817e3bc257b25f77bbc02d`）、`pgsty/silo:RELEASE.2026-11-09T00-00-00Z-distroless`（`sha256:fdf726815e38c2d1cb06c640e237daa83b3914e58099aecd073fef9d8e42cb00`）、`pgsty/silo-console:v2.7.0`（`sha256:85aeb3ce802eb4aaae33503bcb665dc72c7544db037b5cda5ffae73b26719892`）与 `pgsty/mc:RELEASE.2026-11-09T00-00-00Z`（`sha256:82b1c51de77aa7687d4d2c1a2b388dc7752528a64377c48a3e1271dcac39dbcf`）。见 [20261109 发布说明](/zh/release/silo/20261109/)与 [Server 20261109 升级检查](/zh/compatibility/server/#maintenance-20261109)。

## 独立 Console {#console}

[Console v2.8.5](/zh/release/console/2.8.5/)（`3d4dd70b50a6`）已独立发布，并内嵌在 [Server 20261216](/zh/release/silo/20261216/) 中。独立服务和用量统计进程需要分别更新。切换后检查[扫描完成时间](/zh/release/console/2.8.5/#usage)和 [LDAP 登录流程](/zh/release/console/2.8.5/#ldap)。

<span id="console-2-7-2"></span><span id="console-2-6-0"></span>

[SILO Server 20261207](/zh/release/silo/20261207/) 选用的 Console 为 [2.8.2](/zh/release/console/2.8.2/)（`2e9e7c17f5ef`），
同时独立交付并内嵌于服务端二进制。
该版本在自定义存储桶策略写入时启用严格校验（`BucketPolicy.ValidateStrict`）、在入站 HTTPS 监听器启用 Go 默认 TLS 密钥交换组（`#104`）、按可用容器宽度自适应 **Buckets** 表格列宽并对齐滚动条槽位（`#98`）、在开启瞬间按 `Escape` 关闭时保留弹窗实例、仅提交实际修改的受支持 API 配置项（`#92`、`#94`）、修复 Windows 深层路径下载与重命名下载（`#91`、`#94`）、约束对象详情页超长文件名（`#96`、`SILO #367`）、对齐窄屏 LDAP／OpenID 环境变量提示（`#93`、`#94`），并基于 Go 1.27.4 升级 DOMPurify（`3.5.1`）、React Router（`7.18.7`）、[silo-pkg v3.17.3](/zh/release/pkg/3.17.3/)、[mcli 20261207](/zh/release/mc/20261207/)（`3713ca1e713e`）与上游 `minio-go`（`e5ff8843d678`）。

此前的 [2.7.2](/zh/release/console/2.7.2/)（`0e7953ff59c4a1eb77c7d203b265e6783ff18d01`，内嵌于 [SILO Server 20261112](/zh/release/silo/20261112/)）与 [2.7.1](/zh/release/console/2.7.1/)（`3825ebc44451fdc8eefda3d4ec523a79dfecb236`）保留服务账号策略继承、拦截空内联策略变体、保留 `--host 0.0.0.0` HTTP→HTTPS 重定向主机名并启用严格策略 JSON 校验；[2.7.0](/zh/release/console/2.7.0/)（`4e91ae506e706ccdecb512b1d8b5ab4d9871d505`，内嵌于 Server 20261109）加入十种界面语言与用量 worker TLS 修复；[2.6.0](/zh/release/console/2.6.0/)（`f8ab146695fd1df74e4b84128a286d552921bf00`）加入用量扫描；Server 20261026 保留 Console 2.5.1。

## mcli 20261207 {#mcli-20261207}

<span id="mcli-20261112"></span><span id="mcli-20261109"></span>

[mcli 20261207](/zh/release/mc/20261207/) 使用标签 `RELEASE.2026-12-07T07-00-00Z`（`3713ca1e713e`），包版本为 `20261207070000.0.0`，基于 Go 1.27.4、[silo-pkg v3.17.3](/zh/release/pkg/3.17.3/) 与上游 `minio-go` `v7.4.2-0.20261201125331-e5ff8843d678` 构建，交付 `ls --sort=size`、带全目标预检与 `./<alias>` 本地路径保护的非递归普通 `rb`、保留 WORM 错误详情的递归 `rm`、先完成全量对比再执行的 `mirror --remove`、S3 原始对象键保留、`watch` 排除屏障、跨文件系统暂存下载、TLS／代理校验加固、可靠的 `support perf` 结果及脚本化 `--json` 输出。Server 20261207 与 Console 2.8.2 均采用 mcli 20261207；历史 Server 20261112 保留 [mcli 20261112](/zh/release/mc/20261112/)（`a37a9f054fba828a0bbbceb4e9ff247ccf09c28d`），Server 20261109 保留 [mcli 20261109](/zh/release/mc/20261109/)（`e1d4cc5abfe00b674eb36347399e7398990be467`），更早二进制保留各自原有的内嵌客户端构建。

## 共享包 v3.17.3 {#pkg-3-17-3}

<span id="pkg-3-17-2"></span><span id="pkg-3-17-1"></span><span id="pkg-3-17-0"></span><span id="pkg-3-16-1"></span><span id="pkg-3-16-0"></span>

[silo-pkg v3.17.3](/zh/release/pkg/3.17.3/)（`69d06355f82ba891824278f25721edfa9e29d69f`）对 KMS 管理动作强制执行字面密钥资源鉴权（`44aa961`），在 IAM 与桶策略写入时拒绝有歧义的无前缀星号资源（`*-prod`、`***`）并对存量策略保守求值，在 `admin:*` 与 `NotAction` 语句中保持 S3、S3 Tables 与 KMS 资源命名空间隔离，新增 `BucketPolicy.ValidateStrict`，完善 IAM 桶级资源匹配（`#17`），并统一 SSE-KMS 条件密钥名比对（`#16`）。

历史 Server 20261112、Console 2.7.2 与 mcli 20261112 保留 [silo-pkg v3.16.1](/zh/release/pkg/3.16.1/)（`433f7eefa714a30b72ca70c4dffcd5faca25804f`）；历史 Server 20261109 保留 [silo-pkg v3.16.0](/zh/release/pkg/3.16.0/)（`b7aeea85e84e8888d6ab424c7123a1297711bc3f`）。外部 Go 调用方需选择 `v3.17.3` 并重新构建。

## 20261026 正式组件 {#server-20261026}

<span id="server-20261025"></span>

| 组件               | 正式版本                               | 固定源码 / 模块                            |
| ------------------ | -------------------------------------- | ------------------------------------------ |
| Server             | `RELEASE.2026-10-26T00-00-00Z`         | `c3ad836aed0d8a7d23c2e44a5eaa3009d08525e3` |
| 内嵌与独立 Console | `v2.5.1`                               | `v0.0.0-20261026153924-fff1618d9abb`       |
| mcli / MC 模块     | `RELEASE.2026-10-26T00-00-00Z`         | `v0.0.0-20261026120214-0ceb298cdcd0`       |
| 公共包             | `github.com/pgsty/silo-pkg/v3 v3.15.2` | `0416eb1f450536ca2cc3592c2c2a06a3df88d4e0` |
| 上游 S3 SDK        | `github.com/minio/minio-go/v7`         | `v7.4.2-0.20261025165926-320af050c445`     |
| 可选 KES           | `RELEASE.2026-10-26T00-00-00Z`         | `e9b4f1acebc11d61b42f876da8df48f548750cc9` |
| Go / 平台归档      | **Go 1.27.3**                          | Windows ZIP；Linux/macOS tar.gz            |
{.wide .expand}

20261026 的 Server、mcli 与 KES 制品使用软件包版本号 `20261026000000.0.0`。单独升级独立部署的 Console 不会替换旧版 Server 内嵌的控制台或服务端逻辑；内置策略 Reset、实时存储桶清单、生命周期过期与复制修复均需配合 Server 20261026 生效。

[三合一发布日志](/zh/release/silo/20261026/) · [Console 2.5](/zh/release/console/2.5.1/) · [pkg 3.15](/zh/release/pkg/3.15.2/) · [升级检查](/zh/compatibility/server/#maintenance-20261026) · [下载](/zh/download/)

可下载版本和对应镜像见[下载页](/zh/download/)。

## Server 20261018 正式发布 {#october-release}

目标标签为 `RELEASE.2026-10-18T00-00-00Z`，包版本为 `20261018000000.0.0`，选定源码为 [`0cd388c66`](https://github.com/pgsty/silo/commit/0cd388c666f8211f552604ae73448a066e9c25ce)。GitHub Release 已**正式发布**，匿名下载与 Docker Hub 镜像于 2026-10-19 完成核验。完整功能、安全、兼容性与剩余限制见 [20261018 发布说明](/zh/release/silo/20261018/)。

[20261015](/zh/release/silo/20261015/) 保留为历史未发布草稿，由 [20261018 正式版](/zh/release/silo/20261018/#delivery)取代并交付 10 月的 Object Lock、IAM 与 LIST 修复（Server 20260916 不含这些修复）。

## 10 月组件依赖图 {#october-components}

| 组件                   | Server 20261018 选用版本                       |
| ---------------------- | ---------------------------------------------- |
| 嵌入式 Console         | v2.4.2，`v0.0.0-20261017112417-ef2dd2c41d21`   |
| MC 模块／镜像内置 mcli | 20261018，`v0.0.0-20261017101407-fa3b8bf72458` |
| Server 共享包          | `github.com/pgsty/silo-pkg/v3 v3.14.3`         |
| 上游 S3 SDK            | `github.com/minio/minio-go/v7 v7.4.1`          |
| 构建工具链             | Go 1.27.2；Console 前端使用 Node 24.22.0 LTS   |
{.wide .expand}

历史版本 Console v2.4.2 与 mcli 20261018 声明 pkg v3.14.2；Server 的模块图选用 v3.14.3。v3.14.2 的[依赖更新](/zh/release/pkg/3.14.2/)与 v3.14.3 的 [admin action 分类优化](/zh/release/pkg/3.14.3/)保持 API、策略格式和授权语义。Server 必须显式选择 Console 与 MC 的 replacement，Go 不会继承依赖的替换配置。正式支持 PGSTY 四组件组合，对原厂 MinIO/MC 兼容尽最大努力。

## 9 月 16 日依赖图 {#source}

[Console v2.4.1](/zh/release/console/2.4.1/) 选择以下已发布的 pkg 与 MC 源码，
各模块身份已通过公共 Go proxy 与校验和数据库验证。

- **Console：** `v0.0.0-20260916075814-1360e26d976d` →
  [`1360e26d976d`](https://github.com/pgsty/silo-console/commit/1360e26d976d82eda395b0b2e449df8c9d49f39c)，标签 `v2.4.1`。
- **pkg：** `v3.14.1` → `fa657ef431ae22e720df37e5144cf00f67102945`。
- **MC：** `v0.0.0-20260916070421-e952aa78f10a` →
  [`e952aa78f10a`](https://github.com/pgsty/mc/commit/e952aa78f10a2b77dd525a2b7e3143bcda0cd377)，标签 `RELEASE.2026-09-16T00-00-00Z`。
- **上游 minio-go：** `v7.3.1-0.20260915093545-32e1f32cb176`。
- **JWX / strfmt / React Router：** v3.3.0 / v0.27.2 / v7.18.4。

Console 嵌入前端已按此依赖图重新构建。历史 Go 模块路径没有 `/v2` 后缀，
所以通过规范伪版本引用 Console。Server 嵌入方必须同时复制 Console 与 MC replacement，
见[Console 集成说明](/zh/compatibility/console/#source)。

升级前请检查[密码权限迁移](/zh/compatibility/password-permissions/)：
`admin:ChangeMyPassword` 与 `admin:CreateUser` 分别控制不同操作。
[Server changelog](https://github.com/pgsty/silo/blob/main/CHANGELOG.md) 和下列源码链接
说明协调升级 Server 时涉及的存储、IAM 与 HTTP 变化。

### 存储、IAM 与 HTTP 修复 {#september-reliability}

以下改动已随 Server 20260916 发布；Server 20260903 不包含这些修复。实现范围可通过所链接的 PR 与源码记录核对。

| 范围                                                     | <span style="white-space:nowrap">已合并 PR</span>                                                                                                                                               | 运维可见行为                                                                                                                                                                                                                                                                                                                                     |
| -------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| <span style="white-space:nowrap">多池存储</span>         | [#188](https://github.com/pgsty/silo/pull/188)<br>[#189](https://github.com/pgsty/silo/pull/189)                                                                                                | 普通单对象版本 DELETE 协调各池副本，副本协调保留标签状态；移除可选的 GET 访问频率池间分层功能。                                                                                                                                                                                                                                                  |
| <span style="white-space:nowrap">分片完成条件</span>     | [#190](https://github.com/pgsty/silo/pull/190)                                                                                                                                                  | 前置条件使用所有池中的逻辑最新对象，避免旧副本接受过期 ETag，或拒绝当前 ETag。                                                                                                                                                                                                                                                                   |
| <span style="white-space:nowrap">分片发现与取消</span>   | [#198](https://github.com/pgsty/silo/pull/198)<br>[#213](https://github.com/pgsty/silo/pull/213)                                                                                                | Server 20260916 默认使用 legacy 列举与取消。显式启用严格模式后，跨 pool/set 发现持久上传、在原生 marker 对应上传消失后继续分页，并要求多数盘确认取消。严格模式要求所有 writer 升级并排空旧上传，见[升级契约](/zh/blog/design/list-multipart-uploads/#implementation-20260916)。                                                                  |
| <span style="white-space:nowrap">普通条件 PUT</span>     | [#207](https://github.com/pgsty/silo/pull/207)                                                                                                                                                  | 公开写入条件使用所有池中的逻辑当前对象，包括正在退役或再平衡的池；可读性及目标版本行为变化见[下文](#conditional-put)。                                                                                                                                                                                                                           |
| <span style="white-space:nowrap">IAM 撤销</span>         | [#191](https://github.com/pgsty/silo/pull/191)<br>[#192](https://github.com/pgsty/silo/pull/192)                                                                                                | 节点间删除通知重新加载已提交状态；持久化删除版本与撤销边界，防止旧站点事件重放恢复已撤销身份或旧授权。                                                                                                                                                                                                                                           |
| <span style="white-space:nowrap">标签与删除标记</span>   | [#193](https://github.com/pgsty/silo/pull/193)<br>[#196](https://github.com/pgsty/silo/pull/196)                                                                                                | SSE-KMS 复制保留标签修订时间；删除标签推进修订并抵御延迟事件；删除标记清除在 MRF 恢复时保留标记身份和重试状态。                                                                                                                                                                                                                                  |
| <span style="white-space:nowrap">删除标记清除</span>     | [`eb4f5e5b3`](https://github.com/pgsty/silo/commit/eb4f5e5b3)<br>[`254b19ac0`](https://github.com/pgsty/silo/commit/254b19ac0)<br>[`358ab38fb`](https://github.com/pgsty/silo/commit/358ab38fb) | 指定版本的清除不再在缺少该标记的盘上创建标记；对已缺失版本的重试须有写仲裁多数的缺失票才确认；heal 后的标记保留复制与清除元数据；排队中的标记创建任务在发送前先在复制锁内复核源端。剩余边界见[下文](#pending)、[#217](https://github.com/pgsty/silo/issues/217) 与[复制可靠性记录第三轮](/zh/blog/design/replication-reliability/#third-round)。 |
| <span style="white-space:nowrap">盘间分歧下的列举</span> | [`8d06424b1`](https://github.com/pgsty/silo/commit/8d06424b1)                                                                                                                                   | 当更新的少数盘排在前面时，仍保留达到列举仲裁的 null 对象版本。滚动重启叠加并发覆盖写时，成功的 LIST 仍可能漏掉可读的 key；见[下文](#pending)、[#218](https://github.com/pgsty/silo/issues/218) 与[设计记录](/zh/blog/design/list-null-version-quorum/)。                                                                                         |
| <span style="white-space:nowrap">跨池迁移标签</span>     | [`fced86303`](https://github.com/pgsty/silo/commit/fced86303)                                                                                                                                   | rebalance 与 decommission 对普通和分片写入都把对象标签及其修订字段带到目标池。此前迁移已丢失的标签不会恢复；见[多池对象一致性](/zh/blog/design/multi-pool-object-consistency/#migration-tags)。                                                                                                                                                  |
| <span style="white-space:nowrap">复制元数据</span>       | [#194](https://github.com/pgsty/silo/pull/194)                                                                                                                                                  | 恢复复制元数据时，不再把传输用的 `aws-chunked` 编码重新写入对象元数据。                                                                                                                                                                                                                                                                          |
| <span style="white-space:nowrap">请求头超时</span>       | [#196](https://github.com/pgsty/silo/pull/196)                                                                                                                                                  | `--read-header-timeout` / `MINIO_READ_HEADER_TIMEOUT` 正确传入 HTTP 服务，对 HTTP/1 请求头设置绝对读取期限，持续少量发送字节也无法延长；正文保留既有滚动空闲超时。                                                                                                                                                                               |
{.wide .expand}

**升级与兼容性要求：**

- **IAM 要求所有参与服务器协调升级。** 不支持共享 IAM 后端的新旧节点混用，也不支持滚动降级。备份完整 IAM 存储及所需加密材料，普通管理导出不包含删除历史。同名父身份重建前签发的旧凭据可能需要重新签发；升级前已经丢失的删除历史无法自动重建。具体操作见 [IAM 升级与回滚说明](/zh/operations/replication/iam-upgrade/)。
- **不可读池会更一致地使写入、删除失败。** 即使另一个池还能处理 GET/HEAD，只要任一池元数据不可读，条件式分片上传完成就会失败。普通版本 DELETE 在池不可读或清理失败时也返回错误；读取仲裁不足返回 `503 SlowDownRead`，应在恢复后重试。出站删除复制尚未完成时，请求成功不代表每块磁盘都已立即物理删除。
- **Server 20260903 从未包含访问频率池间分层。** 只有使用过该实验功能的构建需要按[迁移说明](/zh/compatibility/access-tiering-removal/)清理配置和 XML。普通生命周期过期、远程层迁移、再平衡与池退役仍可使用。
- 清除操作的审计状态由 `COMPLETE` 规范为 `COMPLETED`。历史异常标签修订可能失败并重试，本次修复不会重建其历史。较短的请求头超时也会限制 TLS 握手读取窗口；它不会给 HTTP/1 上传、下载新增总时长限制。
- 带已记录标签修订的对象在显式 resync 或 heal 时**每对象多一次元数据 COPY**；当目的端按桶默认做 KMS 加密时，该复制会重写对象数据。带标签过滤的复制规则仍按删除后的（空）标签状态评估目标资格；任意站点时钟偏差不在修复后的顺序保证之内。复制双方必须都运行修复后的构建，墓碑才会被尊重——旧对端仍会丢弃空值修订。见[复制标签排序](/zh/blog/design/replicated-tag-ordering/)。

[R4–R8 集成记录](https://github.com/pgsty/silo/blob/40220bd836cbd066ca424fa4dc5dbb90057fb55a/docs/investigations/r4-r8-integration/README.md)保留了源码哈希、本地测试及验收边界。PR #196 合并前的 11 项检查全部通过。

### Console 分享下载 {#console-sharing}

[Console #56](https://github.com/pgsty/silo-console/pull/56) 与
[Server #209](https://github.com/pgsty/silo/pull/209) 修复了
[Console #52](https://github.com/pgsty/silo-console/issues/52) 报告的匿名代理边界问题。
代理只允许访问已配置 S3 源地址上的对象内容 GET，拒绝跳转、系统路径以及
通过查询参数选择的非下载操作。没有新增关闭分享的环境变量，正常公共对象、
预签名和版本下载继续可用，详见[行为与设计权衡](/zh/reference/minio-server/settings/console/#object-sharing)。

修复已随 [Console v2.4.1](/zh/release/console/2.4.1/) 发布。
精确发布源码通过完整 CI 矩阵、漏洞检查与发布工作流；真实 API 和浏览器分享测试
覆盖独立与内嵌部署，实际下载的独立二进制也连接 SILO 测试服务通过了分享回归。

### 普通条件 PUT {#conditional-put}

[#199](https://github.com/pgsty/silo/issues/199) 的跨 pool 条件 PUT 问题已在发布版 Server 20260903 上复现。
[PR #207](https://github.com/pgsty/silo/pull/207) 的提交 `4620be394b52` 于 2026-09-16 通过全部 8 项 CI，
随后以 [`9b4ae82a29cc`](https://github.com/pgsty/silo/commit/9b4ae82a29cc2290fb5be7b551ec3d8cf7acdd99) 合入。
**修复已随 Server 20260916 发布。** 具体行为如下：

- 普通多 pool `If-Match` / `If-None-Match` 条件使用所有池中的逻辑当前对象。
  即使另一个池仍可处理 GET，只要无法核实某池元数据，条件写入就可能失败；读取仲裁不足返回 503，应恢复可读性或完成 heal 后重试。
- 请求指定目标 `versionId` 时，公开写入条件仍比较当前对象，写入的目标版本保持请求指定的值；
  内部复制保留按指定版本检查的语义。无条件 PUT 与单 pool 条件写入保持既有行为。
- 条件覆盖成功不会清理其他池中的旧副本，升级也不能恢复历史上已接受的覆盖。
  仍沿用既有修改时间与 pool 排序，不新增全局时钟排序保证。

#190 的分片完成修复既未引入、也未修复此 PUT 问题。
最终打包候选及部署验收仍由 [#203](https://github.com/pgsty/silo/issues/203) 单独跟踪。

### 仍待完成的工作 {#pending}

- **升级与存量准备：** [#200](https://github.com/pgsty/silo/issues/200) 跟踪 [IAM 升级及恢复演练](/zh/operations/replication/iam-upgrade/)；[#201](https://github.com/pgsty/silo/issues/201) 跟踪[历史复制状态检查及修复验证](/zh/operations/replication/replica-metadata-audit/)。
- **发布交付：** [#202](https://github.com/pgsty/silo/issues/202) 汇总说明和组件身份；[#203](https://github.com/pgsty/silo/issues/203) 跟踪最终制品与多进程栈验证。
- **多站删除标记收敛：** `254b19ac0` 的源端复核覆盖不了已经在网络上在途、或由另一站点重放的创建；多数确认的清除之后崩溃留下的少数标记副本，也没有证明持久的清理责任人。[#217](https://github.com/pgsty/silo/issues/217) 跟踪接收端方案；见[设计记录](/zh/blog/design/replication-reliability/#third-round-limits)。
- **滚动重启期间的列举：** [#239](https://github.com/pgsty/silo/pull/239)（已随 [Server 20261018](/zh/release/silo/20261018/) 发布）承接 [#218](https://github.com/pgsty/silo/issues/218)，对符合条件的最新对象分歧进行确认，区分真实删除与读取故障，并把最终错误传递到分页响应。不增加磁盘格式、客户端参数或迁移开关；详见[最新设计与验收边界](/zh/blog/design/listing-recovery-lock-cost/)。
- **跨池迁移与历史标签：**最终 20261018 制品通过四组本地 2/3 池 rebalance/decommission，覆盖标签、版本、删除标记和中断恢复，见[十月迁移修复](/zh/blog/design/multi-pool-object-consistency/#migration-20261018)。修复前已丢失的标签须单独审计。
- **分片上传列表：** [#79](https://github.com/pgsty/silo/issues/79) 保留开放。Server 20261018 撤回默认持久扫描，并退役可选 strict 模式；公开列表重新使用节点本地缓存或精确 key 查询，完整发现、前缀／分页语义和迟到创建写入仍未解决。详见[当前契约与容量证据](/zh/blog/design/list-multipart-uploads/#implementation)。

## 依赖与发布顺序 {#order}

1. 核验上游 SDK 提交与需要的修复，继续使用 `github.com/minio/minio-go/v7`；退役的 `silo-go` 不再属于维护依赖图。
2. 验证并以 `github.com/pgsty/silo-pkg/v3` 发布 pkg，同时提供迁移说明；通过 Go proxy 与校验和数据库解析标签。
3. MC 更新到该 pkg/SDK，验证后发布日历标签的 mcli。Go 消费者引用其规范伪版本。
4. Console 更新直接 pkg 依赖与 MC replacement，验证嵌入前端和集成；需要正式发布时单独发布 Console，也可明确选择已合入的不可变源码提交。
5. Server 更新直接 pkg/SDK 依赖、两个 PGSTY replacement、客户端归档哈希、镜像和 Helm 客户端版本。验证完整依赖图后，再分别完成 Server 发布、镜像发布与集群升级。
{.steps}

Go 不继承依赖模块的 `replace`。即使 Console 已选择 MC，Server 仍必须显式选择受维护的 Console 与 MC。
Console 和 MC 保留历史 MinIO 模块路径，pkg 直接使用自己的路径。
`colorjson`/`dperf` 带入的旧 `minio/pkg/v3` 传递依赖与维护中的策略实现相互独立。

Console v2.4.2、mcli 20261018 与 Server 20261018 使用 Go **1.27.2**，9 月版栈使用 Go **1.27.1**；pkg v3.14.x 系列保留 Go **1.26** 库兼容下限，并通过 Go **1.26.8** race 测试。Server 20261026 与 20261109、独立发布的 Console v2.5.1 至 v2.7.0、mcli 20261026 与 20261109，以及 pkg v3.15.2 与 v3.16.0 均要求 Go **1.27.3**。
Go x/* 依赖已刷新。go-systemd 实际仍选 **v22.6.0**，因为 v22.7.0 在 NetBSD 编译失败；
Console 保留 tablewriter **v0.0.5** replacement 以兼容所用 MC API。

其他依赖按具体 CVE 与缺陷修复更新。
9 月 13 日 Go 扫描没有发现可达或已导入的易受攻击包，未使用的 OpenPGP 代码保留模块级 **GO-2026-5932** 记录。

正式支持的集成对象是协调后的 PGSTY 栈；与原版上游 MinIO/MC 和其他 S3 实现的兼容属于尽力保留。

## 9 月 16 日 Server 源码核对补充 {#source-review}

Server 20260916 源码 [`2a4d51406b7e`](https://github.com/pgsty/silo/commit/2a4d51406b7ed87af5fe6fe0f801f3290f96eb3c) 已选择 pkg v3.14.1、上游 minio-go `32e1f32cb176`、Console v2.4.1 源码 `1360e26d976d` 和 MC `e952aa78f10a`（mcli 20260916）。正式 Server 标签为 `RELEASE.2026-09-16T00-00-00Z`，包版本 `20260916000000.0.0`。

- 分段列表经 #213 保持 **legacy 默认**；strict 仅由 `MINIO_API_MULTIPART_LISTING` 进程环境显式启用并重启，不支持共享动态配置键。严格取消的多数确认也只用于 strict。见[设置参考](/zh/reference/minio-server/settings/core/#multipart-listing)与[升级契约](/zh/blog/design/list-multipart-uploads/#implementation-20260916)。
- [多池对象一致性](/zh/blog/design/multi-pool-object-consistency/)、[条件删除](/zh/blog/design/conditional-delete/)与 [Object Lock 复制排序](/zh/blog/design/object-lock-replication-ordering/)区分逻辑当前对象、指定版本与持久化锁。
- [联邦 CopyObject](/zh/blog/design/federated-copy-object/)和 [SSE-C 副本完整性](/zh/blog/design/ssec-replica-integrity/)记录明文字节校验、复制加密与历史对象限制。
- [IAM 持久撤销](/zh/blog/design/iam-revocations/)与[桶配置收敛](/zh/blog/design/bucket-metadata-convergence/)分别说明协调升级、删除历史及默认关闭的 `MINIO_SITE_REPLICATION_METADATA_TOMBSTONES`。
- [请求头超时](/zh/blog/design/request-header-timeouts/)与 [Go 1.27 TLS/OIDC](/zh/blog/design/go127-tls-oidc-discovery/)说明各自范围。
- [九月安全纪事](/zh/blog/security/20260916-release-hardening/)列出 SN-2026-012/013/014 及不同组件的发布边界。

相关 Server 后续修复均未进入 20260903；文章中的原有 Object Lock 修复及其它已发布前置项按各自明确的版本记载。

最后的存储修复还包括 [`fced86303`](https://github.com/pgsty/silo/commit/fced8630365fd57d6116c595b65252bcd12e13be) 的迁移标签保留、[`8d06424b1`](https://github.com/pgsty/silo/commit/8d06424b126b4ac640cd076a4585b66f2ec753a6) 的 null 版本 quorum，以及 `eb4f5e5b3` / `254b19ac0` / `358ab38fb` 的版本 purge、标记元数据和排队创建修复。仍需注意 [#217](https://github.com/pgsty/silo/issues/217) 的迟到创建/崩溃残留和 [#218](https://github.com/pgsty/silo/issues/218) 的重启期间列表遗漏。

## 10 月 15 日源码验收 {#october-source}

**已纳入 Server 20261015 草稿；Server 20260916 不包含。**
[PR #233](https://github.com/pgsty/silo/pull/233) 已以
[`d94b3b3c9251`](https://github.com/pgsty/silo/commit/d94b3b3c9251af5a9dbdb2d178e892c4de75204a)
合入，修复旧版 `xl.meta` 头部复用时的缺失字段残留，并使扫描更新与最终缓存保持互斥。
存储格式、RPC 字段与依赖版本均未变化。[问题与修复说明](/zh/blog/design/stale-metadata-reuse/)
记录了确定性回归测试、双进程扫描验证、合并后 CI 和运维核验方法。
该源码修复已纳入 [Server 20261015](/zh/release/silo/20261015/) 草稿，并随 [Server 20261018](/zh/release/silo/20261018/) 正式发布。

## 20261015 之后纳入 20261018 的修复 {#post-20261015}

20261018 在早期草稿基础上纳入提交元数据错误分类（#232）、上传时间解析（#236）、校验和与 Console 错误（#229/#238）、IAM 管理授权及批量自查询（#242、`995439260`）、LIST 恢复与目录保留（#239、`3dd53eb81`、`2080b3d03`）、空上传父目录清理（`0f9199e0c`），以及撤回公开持久扫描（`4733e1423`）。共享包已升至 v3.14.3。最终候选还包含跨池迁移旧副本覆盖与删除标记修复（`60c7179dd`、`1748f62c7`），以及持久 STS 枚举、撤销传播和漏通知恢复（`0cd388c66`）。

具体行为、升级步骤与未完成事项以 [20261018 发布说明](/zh/release/silo/20261018/)为准。原 strict 用户会失去持久列表与严格取消能力；#79 与 #217 仍未解决。
