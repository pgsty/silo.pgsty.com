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

**[v3.17.6](/release/pkg/3.17.6/)** updates the S3 SDK and identity dependencies while keeping the exported API unchanged.

This section tracks releases of **[`pgsty/silo-pkg`](https://github.com/pgsty/silo-pkg)** (`github.com/pgsty/silo-pkg/v3`), the shared Go foundation library powering IAM and bucket policy validation, S3 condition matching, ARN parsing, KMS/TLS utilities, and administration primitives across `silo`, `mc`, and `silo-console`.

The preceding GitHub release is **[silo-pkg v3.17.5](/release/pkg/3.17.5/)**. See the [Component Matrix](/compatibility/versions/) for the exact `silo-pkg` revision pinned by each coordinated server, client, and Console release.
