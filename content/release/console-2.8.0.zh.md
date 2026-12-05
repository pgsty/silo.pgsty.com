---
title: "SILO Console 2.8.0：API 配置安全保存、Windows 长路径下载与前端安全更新"
linkTitle: "Console 2.8.0"
date: 2026-12-05T20:30:00+08:00
author: "SILO"
description: "Console 2.8.0 仅保存变更且受支持的 API 设置、修复 Windows 长路径下载与对象详情长文件名溢出、对齐 IDP 提示布局，更新 DOMPurify 3.5.1 与 React Router 7.18.7，并采用 silo-pkg v3.17.0 与 mcli 20261206。"
tags: [Release, Console, Security, SILO]
draft: false
weight: 1
url: "/zh/release/console-2.8.0/"
aliases: [/blog/release/console-2.8.0/]
---

> [!NOTE]
> **发布状态（2026-12-05）：** 签名标签 [`v2.8.0`](https://github.com/pgsty/silo-console/tree/v2.8.0)（`4d0ca60d3c24`）已切出，44 份构建制品已暂存于 **Draft GitHub Release**，待公开转正与推送 Docker Hub 镜像。转正前，[下载页](/zh/download/#console)仍指向已公开的 **[Console 2.7.2](/zh/release/console-2.7.2/)**。

**SILO Console 2.8.0** 接续 [v2.7.2](/zh/release/console-2.7.2/)，既是 12 月独立版管理控制台，也是 **[SILO Server 20261206](/zh/release/silo-20261206/)** 的目标内嵌控制台。标签：[`v2.8.0`](https://github.com/pgsty/silo-console/tree/v2.8.0)；源码提交：[`4d0ca60d3c24`](https://github.com/pgsty/silo-console/commit/4d0ca60d3c2429db0a673f02cbe7c505e09d8a34)。

[完整变更日志](https://github.com/pgsty/silo-console/blob/4d0ca60d3c2429db0a673f02cbe7c505e09d8a34/CHANGELOG.md) · [自 v2.7.2 变更对比](https://github.com/pgsty/silo-console/compare/v2.7.2...v2.8.0) · [兼容性说明](/zh/compatibility/console/#release-280) · [下载页](/zh/download/#console)

## 配置保存、对象浏览器与界面修复 {#overview}

- **安全保存 API 配置（[PR #94](https://github.com/pgsty/silo-console/pull/94)，`c173d1c4c`，修复 [#92](https://github.com/pgsty/silo-console/issues/92)）**：API 设置表单改用 SILO 实际支持的 `replication_max_workers` 字段、剔除已废弃键、排除只读环境变量覆盖项，并仅提交发生变更的受支持配置，避免修改其他字段时误覆盖 CORS 白名单。
- **Windows 长路径下载与重命名对话框（[PR #91](https://github.com/pgsty/silo-console/pull/91)、[#94](https://github.com/pgsty/silo-console/pull/94)，`4a32a2b20`、`eb7d52a35`）**：移除 Windows 客户端在完整对象键超过 200 字符时静默返回的失效分支，仅对末级文件名触发重命名提示，完整保留所选对象键与显式版本号，并通过 `override_file_name` 传递自定义下载文件名。
- **对象详情栏长文件名截断与悬浮展示（[PR #96](https://github.com/pgsty/silo-console/pull/96)，`b2da37c6a`，关联 [SILO #367](https://github.com/pgsty/silo/issues/367)）**：允许对象详情标题栏的嵌套 flex 容器收缩，使长文件名在桌面端与移动端均在面板内正常省略显示；悬停可查看完整名称，触控设备也可在对象信息栏的 Name 字段查看全名。
- **LDAP 与 OpenID 环境变量提示对齐（[PR #94](https://github.com/pgsty/silo-console/pull/94)，`dcdb3a320`，修复 [#93](https://github.com/pgsty/silo-console/issues/93)）**：窄屏下保持受环境变量控制的 LDAP/OpenID 字段图标与提示对齐，不覆盖原生隐藏说明并维持键盘可达性。

## 前端安全、Go 依赖与工具链 {#dependencies}

- **可复现前端重建**：基于 Node `24.22.1` 与不可变 Yarn `4.13.0` lockfile 完成两次字节一致重建，升级 **DOMPurify `3.5.1`**（[PR #99](https://github.com/pgsty/silo-console/pull/99)，清除生产依赖 DOMPurify 安全通告）与 **React Router `7.18.7`**（[PR #96](https://github.com/pgsty/silo-console/pull/96)）。
- **协同 Go 依赖栈（[PR #95](https://github.com/pgsty/silo-console/pull/95)、[#103](https://github.com/pgsty/silo-console/pull/103)）**：基于 **Go `1.27.4`** 构建，采用 **[silo-pkg v3.17.0](/zh/release/pkg-3.17.0/)**、**[mcli 20261206](/zh/release/mcli-20261206/)**（`v0.0.0-20261205115855-81296ef3fe79`）、上游 `minio-go/v7`（`e5ff8843d678`）、`go-swagger v0.36.8` 重新生成的 API 绑定、`pgx/v5 v5.13.0`、`golang.org/x/crypto v0.59.0`、`golang.org/x/net v0.63.0` 与 `klauspost/compress`（`fd36c55f3dcc`）。

**升级说明：** 升级独立版 Console 不会替换旧版 SILO Server 内嵌的控制台；在 [SILO Server 20261206](/zh/release/silo-20261206/) 正式发布前，[SILO Server 20261112](/zh/release/silo-20261112/) 仍内嵌 Console `v2.7.2`。

## 验证与社区致谢 {#verification}

- 提交 [`4d0ca60d3c24`](https://github.com/pgsty/silo-console/commit/4d0ca60d3c2429db0a673f02cbe7c505e09d8a34) 已通过[必选测试矩阵](https://github.com/pgsty/silo-console/actions/runs/47522004377)、[漏洞扫描](https://github.com/pgsty/silo-console/actions/runs/47522004415)与 [GoReleaser 标签构建](https://github.com/pgsty/silo-console/actions/runs/47524020790)（44 份 Draft Release 制品），并完成双次前端字节一致构建与 Playwright 发布元数据校验（`RELEASE_METADATA_MUST_BE_FINAL=1`）。
- 感谢 [@m-aziz-algullu](https://github.com/m-aziz-algullu) 修复 Windows 长路径下载（[#91](https://github.com/pgsty/silo-console/pull/91)）以及 [@cod3mas0n](https://github.com/cod3mas0n) 报告对象详情长文件名溢出问题（[SILO #367](https://github.com/pgsty/silo/issues/367)）。完整名册见[贡献者记录](/zh/about/contributors/)。
