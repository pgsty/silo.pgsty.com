---
title: "silo-pkg 3.17.3: Key-Scoped KMS Authorization, Strict Wildcard Validation, and IAM Bucket Matching"
linkTitle: "pkg 3.17.3"
date: 2026-12-07T07:00:00+08:00
publishDate: 2026-12-05T00:00:00+08:00
author: "SILO"
description: "silo-pkg 3.17.3 enforces literal KMS key resources, rejects ambiguous star-prefixed unqualified wildcards, isolates S3, S3 Tables, and KMS namespaces across admin:* and NotAction, refines IAM bucket resource matching, aligns SSE-KMS conditions, and refreshes Go 1.27.4 dependencies."
tags: [Release, Policy, Security, Dependencies]
weight: 1
url: "/release/pkg-3.17.3/"
aliases: [/blog/release/pkg-3.17.3/]
---

**silo-pkg v3.17.3** ([`69d06355f82b`](https://github.com/pgsty/silo-pkg/commit/69d06355f82ba891824278f25721edfa9e29d69f)) is a source-only module release of `github.com/pgsty/silo-pkg/v3` requiring **Go `1.27.4`**, following [v3.16.1](/release/pkg-3.16.1/). **[SILO Server 20261207](/release/silo-20261207/)** (`20261207070000`), **[Console 2.8.2](/release/console-2.8.2/)**, and **[mcli 20261207](/release/mcli-20261207/)** (`20261207070000`) select this release.

[Source tag](https://github.com/pgsty/silo-pkg/tree/v3.17.3) · [Changelog](https://github.com/pgsty/silo-pkg/blob/69d06355f82ba891824278f25721edfa9e29d69f/CHANGELOG.md) · [Design record](/blog/design/kms-key-scope-and-iam-matching/) · [Changes since v3.16.1](https://github.com/pgsty/silo-pkg/compare/v3.16.1...v3.17.3)

## Key-scoped KMS policies, strict wildcards, and namespace isolation {#kms-policies}

- **Literal KMS key-scoped authorization (`44aa961`):** KMS key creation and status checks (`kms:CreateKey`, `kms:KeyStatus`, and legacy `admin:KMSCreateKey` / `admin:KMSKeyStatus`) evaluate `Resource` and `NotResource` against the effective key identifier literally without filesystem path normalization (supporting exact names such as `arn:minio:kms:::team-a` and KMS ARN wildcards such as `arn:minio:kms:::team-*` or `arn:minio:kms:::*`, while rejecting `/`). Consuming servers pass the effective key name (including `GlobalKMS.DefaultKey` on default-key status requests), as delivered in [SILO Server 20261207](/release/silo-20261207/) (`1dfbdd27a`).
- **Deterministic star-prefix parsing and unqualified wildcard rejection (`69d0635`):** `ParseResource` resolves star-prefixed resource strings deterministically without map-order sensitivity. Strict IAM, custom bucket-policy (`BucketPolicy.ValidateStrict`), and batch job validation rejects invalid KMS key resources, statements mixing `Resource` and `NotResource`, and ambiguous unqualified star-prefixed resources (such as `*-prod` or repeated `***` global wildcards). Stored policies remain loadable and fail closed (`Allow` grants nothing; `Deny` stays active when principal, action, and conditions match).
- **`admin:*` and `NotAction` resource namespace isolation (`8258c0c`, `188b852`, `69d0635`):** Isolates S3 bucket ARNs (`arn:aws:s3:::...`), S3 Tables ARNs, and KMS key ARNs (`arn:minio:kms:::...`) across wildcard `admin:*` and `NotAction` statements so bucket-scoped `Deny` or `NotResource` rules do not block KMS key actions and vice versa, while `BucketPolicy.ValidateStrict` rejects unsupported non-S3 `NotAction` entries.

## IAM bucket matching and SSE-KMS conditions {#policy-matching}

- **IAM bucket-level resource matching ([PR #17](https://github.com/pgsty/silo-pkg/pull/17), `ad84f9a`, `9d7ff44`):** Bucket-level IAM statements match bucket name patterns against bare bucket names in both `Resource` and `NotResource`, while preserving object resource scope, KMS key resource separation, [SN-2026-004](/about/security-advisories/#sn-2026-004) sensitive bucket-write restrictions (protected `Allow` grants must match both `"bucket/"` and `"bucket"`, and `Deny` `NotResource` exclusions are not widened), and the historical matcher when `MINIO_API_LEGACY_BUCKET_RESOURCE_MATCH=on` is set.
- **SSE-KMS key-name condition comparison ([PR #16](https://github.com/pgsty/silo-pkg/pull/16), `7301d03`):** `s3:x-amz-server-side-encryption-aws-kms-key-id` string and wildcard conditions strip one literal `arn:aws:kms:` prefix from request and policy values before comparison, supporting key names that contain colons while keeping stored policy spelling intact.

## Toolchain and dependency updates {#dependencies}

| Module / Toolchain                          | v3.16.1                                 | v3.17.3                                 |
| ------------------------------------------- | --------------------------------------- | --------------------------------------- |
| Go toolchain                                | `1.27.4`                                | `1.27.4`                                |
| `github.com/minio/minio-go/v7`              | `v7.4.2-0.20261025165926-320af050c445`  | `v7.4.2-0.20261201125331-e5ff8843d678`  |
| `github.com/go-ldap/ldap/v3`                | `v3.4.15`                               | `v3.4.16-0.20261126181651-596b9ca7dc3e` |
| `go.etcd.io/etcd/client/v3`                 | `v3.7.3`                                | `v3.7.4`                                |
| `golang.org/x/crypto`                       | `v0.58.1-0.20261009181718-2f1f834330b2` | `v0.59.0`                               |
| `golang.org/x/net`                          | `v0.62.0`                               | `v0.63.0`                               |
| `github.com/grpc-ecosystem/grpc-gateway/v2` | `v2.33.0`                               | `v2.34.0`                               |
| `github.com/goccy/go-json`                  | `v0.11.2`                               | `v0.12.0`                               |
{.wide .expand}

The selected upstream `minio-go` revision (`e5ff8843d678`) checks declared upload lengths on streaming `Core` object and multipart uploads and delivers terminal `ListIncompleteUploads` errors under backpressure (`d7d7b7a`). The `go-ldap/ldap/v3` revision (`596b9ca7dc3e`) brings filter and distinguished-name parsing fixes (`98d9056`), and `golang.org/x/crypto v0.59.0` carries forward the previously pinned security fix in a tagged release.

```sh
go get github.com/pgsty/silo-pkg/v3@v3.17.3
go mod tidy
```

This is a source-only module release; consuming applications must select `v3.17.3`, rebuild with Go 1.27.4, and pass their integration tests. See the [component matrix](/compatibility/versions/#pkg-3-17-3) for adoption across the PGSTY stack.

## Verification {#verification}

Tag `v3.17.3` points to [`69d06355f82b`](https://github.com/pgsty/silo-pkg/commit/69d06355f82ba891824278f25721edfa9e29d69f). Validated by [Go and race tests](https://github.com/pgsty/silo-pkg/actions/runs/47717326401), [Live LDAP integration](https://github.com/pgsty/silo-pkg/actions/runs/47717326344), and [VulnCheck](https://github.com/pgsty/silo-pkg/actions/runs/47717326435).

[Source tag](https://github.com/pgsty/silo-pkg/tree/v3.17.3) · [Changelog](https://github.com/pgsty/silo-pkg/blob/69d06355f82ba891824278f25721edfa9e29d69f/CHANGELOG.md) · [Previous version v3.16.1](/release/pkg-3.16.1/) · [Changes since v3.16.1](https://github.com/pgsty/silo-pkg/compare/v3.16.1...v3.17.3)
