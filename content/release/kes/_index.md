---
title: PGSTY KES Release Notes
linkTitle: kes
description: Release notes and key-store integration updates for the optional external PGSTY KES service (pgsty/kes).
weight: 40
icon: fa-solid fa-key
sidebar_expanded: true
outputs:
  - HTML
  - RSS
  - print
blog_index: table
blog_index_toggle: true
aliases:
  - /releases/kes/
  - /tags/kes/
---

**[KES 20261226](/release/kes/20261226/)** updates backend clients. Keep the complete key history and [verify encrypted reads and writes](/release/kes/20261226/#upgrade) before expanding a rollout.

This section tracks standalone releases of **PGSTY KES** ([`pgsty/kes`](https://github.com/pgsty/kes)), the optional external Key Encryption Service connecting SILO server-side encryption (SSE-KMS) to external key stores such as OpenBao KV v2 and cloud secret managers, delivered via binaries, RPM/DEB/APK packages, and `docker.io/pgsty/kes`.

The release tag is `RELEASE.2026-12-26T00-00-00Z` and the package version is `20261226000000.0.0`. The `20261026` KES maintenance release is recorded inside the coordinated **[SILO 20261026 release notes](/release/silo/20261026/#kes)**. See the [KES Configuration Guide](/operations/server-side-encryption/configure-minio-kes/), [KES–OpenBao Design](/blog/design/kes-openbao/), and [Downloads](/download/#kes).
