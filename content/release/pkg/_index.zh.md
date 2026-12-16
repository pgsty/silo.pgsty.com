---
title: silo-pkg 公共包发布注记
linkTitle: pkg
description: SILO 共享基础库 github.com/pgsty/silo-pkg/v3 的版本发布日志、策略引擎与基础组件更新。
weight: 30
icon: fa-solid fa-cubes
sidebar_expanded: true
outputs:
  - HTML
  - RSS
  - print
blog_index: table
blog_index_toggle: true
aliases:
  - /release/silo-pkg/
  - /releases/pkg/
  - /releases/silo-pkg/
  - /tags/pkg/
  - /tags/silo-pkg/
---

**当前正式版为 [v3.17.5](https://github.com/pgsty/silo-pkg/releases/tag/v3.17.5)。** [v3.17.4](/zh/release/pkg/3.17.4/) 修正证书重载，[v3.17.5](/zh/release/pkg/3.17.5/) 为 SFTP 构建更新 `x/crypto`。各组件实际选用的版本见[组件矩阵](/zh/compatibility/versions/#server-20261216)。

本栏目收录 **[`pgsty/silo-pkg`](https://github.com/pgsty/silo-pkg)**（`github.com/pgsty/silo-pkg/v3`）的历次发布说明。该模块为 `silo`、`mc` 与 `silo-console` 提供统一的 IAM 与桶策略校验、S3 条件求值、ARN 解析、KMS/TLS 工具及管理原语。

上一份 GitHub 正式发布为 **[silo-pkg v3.17.3](/zh/release/pkg/3.17.3/)**。各版本 Server、mcli 与 Console 所锁定的 `silo-pkg` 版本对照见[组件版本矩阵](/zh/compatibility/versions/)。
