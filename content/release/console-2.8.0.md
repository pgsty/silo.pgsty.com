---
title: "Console 2.8.0 · Object downloads and API settings"
linkTitle: "Console 2.8.0"
date: 2026-12-06T00:00:00+08:00
author: "SILO"
description: "Console 2.8.0 keeps long object names visible, downloads the selected version on Windows and preserves unrelated settings when saving API configuration."
tags: [Release, Console]
weight: 1
url: "/release/console-2.8.0/"
aliases: [/blog/release/console-2.8.0/]
---

Console 2.8.0 keeps long object names visible, downloads the selected version on Windows and preserves unrelated settings when saving API configuration. The source tag is `v2.8.0`.

[Source tag](https://github.com/pgsty/silo-console/tree/v2.8.0) · [4d0ca60d3c24](https://github.com/pgsty/silo-console/commit/4d0ca60d3c2429db0a673f02cbe7c505e09d8a34) · [Release build](https://github.com/pgsty/silo-console/actions/runs/47524020790) · [GitHub Releases](https://github.com/pgsty/silo-console/releases)

## Console changes

The Object details panel fits long filenames into its header on desktop and mobile. Hover over the title to read the full name. On Windows, downloads from deep prefixes use the selected key and version and honor the filename entered in the rename dialog. [Issue #367](https://github.com/pgsty/silo/issues/367)

Saving API settings sends only supported fields the operator changed, preserving the CORS allowlist and environment overrides. On narrow screens, LDAP and OpenID fields retain their tooltips and keyboard-accessible indicators.

## Embedded and standalone builds

The embedded frontend was rebuilt with Node 24.22.1 and Yarn 4.13.0 from the lockfile selecting DOMPurify 3.5.1. Standalone Console selects the mcli 20261206 source commit and silo-pkg v3.17.0. SILO Server embeds that Console commit. [mcli notes](/release/mcli-20261206/) · [Server notes](/release/silo-20261206/)

The multi-platform image `docker.io/pgsty/silo-console:v2.8.0` has index digest `sha256:1aec74ac97b8c5f6b574fefc93c4427ef985b2ad388745e401943d57f3d16205`.
