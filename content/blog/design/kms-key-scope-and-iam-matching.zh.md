---
title: "KMS 密钥级鉴权、IAM 桶资源匹配与 SSE-KMS 上传条件绑定"
linkTitle: "KMS 密钥范围与 IAM 匹配"
date: 2026-12-05
author: "PGSTY SILO 维护团队"
description: "说明 silo-pkg v3.17.3 与 SILO 服务端如何按字面密钥名强制 KMS 资源鉴权、拦截无前缀通配资源、在 admin:* 与 NotAction 语句中隔离 S3、S3 Tables 与 KMS 资源命名空间、在不削弱 SN-2026-004 的前提下修正 IAM 桶资源匹配，并将 SSE-KMS 上传条件绑定到实际加密字段。"
tags: [设计, 安全, IAM, KMS, 加密, SILO]
weight: 10
url: "/zh/blog/design/kms-key-scope-and-iam-matching/"
---

**已随 [silo-pkg v3.17.3](/zh/release/pkg/3.17.3/)（PR [#16](https://github.com/pgsty/silo-pkg/pull/16)、[#17](https://github.com/pgsty/silo-pkg/pull/17)、[`44aa961`](https://github.com/pgsty/silo-pkg/commit/44aa961)、[`69d0635`](https://github.com/pgsty/silo-pkg/commit/69d06355f82ba891824278f25721edfa9e29d69f)）与 [SILO Server 20261207](/zh/release/silo/20261207/)（[PR #381](https://github.com/pgsty/silo/pull/381) `652006993`..`dfcf66c15`、[`1dfbdd27a`](https://github.com/pgsty/silo/commit/1dfbdd27a)）正式交付。**

在 2026 年 12 月发布周期中，`silo-pkg/v3/policy` 与 SILO 服务端的 S3/KMS 处理器协同加固了三条紧密关联的策略评估边界：KMS 管理操作的字面密钥级资源鉴权、IAM `Resource` / `NotResource` 对桶名的精确匹配，以及 SSE-KMS 上传条件的单一来源绑定。

## 1. KMS 管理操作的密钥级鉴权 {#kms-key-scope}

此前，KMS 创建密钥（`kms:CreateKey` 及旧管理动作 `admin:KMSCreateKey`）与密钥状态查询（`kms:KeyStatus` 及旧管理动作 `admin:KMSKeyStatus`）在专用路由 `/minio/kms/v1/key/*` 与旧管理路由上未能统一按实际目标密钥评估 `Resource` / `NotResource`；省略 `?key-id` 查询默认密钥状态时，也可能未把 `GlobalKMS.DefaultKey` 传给策略评估器。

`silo-pkg v3.17.3`（`44aa961`..`69d0635`）与 SILO（`1dfbdd27a`）从两侧协同闭合该边界：

- **字面密钥名比对（保留 `*` / `?` 通配符）**：`ResourceSet.matchesKMSKey` 直接按字面值匹配密钥名（`r.match(key, key, values)`），不再做 `path.Clean` 路径规整，避免把不透明 KMS 密钥标识当作文件系统路径处理（`team-a/`、`./team-a` 与 `other/../team-a` 均不匹配 `team-a`，新写入的 KMS 密钥资源拒绝包含 `/`，而 `arn:minio:kms:::team-*` 与 `arn:minio:kms:::*` 等通配模式继续可用）。
- **专用路由与旧管理路由统一**：SILO 先解析实际生效的密钥名（当状态查询未传 `key-id` 时回退到 `GlobalKMS.DefaultKey`），并在调用 `GlobalKMS` **之前**统一经 `authorizeKMSKey` 完成资源鉴权。
- **新策略严格校验、历史策略 fail-closed 读取、无前缀通配拦截与 `admin:*` / `NotAction` 命名空间隔离（`v3.17.3`）**：写入或更新策略时，`validateAdmin` 对含 `KMSCreateKeyAdminAction` / `KMSKeyStatusAdminAction` 的语句调用 `ResourceSet.ValidateKMS` 校验 `Resource` 与 `NotResource`，且禁止在同一条 KMS 语句中混用 `Resource` 和 `NotResource`。`ParseResource` 以确定性顺序解析星号前缀资源字符串，IAM、存储桶策略（`BucketPolicy.ValidateStrict`）与批处理作业写入严格拒绝有歧义的无前缀星号资源（`*-prod`、`***`）及不受支持的非 S3 桶策略 `NotAction` 条目，同时保持存量策略可加载并保守求值（`Allow` 不授权，`Deny` 继续生效）。在 `admin:*` 通配与 `NotAction` 语句中，`silo-pkg v3.17.3` 隔离了 S3 桶 ARN（`arn:aws:s3:::...`）、S3 Tables ARN 与 KMS 密钥 ARN（`arn:minio:kms:::...`），避免桶级 `Deny` 或 `NotResource` 误拒 KMS 密钥动作。已存策略中的畸形 KMS 资源条目继续按安全闭合处理（`Allow` 路径 `invalidMatches = false`，排除路径 `invalidMatches = true`）。
- **发布依赖基线提升**：`buildscripts/release-dependency-guard` 将 SILO 稳定版最低 `silo-pkg` 要求由 `v3.16.1` 提升至 `v3.17.3`，确保稳定服务端同时携带 KMS 密钥级鉴权与 `admin:*` 命名空间隔离。

> [!IMPORTANT]
> **KMS 策略升级要求**：升级到集成 `silo-pkg v3.17.3` 的服务端之前，请核对授予 `kms:CreateKey`、`kms:KeyStatus`、`admin:KMSCreateKey` 或 `admin:KMSKeyStatus` 的现有 IAM 策略，确保其 `Resource` 匹配目标密钥（例如 `arn:minio:kms:::team-a` 或 `arn:minio:kms:::*`）。

## 2. IAM 桶级资源匹配 {#iam-bucket-matching}

历史上 MinIO 在评估桶级 IAM 请求时会给桶名追加末尾斜杠（`"mybucket/"`），导致纯桶 ARN（`arn:aws:s3:::mybucket`）在部分通配符或 `NotResource` 模式下无法命中；而 [SN-2026-004](/zh/about/security-advisories/#sn-2026-004) 针对 12 项敏感桶写操作的 `Allow` 授权撤掉了末尾斜杠，防止对象级 `arn:aws:s3:::mybucket/*` 越权修改桶配置。

`silo-pkg v3.17.3`（`ad84f9a`、`9d7ff44`，合并上游 `minio/pkg#312` 语义）在 `ResourceSet.matchIAMResource` 中对桶级 S3 与桶级管理动作（`args.ObjectName == "" && args.BucketName != ""`）给出精确分区：

| 语句类型                                           | 动作类别                                                                    | 匹配规则（默认关闭历史开关）                 | 保持的安全不变量                                                                                                                |
| -------------------------------------------------- | --------------------------------------------------------------------------- | -------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------- |
| `Allow`（`Resource`）                              | 12 项受保护桶写操作（`SN-2026-004`）                                        | 必须**同时**匹配 `"bucket/"` 与裸 `"bucket"` | 对象级 `arn:aws:s3:::bucket/*` 仍不能授予受保护写权限；同时 `mybucke?` 这类定长通配符也不会凭空获得历史匹配器从未授予的新权限。 |
| `Deny`（`NotResource` 排除）                       | 12 项受保护桶写操作（`SN-2026-004`）                                        | 仅检查历史形式 `"bucket/"`                   | 新增的裸桶名匹配绝不会放大 `NotResource` 例外范围而削弱显式 `Deny`。                                                            |
| 其余桶级 S3 / 桶级管理 `Resource` 与 `NotResource` | 非对象桶读取、`CreateBucket`、桶级 `admin:*`、非受保护 `Deny`/`NotResource` | 匹配 `"bucket/"` **或**裸 `"bucket"`         | 桶级模式在 `Resource` 与 `NotResource` 中均能自然匹配桶名，且不干扰对象级请求与 KMS 密钥动作。                                  |
{.wide .expand}

启动前在进程环境中设置 `MINIO_API_LEGACY_BUCKET_RESOURCE_MATCH=on` 仍可完整回退到历史匹配器。

## 3. SSE-KMS 上传条件绑定 {#sse-kms-conditions}

策略常通过 `s3:x-amz-server-side-encryption` 与 `s3:x-amz-server-side-encryption-aws-kms-key-id` 约束对象上传的加密方式与密钥。此前，签名浏览器 `POST` 表单上传把加密字段放在表单里而条件求值只读 HTTP 头，且字符串条件算子对带 `arn:aws:kms:` 前缀与不带前缀的密钥名比较不一致。

- **服务端单一来源提取（`652006993`..`dfcf66c15`）**：`getRequestConditionValues` 从加密层实际消费的同一来源读取 `X-Amz-Server-Side-Encryption` 与 `X-Amz-Server-Side-Encryption-Aws-Kms-Key-Id`——`PUT`/`COPY`/分段上传取自 HTTP 请求头，签名 `POST` 上传取自 multipart 表单字段——保留存在性与原始拼写。
- **策略包按密钥名规范比对（`7301d03`）**：`stringFunc` 与 `stringLikeFunc` 在评估 `s3:x-amz-server-side-encryption-aws-kms-key-id` 时对请求值与策略值各自剥离一次字面 `arn:aws:kms:` 前缀（`*IgnoreCase` 算子同时兼容混合大小写策略前缀），既支持含冒号的密钥名，也不改写已保存策略。

## 回归验证 {#verification}

- **`silo-pkg`**：`policy/statement_bucketmutation_test.go`、KMS 密钥范围及无前缀通配／命名空间隔离测试（`44aa961`..`69d0635`）以及 `7301d03` 中的 SSE-KMS 条件测试，经 [Go CI](https://github.com/pgsty/silo-pkg/actions/runs/47717326401)、[LDAP CI](https://github.com/pgsty/silo-pkg/actions/runs/47717326344) 与 [VulnCheck](https://github.com/pgsty/silo-pkg/actions/runs/47717326435) 验证通过。
- **`silo`**：`cmd/kms-handlers_test.go`（`TestKMSHandlersCreateKey`、`TestKMSHandlersKeyStatus`）、`cmd/bucket-policy_test.go`、签名 `POST` 非默认 KMS 密钥上传测试（`79bb4d703`、`dfcf66c15`）以及 `buildscripts/release-dependency-guard/main_test.go`。

[silo-pkg v3.17.3 发布说明](/zh/release/pkg/3.17.3/) · [SILO 20261207 发布说明](/zh/release/silo/20261207/) · [SILO PR #381](https://github.com/pgsty/silo/pull/381) · [提交 `1dfbdd27a`](https://github.com/pgsty/silo/commit/1dfbdd27a) · [PBAC 访问控制参考](/zh/administration/identity-access-management/policy-based-access-control/#bucket-and-object-resources)
