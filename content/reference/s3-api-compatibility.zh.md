---
title: "S3 API 兼容性"
url: "/zh/reference/s3-api-compatibility/"
weight: 250
icon: fa-solid fa-cloud
upstream_link: https://github.com/minio/docs/blob/35f2bb81280a3573c64947e8bd979e2c7026d2dd/source/reference/s3-api-compatibility.rst
upstream_modified: true
---

本页以 [SILO 20261216](/zh/release/silo/20261216/) 为当前版本。与 [20261207](/zh/release/silo/20261207/) 相比有变化的行为单独标注。使用新行为前，请确认各端点都已升级。

<a id="s3-api"></a>

本页面记录 MinIO 对象存储支持的 S3 API。 如需查看任意 API 的参考文档，请参阅 Amazon S3 的对应文档。

> [!WARNING]
> **重要**
>
> MinIO 强烈建议使用 [S3 兼容 SDK](/zh/developers/minio-drivers/#minio-drivers) 执行对象存储操作。

<a id="api" data-td-print-local></a>

## 对象 API {#object-apis}

### 20261216 应用检查 {#object-changes-20261216}

| 操作                           | 预期行为                                                                                                                                                                                                               |
| ------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `ListObjects`、`ListObjectsV2` | 平铺列举可同时返回 `reports` 与 `reports/2025.csv`。设置 `Delimiter=/` 后，根目录可以在 `Contents` 返回 `reports`，在 `CommonPrefixes` 返回 `reports/`。升级后[从第一页重建清单](/zh/release/silo/20261216/#listing)。 |
| `ListObjectVersions`           | 仅提供 `version-id-marker`、缺少 `key-marker` 时返回 `400 InvalidArgument`。续页使用服务端返回的一对标记。                                                                                                             |
| `GetObject`、`HeadObject`      | 副本记录有分歧时，读取最新版本或可变版本可能返回 `503`。恢复连通后再试。集群健康检查无法单独确认某个键的状态。                                                                                                         |
| `CopyObject`                   | 指定 `If-None-Match: *` 且目标已存在时返回 `412`。指定 `If-Match: *` 且目标不存在时返回 `404`。重试前先核对目标。另见[条件复制与桶联邦](/zh/release/silo/20261216/#mirror)。                                           |
| `CopyObject`、`UploadPartCopy` | `x-amz-copy-source-if-match` 匹配时优先于 `x-amz-copy-source-if-unmodified-since`，其他独立条件仍然生效。                                                                                                              |
| `DeleteObject`                 | 对不存在的 `dir/` 目录标记，不指定版本 ID 且带 `If-Match: *` 时返回 `404 NoSuchKey`。无条件删除仍返回 `204`。                                                                                                          |
| 表单 POST 与扇出上传           | 遇到 `429` 时降低并发。扇出条目使用[表单或桶的保留策略](/zh/release/silo/20261216/#imports)，重试前逐项核对结果。                                                                                                      |
{.wide .expand}

### API 目录 {#object-catalog}

- [CopyObject](https://docs.aws.amazon.com/AmazonS3/latest/API/API_CopyObject.html)
  - **SILO 20261109：** 单池写入与删除统一在对象所属纠删码集合内加锁（[#298](https://github.com/pgsty/silo/issues/298)），修复规范化路径别名导致的自锁死锁（[#299](https://github.com/pgsty/silo/issues/299)），并消除等待源对象期间的目标锁饥饿（[#300](https://github.com/pgsty/silo/issues/300)）。
- [DeleteObject](https://docs.aws.amazon.com/AmazonS3/latest/API/API_DeleteObject.html)
- [DeleteObjects](https://docs.aws.amazon.com/AmazonS3/latest/API/API_DeleteObjects.html)
  - **条件 DELETE：**已发布的 Server 20260903 忽略 `If-Match`。Server 20260916 通过 #145/#178 支持单个 `DeleteObject` 的非空 `If-Match`，显式版本比较指定版本。批量 `DeleteObjects` 仍忽略 `<Object><ETag>`，没有逐项条件保护。详见[范围与限制](/zh/blog/design/conditional-delete/)。
  - **SILO 20261109 / 20261112：** 在变更锁内跨所有存储池串行核验物理版本删除（`6ef3a52fc`，`1ce6cd1f1` 进一步覆盖显式版本批量删除），防止并发修改法定保留或保留期时绕过锁定保护；删除目录对象 `null` 版本前检查 Object Lock（`aa2d79daf`）；普通批量删除按纠删码集合分组并发执行（[#301](https://github.com/pgsty/silo/issues/301)）。
- [DeleteObjectTagging](https://docs.aws.amazon.com/AmazonS3/latest/API/API_DeleteObjectTagging.html)
- [GetObject](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetObject.html)
  - **SILO 20261109 / 20261112：** 当节点仅看到已存在对象的部分驱动器视图时，返回可重试的 `503 ServiceUnavailable` 而非 `404 NoSuchKey`（[#302](https://github.com/pgsty/silo/issues/302)），并覆盖仅通过对象标签（`s3:ExistingObjectTag/<key>`）授权的读取请求（[#293](https://github.com/pgsty/silo/issues/293)、[PR #294](https://github.com/pgsty/silo/pull/294)）。
- [GetObjectAttributes](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetObjectAttributes.html)
- [GetObjectTagging](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetObjectTagging.html)
- [HeadObject](https://docs.aws.amazon.com/AmazonS3/latest/API/API_HeadObject.html)
  - **SILO 20261109 / 20261112：** 已知部分驱动器视图场景下返回可重试的 `503 ServiceUnavailable` 而非 `404 NoSuchKey`（[#302](https://github.com/pgsty/silo/issues/302)），并覆盖仅通过对象标签授权的读取请求（[#293](https://github.com/pgsty/silo/issues/293)、[PR #294](https://github.com/pgsty/silo/pull/294)）。
- [ListObjects](https://docs.aws.amazon.com/AmazonS3/latest/API/API_ListObjects.html)
- [ListObjectsV2](https://docs.aws.amazon.com/AmazonS3/latest/API/API_ListObjectsV2.html)
- [ListObjectVersions](https://docs.aws.amazon.com/AmazonS3/latest/API/API_ListObjectVersions.html)
  - **SILO 20261207（`ListObjects` / `ListObjectsV2` / `ListObjectVersions`）：** 拒绝格式错误的继续游标（`400 InvalidArgument`），仅在携带非空 `key-marker` 时校验 `version-id-marker`，过滤清理对象版本后遗留的空 CommonPrefix 目录，并确保 `NextKeyMarker` / `NextContinuationToken` 严格推进至已返回边界之后（[PR #379](https://github.com/pgsty/silo/pull/379)，详见[列举分页游标设计](/zh/blog/design/list-pagination-markers/)）。
- [PutObject](https://docs.aws.amazon.com/AmazonS3/latest/API/API_PutObject.html)
- [PutObjectTagging](https://docs.aws.amazon.com/AmazonS3/latest/API/API_PutObjectTagging.html)
- [RestoreObject](https://docs.aws.amazon.com/AmazonS3/latest/API/API_RestoreObject.html)
  - **SILO 20261109（`POST ?restore`）：** 采用两阶段就地恢复，从远端存储层下载期间不持有对象写锁（[#284](https://github.com/pgsty/silo/issues/284)、[#289](https://github.com/pgsty/silo/issues/289)）。恢复取消或失败时先尝试 `100 ms` 标记清理并立即返回，未完成的标记转入后台受限重试清理。只要存在仍运行旧版本或不可达的对端节点，新节点对 `POST ?restore` 返回 `503 ServiceUnavailable`。
- [SelectObjectContent](https://docs.aws.amazon.com/AmazonS3/latest/API/API_SelectObjectContent.html)

### 写入提交错误 {#write-commit-errors}

[PR #232](https://github.com/pgsty/silo/pull/232) 包含于 Server 20261018 正式版：PUT 或分片上传完成操作在最终提交时丢失暂存的 `xl.meta`，返回 HTTP 503
`SlowDownWrite`。原代码可能对 PUT 返回 `400 IncompleteBody`，对分片完成返回
`404 NoSuchKey`。真正的客户端上传不完整仍保留原有错误处理。这项分类修复允许 SDK
重试，但不会恢复丢失的暂存数据。见[源码与发布边界](/zh/compatibility/versions/#post-20261015)。

<a id="id2" data-td-print-local></a>

### 对象锁定 {#object-locking}

- [GetObjectRetention](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetObjectRetention.html)
- [PutObjectRetention](https://docs.aws.amazon.com/AmazonS3/latest/API/API_PutObjectRetention.html)
- [GetObjectLegalHold](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetObjectLegalHold.html)
- [PutObjectLegalHold](https://docs.aws.amazon.com/AmazonS3/latest/API/API_PutObjectLegalHold.html)
- [GetObjectLockConfiguration](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetObjectLockConfiguration.html)
- [PutObjectLockConfiguration](https://docs.aws.amazon.com/AmazonS3/latest/API/API_PutObjectLockConfiguration.html)

<a id="id3" data-td-print-local></a>

### 不支持的 API 对象端点 {#unsupported-api-object-endpoints}

```text
GetObjectAcl
PutObjectAcl
```

<a id="id4" data-td-print-local></a>

### 多部分上传 {#multipart-uploads}

**20261216。** 有效上传尚无分段时，`ListParts` 返回空清单。某个分段无法取得唯一仲裁结果而收到 `503` 时，保留上传 ID 并退避重试。收到 `NoSuchUpload` 时，核对该上传是否已完成、被中止或已过期清理。[完成上传](/zh/release/silo/20261216/#writes)时按选中的分段合计检查配额。带范围的 `UploadPartCopy` 按请求的字节数检查。

- [AbortMultipartUpload](https://docs.aws.amazon.com/AmazonS3/latest/API/API_AbortMultipartUpload.html)
- [CompleteMultipartUpload](https://docs.aws.amazon.com/AmazonS3/latest/API/API_CompleteMultipartUpload.html)
  - **SILO 20261109：** 普通分段上传完成（`CompleteMultipartUpload`）尝试失败后，原上传仍保持可用并可继续重试（[#327](https://github.com/pgsty/silo/issues/327)）。
- [CreateMultipartUpload](https://docs.aws.amazon.com/AmazonS3/latest/API/API_CreateMultipartUpload.html)
  - **SILO 20261109：** 多存储池部署下，`If-Match` 与 `If-None-Match` 条件统一针对跨池当前对象求值（[#291](https://github.com/pgsty/silo/issues/291)、[PR #292](https://github.com/pgsty/silo/pull/292)）。
- [ListMultipartUploads](https://docs.aws.amazon.com/AmazonS3/latest/API/API_ListMultipartUploads.html)
- [ListParts](https://docs.aws.amazon.com/AmazonS3/latest/API/API_ListParts.html)
- [UploadPart](https://docs.aws.amazon.com/AmazonS3/latest/API/API_UploadPart.html)
- [UploadPartCopy](https://docs.aws.amazon.com/AmazonS3/latest/API/API_UploadPartCopy.html)

<a id="id5" data-td-print-local></a>

#### 与 S3 API 在多部分上传方面的差异 {#differences-from-s3-apis-for-multipart-uploads}

- 已发布的 Server 20260903：`ListMultipartUploads` 将非空 `prefix` 当成精确对象名；空 prefix 使用节点本地易失缓存，不具备完整分页、marker 和 delimiter 语义。
- Server 20260916 以可选 strict 模式增加持久扫描，默认仍保留 legacy 精确键／缓存行为。运行该版本时仍适用其[历史升级契约](/zh/blog/design/list-multipart-uploads/#implementation-20260916)。
- **[SILO 20261207](/zh/release/silo/20261207/)（自 Server 20261018 起）：** 撤回默认持久扫描，公开列表恢复无 prefix 的节点缓存和非空 prefix 的精确对象查找（[#79](https://github.com/pgsty/silo/issues/79)）；重启漏项、真正前缀筛选及缓存分页缺陷仍然存在。模式开关被忽略并告警，旧共享配置键被容忍；已有 strict 用户会失去可选持久列表和严格取消。诊断扫描保留资源限制但不控制业务入口。身份字段、安全校验、默认尽力取消和后台清理修复保留。见[决策、容量与限制](/zh/blog/design/list-multipart-uploads/#decision-20261018)。
- **20261216。** `PutBucketLifecycleConfiguration` 支持按整桶或键名前缀配置 [`AbortIncompleteMultipartUpload`](#bucket-lifecycle)。这项改动影响清理行为，`ListMultipartUploads` 的发现方式另见上文。

<a id="id6" data-td-print-local></a>

## 存储桶 API {#bucket-apis}

- [CreateBucket](https://docs.aws.amazon.com/AmazonS3/latest/API/API_CreateBucket.html)
  - **SILO 20261207：** 带 `x-amz-bucket-object-lock-enabled: true` 重复调用 `CreateBucket` 时核查已存在桶持久化的 Object Lock 与全桶版本控制配置（任一缺失返回 `409 InvalidBucketState`，无法读取元数据法定多数返回 `503 SlowDownRead`；[PR #375](https://github.com/pgsty/silo/pull/375)）。
- [DeleteBucket](https://docs.aws.amazon.com/AmazonS3/latest/API/API_DeleteBucket.html)
- [DeleteBucketEncryption](https://docs.aws.amazon.com/AmazonS3/latest/API/API_DeleteBucketEncryption.html)
- [DeleteBucketTagging](https://docs.aws.amazon.com/AmazonS3/latest/API/API_DeleteBucketTagging.html)
- [GetBucketEncryption](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetBucketEncryption.html)
- [GetBucketLocation](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetBucketLocation.html)
- [GetBucketTagging](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetBucketTagging.html)
- [GetBucketVersioning](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetBucketVersioning.html)
- [HeadBucket](https://docs.aws.amazon.com/AmazonS3/latest/API/API_HeadBucket.html)
- [ListBuckets](https://docs.aws.amazon.com/AmazonS3/latest/API/API_ListBuckets.html)
- [ListDirectoryBuckets](https://docs.aws.amazon.com/AmazonS3/latest/API/API_ListDirectoryBuckets.html)
- [PutBucketEncryption](https://docs.aws.amazon.com/AmazonS3/latest/API/API_PutBucketEncryption.html)
- [PutBucketTagging](https://docs.aws.amazon.com/AmazonS3/latest/API/API_PutBucketTagging.html)
- [PutBucketVersioning](https://docs.aws.amazon.com/AmazonS3/latest/API/API_PutBucketVersioning.html)

<a id="id7" data-td-print-local></a>

### 存储桶复制 {#bucket-replication}

- [GetBucketReplication](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetBucketReplication.html)
- [PutBucketReplication](https://docs.aws.amazon.com/AmazonS3/latest/API/API_PutBucketReplication.html)
  - **SILO 20261109：** 复制删除保留目标端的 Object Lock 保留期与法定保留（`7e9ee6bef`）；源端通过绕过 `GOVERNANCE` 保留期发起的版本清除在目标端仍受锁保护时会被拒绝，源端持续重试直至目标锁允许删除。
- [DeleteBucketReplication](https://docs.aws.amazon.com/AmazonS3/latest/API/API_DeleteBucketReplication.html)

<a id="id8" data-td-print-local></a>

### 存储桶生命周期 {#bucket-lifecycle}

**20261216。** [未完成上传清理](/zh/administration/object-management/create-lifecycle-management-expiration-rule/#abort-incomplete)接受正整数 `DaysAfterInitiation` 与可选前缀。匹配规则优先于全局超时。写入后请回读规则。即时转换会显式返回 `<Days>0</Days>`，按日期转换的规则保留原日期。

- [GetBucketLifecycle](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetBucketLifecycle.html)
- [GetBucketLifecycleConfiguration](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetBucketLifecycleConfiguration.html)
- [PutBucketLifecycle](https://docs.aws.amazon.com/AmazonS3/latest/API/API_PutBucketLifecycle.html)
  - **SILO 20261109：** 生命周期过期在对象锁内跨所有存储池评估权威版本历史与 Object Lock 保护状态（[#278](https://github.com/pgsty/silo/issues/278)），将 `ExpiredObjectAllVersions` 与 `DelMarkerExpiration` 严格限定在过期精确键而不误删子键（[#297](https://github.com/pgsty/silo/issues/297)），执行仅含 `DelMarkerExpiration` 动作的规则（[#268](https://github.com/pgsty/silo/issues/268)），仅使已分层当前版本的本地临时恢复副本过期而保留底层对象（[#281](https://github.com/pgsty/silo/issues/281)），且不再复制由生命周期生成的删除标记或版本清除（`1bd0b1b04`）。
- [PutBucketLifecycleConfiguration](https://docs.aws.amazon.com/AmazonS3/latest/API/API_PutBucketLifecycleConfiguration.html)
- [DeleteBucketLifecycle](https://docs.aws.amazon.com/AmazonS3/latest/API/API_DeleteBucketLifecycle.html)

<a id="id9" data-td-print-local></a>

### 存储桶通知 {#bucket-notifications}

- [GetBucketNotification](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetBucketNotification.html)
- [GetBucketNotificationConfiguration](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetBucketNotificationConfiguration.html)
- [PutBucketNotification](https://docs.aws.amazon.com/AmazonS3/latest/API/API_PutBucketNotification.html)
- [PutBucketNotificationConfiguration](https://docs.aws.amazon.com/AmazonS3/latest/API/API_PutBucketNotificationConfiguration.html)

<a id="id10" data-td-print-local></a>

### 存储桶策略 {#bucket-policies}

- [GetBucketPolicy](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetBucketPolicy.html)
- [GetBucketPolicyStatus](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetBucketPolicyStatus.html)
- [PutBucketPolicy](https://docs.aws.amazon.com/AmazonS3/latest/API/API_PutBucketPolicy.html)
- [DeleteBucketPolicy](https://docs.aws.amazon.com/AmazonS3/latest/API/API_DeleteBucketPolicy.html)
- [GetBucketCors](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetBucketCors.html)
- [PutBucketCors](https://docs.aws.amazon.com/AmazonS3/latest/API/API_PutBucketCors.html)
- [DeleteBucketCors](https://docs.aws.amazon.com/AmazonS3/latest/API/API_DeleteBucketCors.html)

<a id="id11" data-td-print-local></a>

### 不支持的 API 存储桶操作 {#unsupported-api-bucket-operations}

```text
GetBucketInventoryConfiguration
PutBucketInventoryConfiguration
DeleteBucketInventoryConfiguration
GetBucketMetricsConfiguration
PutBucketMetricsConfiguration
DeleteBucketMetricsConfiguration
PutBucketWebsite
GetBucketLogging
PutBucketLogging
PutBucketAccelerateConfiguration
DeleteBucketAccelerateConfiguration
PutBucketRequestPayment
DeleteBucketRequestPayment
PutBucketAcl
HeadBucketAcl
GetPublicAccessBlock
PutPublicAccessBlock
DeletePublicAccessBlock
GetBucketOwnershipControls
PutBucketOwnershipControls
DeleteBucketOwnershipControls
GetBucketIntelligentTieringConfiguration
PutBucketIntelligentTieringConfiguration
ListBucketIntelligentTieringConfigurations
DeleteBucketIntelligentTieringConfiguration
GetBucketAnalyticsConfiguration
PutBucketAnalyticsConfiguration
ListBucketAnalyticsConfigurations
DeleteBucketAnalyticsConfiguration
CreateSession
```

<a id="minio" data-td-print-local></a>

### MinIO 针对不支持的存储桶资源的替代方案 {#minio-alternatives-for-unsupported-bucket-resources}

- 对于 `BucketACL` 或 `ObjectACL` 操作调用，请使用 [Policies](/zh/administration/identity-access-management/policy-based-access-control/#minio-policy)。
- 自 `RELEASE.2026-09-03T13-18-01Z` 起支持 `BucketCORS` 操作。设置了自身 CORS 配置的存储桶只按该配置响应；未设置的存储桶使用服务端全局的 `MINIO_API_CORS_ALLOW_ORIGIN` 策略，默认允许所有来源。
- 对于 `BucketWebsite` 操作调用，请使用 `caddy` 或 `nginx`。
- 对于 `BucketAnalytics`、`BucketMetrics` 或 `BucketLogging` 操作调用，请使用 [存储桶通知](/zh/administration/monitoring/bucket-notifications/#minio-bucket-notifications)。
