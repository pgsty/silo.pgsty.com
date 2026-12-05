---
title: "silo-pkg 3.17.0：KMS 密钥级鉴权、IAM 桶资源匹配与 SSE-KMS 条件比对"
linkTitle: "pkg 3.17.0"
date: 2026-12-04T22:44:00+08:00
author: "SILO"
description: "silo-pkg 3.17.0 对 KMS 管理动作强制按字面密钥资源鉴权、完善 IAM 桶级资源匹配、统一 SSE-KMS 密钥条件比对，并刷新 S3 SDK、LDAP、etcd 与 x/* 依赖。"
tags: [Release, Security, Dependencies]
weight: 1
url: "/zh/release/pkg-3.17.0/"
aliases: [/blog/release/pkg-3.17.0/]
---

**silo-pkg v3.17.0 已正式发布。** 本版本是 `github.com/pgsty/silo-pkg/v3` 继 [v3.16.1](/zh/release/pkg-3.16.1/) 之后的纯源码模块发布。标签：[`v3.17.0`](https://github.com/pgsty/silo-pkg/releases/tag/v3.17.0)；源码提交：[`32f9d62580dc`](https://github.com/pgsty/silo-pkg/commit/32f9d62580dcc6cae808b94bc7f2e927927f09de)；最低 Go 版本：**Go 1.27.4**。[mcli 20261206](/zh/release/mcli-20261206/) 与 [Console 2.8.0](/zh/release/console-2.8.0/) 已采用 `v3.17.0`；已发布的 [SILO Server 20261112](/zh/release/silo-20261112/) 及更早制品在重新构建发布前仍保留原有模块版本。

[GitHub Release](https://github.com/pgsty/silo-pkg/releases/tag/v3.17.0) · [变更日志](https://github.com/pgsty/silo-pkg/blob/32f9d62580dcc6cae808b94bc7f2e927927f09de/CHANGELOG.md) · [设计记录](/zh/blog/design/kms-key-scope-and-iam-matching/) · [自 v3.16.1 变更对比](https://github.com/pgsty/silo-pkg/compare/v3.16.1...v3.17.0)

## KMS 策略升级说明 {#kms-policies}

KMS 密钥创建与状态查询——涵盖 `kms:CreateKey` / `kms:KeyStatus` 与旧管理动作 `admin:KMSCreateKey` / `admin:KMSKeyStatus`——现在针对实际选定的密钥标识按字面匹配评估 `Resource` 与 `NotResource`，不再做路径规整（`44aa961`）。

- **升级服务端前请先核对现有 KMS 策略**：授予密钥创建或状态查询权限的策略必须声明与目标密钥匹配的 KMS 资源（例如 `arn:minio:kms:::team-a` 指定密钥 `team-a`，或 `arn:minio:kms:::*` 匹配全部密钥）。
- **新策略严格写入、旧策略兼容加载**：创建或更新 KMS 管理策略时会拒绝非法密钥资源及混用 `Resource`/`NotResource` 的语句。磁盘上已有的历史策略仍可正常加载，但其中的非法资源项既不能授权，也不能把密钥从显式 `Deny` 中豁免。
- **服务端集成前提**：集成 `v3.17.0` 的服务端必须向策略评估器传入实际生效的密钥名（包括默认密钥状态查询对应的 `GlobalKMS.DefaultKey`），`pgsty/silo` `main` 分支已完成配套适配（`1dfbdd27a`）。

## IAM 桶级资源匹配与 SSE-KMS 条件比对 {#policy-matching}

- **IAM 桶级资源匹配（[PR #17](https://github.com/pgsty/silo-pkg/pull/17)，`ad84f9a`、`9d7ff44`）**：桶级 IAM 语句在 `Resource` 与 `NotResource` 中均按裸桶名匹配模式，同时保留对象级资源范围、KMS 密钥资源隔离、[SN-2026-004](/zh/about/security-advisories/#sn-2026-004) 敏感桶写保护（受保护 `Allow` 仍须同时匹配 `"bucket/"` 与 `"bucket"`，且不扩大 `Deny` 的 `NotResource` 豁免），并保留 `MINIO_API_LEGACY_BUCKET_RESOURCE_MATCH=on` 历史匹配开关。
- **SSE-KMS 密钥名条件比对（[PR #16](https://github.com/pgsty/silo-pkg/pull/16)，`7301d03`）**：评估 `s3:x-amz-server-side-encryption-aws-kms-key-id` 字符串与通配符条件时，对请求与策略值各自剥离一次字面 `arn:aws:kms:` 前缀后再比较，支持含冒号的密钥名并保持既有策略拼写不变。

## 工具链与依赖更新 {#dependencies}

| 模块 / 工具链                               | v3.16.1                                 | v3.17.0                                 |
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

选定的上游 `minio-go` 提交（`e5ff8843d678`）对流式 `Core` 对象与分段上传校验声明长度，并在背压下向活跃客户端传递 `ListIncompleteUploads` 终态错误（`d7d7b7a`）。`go-ldap/ldap/v3` 提交（`596b9ca7dc3e`）包含过滤器与 DN 解析修复（`98d9056`）。`golang.org/x/crypto v0.59.0` 将此前锁定的安全修复纳入正式标签版本。

```sh
go get github.com/pgsty/silo-pkg/v3@v3.17.0
go mod tidy
```

本版本仅发布 Go 源码模块；下游应用须显式升级至 `v3.17.0`、使用 Go 1.27.4 重新构建并通过集成测试。PGSTY 全栈采用进度见[组件版本矩阵](/zh/compatibility/versions/#pkg-3-17-0)。

## 验证记录 {#verification}

签名标签 `v3.17.0` 指向提交 [`32f9d62580dc`](https://github.com/pgsty/silo-pkg/commit/32f9d62580dcc6cae808b94bc7f2e927927f09de)，已通过 [Go 与竞态测试](https://github.com/pgsty/silo-pkg/actions/runs/47356803914)、[实时 LDAP 集成测试](https://github.com/pgsty/silo-pkg/actions/runs/47356803790)与 [VulnCheck](https://github.com/pgsty/silo-pkg/actions/runs/47356803734)。

[GitHub Release](https://github.com/pgsty/silo-pkg/releases/tag/v3.17.0) · [自 v3.16.1 变更对比](https://github.com/pgsty/silo-pkg/compare/v3.16.1...v3.17.0)
