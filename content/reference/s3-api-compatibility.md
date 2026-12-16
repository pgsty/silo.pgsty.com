---
title: "S3 API Compatibility"
url: "/reference/s3-api-compatibility/"
weight: 250
icon: fa-solid fa-cloud
upstream_link: https://github.com/minio/docs/blob/35f2bb81280a3573c64947e8bd979e2c7026d2dd/source/reference/s3-api-compatibility.rst
upstream_modified: true
---

This catalog describes [SILO 20261216](/release/silo/20261216/). It marks changes since [20261207](/release/silo/20261207/). Confirm the version on every endpoint before relying on the new behavior.

<a id="s3-api-compatibility"></a>

This page documents S3 APIs supported by MinIO Object Storage. For reference documentation on any given API, see the corresponding documentation for Amazon S3.

> [!WARNING]
> **Important**
>
> MinIO strongly recommends using an [S3-Compatible SDK](/developers/minio-drivers/#minio-drivers) for performing object storage operations.

## Object APIs {#object-apis}

### Application checks for 20261216 {#object-changes-20261216}

| Operation                      | What to expect                                                                                                                                                                                                                                          |
| ------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `ListObjects`, `ListObjectsV2` | A stored `reports` and `reports/2025.csv` both appear in a flat listing. With `Delimiter=/`, the root can contain `reports` in `Contents` and `reports/` in `CommonPrefixes`. [Restart inventory scans](/release/silo/20261216/#listing) from page one. |
| `ListObjectVersions`           | Supplying `version-id-marker` without `key-marker` returns `400 InvalidArgument`. Reuse both markers returned by the service.                                                                                                                           |
| `GetObject`, `HeadObject`      | The latest or a mutable version can return `503` if the replicas disagree. Restore connectivity and retry. A cluster-health result alone cannot establish the state of a key.                                                                           |
| `CopyObject`                   | With `If-None-Match: *`, an existing destination returns `412`. With `If-Match: *`, a missing destination returns `404`. Recheck the destination before retrying. See [conditional copies and federation](/release/silo/20261216/#mirror).              |
| `CopyObject`, `UploadPartCopy` | A matching `x-amz-copy-source-if-match` takes precedence over `x-amz-copy-source-if-unmodified-since`. Other conditions still apply.                                                                                                                    |
| `DeleteObject`                 | For a missing `dir/` marker without a version ID, `If-Match: *` returns `404 NoSuchKey`. An unconditional delete still returns `204`.                                                                                                                   |
| Form POST and fan-out          | Limit concurrent uploads on `429` and inspect every fan-out result before retrying. [Form or bucket retention](/release/silo/20261216/#imports) applies to the entries.                                                                                 |
{.wide .expand}

### API catalog {#object-catalog}

- [CopyObject](https://docs.aws.amazon.com/AmazonS3/latest/API/API_CopyObject.html)
  - **SILO 20261109:** aligns single-pool writes and deletes with the object's own erasure-set lock ([#298](https://github.com/pgsty/silo/issues/298)), fixes self-lock deadlocks on normalized path aliases ([#299](https://github.com/pgsty/silo/issues/299)), and prevents destination lock starvation while waiting on the source ([#300](https://github.com/pgsty/silo/issues/300)).
- [DeleteObject](https://docs.aws.amazon.com/AmazonS3/latest/API/API_DeleteObject.html)
- [DeleteObjects](https://docs.aws.amazon.com/AmazonS3/latest/API/API_DeleteObjects.html)
  - **Conditional DELETE:** published Server 20260903 ignores `If-Match`. Server 20260916 supports nonempty `If-Match` on single `DeleteObject` (#145/#178), including addressed-version comparison. Batch `DeleteObjects` still ignores `<Object><ETag>` and provides no per-item conditional guard. See [scope and limitations](/blog/design/conditional-delete/).
  - **SILO 20261109 / 20261112:** checks physical version removals sequentially under the mutation lock across all pools (`6ef3a52fc`, extended across explicit-version batches in `1ce6cd1f1`) so concurrent legal-hold or retention updates cannot be bypassed, checks Object Lock on directory `null` versions (`aa2d79daf`), and runs ordinary bulk-delete erasure-set groups concurrently ([#301](https://github.com/pgsty/silo/issues/301)).
- [DeleteObjectTagging](https://docs.aws.amazon.com/AmazonS3/latest/API/API_DeleteObjectTagging.html)
- [GetObject](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetObject.html)
  - **SILO 20261109 / 20261112:** returns retryable `503 ServiceUnavailable` instead of `404 NoSuchKey` when a node sees only a partial drive view of an existing object ([#302](https://github.com/pgsty/silo/issues/302)), including reads authorized solely by object tags (`s3:ExistingObjectTag/<key>`, [#293](https://github.com/pgsty/silo/issues/293), [PR #294](https://github.com/pgsty/silo/pull/294)).
- [GetObjectAttributes](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetObjectAttributes.html)
- [GetObjectTagging](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetObjectTagging.html)
- [HeadObject](https://docs.aws.amazon.com/AmazonS3/latest/API/API_HeadObject.html)
  - **SILO 20261109 / 20261112:** returns retryable `503 ServiceUnavailable` instead of `404 NoSuchKey` on known partial drive views ([#302](https://github.com/pgsty/silo/issues/302)), including reads authorized solely by object tags ([#293](https://github.com/pgsty/silo/issues/293), [PR #294](https://github.com/pgsty/silo/pull/294)).
- [ListObjects](https://docs.aws.amazon.com/AmazonS3/latest/API/API_ListObjects.html)
- [ListObjectsV2](https://docs.aws.amazon.com/AmazonS3/latest/API/API_ListObjectsV2.html)
- [ListObjectVersions](https://docs.aws.amazon.com/AmazonS3/latest/API/API_ListObjectVersions.html)
  - **SILO 20261207 (`ListObjects` / `ListObjectsV2` / `ListObjectVersions`):** rejects malformed continuation tokens (`400 InvalidArgument`), validates `version-id-marker` only when paired with a non-empty `key-marker`, suppresses empty CommonPrefix folders after key purges, and advances `NextKeyMarker` / `NextContinuationToken` strictly past emitted boundaries ([PR #379](https://github.com/pgsty/silo/pull/379); see [List Pagination Markers](/blog/design/list-pagination-markers/)).
- [PutObject](https://docs.aws.amazon.com/AmazonS3/latest/API/API_PutObject.html)
- [PutObjectTagging](https://docs.aws.amazon.com/AmazonS3/latest/API/API_PutObjectTagging.html)
- [RestoreObject](https://docs.aws.amazon.com/AmazonS3/latest/API/API_RestoreObject.html)
  - **SILO 20261109 (`POST ?restore`):** executes two-phase in-place restores without holding the object write lock during remote-tier download ([#284](https://github.com/pgsty/silo/issues/284), [#289](https://github.com/pgsty/silo/issues/289)). Canceled or failed restores return immediately after a `100 ms` marker-cleanup attempt and finish cleanup in the background. Upgraded nodes return `503 ServiceUnavailable` while any peer is unreachable or still on an older version.
- [SelectObjectContent](https://docs.aws.amazon.com/AmazonS3/latest/API/API_SelectObjectContent.html)

### Write commit errors {#write-commit-errors}

[PR #232](https://github.com/pgsty/silo/pull/232), included in the Server 20261018
release, returns HTTP 503 `SlowDownWrite` when staged `xl.meta`
disappears at the final commit of PUT or multipart completion. Earlier code
could report `400 IncompleteBody` for PUT or `404 NoSuchKey` for completion.
Actual incomplete client uploads retain their existing error handling. This
classification allows SDK retries; it does not restore lost staging data.
See the [source and release boundary](/compatibility/versions/#post-20261015).

### Object Locking {#object-locking}

- [GetObjectRetention](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetObjectRetention.html)
- [PutObjectRetention](https://docs.aws.amazon.com/AmazonS3/latest/API/API_PutObjectRetention.html)
- [GetObjectLegalHold](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetObjectLegalHold.html)
- [PutObjectLegalHold](https://docs.aws.amazon.com/AmazonS3/latest/API/API_PutObjectLegalHold.html)
- [GetObjectLockConfiguration](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetObjectLockConfiguration.html)
- [PutObjectLockConfiguration](https://docs.aws.amazon.com/AmazonS3/latest/API/API_PutObjectLockConfiguration.html)

### Unsupported API Object Endpoints {#unsupported-api-object-endpoints}

```text
GetObjectAcl
PutObjectAcl
```

### Multipart Uploads {#multipart-uploads}

**20261216.** An active upload with no parts returns an empty `ListParts` response. If a part has no unique quorum, keep the upload ID and retry with backoff on `503`. On `NoSuchUpload`, check whether another request completed or aborted the upload or a cleanup rule expired it. [Completion](/release/silo/20261216/#writes) checks quota against the selected parts. A ranged `UploadPartCopy` checks the requested byte count.

- [AbortMultipartUpload](https://docs.aws.amazon.com/AmazonS3/latest/API/API_AbortMultipartUpload.html)
- [CompleteMultipartUpload](https://docs.aws.amazon.com/AmazonS3/latest/API/API_CompleteMultipartUpload.html)
  - **SILO 20261109:** a failed ordinary `CompleteMultipartUpload` attempt leaves the multipart upload usable for retry ([#327](https://github.com/pgsty/silo/issues/327)).
- [CreateMultipartUpload](https://docs.aws.amazon.com/AmazonS3/latest/API/API_CreateMultipartUpload.html)
  - **SILO 20261109:** evaluates `If-Match` and `If-None-Match` against the current object across multiple pools ([#291](https://github.com/pgsty/silo/issues/291), [PR #292](https://github.com/pgsty/silo/pull/292)).
- [ListMultipartUploads](https://docs.aws.amazon.com/AmazonS3/latest/API/API_ListMultipartUploads.html)
- [ListParts](https://docs.aws.amazon.com/AmazonS3/latest/API/API_ListParts.html)
- [UploadPart](https://docs.aws.amazon.com/AmazonS3/latest/API/API_UploadPart.html)
- [UploadPartCopy](https://docs.aws.amazon.com/AmazonS3/latest/API/API_UploadPartCopy.html)

#### Differences from S3 APIs for Multipart Uploads {#differences-from-s3-apis-for-multipart-uploads}

- Published Server 20260903 treats a non-empty `ListMultipartUploads` prefix as an exact object name. An empty prefix uses node-local volatile state without complete pagination, marker or delimiter semantics.
- Server 20260916 adds persistent scanning as an opt-in strict mode while retaining legacy exact-key/cache behavior by default. Its [historical upgrade contract](/blog/design/list-multipart-uploads/#implementation-20260916) still applies to those binaries.
- **[SILO 20261207](/release/silo/20261207/) (since Server 20261018):** withdraw default persistent scanning and restore node-local cache listing for an empty prefix and exact-key lookup otherwise ([#79](https://github.com/pgsty/silo/issues/79)). Restart omissions, true-prefix and cache-pagination defects remain. Ignore the retired mode switch with a warning and tolerate its obsolete shared key; existing strict users lose optional durable listing and strict cancellation. Diagnostic scans retain resource limits without gating public operations. Preserve identity fields, safety checks, default best-effort Abort and cleanup repairs. See the [decision, capacity and limits](/blog/design/list-multipart-uploads/#decision-20261018).
- **20261216.** `PutBucketLifecycleConfiguration` accepts [`AbortIncompleteMultipartUpload`](#bucket-lifecycle) for the whole bucket or a key prefix. This change affects cleanup, independent of how `ListMultipartUploads` discovers uploads.

## Bucket APIs {#bucket-apis}

- [CreateBucket](https://docs.aws.amazon.com/AmazonS3/latest/API/API_CreateBucket.html)
  - **SILO 20261207:** duplicate `CreateBucket` with `x-amz-bucket-object-lock-enabled: true` verifies persisted Object Lock and full-bucket versioning on the existing bucket (`409 InvalidBucketState` if missing, `503 SlowDownRead` if metadata quorum cannot be read; [PR #375](https://github.com/pgsty/silo/pull/375)).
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

### Bucket Replication {#bucket-replication}

- [GetBucketReplication](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetBucketReplication.html)
- [PutBucketReplication](https://docs.aws.amazon.com/AmazonS3/latest/API/API_PutBucketReplication.html)
  - **SILO 20261109:** replicated deletes preserve target Object Lock retention and legal hold (`7e9ee6bef`); a source version purge that bypassed `GOVERNANCE` retention is refused when the target copy still carries active retention, and replication retries until the target lock allows removal.
- [DeleteBucketReplication](https://docs.aws.amazon.com/AmazonS3/latest/API/API_DeleteBucketReplication.html)

### Bucket Lifecycle {#bucket-lifecycle}

**20261216.** [Incomplete-upload cleanup](/administration/object-management/create-lifecycle-management-expiration-rule/#abort-incomplete) accepts a positive `DaysAfterInitiation` and an optional prefix. A matching rule takes precedence over the global timeout. Read the rule back after writing it. An immediate transition is returned as `<Days>0</Days>`. Date-based transitions keep their dates.

- [GetBucketLifecycle](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetBucketLifecycle.html)
- [GetBucketLifecycleConfiguration](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetBucketLifecycleConfiguration.html)
- [PutBucketLifecycle](https://docs.aws.amazon.com/AmazonS3/latest/API/API_PutBucketLifecycle.html)
  - **SILO 20261109:** lifecycle expiration evaluates authoritative version history and Object Lock protection across all pools under the object lock ([#278](https://github.com/pgsty/silo/issues/278)), restricts `ExpiredObjectAllVersions` and `DelMarkerExpiration` to the exact expired key rather than child keys ([#297](https://github.com/pgsty/silo/issues/297)), executes rules whose only action is `DelMarkerExpiration` ([#268](https://github.com/pgsty/silo/issues/268)), expires only the cached restored copy of a tiered current version instead of the underlying object ([#281](https://github.com/pgsty/silo/issues/281)), and does not replicate lifecycle-generated delete markers or version purges (`1bd0b1b04`).
- [PutBucketLifecycleConfiguration](https://docs.aws.amazon.com/AmazonS3/latest/API/API_PutBucketLifecycleConfiguration.html)
- [DeleteBucketLifecycle](https://docs.aws.amazon.com/AmazonS3/latest/API/API_DeleteBucketLifecycle.html)

### Bucket Notifications {#bucket-notifications}

- [GetBucketNotification](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetBucketNotification.html)
- [GetBucketNotificationConfiguration](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetBucketNotificationConfiguration.html)
- [PutBucketNotification](https://docs.aws.amazon.com/AmazonS3/latest/API/API_PutBucketNotification.html)
- [PutBucketNotificationConfiguration](https://docs.aws.amazon.com/AmazonS3/latest/API/API_PutBucketNotificationConfiguration.html)

### Bucket Policies {#bucket-policies}

- [GetBucketPolicy](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetBucketPolicy.html)
- [GetBucketPolicyStatus](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetBucketPolicyStatus.html)
- [PutBucketPolicy](https://docs.aws.amazon.com/AmazonS3/latest/API/API_PutBucketPolicy.html)
- [DeleteBucketPolicy](https://docs.aws.amazon.com/AmazonS3/latest/API/API_DeleteBucketPolicy.html)
- [GetBucketCors](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetBucketCors.html)
- [PutBucketCors](https://docs.aws.amazon.com/AmazonS3/latest/API/API_PutBucketCors.html)
- [DeleteBucketCors](https://docs.aws.amazon.com/AmazonS3/latest/API/API_DeleteBucketCors.html)

### Unsupported API Bucket Operations {#unsupported-api-bucket-operations}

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

### MinIO alternatives for unsupported Bucket resources {#minio-alternatives-for-unsupported-bucket-resources}

- For calls to `BucketACL` or `ObjectACL` operations, use [Policies](/administration/identity-access-management/policy-based-access-control/#minio-policy).
- `BucketCORS` operations are supported since `RELEASE.2026-09-03T13-18-01Z`. A bucket with its own CORS configuration is served only by that configuration; buckets without one use the server-wide `MINIO_API_CORS_ALLOW_ORIGIN` policy, which allows every origin by default.
- For calls to `BucketWebsite` operations, use `caddy` or `nginx`.
- For calls to `BucketAnalytics`, `BucketMetrics`, or `BucketLogging` operations, use [Bucket Notifications](/administration/monitoring/bucket-notifications/#minio-bucket-notifications).
