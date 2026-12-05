---
title: "SILO Console 2.8.0: API Settings Safety, Windows Long-Path Downloads, and Frontend Security Updates"
linkTitle: "Console 2.8.0"
date: 2026-12-05T20:30:00+08:00
author: "SILO"
description: "Console 2.8.0 saves only changed supported API settings, repairs Windows long-path downloads and Object details filename overflow, aligns IDP tooltips, updates DOMPurify 3.5.1 and React Router 7.18.7, and adopts silo-pkg v3.17.0 and mcli 20261206."
tags: [Release, Console, Security, SILO]
draft: false
weight: 1
url: "/release/console-2.8.0/"
aliases: [/blog/release/console-2.8.0/]
---

> [!NOTE]
> **Release status (2026-12-05):** Signed tag [`v2.8.0`](https://github.com/pgsty/silo-console/tree/v2.8.0) (`4d0ca60d3c24`) has been cut and its 44 release assets are staged in a **Draft GitHub Release**, awaiting public promotion and Docker Hub image publication. Published standalone downloads on `/download/#console` continue to serve **[Console 2.7.2](/release/console-2.7.2/)** until promotion completes.

**SILO Console 2.8.0**, following [v2.7.2](/release/console-2.7.2/), is the December standalone Console release and the target embedded Console for **[SILO Server 20261206](/release/silo-20261206/)**. Tag: [`v2.8.0`](https://github.com/pgsty/silo-console/tree/v2.8.0); source: [`4d0ca60d3c24`](https://github.com/pgsty/silo-console/commit/4d0ca60d3c2429db0a673f02cbe7c505e09d8a34).

[Full Changelog](https://github.com/pgsty/silo-console/blob/4d0ca60d3c2429db0a673f02cbe7c505e09d8a34/CHANGELOG.md) · [Changes since v2.7.2](https://github.com/pgsty/silo-console/compare/v2.7.2...v2.8.0) · [Compatibility notes](/compatibility/console/#release-280) · [Downloads](/download/#console)

## Configuration, Object Browser, and UI repairs {#overview}

- **Safe API configuration saves ([PR #94](https://github.com/pgsty/silo-console/pull/94), `c173d1c4c`, fixes [#92](https://github.com/pgsty/silo-console/issues/92)):** The API settings form uses SILO's `replication_max_workers` setting, omits retired keys, keeps read-only environment overrides out of writes, and saves only changed supported settings — preventing an unrelated configuration save from overwriting the CORS allowlist.
- **Windows long-path downloads and rename dialog ([PR #91](https://github.com/pgsty/silo-console/pull/91), [#94](https://github.com/pgsty/silo-console/pull/94), `4a32a2b20`, `eb7d52a35`):** Removes the dead 200-character early return on Windows clients, evaluates the Windows filename prompt against the leaf filename, keeps the selected object's full key and explicit version ID, and forwards the custom filename as `override_file_name`.
- **Long filenames in Object details header ([PR #96](https://github.com/pgsty/silo-console/pull/96), `b2da37c6a`, refs [SILO #367](https://github.com/pgsty/silo/issues/367)):** Allows the nested title flex item to shrink so long filenames ellipsize cleanly inside the Object details header on desktop and mobile; hovering reveals the full filename, and the Name field under Object Info displays the complete name on touch devices.
- **LDAP and OpenID environment-override tooltips ([PR #94](https://github.com/pgsty/silo-console/pull/94), `dcdb3a320`, fixes [#93](https://github.com/pgsty/silo-console/issues/93)):** Keeps environment-controlled LDAP and OpenID field icons aligned with their tooltips at narrow widths without overriding hidden native descriptions, retaining keyboard accessibility.

## Frontend security, Go dependencies, and toolchain {#dependencies}

- **Reproducible frontend rebuild:** Rebuilt twice from the immutable Yarn `4.13.0` lockfile on Node `24.22.1` (verified byte-identical) with **DOMPurify `3.5.1`** ([PR #99](https://github.com/pgsty/silo-console/pull/99), clearing production DOMPurify advisories) and **React Router `7.18.7`** ([PR #96](https://github.com/pgsty/silo-console/pull/96)).
- **Coordinated Go stack ([PR #95](https://github.com/pgsty/silo-console/pull/95), [#103](https://github.com/pgsty/silo-console/pull/103)):** Built with **Go `1.27.4`**, **[silo-pkg v3.17.0](/release/pkg-3.17.0/)**, **[mcli 20261206](/release/mcli-20261206/)** (`v0.0.0-20261205115855-81296ef3fe79`), upstream `minio-go/v7` (`e5ff8843d678`), `go-swagger v0.36.8` regenerated API bindings, `pgx/v5 v5.13.0`, `golang.org/x/crypto v0.59.0`, `golang.org/x/net v0.63.0`, and `klauspost/compress` (`fd36c55f3dcc`).

**Upgrade note:** Upgrading standalone Console does not replace the embedded Console inside an older SILO Server binary; [SILO Server 20261112](/release/silo-20261112/) continues to embed Console `v2.7.2` until [SILO Server 20261206](/release/silo-20261206/) is published.

## Verification and credits {#verification}

- Commit [`4d0ca60d3c24`](https://github.com/pgsty/silo-console/commit/4d0ca60d3c2429db0a673f02cbe7c505e09d8a34) passed the [Required matrix](https://github.com/pgsty/silo-console/actions/runs/47522004377), [Vulnerability Check](https://github.com/pgsty/silo-console/actions/runs/47522004415), and [GoReleaser tag build](https://github.com/pgsty/silo-console/actions/runs/47524020790) (44 staged Draft Release assets), plus double-build frontend reproducibility and Playwright release-version metadata checks (`RELEASE_METADATA_MUST_BE_FINAL=1`).
- Thanks to [@m-aziz-algullu](https://github.com/m-aziz-algullu) for the Windows long-path download fix ([#91](https://github.com/pgsty/silo-console/pull/91)) and [@cod3mas0n](https://github.com/cod3mas0n) for the Object details overflow report ([SILO #367](https://github.com/pgsty/silo/issues/367)). See the [contributor record](/about/contributors/).
