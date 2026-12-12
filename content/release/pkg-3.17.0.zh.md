---
title: "silo-pkg 3.17.0 · 桶资源匹配与具名 KMS 密钥授权"
linkTitle: "silo-pkg 3.17.0"
date: 2026-12-04T00:00:00+08:00
author: "SILO"
description: "12 月 4 日发布的 silo-pkg 3.17.0 调整桶级 IAM 和 KMS 密钥资源匹配，并更新上游 S3 客户端。"
tags: [Release, Dependencies]
weight: 3
url: "/zh/release/pkg-3.17.0/"
aliases: [/blog/release/pkg-3.17.0/]
---

12 月 4 日发布的 silo-pkg 3.17.0 调整桶级 IAM 和 KMS 密钥资源匹配，并更新上游 S3 客户端。 源码版本为 `v3.17.0`。

[源码标签](https://github.com/pgsty/silo-pkg/tree/v3.17.0) · [32f9d62580dc](https://github.com/pgsty/silo-pkg/commit/32f9d62580dcc6cae808b94bc7f2e927927f09de) · [GitHub Releases](https://github.com/pgsty/silo-pkg/releases)

## 策略与依赖变化

桶级 IAM 操作在 `Resource` 和 `NotResource` 中均按桶名匹配，对象级资源保留原有范围。SSE-KMS 上传条件按 SILO 选择的实际密钥名比较。创建具名 KMS 密钥和查询密钥状态时，也会核对该密钥对应的策略资源。

升级服务端前，请检查具名 KMS 操作的授权，为每项授权配置与目标密钥匹配的资源。已有策略仍可加载，新策略在创建时校验密钥资源。设置 `MINIO_API_LEGACY_BUCKET_RESOURCE_MATCH` 仍可使用历史桶匹配逻辑。

该模块要求 Go 1.27.4。采用的上游 `github.com/minio/minio-go/v7` 版本会检查 Core 对象上传和分片上传的长度。本次服务端、Console 和 mcli 均采用这个已发布的库版本。[服务端源码](https://github.com/pgsty/silo/tree/RELEASE.2026-12-06T00-00-00Z)
