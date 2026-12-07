---
title: "KMS Key-Scoped Authorization, IAM Bucket Resource Matching, and SSE-KMS Upload Conditions"
linkTitle: "KMS key scope & IAM matching"
date: 2026-12-05
author: "PGSTY SILO Maintainers"
description: "How silo-pkg v3.17.3 and SILO Server enforce literal KMS key resources, reject ambiguous unqualified wildcards, isolate S3, S3 Tables, and KMS namespaces across admin:* and NotAction, align IAM bucket resource matching without weakening SN-2026-004, and bind SSE-KMS upload conditions to effective encryption fields."
tags: [Design, Security, IAM, KMS, Encryption, SILO]
weight: 10
url: "/blog/design/kms-key-scope-and-iam-matching/"
---

**Shipped in [silo-pkg v3.17.3](/release/pkg-3.17.3/) (PR [#16](https://github.com/pgsty/silo-pkg/pull/16), [#17](https://github.com/pgsty/silo-pkg/pull/17), [`44aa961`](https://github.com/pgsty/silo-pkg/commit/44aa961), [`69d0635`](https://github.com/pgsty/silo-pkg/commit/69d06355f82ba891824278f25721edfa9e29d69f)) and [SILO Server 20261207](/release/silo-20261207/) ([PR #381](https://github.com/pgsty/silo/pull/381) `652006993`..`dfcf66c15`, [`1dfbdd27a`](https://github.com/pgsty/silo/commit/1dfbdd27a)).**

Three closely related policy-evaluation boundaries in `silo-pkg/v3/policy` and SILO's S3/KMS request handlers were hardened together for the December 2026 release wave: literal key-scoped authorization for KMS management actions, bare bucket-name matching across IAM `Resource` and `NotResource`, and single-source binding for SSE-KMS upload conditions.

## 1. Key-scoped KMS management authorization {#kms-key-scope}

Previously, KMS key creation (`kms:CreateKey`, legacy `admin:KMSCreateKey`) and key status inspection (`kms:KeyStatus`, legacy `admin:KMSKeyStatus`) did not consistently enforce KMS `Resource` / `NotResource` patterns against the effective key name across both dedicated `/minio/kms/v1/key/*` and legacy admin routes, and default-key status requests (where `?key-id` was omitted) could evaluate without passing `GlobalKMS.DefaultKey` as the resource.

`silo-pkg v3.17.3` (`44aa961`..`69d0635`) and SILO (`1dfbdd27a`) close both halves together:

- **Literal key comparison (with `*` / `?` wildcards):** `ResourceSet.matchesKMSKey` compares KMS key names verbatim (`r.match(key, key, values)`) instead of running `path.Clean`, because KMS key names are opaque identifiers rather than filesystem paths (`team-a/`, `./team-a`, and `other/../team-a` do not match `team-a`, and `/` is rejected in KMS key resources, while KMS ARN wildcards such as `arn:minio:kms:::team-*` and `arn:minio:kms:::*` continue to work).
- **Dedicated and legacy routes unified:** SILO resolves the effective key name (falling back to `GlobalKMS.DefaultKey` on status requests when `key-id` is empty) and authorizes `authorizeKMSKey` against that key **before** invoking `GlobalKMS`.
- **Strict policy writes, fail-closed legacy reads, unqualified wildcard rejection, and `admin:*` / `NotAction` namespace separation (`v3.17.3`):** On policy creation and updates, `validateAdmin` validates `Resource` and `NotResource` on `KMSCreateKeyAdminAction` / `KMSKeyStatusAdminAction` statements with `ResourceSet.ValidateKMS` and rejects statements mixing `Resource` and `NotResource` in the same KMS statement. `ParseResource` resolves star-prefixed resource strings deterministically without map-order sensitivity, and strict IAM, bucket-policy (`BucketPolicy.ValidateStrict`), and batch job validation rejects ambiguous unqualified star-prefixed resources (`*-prod`, `***`) and unsupported non-S3 bucket `NotAction` entries while keeping stored policies loadable (`Allow` grants nothing; `Deny` stays active). Across wildcard `admin:*` and `NotAction` statements, `silo-pkg v3.17.3` isolates S3 bucket ARNs (`arn:aws:s3:::...`), S3 Tables ARNs, and KMS key ARNs (`arn:minio:kms:::...`) so bucket-scoped `Deny` or `NotResource` rules do not block KMS key actions and vice versa. Malformed KMS ARNs in stored policies continue to fail closed (`invalidMatches = false` on `Allow` resources, `invalidMatches = true` on exclusions).
- **Release dependency floor:** `buildscripts/release-dependency-guard` raises SILO's minimum stable package floor from `v3.16.1` to `v3.17.3` so no stable SILO Server can ship without key-scoped KMS enforcement and `admin:*` namespace isolation.

> [!IMPORTANT]
> **Upgrade action for KMS policies:** Before upgrading to a Server integrating `silo-pkg v3.17.3`, review IAM policies granting `kms:CreateKey`, `kms:KeyStatus`, `admin:KMSCreateKey`, or `admin:KMSKeyStatus` and ensure they declare KMS key resources matching the intended keys (for example `arn:minio:kms:::team-a` or `arn:minio:kms:::*`).

## 2. IAM bucket-level resource matching {#iam-bucket-matching}

Historically, MinIO appended a trailing `/` to bucket-level IAM evaluation strings (`"mybucket/"`), which caused bare bucket ARNs (`arn:aws:s3:::mybucket`) to miss certain wildcard or `NotResource` patterns unless written with `/*`, while [SN-2026-004](/about/security-advisories/#sn-2026-004) withheld the trailing slash specifically on `Allow` grants for 12 sensitive bucket-mutation actions so object-only `arn:aws:s3:::mybucket/*` grants could not escalate to bucket administration.

`silo-pkg v3.17.3` (`ad84f9a`, `9d7ff44`, integrating upstream `minio/pkg#312`) refines `ResourceSet.matchIAMResource` for bucket-scoped S3 and bucket-admin actions (`args.ObjectName == "" && args.BucketName != ""`):

| Statement type                                                  | Action class                                                                                         | Matching rule (default, legacy flag off)            | Security invariant preserved                                                                                                                                                        |
| --------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------- | --------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `Allow` (`Resource`)                                            | 12 protected bucket mutations (`SN-2026-004`)                                                        | Must match **both** `"bucket/"` and bare `"bucket"` | Object-only `arn:aws:s3:::bucket/*` still cannot grant protected writes, and fixed-width patterns such as `mybucke?` cannot gain a brand-new grant that did not match historically. |
| `Deny` (`NotResource` exclusion)                                | 12 protected bucket mutations (`SN-2026-004`)                                                        | Checks historical `"bucket/"` only                  | A bare-name match can never widen a `NotResource` exception to weaken an explicit `Deny`.                                                                                           |
| Other bucket-level S3 / bucket-admin `Resource` & `NotResource` | Non-object bucket reads, `CreateBucket`, bucket-scoped `admin:*`, non-protected `Deny`/`NotResource` | Matches `"bucket/"` **or** bare `"bucket"`          | Bucket-level patterns match the bucket name cleanly in both `Resource` and `NotResource` without altering object requests or KMS key actions.                                       |
{.wide .expand}

Setting `MINIO_API_LEGACY_BUCKET_RESOURCE_MATCH=on` in the process environment before startup continues to restore the exact historical matcher across all statements.

## 3. SSE-KMS upload condition binding {#sse-kms-conditions}

Policies often restrict uploads using `s3:x-amz-server-side-encryption` and `s3:x-amz-server-side-encryption-aws-kms-key-id`. Previously, signed browser `POST` uploads carried encryption parameters in multipart form fields while condition evaluation inspected request headers, and string condition operators compared raw `arn:aws:kms:`-prefixed strings against unprefixed key names inconsistently.

- **Single effective source in SILO (`652006993`..`dfcf66c15`):** `getRequestConditionValues` reads `X-Amz-Server-Side-Encryption` and `X-Amz-Server-Side-Encryption-Aws-Kms-Key-Id` once from the exact source used by the encryption layer — HTTP request headers on `PUT`/`COPY`/multipart requests, and signed multipart form values on `POST` uploads — preserving presence and original spelling.
- **Canonical key-name comparison in `silo-pkg` (`7301d03`):** Both `stringFunc` and `stringLikeFunc` strip one literal `arn:aws:kms:` prefix (`kmsKeyName`) from request and policy values for `s3:x-amz-server-side-encryption-aws-kms-key-id` (with case-insensitive policy prefix handling for `*IgnoreCase` operators), allowing key names that themselves contain colons without rewriting stored policies.

## Regression coverage {#verification}

- **`silo-pkg`:** `policy/statement_bucketmutation_test.go`, KMS key-scope and wildcard/namespace policy tests (`44aa961`..`69d0635`), and SSE-KMS condition tests in `7301d03`, verified by [Go CI](https://github.com/pgsty/silo-pkg/actions/runs/47717326401), [LDAP CI](https://github.com/pgsty/silo-pkg/actions/runs/47717326344), and [VulnCheck](https://github.com/pgsty/silo-pkg/actions/runs/47717326435).
- **`silo`:** `cmd/kms-handlers_test.go` (`TestKMSHandlersCreateKey`, `TestKMSHandlersKeyStatus`), `cmd/bucket-policy_test.go`, signed `POST` form non-default KMS key tests (`79bb4d703`, `dfcf66c15`), and `buildscripts/release-dependency-guard/main_test.go`.

[silo-pkg v3.17.3 Release Notes](/release/pkg-3.17.3/) · [SILO 20261207 Release Notes](/release/silo-20261207/) · [SILO PR #381](https://github.com/pgsty/silo/pull/381) · [Commit `1dfbdd27a`](https://github.com/pgsty/silo/commit/1dfbdd27a) · [PBAC Reference](/administration/identity-access-management/policy-based-access-control/#bucket-and-object-resources)
