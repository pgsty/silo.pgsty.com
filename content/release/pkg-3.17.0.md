---
title: "silo-pkg 3.17.0: Key-Scoped KMS Authorization, IAM Bucket Matching, and SSE-KMS Conditions"
linkTitle: "pkg 3.17.0"
date: 2026-12-04T22:44:00+08:00
author: "SILO"
description: "silo-pkg 3.17.0 enforces literal KMS key resources for named KMS actions, refines IAM bucket resource matching, aligns SSE-KMS condition key comparison, and refreshes S3 SDK, LDAP, etcd, and x/* dependencies."
tags: [Release, Security, Dependencies]
weight: 1
url: "/release/pkg-3.17.0/"
aliases: [/blog/release/pkg-3.17.0/]
---

**silo-pkg v3.17.0 is published.** It is a source-only release of `github.com/pgsty/silo-pkg/v3`, following [v3.16.1](/release/pkg-3.16.1/). Tag: [`v3.17.0`](https://github.com/pgsty/silo-pkg/releases/tag/v3.17.0); source: [`32f9d62580dc`](https://github.com/pgsty/silo-pkg/commit/32f9d62580dcc6cae808b94bc7f2e927927f09de); minimum Go version: **Go 1.27.4**. [mcli 20261206](/release/mcli-20261206/) and [Console 2.8.0](/release/console-2.8.0/) adopt `v3.17.0`; published [SILO Server 20261112](/release/silo-20261112/) and earlier application artifacts retain their original module versions until rebuilt.

[GitHub release](https://github.com/pgsty/silo-pkg/releases/tag/v3.17.0) · [Changelog](https://github.com/pgsty/silo-pkg/blob/32f9d62580dcc6cae808b94bc7f2e927927f09de/CHANGELOG.md) · [Design record](/blog/design/kms-key-scope-and-iam-matching/) · [Changes since v3.16.1](https://github.com/pgsty/silo-pkg/compare/v3.16.1...v3.17.0)

## Upgrading KMS policies {#kms-policies}

KMS key creation and status checks — both `kms:CreateKey` / `kms:KeyStatus` and the legacy `admin:KMSCreateKey` / `admin:KMSKeyStatus` actions — now enforce `Resource` and `NotResource` against the selected key identifier literally, without path normalization (`44aa961`).

- **Review existing grants before upgrading consuming servers:** Policies that grant KMS key creation or status inspection must specify KMS key resources matching the intended keys (for example `arn:minio:kms:::team-a` for the key named `team-a`, or `arn:minio:kms:::*` for all keys).
- **Strict write validation, compatible stored-policy loading:** New and updated KMS admin policies reject invalid key resources and statements mixing `Resource` and `NotResource`. Existing stored policies remain loadable, but invalid resource entries cannot grant access or exempt a key from an explicit `Deny`.
- **Server integration requirement:** Servers integrating `v3.17.0` must pass the effective key name (including `GlobalKMS.DefaultKey` for default-key status requests) to the policy evaluator, as implemented on `pgsty/silo` `main` (`1dfbdd27a`).

## IAM bucket matching and SSE-KMS conditions {#policy-matching}

- **IAM bucket-level resource matching ([PR #17](https://github.com/pgsty/silo-pkg/pull/17), `ad84f9a`, `9d7ff44`):** Bucket-level IAM statements now match bucket name patterns against bare bucket names in both `Resource` and `NotResource`, while preserving object resource scope, KMS key resource separation, [SN-2026-004](/about/security-advisories/#sn-2026-004) sensitive bucket-write restrictions (protected `Allow` grants must match both `"bucket/"` and `"bucket"`, and `Deny` `NotResource` exclusions are not widened), and the historical matcher when `MINIO_API_LEGACY_BUCKET_RESOURCE_MATCH=on` is set.
- **SSE-KMS key-name condition comparison ([PR #16](https://github.com/pgsty/silo-pkg/pull/16), `7301d03`):** `s3:x-amz-server-side-encryption-aws-kms-key-id` string and wildcard conditions strip one literal `arn:aws:kms:` prefix from request and policy values before comparison (preserving key names that contain colons and stored policy spelling).

## Toolchain and dependency updates {#dependencies}

| Module / Toolchain                          | v3.16.1                                 | v3.17.0                                 |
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

The selected upstream `minio-go` revision (`e5ff8843d678`) checks declared upload lengths on streaming `Core` object and multipart uploads and delivers terminal `ListIncompleteUploads` errors under backpressure (`d7d7b7a`). The `go-ldap/ldap/v3` revision (`596b9ca7dc3e`) brings filter and distinguished-name parsing fixes (`98d9056`). `golang.org/x/crypto v0.59.0` carries forward the previously pinned fix in a tagged release.

```sh
go get github.com/pgsty/silo-pkg/v3@v3.17.0
go mod tidy
```

This is a source-only module release; consuming applications must select `v3.17.0`, rebuild with Go 1.27.4, and pass their integration tests. See the [component matrix](/compatibility/versions/#pkg-3-17-0) for adoption across the PGSTY stack.

## Verification {#verification}

Signed tag `v3.17.0` points to [`32f9d62580dc`](https://github.com/pgsty/silo-pkg/commit/32f9d62580dcc6cae808b94bc7f2e927927f09de). Validated by [Go and race tests](https://github.com/pgsty/silo-pkg/actions/runs/47356803914), [Live LDAP integration](https://github.com/pgsty/silo-pkg/actions/runs/47356803790), and [VulnCheck](https://github.com/pgsty/silo-pkg/actions/runs/47356803734).

[GitHub release](https://github.com/pgsty/silo-pkg/releases/tag/v3.17.0) · [Changes since v3.16.1](https://github.com/pgsty/silo-pkg/compare/v3.16.1...v3.17.0)
