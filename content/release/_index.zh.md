---
title: 发布注记
linkTitle: 发布
description: SILO 技术栈（silo、mc、pkg、kes、console）正式发布日志与历史版本记录。
weight: 35
type: blog
icon: fa-solid fa-tags
sidebar_root_for: self
sidebar_root_link_self: true
sidebar_expanded: true
outputs:
  - HTML
  - RSS
  - print
blog_index: table
blog_index_toggle: true
toc_taxonomies: false
cascade:
  type: blog
  images: [/images/blog/silo-release.webp]
  outputs:
    - HTML
    - print
  params:
    toc_taxonomies: false
    sidebar_menu_foldable: true
    sidebar_menu_compact: false
    sidebar_expand_levels: 3
aliases:
  - /releases/
  - /blog/release/
  - /tags/release/
---

| 子栏目                              | 组件与源码仓库                           | 最新版本                                    | 职责范围                                                      |
| ----------------------------------- | ---------------------------------------- | ------------------------------------------- | ------------------------------------------------------------- |
| **[silo](/zh/release/silo/)**       | SILO Server（`pgsty/silo`）              | [SILO 20261207](/zh/release/silo/20261207/) | 对象存储服务端、内嵌控制台、系统包、容器镜像与 `helm/silo`    |
| **[mc](/zh/release/mc/)**           | MCLI 客户端（`pgsty/mc`，制品名 `mcli`） | [mcli 20261207](/zh/release/mc/20261207/)   | S3 与集群管理命令行工具（`mcli` 软件包、`pgsty/mc` 镜像）     |
| **[pkg](/zh/release/pkg/)**         | 共享 Go 基础库（`pgsty/silo-pkg`）       | [pkg 3.17.3](/zh/release/pkg/3.17.3/)       | `github.com/pgsty/silo-pkg/v3` 策略、S3 条件、KMS 与 TLS 引擎 |
| **[kes](/zh/release/kes/)**         | 密钥加密服务（`pgsty/kes`）              | [KES 20261207](/zh/release/kes/20261207/)   | 可选外部 SSE-KMS 密钥代理，对接 OpenBao 与云端密钥存储        |
| **[console](/zh/release/console/)** | SILO Console（`pgsty/silo-console`）     | [Console 2.8.2](/zh/release/console/2.8.2/) | 完整恢复的 Web 管理控制台（随服务端内嵌及独立部署）           |
{.wide .expand}