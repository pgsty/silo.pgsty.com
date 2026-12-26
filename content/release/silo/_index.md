---
title: SILO Server Release Notes
linkTitle: silo
description: Release notes, upgrade requirements, and artifact records for the SILO object storage server (pgsty/silo).
weight: 10
icon: fa-solid fa-server
sidebar_expanded: true
outputs:
  - HTML
  - RSS
  - print
blog_index: table
blog_index_toggle: true
aliases:
  - /releases/silo/
  - /tags/silo/
---

**[Server 20261226](/release/silo/20261226/)** restores notification rules after transient startup errors and reduces large-bucket listing work. [Defer cross-site delete-marker purges](/release/silo/20261226/#replication) and review [the upgrade checklist](/release/silo/20261226/#upgrade).

This section covers releases of **SILO Server** ([`pgsty/silo`](https://github.com/pgsty/silo)), including the `silo` binary, RPM/DEB/APK packages, `docker.io/pgsty/silo` standard and distroless container images, embedded Console, and the standalone `helm/silo` Kubernetes chart.

The release tag is `RELEASE.2026-12-26T00-00-00Z` and the package version is `20261226000000.0.0`. Review the [Component Matrix](/compatibility/versions/), [Server Upgrade Notes](/compatibility/server/), [Security Advisories](/about/security-advisories/), and [Downloads](/download/#server) before upgrading.
