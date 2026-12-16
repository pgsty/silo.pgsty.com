---
title: MCLI 客户端（mc）发布注记
linkTitle: mc
description: SILO 命令行管理客户端（pgsty/mc，独立制品名 mcli）的版本发布日志、兼容性变更与制品记录。
weight: 20
icon: fa-solid fa-terminal
sidebar_expanded: true
outputs:
  - HTML
  - RSS
  - print
blog_index: table
blog_index_toggle: true
aliases:
  - /release/mcli/
  - /releases/mcli/
  - /releases/mc/
  - /tags/mcli/
  - /tags/mc/
---

**[mcli 20261216](/zh/release/mc/20261216/) 已发布。** 升级任一站点前，请暂停相关镜像任务，并按[升级清单](/zh/release/mc/20261216/#upgrade)检查定时任务、容器和持续监听进程。

本栏目收录维护版 S3 与集群管理命令行客户端（[`pgsty/mc`](https://github.com/pgsty/mc)）的历次发布说明。独立归档与 Linux 软件包使用 `mcli` 命令名，容器镜像 `docker.io/pgsty/mc` 保留 `mc` 入口点，标准服务端镜像 `docker.io/pgsty/silo` 同时内置该客户端。

标签为 `RELEASE.2026-12-16T00-00-00Z`，软件包版本为 `20261216000000.0.0`。`20261026` 维护版本的客户端变更合并记录于 **[SILO 20261026 联合发布说明](/zh/release/silo/20261026/#mcli)**。另见[客户端命令参考](/zh/reference/minio-mc/)、[管理命令参考](/zh/reference/minio-mc-admin/)与[下载页](/zh/download/#client)。
