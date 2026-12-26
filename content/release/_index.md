---
title: Release Notes
linkTitle: Release
description: "SILO 20261226 release notes and published Server, mcli, Console, KES and silo-pkg versions."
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

**[SILO 20261226](/release/silo/20261226/)** restores bucket notifications after temporary startup failures and reduces listing work on large versioned buckets. Defer upgrades for deployments that purge delete markers by version across sites. [Check every replica](/release/silo/20261226/#replication).

[Download and install](/download/) · [Upgrade checklist](/release/silo/20261226/#upgrade) · [Versions and image digests](/compatibility/versions/#server-20261226)

| Component                     | Current                             | Previous                                                           | Check before upgrading                                 |
| ----------------------------- | ----------------------------------- | ------------------------------------------------------------------ | ------------------------------------------------------ |
| [SILO Server](/release/silo/) | [20261226](/release/silo/20261226/) | [20261216](/release/silo/20261216/)                                | Webhook capacity, replica visibility, OnDelete cutover |
| [mcli](/release/mc/)          | [20261226](/release/mc/20261226/)   | [20261216](/release/mc/20261216/)                                  | Same-name headers, metadata and tags                   |
| [Console](/release/console/)  | [2.8.8](/release/console/2.8.8/)    | [2.8.6](https://github.com/pgsty/silo-console/releases/tag/v2.8.6) | Two-minute pages, one-minute rewind                    |
| [KES](/release/kes/)          | [20261226](/release/kes/20261226/)  | [20261216](/release/kes/20261216/)                                 | New encrypted writes and key history                   |
| [silo-pkg](/release/pkg/)     | [3.17.6](/release/pkg/3.17.6/)      | [3.17.5](/release/pkg/3.17.5/)                                     | S3 SDK and identity dependencies                       |
{.wide .expand}

Server embeds Console 2.8.7. The previous standalone Console image was [2.8.5](/release/console/2.8.5/). The standard Server image and the Helm 7.3.6 bucket jobs retain mcli 20261216.
