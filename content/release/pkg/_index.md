---
title: silo-pkg Shared Package Release Notes
linkTitle: pkg
description: Release notes and policy, S3 condition, KMS, and TLS engine updates for github.com/pgsty/silo-pkg/v3.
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

**The current release is [v3.17.5](https://github.com/pgsty/silo-pkg/releases/tag/v3.17.5).** [v3.17.4](/release/pkg/3.17.4/) updates certificate reloads. [v3.17.5](/release/pkg/3.17.5/) updates `x/crypto` for SFTP builds. Check the [component matrix](/compatibility/versions/#server-20261216) for the selected revisions.

This section tracks releases of **[`pgsty/silo-pkg`](https://github.com/pgsty/silo-pkg)** (`github.com/pgsty/silo-pkg/v3`), the shared Go foundation library powering IAM and bucket policy validation, S3 condition matching, ARN parsing, KMS/TLS utilities, and administration primitives across `silo`, `mc`, and `silo-console`.

The preceding GitHub release is **[silo-pkg v3.17.3](/release/pkg/3.17.3/)**. See the [Component Matrix](/compatibility/versions/) for the exact `silo-pkg` revision pinned by each coordinated server, client, and Console release.
