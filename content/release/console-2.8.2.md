---
title: "SILO Console 2.8.2: Strict Bucket Policy Validation, Go Default TLS Key Exchange, and UI Polish"
linkTitle: "Console 2.8.2"
date: 2026-12-07T07:00:00+08:00
publishDate: 2026-12-05T00:00:00+08:00
author: "SILO"
description: "Console 2.8.2 enforces strict wildcard resource and NotAction validation on custom bucket policy writes via BucketPolicy.ValidateStrict, adopts Go default TLS key exchanges on inbound HTTPS, saves only changed supported API settings, fixes Windows deep-path downloads and responsive Buckets/Object/IDP layouts, and upgrades to silo-pkg v3.17.3 and mcli 20261207070000."
tags: [Release, Console, Security, SILO]
draft: false
weight: 1
url: "/release/console-2.8.2/"
aliases: [/blog/release/console-2.8.2/]
---

**SILO Console 2.8.2** (`v2.8.2`, commit [`2e9e7c17f5ef`](https://github.com/pgsty/silo-console/commit/2e9e7c17f5efe584b9119f51d498b7284eaa2f5e)) follows [2.7.2](/release/console-2.7.2/) and runs either standalone or as the embedded Console in **[SILO Server 20261207](/release/silo-20261207/)** (`RELEASE.2026-12-07T07-00-00Z`).

[Source tag](https://github.com/pgsty/silo-console/tree/v2.8.2) · [Full changelog](https://github.com/pgsty/silo-console/blob/v2.8.2/CHANGELOG.md) · [Changes since v2.7.2](https://github.com/pgsty/silo-console/compare/v2.7.2...v2.8.2) · [SILO 20261207 release notes](/release/silo-20261207/) · [Compatibility notes](/compatibility/console/#release-282) · [Downloads](/download/#console)

## Policy validation, inbound HTTPS TLS, and administration safety {#tls-settings}

- **Strict custom bucket-policy validation ([silo-pkg v3.17.3](/release/pkg-3.17.3/)):** Enforces `BucketPolicy.ValidateStrict` on custom bucket-policy writes alongside IAM policy writes, rejecting ambiguous unqualified star-prefixed resources (such as `*bucktest1*` or `***`) and unsupported non-S3 `NotAction` entries (such as `admin:*` or `kms:*`) while keeping existing stored policies loadable and failing closed on ambiguous wildcards.
- **Go default TLS key exchange groups on inbound HTTPS ([#104](https://github.com/pgsty/silo-console/pull/104)):** Removes the legacy `CurveP256`-only curve pin from the inbound HTTPS Console listener so both standalone and embedded Console servers negotiate Go's default TLS key exchange preferences (`X25519MLKEM768` hybrid post-quantum key exchange plus classical ECDHE curves under Go `1.27.4`, honoring `GODEBUG=tlsmlkem=0` and `GODEBUG=tlssecpmlkem=0`), matching the SILO S3 API listener and outbound Console HTTPS connections. TLS 1.2 minimum and explicit TLS 1.2 ECDHE cipher suites remain enforced. See the [TLS design record](/blog/design/go127-tls-oidc-discovery/).
- **Safe API configuration updates ([#92](https://github.com/pgsty/silo-console/issues/92), [PR #94](https://github.com/pgsty/silo-console/pull/94)):** Saves only modified, supported `api` configuration keys instead of resubmitting every field on the form. Updating `replication_workers` or another individual setting preserves `cors_allow_origin` allowlists and active environment variable overrides.

## Object browser, responsive tables, and dialogs {#ui-fixes}

- **Windows deep-path downloads and custom download filenames ([PR #91](https://github.com/pgsty/silo-console/pull/91), [PR #94](https://github.com/pgsty/silo-console/pull/94)):** Fixes downloads from deep object prefixes on Windows so Console requests the selected object key and version ID cleanly and passes the exact filename entered in the **Download As** dialog (`override_file_name`) without corrupting path separators.
- **Object details long-filename containment ([PR #96](https://github.com/pgsty/silo-console/pull/96), [SILO #367](https://github.com/pgsty/silo/issues/367)):** Constrains long uninterrupted object names with ellipsis inside the Object details drawer header on desktop and mobile widths while exposing the full key on hover.
- **Container-width Buckets table columns and scrollbar gutters ([#98](https://github.com/pgsty/silo-console/pull/98)):** Sizes **Buckets** table columns to the available container width rather than the full viewport, reserves font-relative numeric width for sorted **Objects** and **Current size** columns, and keeps header and body scrollbar gutters aligned as lists grow or filter.
- **LDAP and OpenID tooltip alignment ([#93](https://github.com/pgsty/silo-console/issues/93), [PR #94](https://github.com/pgsty/silo-console/pull/94)):** Keeps environment-controlled LDAP and OpenID Connect configuration fields aligned with their status tooltips at narrow widths while retaining keyboard focus access to the indicators.
- **Modal early-dismissal retention:** Retains the opening modal dialog instance when `Escape` is pressed during the opening layout commit, preventing stateful business dialogs from unmounting and remounting mid-dismissal while preserving exit fade transitions and trigger focus restoration.

## Toolchain, dependencies, and upgrades {#dependencies}

- **Frontend and Go dependency updates ([PR #95](https://github.com/pgsty/silo-console/pull/95), [PR #96](https://github.com/pgsty/silo-console/pull/96), [PR #99](https://github.com/pgsty/silo-console/pull/99)):** Rebuilds the embedded frontend (`2.8.2`) from the immutable lockfile with Node `24.22.1`, **DOMPurify `3.5.1`**, and **React Router `7.18.7`**; refreshes Go modules and regenerates OpenAPI bindings with `go-swagger v0.36.8`; and adopts **[silo-pkg v3.17.3](/release/pkg-3.17.3/)**, **[mcli 20261207070000](/release/mcli-20261207/)** (`3713ca1e713e`), and the verified upstream `minio-go/v7` Core upload revision (`v7.4.2-0.20261201125331-e5ff8843d678`) on **Go `1.27.4`**.
- **Upgrade notes:** Upgrading to [SILO Server 20261207](/release/silo-20261207/) updates the embedded Console to `v2.8.2` automatically. Standalone Console deployments can upgrade directly to `v2.8.2`; TLS clients or middleboxes that mishandle larger post-quantum `ClientHello` / `ServerHello` messages can disable hybrid key shares on the listener with `GODEBUG=tlsmlkem=0`. When upgrading `console usage-worker` from pre-`2.7.0` builds, stop older worker processes before starting `2.8.2` workers.

## Verification and community credits {#verification}

- Release checks cover Go unit and integration tests with SILO and PostgreSQL, frontend unit, accessibility and responsive layout checks across ten languages, VulnCheck, credits, replacements and artifact reproducibility. [CI results](https://github.com/pgsty/silo-console/actions)
- Multi-platform images are published as `docker.io/pgsty/silo-console:v2.8.2` and `docker.io/pgsty/silo-console:latest` (`sha256:5b7bd823e4997e6a4f030f80937b98ee73564858b502ffc45cdbf7271e2df411`) for `linux/amd64` and `linux/arm64`. GitHub Releases provides the Linux RPM/DEB/APK packages, executables and archives for six platforms, SPDX SBOMs, legal notices, and Cosign-signed SHA-256 manifests. [GitHub Release](https://github.com/pgsty/silo-console/releases/tag/v2.8.2) · [Docker tags](https://hub.docker.com/r/pgsty/silo-console/tags)
- Thanks to [@veteranbv](https://github.com/veteranbv) (inbound HTTPS Go default TLS key exchanges, [#104](https://github.com/pgsty/silo-console/pull/104)), [@wildhi](https://github.com/wildhi) (Buckets table container-width column sizing, [#98](https://github.com/pgsty/silo-console/pull/98)), [@m-aziz-algullu](https://github.com/m-aziz-algullu) (Windows long-path downloads, [#91](https://github.com/pgsty/silo-console/pull/91)), [@cod3mas0n](https://github.com/cod3mas0n) (Object details filename overflow report, [SILO #367](https://github.com/pgsty/silo/issues/367)), [@MikeVL](https://github.com/MikeVL) (API settings CORS preservation report, [#92](https://github.com/pgsty/silo-console/issues/92)), and [@abjoseph](https://github.com/abjoseph) (LDAP configuration layout report, [#93](https://github.com/pgsty/silo-console/issues/93)). See the [contributor record](/about/contributors/).
