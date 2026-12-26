---
title: 发布注记
linkTitle: 发布
description: "SILO 20261226 正式版及 Server、mcli、Console、KES 和 silo-pkg 的正式发布记录。"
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

**[SILO 20261226](/zh/release/silo/20261226/)** 修复启动时的桶通知恢复，优化大型版本化桶列举。跨站点按版本精确清理删除标记的部署请暂缓升级，[逐站核对](/zh/release/silo/20261226/#replication)。

[下载与安装](/zh/download/) · [升级清单](/zh/release/silo/20261226/#upgrade) · [组件版本与镜像摘要](/zh/compatibility/versions/#server-20261226)

| 组件                             | 当前版本                               | 上一版                                                             | 升级前检查                                   |
| -------------------------------- | -------------------------------------- | ------------------------------------------------------------------ | -------------------------------------------- |
| [SILO Server](/zh/release/silo/) | [20261226](/zh/release/silo/20261226/) | [20261216](/zh/release/silo/20261216/)                             | Webhook 容量、副本可见性与 OnDelete 整组切换 |
| [mcli](/zh/release/mc/)          | [20261226](/zh/release/mc/20261226/)   | [20261216](/zh/release/mc/20261216/)                               | 同名 HTTP 头、元数据与对象标签               |
| [Console](/zh/release/console/)  | [2.8.8](/zh/release/console/2.8.8/)    | [2.8.6](https://github.com/pgsty/silo-console/releases/tag/v2.8.6) | 单页两分钟，历史回溯一分钟                   |
| [KES](/zh/release/kes/)          | [20261226](/zh/release/kes/20261226/)  | [20261216](/zh/release/kes/20261216/)                              | 新加密写入与历史密钥                         |
| [silo-pkg](/zh/release/pkg/)     | [3.17.6](/zh/release/pkg/3.17.6/)      | [3.17.5](/zh/release/pkg/3.17.5/)                                  | S3 SDK 与认证依赖                            |
{.wide .expand}

Server 内嵌 Console 2.8.7。独立 Console 镜像的上一版为 [2.8.5](/zh/release/console/2.8.5/)。标准 Server 镜像和 Helm 7.3.6 建桶任务仍使用 mcli 20261216。
