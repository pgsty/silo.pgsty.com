---
title: "SILO Console 2.8.2：严格存储桶策略校验、Go 默认 TLS 密钥交换与界面体验打磨"
linkTitle: "Console 2.8.2"
date: 2026-12-07T07:00:00+08:00
publishDate: 2026-12-05T00:00:00+08:00
author: "SILO"
description: "Console 2.8.2 通过 BucketPolicy.ValidateStrict 在自定义存储桶策略写入时严格拦截有歧义的无前缀通配资源与非 S3 NotAction 条目，在入站 HTTPS 启用 Go 默认 TLS 密钥交换，仅保存变更的受支持 API 配置，修复 Windows 深层路径下载与响应式表格／弹窗体验，并升级至 silo-pkg v3.17.3 与 mcli 20261207070000。"
tags: [Release, Console, Security, SILO]
draft: false
weight: 1
url: "/zh/release/console-2.8.2/"
aliases: [/blog/release/console-2.8.2/]
---

**SILO Console 2.8.2**（标签 `v2.8.2`，提交 [`2e9e7c17f5ef`](https://github.com/pgsty/silo-console/commit/2e9e7c17f5efe584b9119f51d498b7284eaa2f5e)）接续 [2.7.2](/zh/release/console-2.7.2/) 正式发布，可独立运行，也作为 **[SILO Server 20261207](/zh/release/silo-20261207/)**（`RELEASE.2026-12-07T07-00-00Z`）的内嵌控制台。

[源码标签](https://github.com/pgsty/silo-console/tree/v2.8.2) · [完整变更日志](https://github.com/pgsty/silo-console/blob/v2.8.2/CHANGELOG.md) · [自 v2.7.2 变更对比](https://github.com/pgsty/silo-console/compare/v2.7.2...v2.8.2) · [SILO 20261207 发布说明](/zh/release/silo-20261207/) · [兼容性注记](/zh/compatibility/console/#release-282) · [下载](/zh/download/#console)

## 策略校验、入站 HTTPS TLS 与管理配置安全 {#tls-settings}

- **自定义存储桶策略严格写入校验（[silo-pkg v3.17.3](/zh/release/pkg-3.17.3/)）：** 在自定义存储桶策略写入接口启用 `BucketPolicy.ValidateStrict`（与 IAM 策略写入一致），拒绝有歧义的无前缀星号资源（如 `*bucktest1*` 或 `***`）及非 S3 `NotAction` 条目（如 `admin:*`、`kms:*`），同时保持存量策略可加载并对模糊通配资源保守求值。
- **入站 HTTPS 监听器启用 Go 默认 TLS 密钥交换组（[#104](https://github.com/pgsty/silo-console/pull/104)）：** 移除入站 HTTPS Console 监听器历史上仅允许 `CurveP256` 的硬编码限制，使独立版与内嵌版 Console 均按 Go `1.27.4` 默认策略协商密钥交换（默认优先协商 `X25519MLKEM768` 后量子混合密钥交换及经典 ECDHE 曲线，并遵循 `GODEBUG=tlsmlkem=0` 与 `GODEBUG=tlssecpmlkem=0`），与 SILO S3 API 监听器及 Console 出站 HTTPS 连接保持一致；最低 TLS 1.2 与显式 TLS 1.2 ECDHE 密码套件约束保持不变。详见 [TLS 设计记录](/zh/blog/design/go127-tls-oidc-discovery/)。
- **按需保存受支持的 API 配置项（[#92](https://github.com/pgsty/silo-console/issues/92)、[PR #94](https://github.com/pgsty/silo-console/pull/94)）：** 仅提交用户实际修改且受支持的 `api` 配置键，不再整表重传未改动字段；调整 `replication_workers` 等单项设置时完整保留 `cors_allow_origin` 白名单及环境变量覆盖项。

## 对象浏览器、响应式表格与弹窗体验 {#ui-fixes}

- **Windows 深层前缀下载与自定义重命名下载（[PR #91](https://github.com/pgsty/silo-console/pull/91)、[PR #94](https://github.com/pgsty/silo-console/pull/94)）：** 修复 Windows 客户端从深层目录前缀下载对象时的路径处理，确保准确请求所选对象键与版本 ID，并按重命名下载弹窗填写的文件名（`override_file_name`）保存文件。
- **对象详情页超长文件名省略展示（[PR #96](https://github.com/pgsty/silo-console/pull/96)、[SILO #367](https://github.com/pgsty/silo/issues/367)）：** 在桌面端与移动端宽度下将超长无空格对象名约束在详情抽屉标题栏内省略显示，悬停标题即可查看完整对象名。
- **Buckets 表格按容器宽度自适应列宽与滚动条槽位（[#98](https://github.com/pgsty/silo-console/pull/98)）：** 按实际可用容器宽度（而非整屏视口宽度）计算 **Buckets** 表格列宽，为排序后的 **Objects** 与 **Current size** 列预留基于字号的数值宽度，并在列表增减或筛选时保持表头与表体滚动条槽位对齐。
- **LDAP 与 OpenID 环境变量提示对齐（[#93](https://github.com/pgsty/silo-console/issues/93)、[PR #94](https://github.com/pgsty/silo-console/pull/94)）：** 在窄屏宽度下保持受环境变量控制的 LDAP 与 OpenID Connect 字段及其提示气泡对齐，并保留提示图标的键盘焦点可达性。
- **弹窗开启瞬间按 Escape 关闭时的实例保持：** 当弹窗尚在开启布局提交阶段即收到 `Escape` 关闭指令时，保留当前挂载的弹窗组件实例而非中途卸载重建，避免有状态业务弹窗闪烁重置，同时完整保留淡出动画与触发按钮焦点恢复。

## 工具链、依赖与升级说明 {#dependencies}

- **前端与 Go 依赖更新（[PR #95](https://github.com/pgsty/silo-console/pull/95)、[PR #96](https://github.com/pgsty/silo-console/pull/96)、[PR #99](https://github.com/pgsty/silo-console/pull/99)）：** 基于锁定文件与 Node `24.22.1` 重新构建内嵌前端静态资源（`2.8.2`），升级 **DOMPurify `3.5.1`** 与 **React Router `7.18.7`**；使用 `go-swagger v0.36.8` 刷新 Go 依赖与 OpenAPI 绑定；在 **Go `1.27.4`** 上采用 **[silo-pkg v3.17.3](/zh/release/pkg-3.17.3/)**、**[mcli 20261207070000](/zh/release/mcli-20261207/)**（`3713ca1e713e`）及经核验的上游 `minio-go/v7` Core 上传修订（`v7.4.2-0.20261201125331-e5ff8843d678`）。
- **升级提示：** 升级至 [SILO Server 20261207](/zh/release/silo-20261207/) 即可自动将内嵌 Console 更新至 `v2.8.2`。独立部署的 Console 可直接升级至 `v2.8.2`；若前置旧款网络中间件无法处理后量子混合握手报文，可在服务端设置 `GODEBUG=tlsmlkem=0` 回退至经典曲线。从 `2.7.0` 之前版本升级 `console usage-worker` 时，仍须先停止旧版 worker 进程再启动 `2.8.2` worker。

## 验证与社区致谢 {#verification}

- 发布检查覆盖针对 SILO 与 PostgreSQL 的 Go 单元及集成测试、十种语言的前端单元测试、无障碍与响应式布局检查，以及 VulnCheck、credits、replacements 和制品可复现性校验。[CI 结果](https://github.com/pgsty/silo-console/actions)
- `linux/amd64` 与 `linux/arm64` 多架构镜像发布为 `docker.io/pgsty/silo-console:v2.8.2` 与 `docker.io/pgsty/silo-console:latest`（`sha256:5b7bd823e4997e6a4f030f80937b98ee73564858b502ffc45cdbf7271e2df411`）。GitHub Releases 提供 Linux RPM/DEB/APK 软件包、六个平台的可执行文件与归档、SPDX SBOM、法律声明及 Cosign 签名的 SHA-256 清单。[GitHub Release](https://github.com/pgsty/silo-console/releases/tag/v2.8.2) · [镜像标签](https://hub.docker.com/r/pgsty/silo-console/tags)
- 感谢社区贡献者与问题报告者：[@veteranbv](https://github.com/veteranbv)（入站 HTTPS Go 默认 TLS 密钥交换，[#104](https://github.com/pgsty/silo-console/pull/104)）、[@wildhi](https://github.com/wildhi)（Buckets 表格容器自适应列宽，[#98](https://github.com/pgsty/silo-console/pull/98)）、[@m-aziz-algullu](https://github.com/m-aziz-algullu)（Windows 深层路径下载修复，[#91](https://github.com/pgsty/silo-console/pull/91)）、[@cod3mas0n](https://github.com/cod3mas0n)（对象详情长文件名溢出反馈，[SILO #367](https://github.com/pgsty/silo/issues/367)）、[@MikeVL](https://github.com/MikeVL)（API 配置保存保留 CORS 白名单反馈，[#92](https://github.com/pgsty/silo-console/issues/92)）以及 [@abjoseph](https://github.com/abjoseph)（LDAP 配置表格布局反馈，[#93](https://github.com/pgsty/silo-console/issues/93)）。完整名单见[贡献者名录](/zh/about/contributors/)。
