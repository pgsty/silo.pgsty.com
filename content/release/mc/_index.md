---
title: MCLI Client (mc) Release Notes
linkTitle: mc
description: Release notes, CLI compatibility updates, and artifact records for the SILO client (pgsty/mc, shipped as mcli).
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

**[mcli 20261226](/release/mc/20261226/)** preserves user metadata with the same name as HTTP headers. [Verify object tags separately](/release/mc/20261226/#metadata) before moving data.

This section tracks releases of the maintained S3 and cluster administration client ([`pgsty/mc`](https://github.com/pgsty/mc)), distributed as `mcli` in standalone archives and Linux packages, as `docker.io/pgsty/mc` (preserving the `mc` entrypoint), and bundled inside the standard `docker.io/pgsty/silo` server image.

The release tag is `RELEASE.2026-12-26T00-00-00Z` and the package version is `20261226000000.0.0`. The `20261026` client maintenance update is documented inside the coordinated **[SILO 20261026 release notes](/release/silo/20261026/#mcli)**. See the [Client Reference](/reference/minio-mc/), [Admin CLI Reference](/reference/minio-mc-admin/), and [Downloads](/download/#client).
