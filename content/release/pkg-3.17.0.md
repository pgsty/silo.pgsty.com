---
title: "silo-pkg 3.17.0 · Policy evaluation for buckets and named KMS keys"
linkTitle: "silo-pkg 3.17.0"
date: 2026-12-04T00:00:00+08:00
author: "SILO"
description: "The December 4 release of silo-pkg updates IAM bucket matching, KMS key scoping and the upstream S3 client."
tags: [Release, Dependencies]
weight: 3
url: "/release/pkg-3.17.0/"
aliases: [/blog/release/pkg-3.17.0/]
---

The December 4 release of silo-pkg updates IAM bucket matching, KMS key scoping and the upstream S3 client. The source tag is `v3.17.0`.

[Source tag](https://github.com/pgsty/silo-pkg/tree/v3.17.0) · [32f9d62580dc](https://github.com/pgsty/silo-pkg/commit/32f9d62580dcc6cae808b94bc7f2e927927f09de) · [GitHub Releases](https://github.com/pgsty/silo-pkg/releases)

## Policy and dependency changes

Bucket-level IAM actions match the bucket name in both `Resource` and `NotResource`. Object-level resources keep their existing scope. SSE-KMS upload conditions compare the effective key name selected by SILO. Named KMS creation and status actions also evaluate policy resources for that key.

Before upgrading the server, check grants for named KMS actions and give each one resources matching the intended keys. Existing policies can be loaded. New policies are checked for valid key resources. The historical bucket matcher remains available through `MINIO_API_LEGACY_BUCKET_RESOURCE_MATCH`.

The module requires Go 1.27.4. It selects the upstream `github.com/minio/minio-go/v7` revision that validates the lengths of Core object and part uploads. The December server, Console and mcli select this already published library version. [Server source](https://github.com/pgsty/silo/tree/RELEASE.2026-12-06T00-00-00Z)
