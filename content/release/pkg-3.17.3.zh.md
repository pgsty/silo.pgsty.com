---
title: "silo-pkg 3.17.3：KMS 密钥级鉴权、无前缀通配严格拦截与 IAM 桶资源匹配"
linkTitle: "pkg 3.17.3"
date: 2026-12-07T07:00:00+08:00
publishDate: 2026-12-05T00:00:00+08:00
author: "SILO"
description: "silo-pkg 3.17.3 对 KMS 管理动作强制执行字面密钥资源鉴权、严格拦截有歧义的无前缀星号通配资源、在 admin:* 与 NotAction 语句中隔离 S3／S3 Tables／KMS 资源命名空间、完善 IAM 桶级资源匹配、统一 SSE-KMS 条件比对，并刷新 Go 1.27.4 依赖栈。"
tags: [Release, Policy, Security, Dependencies]
weight: 1
url: "/zh/release/pkg-3.17.3/"
aliases: [/blog/release/pkg-3.17.3/]
---

**silo-pkg v3.17.3**（[`69d06355f82b`](https://github.com/pgsty/silo-pkg/commit/69d06355f82ba891824278f25721edfa9e29d69f)）是 `github.com/pgsty/silo-pkg/v3` 继 [v3.16.1](/zh/release/pkg-3.16.1/) 之后的纯源码模块发布，要求 **Go `1.27.4`**。**[SILO Server 20261207](/zh/release/silo-20261207/)**（`20261207070000`）、**[Console 2.8.2](/zh/release/console-2.8.2/)** 与 **[mcli 20261207](/zh/release/mcli-20261207/)**（`20261207070000`）均正式选用此版本。

[源码标签](https://github.com/pgsty/silo-pkg/tree/v3.17.3) · [变更日志](https://github.com/pgsty/silo-pkg/blob/69d06355f82ba891824278f25721edfa9e29d69f/CHANGELOG.md) · [设计记录](/zh/blog/design/kms-key-scope-and-iam-matching/) · [自 v3.16.1 变更对比](https://github.com/pgsty/silo-pkg/compare/v3.16.1...v3.17.3)

## KMS 密钥级鉴权、无前缀通配严格拦截与命名空间隔离 {#kms-policies}

- **字面 KMS 密钥级管理鉴权（`44aa961`）：** KMS 密钥创建与状态查询（`kms:CreateKey`、`kms:KeyStatus` 及旧管理动作 `admin:KMSCreateKey` / `admin:KMSKeyStatus`）针对实际选定的密钥标识按字面匹配评估 `Resource` 与 `NotResource`，不做文件系统路径规整（支持 `arn:minio:kms:::team-a` 精确密钥及 `arn:minio:kms:::team-*`、`arn:minio:kms:::*` 通配模式，拒绝含 `/` 的资源）。下游服务端向策略评估器传入实际生效密钥名（含默认密钥状态查询对应的 `GlobalKMS.DefaultKey`），已在 [SILO Server 20261207](/zh/release/silo-20261207/)（`1dfbdd27a`）中配套交付。
- **确定性星号前缀解析与无前缀通配拦截（`69d0635`）：** `ParseResource` 以确定性顺序解析星号前缀资源字符串，消除哈希表迭代顺序影响。新建或更新 IAM 策略、自定义存储桶策略（`BucketPolicy.ValidateStrict`）与批处理作业时，严格拒绝非法 KMS 资源、混用 `Resource`/`NotResource` 语句以及有歧义的无前缀星号资源（如 `*-prod` 或重复星号 `***`）；历史已存策略保持可加载并按保守边界求值（`Allow` 不授权，`Deny` 在主体、动作与条件匹配时继续生效）。
- **`admin:*` 与 `NotAction` 资源命名空间隔离（`8258c0c`、`188b852`、`69d0635`）：** 在 `admin:*` 通配与 `NotAction` 语句中清晰隔离 S3 存储桶 ARN（`arn:aws:s3:::...`）、S3 Tables ARN 与 KMS 密钥 ARN（`arn:minio:kms:::...`），避免桶级 `Deny` 或 `NotResource` 规则误拒 KMS 密钥动作，同时 `BucketPolicy.ValidateStrict` 拒绝不受支持的非 S3 桶策略 `NotAction` 条目。

## IAM 桶级资源匹配与 SSE-KMS 条件比对 {#policy-matching}

- **IAM 桶级资源匹配（[PR #17](https://github.com/pgsty/silo-pkg/pull/17)，`ad84f9a`、`9d7ff44`）：** 桶级 IAM 语句在 `Resource` 与 `NotResource` 中均按裸桶名匹配模式，同时保留对象级资源范围、KMS 密钥资源隔离、[SN-2026-004](/zh/about/security-advisories/#sn-2026-004) 敏感桶写保护（受保护 `Allow` 仍须同时匹配 `"bucket/"` 与 `"bucket"`，且不扩大 `Deny` 的 `NotResource` 豁免），并保留 `MINIO_API_LEGACY_BUCKET_RESOURCE_MATCH=on` 历史匹配开关。
- **SSE-KMS 密钥名条件比对（[PR #16](https://github.com/pgsty/silo-pkg/pull/16)，`7301d03`）：** 评估 `s3:x-amz-server-side-encryption-aws-kms-key-id` 字符串与通配符条件时，对请求与策略值各自剥离一次字面 `arn:aws:kms:` 前缀后再比较，支持含冒号的密钥名并保持既有策略拼写不变。

## 工具链与依赖更新 {#dependencies}

| 模块 / 工具链                               | v3.16.1                                 | v3.17.3                                 |
| ------------------------------------------- | --------------------------------------- | --------------------------------------- |
| Go 工具链                                   | `1.27.4`                                | `1.27.4`                                |
| `github.com/minio/minio-go/v7`              | `v7.4.2-0.20261025165926-320af050c445`  | `v7.4.2-0.20261201125331-e5ff8843d678`  |
| `github.com/go-ldap/ldap/v3`                | `v3.4.15`                               | `v3.4.16-0.20261126181651-596b9ca7dc3e` |
| `go.etcd.io/etcd/client/v3`                 | `v3.7.3`                                | `v3.7.4`                                |
| `golang.org/x/crypto`                       | `v0.58.1-0.20261009181718-2f1f834330b2` | `v0.59.0`                               |
| `golang.org/x/net`                          | `v0.62.0`                               | `v0.63.0`                               |
| `github.com/grpc-ecosystem/grpc-gateway/v2` | `v2.33.0`                               | `v2.34.0`                               |
| `github.com/goccy/go-json`                  | `v0.11.2`                               | `v0.12.0`                               |
{.wide .expand}

选定的上游 `minio-go` 提交（`e5ff8843d678`）对流式 `Core` 对象与分段上传校验声明长度，并在背压下向活跃客户端传递 `ListIncompleteUploads` 终态错误（`d7d7b7a`）。`go-ldap/ldap/v3` 提交（`596b9ca7dc3e`）包含过滤器与 DN 解析修复（`98d9056`），`golang.org/x/crypto v0.59.0` 将此前锁定的安全修复纳入正式标签版本。

```sh
go get github.com/pgsty/silo-pkg/v3@v3.17.3
go mod tidy
```

本版本仅发布 Go 源码模块；下游应用须显式升级至 `v3.17.3`、使用 Go 1.27.4 重新构建并通过集成测试。PGSTY 全栈采用关系见[组件版本矩阵](/zh/compatibility/versions/#pkg-3-17-3)。

## 验证记录 {#verification}

标签 `v3.17.3` 指向提交 [`69d06355f82b`](https://github.com/pgsty/silo-pkg/commit/69d06355f82ba891824278f25721edfa9e29d69f)，已通过 [Go 与竞态测试](https://github.com/pgsty/silo-pkg/actions/runs/47717326401)、[实时 LDAP 集成测试](https://github.com/pgsty/silo-pkg/actions/runs/47717326344)与 [VulnCheck](https://github.com/pgsty/silo-pkg/actions/runs/47717326435)。

[源码标签](https://github.com/pgsty/silo-pkg/tree/v3.17.3) · [变更日志](https://github.com/pgsty/silo-pkg/blob/69d06355f82ba891824278f25721edfa9e29d69f/CHANGELOG.md) · [上一版 v3.16.1](/zh/release/pkg-3.16.1/) · [自 v3.16.1 变更对比](https://github.com/pgsty/silo-pkg/compare/v3.16.1...v3.17.3)
