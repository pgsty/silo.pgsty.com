---
title: Release Notes
linkTitle: Release
description: SILO stack release notes and historical version records across silo, mc, pkg, kes, and console.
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

| Section                          | Component & repository                      | Latest release                           | Scope                                                                    |
| -------------------------------- | ------------------------------------------- | ---------------------------------------- | ------------------------------------------------------------------------ |
| **[silo](/release/silo/)**       | SILO Server (`pgsty/silo`)                  | [SILO 20261207](/release/silo/20261207/) | Object storage server, embedded Console, packages, images, `helm/silo`   |
| **[mc](/release/mc/)**           | MCLI Client (`pgsty/mc`, shipped as `mcli`) | [mcli 20261207](/release/mc/20261207/)   | S3 & cluster administration CLI (`mcli` packages, `pgsty/mc` image)      |
| **[pkg](/release/pkg/)**         | Shared Go library (`pgsty/silo-pkg`)        | [pkg 3.17.3](/release/pkg/3.17.3/)       | `github.com/pgsty/silo-pkg/v3` policy, S3 condition, KMS, and TLS engine |
| **[kes](/release/kes/)**         | Key Encryption Service (`pgsty/kes`)        | [KES 20261207](/release/kes/20261207/)   | Optional external SSE-KMS bridge for OpenBao and cloud secret stores     |
| **[console](/release/console/)** | SILO Console (`pgsty/silo-console`)         | [Console 2.8.2](/release/console/2.8.2/) | Restored web management UI (embedded in Server and standalone)           |
{.wide .expand}
