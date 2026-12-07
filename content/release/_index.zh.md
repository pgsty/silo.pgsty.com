---
title: 发布注记
linkTitle: 发布
description: SILO 正式发布日志与历史版本记录。
weight: 35
type: blog
icon: fa-solid fa-tags
sidebar_root_for: self
sidebar_root_link_self: true
sidebar_expanded: true
module: [BLOG]
outputs:
  - HTML
  - RSS
  - print
# 发布注记的用途是快速扫读，索引页整个渲染成一张表：日期、标题、标签，
# 不分页。参见 params.ui.blog_index。
blog_index: table
blog_index_toggle: true
cascade:
  type: blog
  images: [/images/blog/silo-release.webp]
  outputs:
    - HTML
    - print
  params:
    sidebar_menu_foldable: false
    sidebar_menu_compact: false
    sidebar_expand_levels: 3
aliases:
  - /releases/
  - /blog/release/
---

发布日志记录各版本的功能演进、安全修复、依赖更新、兼容性要求与交付制品。

当前最新联合发布为 **[SILO Server 20261207](/zh/release/silo-20261207/)**（`RELEASE.2026-12-07T07-00-00Z`，软件包版本 `20261207070000.0.0`），基于 Go `1.27.4` 构建，配套 **[Console 2.8.2](/zh/release/console-2.8.2/)**、**[mcli 20261207](/zh/release/mcli-20261207/)**（`20261207070000.0.0`）、**[silo-pkg 3.17.3](/zh/release/pkg-3.17.3/)**、Helm Chart **`7.3.0`** 与可选 **[KES 20261207](/zh/release/kes-20261207/)**（`20261207070000.0.0`）。

上一版 **[20261112 联合发布](/zh/release/silo-20261112/)** 基于 Go 1.27.4 交付 SILO Server 20261112，配套 **[Console 2.7.2](/zh/release/console-2.7.2/)**（接续 **[2.7.1](/zh/release/console-2.7.1/)**）、**[mcli 20261112](/zh/release/mcli-20261112/)** 与 **[silo-pkg 3.16.1](/zh/release/pkg-3.16.1/)**，涵盖 `SN-2026-020` 至 `SN-2026-025` 安全加固、服务账号三态内联策略保护、严格策略 JSON 校验、Object Lock `null` 版本与副本保护，以及多存储池和压缩加密对象区间读取修复。

此前的 **[20261109 联合发布](/zh/release/silo-20261109/)** 交付 SILO Server 20261109 与 **[Console 2.7.0](/zh/release/console-2.7.0/)**、**[mcli 20261109](/zh/release/mcli-20261109/)**、**[silo-pkg 3.16.0](/zh/release/pkg-3.16.0/)**；**[20261026 联合发布](/zh/release/silo-20261026/)** 汇总了 SILO Server、mcli 与可选外部 **KES 20261026** 自 20261018 以来的更新，配套 **[Console 2.5.1](/zh/release/console-2.5.1/)** 与 **[silo-pkg 3.15.2](/zh/release/pkg-3.15.2/)**（10 月 24—25 日的阶段性维护记录已并入正式发布日志并自动重定向）。
