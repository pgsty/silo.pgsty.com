---
title: 发布注记
linkTitle: 发布
description: "SILO 20261216 正式版及 Server、mcli、Console、KES 和 silo-pkg 的正式发布记录。"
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

**[SILO 20261216](/zh/release/silo/20261216/) 于 2026 年 12 月 16 日正式发布。** 本版修正了对象名与目录前缀重合时的漏列。升级前请核对哪些存量对象可能触发过期规则，并暂停镜像任务。切换后重新核对两端清单，再恢复任务。

[下载与安装](/zh/download/) · [升级检查清单](/zh/release/silo/20261216/#upgrade) · [组件版本与镜像摘要](/zh/compatibility/versions/#server-20261216)

| 组件                             | 当前正式版                             | 上个正式版                             | 重点核对                       |
| -------------------------------- | -------------------------------------- | -------------------------------------- | ------------------------------ |
| [SILO Server](/zh/release/silo/) | [20261216](/zh/release/silo/20261216/) | [20261207](/zh/release/silo/20261207/) | 对象清单、过期规则、仲裁与上传 |
| [mcli](/zh/release/mc/)          | [20261216](/zh/release/mc/20261216/)   | [20261207](/zh/release/mc/20261207/)   | 镜像、历史版本与脚本           |
| [Console](/zh/release/console/)  | [2.8.5](/zh/release/console/2.8.5/)    | [2.8.2](/zh/release/console/2.8.2/)    | 用量扫描与内嵌 LDAP 登录       |
| [KES](/zh/release/kes/)          | [20261216](/zh/release/kes/20261216/)  | [20261207](/zh/release/kes/20261207/)  | 密钥列举、迁移与后端可用性     |
| [silo-pkg](/zh/release/pkg/)     | [3.17.5](/zh/release/pkg/3.17.5/)      | [3.17.3](/zh/release/pkg/3.17.3/)      | TLS 证书轮换与 SFTP 构建       |
{.wide .expand}
