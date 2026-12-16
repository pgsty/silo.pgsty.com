---
title: PGSTY KES 发布注记
linkTitle: kes
description: 可选外部密钥加密服务 PGSTY KES（pgsty/kes）的版本发布日志与密钥后端兼容说明。
weight: 40
icon: fa-solid fa-key
sidebar_expanded: true
outputs:
  - HTML
  - RSS
  - print
blog_index: table
blog_index_toggle: true
aliases:
  - /releases/kes/
  - /tags/kes/
---

**[KES 20261216](/zh/release/kes/20261216/) 已发布。** 切换前请核对密钥清单、后端访问权限和 [Transit 轮换与回退要求](/zh/release/kes/20261216/#transit)。

本栏目收录独立维护版 **PGSTY KES**（[`pgsty/kes`](https://github.com/pgsty/kes)）的发布说明。KES 作为可选外部密钥加密服务，为 SILO 服务端加密（SSE-KMS）对接 OpenBao KV v2 及各类云端密钥存储，提供二进制、RPM/DEB/APK 系统包与 `docker.io/pgsty/kes` 容器镜像（不内嵌于 SILO Server）。

标签为 `RELEASE.2026-12-16T00-00-00Z`，软件包版本为 `20261216000000.0.0`。`20261026` 维护版本的 KES 变更合并记录于 **[SILO 20261026 联合发布说明](/zh/release/silo/20261026/#kes)**。另见 [KES 配置指南](/zh/operations/server-side-encryption/configure-minio-kes/)、[KES—OpenBao 集成设计](/zh/blog/design/kes-openbao/)与[下载页](/zh/download/#kes)。
