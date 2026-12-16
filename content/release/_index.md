---
title: Release Notes
linkTitle: Release
description: "SILO 20261216 release notes and published Server, mcli, Console, KES and silo-pkg versions."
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

**[SILO 20261216](/release/silo/20261216/) was released on December 16, 2026.** This version fixes omissions when an object name is also a prefix. Before upgrading, check which objects may become eligible for expiration. Pause mirrors and review both inventories before resuming them.

[Download and install](/download/) · [Upgrade checklist](/release/silo/20261216/#upgrade) · [Versions and image digests](/compatibility/versions/#server-20261216)

| Component                     | Current release                     | Previous release                    | What to review                                   |
| ----------------------------- | ----------------------------------- | ----------------------------------- | ------------------------------------------------ |
| [SILO Server](/release/silo/) | [20261216](/release/silo/20261216/) | [20261207](/release/silo/20261207/) | Inventories, expiration, quorum and uploads      |
| [mcli](/release/mc/)          | [20261216](/release/mc/20261216/)   | [20261207](/release/mc/20261207/)   | Mirrors, historical versions and scripts         |
| [Console](/release/console/)  | [2.8.5](/release/console/2.8.5/)    | [2.8.2](/release/console/2.8.2/)    | Usage scans and embedded LDAP login              |
| [KES](/release/kes/)          | [20261216](/release/kes/20261216/)  | [20261207](/release/kes/20261207/)  | Key listings, migration and backend availability |
| [silo-pkg](/release/pkg/)     | [3.17.5](/release/pkg/3.17.5/)      | [3.17.3](/release/pkg/3.17.3/)      | TLS certificate rotation and SFTP builds         |
{.wide .expand}
