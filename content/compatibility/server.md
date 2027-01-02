---
title: "Silo vs. MinIO Server Compatibility"
linkTitle: "Silo Server"
description: "A code-verified compatibility audit of the Silo server fork: binaries, configuration, S3 and admin behavior, storage internals, packaging, containers, and Helm."
url: "/compatibility/server/"
weight: 10
type: docs
icon: fa-solid fa-server
---


**Start with the [three-level overview](/compatibility/): 12 compatible improvements, 4 minor differences and 8 conditional checks.** This page provides server details, preserving the fixed 2026-08-06 audit baseline and separating [subsequently released changes](#since-20260806) from [September 16 source changes](#september-2026). The historical audit baseline is separate from the [original fork baseline](/compatibility/#scope).

> [!WARNING]
> **Read this before replacing a MinIO deployment.** The binary, package, service account, systemd unit, default local configuration directory, container path, Helm resource names, embedded Console, update behavior, several authorization decisions, and some error responses changed. Data disks and the `MINIO_*` configuration namespace did not receive a matching rename.

## Server 20270101 upgrade checks {#maintenance-20270101}

Defer upgrades for [version-specific delete marker purges across sites](/release/silo/20270101/#replication). Pause affected batch expiration and key rotation jobs. Compare saved filters with the original YAML and [recreate jobs with missing conditions](/release/silo/20270101/#batch) before resuming.

Review the [queue directory and target schemas](/release/silo/20270101/#notifications). Check per-object errors on bulk deletes even after HTTP 200. Recheck [S3 Select reports](/release/silo/20270101/#select), traffic direction and [quorum alerts](/release/silo/20270101/#monitoring) after the coordinated restart.

## Server 20261226 upgrade checks {#maintenance-20261226}

Defer the upgrade if you purge delete markers by exact version across sites. A late marker can cause persistent disagreement on current reads. Check each site separately. [Rollback is not a repair for this problem](/release/silo/20261226/#replication).

[Startup recovery](/release/silo/20261226/#notifications) restores notification rules. Webhook receivers still need persistent queues, capacity alerts, idempotency and reconciliation. Check [multipart listing and Mint limitations](/release/silo/20261226/#compatibility), replica retention, historical reads and encryption before switching. Keep the previous packages, backups, configuration and KES key history. Stop the entire distributed cluster before changing Server versions. See the [upgrade checklist](/release/silo/20261226/#upgrade).

## Server 20261216 upgrade checks {#maintenance-20261216}

Follow the [server upgrade checklist](/release/silo/20261216/#upgrade) before switching either end of a mirror. The supported procedure is a coordinated stop and restart with the same build on every node.

- **Inventories and expiration.** A regular object and a prefix of the same name can now both appear. Existing expiration, replication, accounting and recursive operations can reach newly visible keys. Rebuild inventories from page one. Review prefix-based incomplete-upload cleanup separately.
- **Read and write outcomes.** An ambiguous latest version or part can cause a retryable error. After a write timeout, verify the object and version before repeating the request. A second write can create another version. Check [degraded reads and write preconditions](/release/silo/20261216/#degraded-reads).
- **Operational checks.** Verify [readiness on each node](/operations/monitoring/healthcheck-probe/#startup-readiness-window), signed requests through the application endpoint, and the remaining redundancy before any further stop. Monitor LIST latency on wide directory trees and writes to heavily versioned keys.
- **Applications.** Check [conditional copies, import timestamps, fan-out results and POST retries](/release/silo/20261216/#operations). If using OpenID UserInfo, confirm that both subjects match. Verify live mirrors and deletion acknowledgments separately.

## Server 20261207 upgrade checks {#maintenance-20261207}

[Server 20261207](/release/silo/20261207/) (`RELEASE.2026-12-07T07-00-00Z`, package `20261207070000.0.0`, source [`ce33110a0f5b`](https://github.com/pgsty/silo/commit/ce33110a0f5b7a16a162846ade0e1b07117266c8)) is published with Go `1.27.4`, embedded [Console v2.8.2](/release/console/2.8.2/), [mcli 20261207](/release/mc/20261207/), [silo-pkg v3.17.3](/release/pkg/3.17.3/), Helm chart `7.3.0`, and optional external [KES 20261207](/release/kes/20261207/). Upgrading standalone Console or `mcli` does not add these server-side repairs to older Server binaries:

- **KMS key-scoped authorization (`1dfbdd27a`, [silo-pkg v3.17.3](/release/pkg/3.17.3/)):** `kms:CreateKey`, `kms:KeyStatus`, `admin:KMSCreateKey`, and `admin:KMSKeyStatus` (including default-key status requests) enforce literal `arn:minio:kms:::<key>` `Resource`/`NotResource` matching without path normalization (supporting `*` and `?` wildcards while rejecting `/`) before calling the KMS. Audit existing KMS policies before upgrading; see [KMS key scope & IAM matching](/blog/design/kms-key-scope-and-iam-matching/).
- **IAM bucket matching & SSE-KMS upload conditions ([PR #381](https://github.com/pgsty/silo/pull/381), `silo-pkg v3.17.3`):** Bucket-level `Resource` and `NotResource` match bare bucket names while preserving `SN-2026-004` protected-write restrictions and `MINIO_API_LEGACY_BUCKET_RESOURCE_MATCH=on`; SSE-KMS upload condition keys bind once from explicit request headers or signed multipart `POST` form fields and normalize one literal `arn:aws:kms:` prefix.
- **Multi-pool `.minio.sys` consistency & bounded lock quorum ([PR #384](https://github.com/pgsty/silo/pull/384) `02abeb806`, [PR #387](https://github.com/pgsty/silo/pull/387) `84fd5f8ad`):** Metadata-bucket lookups, conditional prechecks, decommission checks, and body reads require `ceil(N/2)` missing drives before treating a pool as empty, and configuration rewrites target the newest active pool with monotonic timestamps while isolating decommissioning pools ([design record](/blog/design/multi-pool-config-consistency/)). When too few distributed lock voters are connected (including Pool 0 outages on `.minio.sys`), `dsync` waits at most a three-second reconnect grace before returning a retryable `503 SlowDownRead` / `SlowDownWrite` / `XMinioAdminConfigNoQuorum` error instead of blocking for the 10-minute contention budget ([#386](https://github.com/pgsty/silo/issues/386)).
- **Split-overwrite heal & `CheckParts` safety ([PR #360](https://github.com/pgsty/silo/pull/360), [#377](https://github.com/pgsty/silo/pull/377), `be8f3a90d`):** Eliminates nil-response panics on disconnected `CheckParts` streams, enables verified cross-generation shard recovery in targeted heal ([design record](/blog/design/split-overwrite-heal/)), and preserves bucket dry-run drive states.
- **S3 listing pagination & duplicate Object Lock `CreateBucket` ([PR #376](https://github.com/pgsty/silo/pull/376), [#375](https://github.com/pgsty/silo/pull/375)):** Fixes cold markers, `max-keys=1` folder-marker collisions, exact prefix matches, and cached final-page detection ([design record](/blog/design/list-pagination-markers/)); duplicate `CreateBucket` with Object Lock checks stored lock and full-bucket versioning (`0c28e14a8`, [#355](https://github.com/pgsty/silo/issues/355)).
- **Storage, transport, Console TLS, and Helm `7.3.0`:** Persists `CleanAbandonedData` inline cleanup (`#364`), trims whitespace and folds case for `aws-chunked` `Content-Encoding` (`#365`), enforces `replicationHeadersSigned` on Snowball `PutObjectExtract` and fail-closed `isActionExplicitlyDenied` (`#378`), updates `gobwas/ws` to `v1.5.0` with bounded 32 KiB grid read reservations (`GO-2026-6940`, `#358`), refreshes UBI 9 base image digests (`#352`), fixes 32-bit atomic alignment (`#356`), bounds webhook shutdown queue handoff (`cb5207ae3`), adopts Go default TLS key exchanges on embedded Console's HTTPS listener (`silo-console#104`), and advances `helm/silo` to `7.3.0` with optional Kubernetes liveness/readiness/startup probes and `commonLabels` (`#351`, `#357`, `#372`; pass `--set-string image.tag=RELEASE.2026-12-07T07-00-00Z` and `--set-string mcImage.tag=RELEASE.2026-12-07T07-00-00Z` when using `--reuse-values`).

<a id="candidate-after-20261109"></a>

## Server 20261112 upgrade checks {#maintenance-20261112}

[Server 20261112](/release/silo/20261112/) (`RELEASE.2026-11-12T00-00-00Z`, package `20261112000000.0.0`, source [`44e848fedf8c`](https://github.com/pgsty/silo/commit/44e848fedf8cec3d8c0da4b1aa8422390a2b7a8b)) is published with Go `1.27.4`, embedded [Console v2.7.2](/release/console/2.7.2/), [mcli 20261112](/release/mc/20261112/), [silo-pkg v3.16.1](/release/pkg/3.16.1/), and Helm chart `7.0.5` (KES remains `20261026`). Upgrading standalone Console or `mcli` does not add these server-side repairs to older Server binaries.

- **Read and write tag/version authorization:** `GetObjectAttributes` checks both Attributes and GetObject permissions against the addressed version's actual tags, and `GetObject`/`HeadObject` preserve `5xx` storage errors when tag-conditioned reads fail to reach read quorum ([#293](https://github.com/pgsty/silo/issues/293), [#294](https://github.com/pgsty/silo/pull/294)). Both `x-amz-tagging-count` and `X-Amz-Tagging` (`X-Amz-Tagging-Directive: ACCESS`) are omitted on `GET`/`HEAD` responses (including versioned reads, STS sessions, presigned/anonymous requests, and active-active replication proxies) unless `s3:GetObjectTagging` / `s3:GetObjectVersionTagging` (with no explicit `Deny`) or header-signed `s3:ReplicateTags` permits. `CopyObject`, `UploadPartCopy`, and `SelectObjectContent` authorize the source using stored tags; `CopyObject` with the `COPY` tagging directive evaluates destination request-tag conditions against the tags actually copied. Tagging endpoints bind authorization to stored tags and the requested version. Ordinary metadata listing checks current-object permissions; version listing checks each version. For GET and tagging operations with `versionId`, explicit version-action denies take precedence; SILO retains its legacy base-action grants when no such deny applies. This compatibility fallback differs from AWS's requirement for a version-specific grant. Object-lock changes continue to require their retention/legal-hold permissions and stored lock checks. Missing-object masking still uses `s3:ListBucket`.
- **ZIP reads:** GET, HEAD and member listing authorize the ZIP object's actual tags. Listing members requires both `s3:ListBucket` on the bucket and `s3:GetObject` on the ZIP. These reads build a missing index in memory without persisting it or changing the ZIP metadata, so they need no additional write permission. The archive-member view supports GET, HEAD and listing only; it does not edit or delete members inside the ZIP. An authorized upload of the ZIP itself can still explicitly request a persisted index with `x-minio-extract: true`.
- **Object Lock and request authentication:** replica writes/copies reconcile the destination version's lock and tag state, verify staged replica content hashes, SSE-C status, and compressed `ActualSize` before `renameData`, prevent incoming peer timestamps from stripping or shortening unexpired `COMPLIANCE` retention, require SigV4 `SignedHeaders` coverage across `X-Minio-Replication-*` headers, and fail closed when `x-minio-force-delete` encounters bucket lock metadata read errors. Versioning-suspended and prefix-excluded buckets now also protect existing locked `null` versions against ordinary overwrites, delete markers, and shadowed unversioned `DELETE` calls across single-pool and multi-pool deployments. Tagging proxies (`GET`, `PUT` and `DELETE`) authorize every present replica, fail closed on unreadable targets, and skip missing replicas caused by replication lag unless all targets are absent; active-active `GET` and `HEAD` proxies also filter canonical-case peer `X-Amz-Object-Lock-*` headers when `s3:GetObjectRetention` or `s3:GetObjectLegalHold` is denied. SigV4 requests reject credential scope dates that do not match the signed request timestamp, negative `X-Amz-Decoded-Content-Length` headers, and truncated or oversized (`> 64 KiB`) streaming trailers; authenticated unsigned-trailer uploads enforce the 15-minute skew window and `checkUnsignedHeaders` coverage while preserving bucket-policy-authorized anonymous uploads.
- **Bulk-delete cost:** every explicit version removal in `DeleteObjects` follows the sequential single-object path, including buckets without Object Lock, so large version purges can take longer. Unaddressed deletes that can replace a locked null version also use the single-object path; other entries without a version ID retain bulk execution.
- **Pools, compressed encrypted ranges, metadata cache, and restore:** historical-version self-copy can create a readable new version when the source and destination are in different pools, including encrypted and compressed objects, while preserving multi-block S2 seek indexes ([#343](https://github.com/pgsty/silo/issues/343)). Indexed `Range` reads into compressed, server-side encrypted (`SSE-S3`, `SSE-KMS`, `SSE-C`) objects also succeed when the target compressed block starts inside the first 64 KiB encrypted frame (`decryptSkip > 0`), without rewriting stored objects. In-place replica metadata updates preserve the authoritative content even when its pool is draining or rebalancing; copies that require encryption or checksum recomputation use an active pool. Lifecycle and restore history normalize pre-`2024-04-28` healed `xl.meta` headers ([#332](https://github.com/pgsty/silo/pull/332)) and clear the time-dependent `xlFlagUsesDataDir` bit ([#344](https://github.com/pgsty/silo/issues/344)) so partial heals and expired restored copies do not split revision quorum, and `BucketMetadataSys.GetConfig` guards against stale cache overwrites. Decommission stops scans without physical progress, returns cancellation errors, rescans hidden child keys ([#334](https://github.com/pgsty/silo/issues/334)), and tolerates offline drives within the erasure set's read quorum when verifying source cleanup; see the [decommission procedure](/operations/deployments/baremetal-decommission-server-pool/).
- **IAM, strict policy JSON, and site replication:** IAM named policies, service-account session policies, STS `Policy` parameters, and bucket policies enforce strict JSON decoding (rejecting unknown fields, trailing payloads, and non-object inputs). On service-account updates, omitted or null policy preserves the inline policy (including historical pre-`20261111` empty `embedded-policy` deny-all accounts); `{}` or `{"Statement":[]}` removes it and restores inheritance; a nonempty policy without Version receives the default. IAM imports and replication reject unknown policy fields while retaining supported historical policy semantics; the whole policies file is validated before applying entries. Stored IAM policy reads remain compatible. Explicit null bucket-policy replication tombstones still delete the policy. Import preserves disabled accounts/groups and reports group failures. Replicated/exported credentials exclude derived policy claims, and bucket healing, metadata healing, status collection and replication hooks snapshot site topology and release their state lock before storage I/O and peer RPCs. Matching [Console](/compatibility/console/) and [mcli](/compatibility/mcli/) changes are separate deliverables.
- **SSE-KMS encryption context and batch jobs:** HTTP `X-Amz-Server-Side-Encryption-Context` headers on `PutObject`, `CopyObject`, `CreateMultipartUpload`, and browser `POST` uploads reject empty values, malformed Base64/UTF-8/JSON, trailing tokens, and non-string/non-`null` member values with `400 InvalidArgument` instead of `500 InternalError`. Batch [key rotation](/administration/batch-framework-job-keyrotate/) preserves the configured KMS context on execution, retry and reload (rejecting invalid UTF-8 before changing an object key), stream-rewrites legacy `XLV1` objects onto `XLV2` with sealed plaintext MD5 ETags and preserved tags/expiry, and retains internal multipart/tier headers on `SSE-S3` to `SSE-KMS` rekeying. Variable preflight follows the pinned policy evaluator: unsupported `${...}` sequences remain literal, while genuinely unavailable request context still restricts the job. This does not implement AWS special-variable escape expansion.

The 20261109 upgrade checks below remain required when upgrading from `20261026` or earlier; Server 20261112 does not relax the existing lock-domain, restore, or batch-manifest upgrade requirements. Before restarting all nodes together, verify that `.minio.sys` has healthy read quorum across erasure sets, and drain or pause concurrent S3 writes during multi-pool cutovers so lock-ordering and cross-pool `null`-version checks apply uniformly on every node. During a mixed-site cutover, avoid editing service accounts on old sites: even a description-only edit can remove an inline restriction there. After every site is upgraded, reconcile accounts against an explicitly reviewed intended policy; a blind resync can propagate the old site's already-weakened state. Pass `--set image.tag=RELEASE.2026-11-12T00-00-00Z` when upgrading Helm chart `7.0.5` with `--reuse-values`.

<span id="maintenance-20261025"></span>
<span id="post-20261026"></span>

## Server 20261109 upgrade checks {#maintenance-20261109}

[Server 20261109](/release/silo/20261109/) (`RELEASE.2026-11-09T00-00-00Z`, package `20261109000000.0.0`, source [`d998292387cc`](https://github.com/pgsty/silo/commit/d998292387ccf1d2907749e0fb1575ef5fb93fda)) is published with embedded Console `v2.7.0`, `mcli 20261109`, `silo-pkg v3.16.0`, and Helm chart `7.0.4` (KES remains `20261026`). Upgrading standalone Console or `mcli` does not add these server-side repairs to older Server binaries.

- **Lock-domain migration:** a single pool whose erasure sets do not all share the same hosts (normally 18 or more hosts with automatic layout) requires draining traffic and confirming every old process has exited before starting any new process, so old and new lock domains never overlap.
- **Restore and pools:** new nodes return `503` for `POST ?restore` while any peer is old or unreachable. Complete multi-pool lifecycle expiry and bulk-delete protection require every node to run `20261109`.
- **Object Lock:** physical version removal in S3 `DeleteObjects` rechecks cross-pool retention and legal hold under the mutation lock ([`6ef3a52fc`](https://github.com/pgsty/silo/commit/6ef3a52fc)); large version-purge batches in protected buckets run sequentially and take longer. Target-side replicated `DELETE` honors destination Object Lock retention and retries refusals.
- **Batch formats:** stop batch submissions and drain or cancel unfinished jobs before changing versions. Resubmit unfinished legacy jobs after all nodes upgrade; `20261026` rejects submitter-bound v2 manifests and reports. See [batch upgrade and rollback](/administration/batch-framework/#upgrade-20261109).
- **S3 data-path verification and Helm:** `ready` and `cluster` probes do not replace bounded signed S3 write/read checks through every node. Preserve bootstrap peer discovery, and explicitly set `image.tag=RELEASE.2026-11-09T00-00-00Z` when upgrading Helm chart `7.0.4` with `--reuse-values`.

Follow the complete [upgrade and rollback procedure](/release/silo/20261109/#upgrade). Design records below retain their original validation scope.

| Area                                      | Design and upgrade references                                                                                                                                                                                                                            |
| ----------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Lifecycle, whole-key deletion and restore | [Multi-pool lifecycle](/blog/design/multi-pool-lifecycle-expiry/), [exact-key deletion](/blog/design/ilm-delete-all-exact-key/), [restored-copy expiry](/blog/design/restored-copy-expiry/), [two-phase restore](/blog/design/native-restore-two-phase/) |
| Locking, reads and healing                | [Single-pool lock domains](/blog/design/single-pool-lock-domains/), [partial-view reads](/blog/design/partial-view-read-404/), [heal dry runs](/blog/design/heal-dry-run-safety/), [failed-write cleanup](/blog/design/failed-rename-empty-prefix/)      |
| Batch and configuration reload            | [Batch authorization and retries](/administration/batch-framework/#silo-lifecycle), [webhook peer reload](/blog/design/audit-webhook-peer-reload/), [IAM revocations](/blog/design/iam-revocations/)                                                     |
| Containers                                | [Healthchecks and distroless images](/compatibility/feature/healthcheck/#distroless)                                                                                                                                                                     |
{.wide .expand}

## Server 20261026 upgrade checks {#maintenance-20261026}

This section covers the [Server 20261026 release](/release/silo/20261026/#server-20261026), source [`c3ad836aed0d`](https://github.com/pgsty/silo/commit/c3ad836aed0d8a7d23c2e44a5eaa3009d08525e3).

| Scenario                            | Behavior change and upgrade action                                                                                                                                                                                                                                                                                                                            |
| ----------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| LDAP users with long normalized DNs | Group-based login continues past missing optional IAM records whose ASCII filename component exceeds 255 bytes; unreadable revocation records and storage errors still fail closed, and writing overlong path records remains unsupported on the object backend. See the [LDAP guide](/administration/identity-access-management/ad-ldap-access-management/). |
| Built-in policy overrides           | Reset removes an override and immediately restores the native policy while retaining in-use checks; delayed peer/etcd notifications reload committed state, and custom-policy deletion still deletes the policy. See [Console policies](/administration/console/security-and-access/#minio-console-admin-policies).                                           |
| Console bucket creation/deletion    | `account-info` reads the live bucket inventory (older Servers can return a stale cached list after refresh); usage statistics remain scanner-derived.                                                                                                                                                                                                         |
| Storage timeouts and rollback       | Preserves drive and internode RPC timeout and cancellation propagation, and forwards internal delete options during overwrite rollback (draft mutation guards and unbounded completion waits are not included in this release).                                                                                                                               |
| Multi-pool deletion                 | Ordinary and bulk deletion clean up non-authoritative copies before removing the authoritative copy and protect shared remote tier references; retry failed deletes after drive recovery.                                                                                                                                                                     |
| Versioned remote-tier expiration    | Lifecycle expiration that only writes a delete marker preserves the prior version's remote tier data (including non-null versions in suspended buckets); data deleted on earlier releases must be restored from backups.                                                                                                                                      |
| Multipart replication               | Forwards the `FULL_OBJECT` checksum type for composite CRC algorithms; upgrade the sending Server and verify pending replication queues.                                                                                                                                                                                                                      |
| Build and packaging                 | Built with Go 1.27.3, Console v2.5.1, mcli 20261026, pkg v3.15.2, and pinned upstream `minio-go`; Windows archives use ZIP. See the [component matrix](/compatibility/versions/#server-20261026).                                                                                                                                                             |
{.wide .expand}

**Read and failure boundaries:** A timeout does not prove that I/O stopped, and delayed rollback remains possible. Lease expiration or network partitions can still allow late commits, and partial metadata updates can still expose stale values or tags. Existing read-quorum and healing rules remain unchanged (stricter fencing, rollback and read-recovery diagnostics remain under the `consistency_strict` build tag); upgrading does not add distributed fencing or automatically repair pre-existing inconsistent objects. The 20261018 Object Lock, IAM, and retired multipart-mode upgrade requirements below continue to apply.

## Server 20261018 upgrade checks {#october-2026}

This section targets the [20261018 release](/release/silo/20261018/), now publicly released. Older audits and the 20260916 sections below retain their historical scope.

| Workload                                      | Change and action                                                                                                                                                                                                                                 |
| --------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Object Lock / version-addressed writes        | Retention requires its base permission and applicable bypass permission; addressed writes require trusted replication; directory and old multipart targets are rechecked under the write lock and fail closed. Upgrade all write-accepting sites. |
| Service accounts / STS / Admin automation     | Explicit self denies and session restrictions apply. Restricted credentials cannot delegate broader access; non-root administrators cannot mutate root-derived credentials. Check the actual actor and external plugin.                           |
| Object inventories and backup synchronization | Eligible uncertain LIST entries are confirmed or cause an error. Read every page and never turn an error into an empty inventory; no cross-page snapshot is promised.                                                                             |
| Multipart listing and cancellation            | The default remains cache/exact-key lookup. The strict switch is ignored with a warning; former strict users lose durable enumeration and strict cancellation. Restart omissions, prefix/pagination limits and delayed creation remain.           |
| Errors / OIDC                                 | Lost staged commit metadata returns `503 SlowDownWrite`; checksum message text can change. JOSE rejects RSA JWKs above 4096 bits, so verify login before upgrading.                                                                               |
{.wide .expand}

See [IAM authorization](/blog/design/iam-admin-authorization/), [LIST recovery](/blog/design/listing-recovery-lock-cost/), the [multipart decision](/blog/design/list-multipart-uploads/#implementation) and [security update](/blog/security/20261018-release-hardening/). #79 and #217 remain unresolved; disk formats and established configuration names are unchanged. The PGSTY stack is supported, with best-effort upstream compatibility.


## Audit scope and method {#scope}

| Boundary          | Audited value                                                                                                                                        |
| :---------------- | :--------------------------------------------------------------------------------------------------------------------------------------------------- |
| Upstream baseline | [`minio/minio@7aac2a2c5b7c882e68c1ce017d8256be2feea27f`](https://github.com/minio/minio/commit/7aac2a2c5b7c882e68c1ce017d8256be2feea27f), 2026-02-11 |
| Silo snapshot     | `pgsty/silo@219670d3176a5b27ded60914390d5ee7e763cf58`, 2026-08-06                                                                                    |
| Commit set        | `7aac2a2c..219670d3`: 96 reachable commits; 93 were on `origin/main` and the final three were committed locally at audit time                        |
| Net source diff   | 523 files, 36,715 insertions, 21,450 deletions                                                                                                       |
| Interpretation    | The behavior of the final snapshot. Intermediate changes later replaced or removed are not presented as current behavior                             |
{.wide .expand}

Every commit in the range was inspected against the final implementation, tests, dependency graph, build recipes, package payloads, container entrypoint, and rendered Helm manifests. The [complete commit ledger](#ledger) tracks every commit in the range, including documentation and CI updates.

The range is defined by Git reachability, including `d4cd4b433` (authored in December 2025 and merged into the post-baseline graph later).

The tagged [`RELEASE.2026-08-04T00-00-00Z`](https://github.com/pgsty/silo/releases/tag/RELEASE.2026-08-04T00-00-00Z) ends at `d88f46cce`, 18 commits before this 2026-08-06 audit head (which subsequently shipped in [Server 20260806](/release/silo/20260806/)).

## Executive compatibility matrix {#matrix}

| Surface                         | Status                                                                      | Practical result                                                                                                                                                                                                                   |
| :------------------------------ | :-------------------------------------------------------------------------- | :--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| S3 wire API                     | Compatible with documented exceptions                                       | Routes, XML/JSON schemas, SigV4, S3 headers, ports, and ordinary error codes retain the MinIO contract. Security and correctness fixes below deliberately reject some requests previously accepted                                 |
| Data disks                      | Compatible                                                                  | `.minio.sys`, erasure metadata, bucket/object layout, healing, replication, and encryption formats keep their names and schemas. Poisoned or unusable metadata is now rejected earlier                                             |
| Configuration                   | Mostly compatible                                                           | Existing `MINIO_*` variables, config keys, KMS/KES, IAM, notification, and storage settings remain. The default per-user directory becomes `~/.silo`, with a deterministic `~/.minio` fallback                                     |
| Metrics and automation APIs     | Compatible                                                                  | `minio_*` Prometheus metrics, `/minio/*` routes, `x-minio-*` headers, admin/S3 error identifiers, and release tag syntax stay unchanged                                                                                            |
| Binary and distribution         | Renamed                                                                     | `minio` becomes `silo`; package, unit, image, chart, archives, checksums, and paths move to the Silo identity. There is no installed server-binary alias                                                                           |
| Runtime identity                | Changed                                                                     | CLI text, banners, HTTP `Server`, User-Agent application names, FTP banner, log names, support links, and some human-readable errors say Silo                                                                                      |
| Upstream network services       | Disabled                                                                    | In-place update, update polling, callhome, SUBNET registration, and diagnostic uploads do not contact MinIO services                                                                                                               |
| Authorization/security          | Intentionally stricter                                                      | OIDC HMAC tokens, unsafe LDAP failures, forged replication metadata, object-only grants for protected bucket writes, shadowed policy inputs, ambiguous version IDs, and several malformed internode requests change behavior       |
| Embedded UI and Go dependencies | Console and MCLI forked behind compatible import paths; pkg on its own path | Silo Console and MCLI are selected with `replace` directives while `github.com/minio/console` / `github.com/minio/mc` paths remain; Silo Pkg is consumed directly under `github.com/pgsty/silo-pkg/v3`                             |
| Mixed-version cluster           | Not supported                                                               | Distributed bootstrap verifies peer binary checksums across releases, and the private `ReadMultiple` storage-REST operation was removed without bumping storage REST v63. Upgrade all nodes as one build and restart them together |
{.wide .expand}

## What deliberately stays compatible {#same}

### Protocol, storage, and configuration names {#stable-contract}

The following MinIO identifiers are compatibility identifiers, not unfinished branding work, and must remain visible:

- the Go module path `github.com/minio/minio` and the inherited `github.com/minio/...` imports;
- the `MINIO_*` environment namespace, including `MINIO_ROOT_USER`, `MINIO_ROOT_PASSWORD`, `MINIO_VOLUMES`, `MINIO_OPTS`, and notification variables;
- S3 and admin routes under `/minio/*`, `x-minio-*` headers, MinIO-specific S3 extensions, and established API error codes;
- Prometheus metric names under `minio_*`;
- the `.minio.sys` internal volume and all existing disk metadata names;
- the default S3 port `9000`, existing `--address` / `--console-address` flags, and release tags of the form `RELEASE.YYYY-MM-DDTHH-MM-SSZ`;
- configuration KV formats, IAM data, KMS/KES configuration, encryption metadata, bucket metadata, replication state, and healing state.

The rebrand guard checks an explicit identifier inventory. The archived `219670d3` manifest contained 137 imports, 436 environment names, 19 metric namespaces, 84 headers, 330 routes, one root, three Grid namespaces, 15 storage identifiers, 58 policy identifiers and 9,014 exported symbols. The [current source manifest](https://github.com/pgsty/silo/blob/f99ed829b5eba549160725f035156c9e020b6a07/buildscripts/rebrand-guard/compat-baseline.json) is version 4 and no longer tracks exported symbols. Run `make rebrand-guard` against the exact source revision to review intentional inventory changes.

No data copy or metadata rewrite is required when the same disks move from MinIO to Silo. This does not mean every malformed historical object is accepted: the storage hardening described below rejects unsafe paths, invalid erasure geometry, negative part sizes, and poisoned metadata that older code could carry farther into the stack.

### Source compatibility {#source-compatibility}

The server module remains `github.com/minio/minio`, and Console and the client library are selected through replacements without forcing callers to rewrite imports:

```go
replace github.com/minio/console => github.com/pgsty/silo-console ...
replace github.com/minio/mc      => github.com/pgsty/mc ...
```

Server 20261216, Console v2.8.5 and mcli 20261216 all require [silo-pkg v3.17.5](/release/pkg/3.17.5/) directly. The package has used its own module path since [v3.13.0](/release/pkg/3.13.0/). Server 20261207 used v3.17.3 and Server 20261112 used v3.16.1.

```go
require github.com/pgsty/silo-pkg/v3 v3.17.5
```

The historical `replace github.com/minio/pkg/v3 => ...` arrangement is retired; `github.com/minio/pkg/v3` now appears only as a legacy *indirect* dependency (via `colorjson`/`dperf`), separate from the maintained policy implementation. The upstream SDK `github.com/minio/minio-go/v7` is the other explicit exception: it is consumed directly from upstream at a verified commit, and the retired `silo-go` fork is not part of the maintained graph.

This preserves most source compatibility, but it is not an assertion that every private or exported Go symbol is frozen. The internal `ReadMultiple` storage interface was removed, and the selected `silo-pkg` release has several developer-visible fixes described in [Dependencies](#dependencies).

The maintained source remote is `github.com/pgsty/silo` on branch `main`; the former `minio` branch is archived. `go install github.com/minio/minio@...` still resolves the upstream project, not Silo, so clone the Silo repository or use an explicit module `replace`. Contributions no longer require MinIO's CLA, but commits require DCO sign-off (`git commit -s`).

## Identity, binary, and outbound-service changes {#identity}

| Surface                    | Upstream baseline                                                   | Silo snapshot                                                                                                     | Compatibility consequence                                                                                             |
| :------------------------- | :------------------------------------------------------------------ | :---------------------------------------------------------------------------------------------------------------- | :-------------------------------------------------------------------------------------------------------------------- |
| Server executable          | `minio` / `minio.exe`                                               | `silo` / `silo.exe`                                                                                               | Scripts and absolute paths must change. Archives, packages, and images do not install a `/usr/bin/minio` server alias |
| Version output             | MinIO identity                                                      | Silo release/commit/runtime, AGPL, upstream copyright, PGSTY modification copyright, and MinIO technology lineage | Parsers should rely on stable fields, not grep for `MinIO` prose                                                      |
| Local config home          | `~/.minio`                                                          | `~/.silo` for a new home                                                                                          | See the fallback rules below; data disks are unrelated                                                                |
| HTTP identity              | `Server: MinIO` and MinIO application UAs                           | `Server: Silo`; internal batch/fan-out/perf UAs use `silo-*` / Silo names                                         | Protocol headers such as `x-minio-*` remain unchanged; identity-sensitive monitoring may need an update               |
| Human text                 | MinIO banner, help, errors, examples, FTP greeting, support links   | Silo identity; examples prefer `mysilo`                                                                           | Exact-string log parsers and snapshots may change, not status/error codes unless listed elsewhere                     |
| Integration-visible labels | MinIO NATS/Redis connection names and Veeam model                   | NATS name `Silo Notification`, Redis `CLIENT SETNAME Silo`, Veeam model `"Silo <release>"`                        | Broker dashboards, connection-name filters, and Veeam inventory display can change                                    |
| KMS validation prose       | MinIO-branded conflict messages                                     | Brand-neutral “both KMS/KES/static-key configuration” messages                                                    | Configuration rules are the same; exact-text automation can change                                                    |
| Updater                    | Release polling and in-place update paths                           | Permanently disabled                                                                                              | `MINIO_UPDATE` is parsed but cannot re-enable it; admin update routes remain and fail stably instead of disappearing  |
| Callhome/SUBNET            | Registration, callhome, support uploads, embedded MinIO support key | Configuration is accepted for migration but forced off; no registration/upload/post; no fallback encryption key   | Remove automation that expects MinIO-operated services. Requester-key inspect encryption remains                      |
| Embedded Console           | Upstream snapshot had the Console stripped                          | Silo Console v2.1.1, English/Chinese UI, Metrics V3, no SUBNET UI                                                 | Browser behavior and assets change; the S3/Admin API boundary remains the server contract                             |
| Bundled client in OCI      | No maintained fork contract                                         | `/usr/bin/mcli` plus `/usr/bin/mc -> mcli`                                                                        | This `mc` is the client compatibility alias, never a server alias                                                     |
| Warm-tier probe            | Temporary object contains `MinIO`                                   | Same-length probe contains `Silo!`                                                                                | Only observable through backend inspection or a failed cleanup; protocol semantics do not change                      |
| Log rotation default       | `minio-*.log`                                                       | `silo-*.log`                                                                                                      | Log collectors matching filenames must change                                                                         |
{.wide .expand}

The deleted `/api/health/upload` reference was an **outbound SUBNET URL path**, not a local Silo HTTP endpoint. The compatibility change is that Silo no longer issues that POST; it is incorrect to describe this as removal of a server route.

### Default configuration-directory selection {#config-dir}

Unless `--config-dir` is explicit, Silo makes one decision at startup:

| Home-directory state     | Selected directory | Message                                         |
| :----------------------- | :----------------- | :---------------------------------------------- |
| Neither directory exists | `~/.silo`          | none                                            |
| Only `~/.silo` exists    | `~/.silo`          | none                                            |
| Only `~/.minio` exists   | `~/.minio`         | informational legacy notice; no files are moved |
| Both exist               | `~/.silo`          | ambiguity warning                               |
{.wide .expand}

`--config-dir` always wins. Unless `--certs-dir` is also supplied, the certificate directory follows the selected configuration directory. For deterministic automation, set `--config-dir` instead of depending on filesystem discovery.

The fork adds only three server configuration controls that materially change compatibility behavior; there is no parallel `SILO_*` replacement namespace:

| Setting                                                                    | Purpose                                                         | Default                                    |
| :------------------------------------------------------------------------- | :-------------------------------------------------------------- | :----------------------------------------- |
| `MINIO_API_TRUSTED_PROXIES`                                                | General source-address trust boundary                           | unset: exact historical trust-any behavior |
| `MINIO_IDENTITY_LDAP_STS_TRUSTED_PROXIES` / LDAP key `sts_trusted_proxies` | Source buckets used by LDAP STS failure limiting                | no trusted proxy; use the socket peer      |
| `MINIO_API_LEGACY_BUCKET_RESOURCE_MATCH`                                   | Temporary rollback for the protected bucket/object IAM boundary | off                                        |
{.wide .expand}

Notification KV registration fixes do not rename their existing environment variables. `MINIO_UPDATE`, SUBNET, and callhome inputs are retained only as ignored/migration-compatible inputs as described next. `SILO_OPTS` appears only inside the generated inspect helper, not as a general replacement for `MINIO_OPTS`.

### Updater, callhome, SUBNET, and inspect {#offline-services}

- Startup never polls `dl.min.io`; the release URL and upstream minisign root are absent.
- `MINIO_UPDATE` values that request updates produce a warning and are ignored. Public and peer admin update handlers remain registered, returning `MethodNotAllowed` or the stable “in-place updates are disabled” error.
- Legacy `subnet` and `callhome` keys remain parseable so an old config can start. Registration state is always false, Console SUBNET variables are unset, callhome is forced off, and no diagnostic or license payload is posted.
- Inspect output is encrypted only for a requester-provided public key. It no longer falls back to MinIO's built-in support key. The helper is `start-silo.sh`, invokes `silo`, and includes `cluster.info` only in the requester-key flow.
- Upgrade through a package manager, an image rollout, or an orchestrator. Do not call `mc admin update` / `mcli admin update` against Silo as an upgrade mechanism.

## Installation and deployment compatibility {#delivery}

### RPM, DEB, and APK {#packages}

The package is `silo` for Linux amd64/arm64. Its relevant payload is:

```text
/usr/bin/silo
/usr/lib/systemd/system/silo.service
/etc/default/silo                 (config, noreplace)
/usr/lib/sysusers.d/silo.conf
/usr/share/doc/silo/LICENSE
/usr/share/doc/silo/NOTICE
```

The package creates a system `silo:silo` account without a home. It does **not** chown existing data, migrate ownership, stop a running MinIO service during installation, or declare package-manager `Provides`, `Obsoletes`, `Replaces`, or `Conflicts` against the `minio` package. Both packages can therefore be installed, but their services cannot run together through the shipped units.

`silo.service` has `Conflicts=minio.service`, runs as `silo:silo`, and reads `/etc/default/minio` first and `/etc/default/silo` second. The shipped Silo file has no active assignments, so a legacy file continues to work until an administrator overrides it in the later file. It starts:

```text
/usr/bin/silo server $MINIO_OPTS $MINIO_VOLUMES
```

Before switching the unit, make every data, certificate, KMS credential, and environment-file path readable by `silo` and every writable path writable by it. An old deployment owned by `minio:minio` will otherwise fail at startup. Package removal stops/disables `silo.service`; package upgrades do not deliberately stop the running service in the pre-remove hook.

### Container image {#container}

The source repository is `github.com/pgsty/silo`; the intended image name is `docker.io/pgsty/silo`. There is no registry-level promise that `pgsty/minio` redirects to it.

- The server exists only at `/usr/bin/silo`; an explicit `/usr/bin/minio ...` command breaks.
- The entrypoint translates a first argv word of `minio` to `silo`, and prepends `silo` when argv starts with `server`, `fmt-gen`, or an option. Consequently the common `command: minio server /data` form continues to work.
- An explicitly requested shell or utility is left alone.
- Every privilege path uses `exec`, so the server becomes PID 1 and receives `SIGTERM` for graceful shutdown instead of timing out behind the entrypoint.
- `HOME=/tmp` is the image default and is normalized to a writable directory for arbitrary-UID and legacy `MINIO_USERNAME` drop-user execution.
- Port `9000`, `/data`, and the `MINIO_*` interface remain. The amd64/arm64 image manifest also contains checksummed MCLI `RELEASE.2026-08-06T00-00-00Z` (bumped in the release commit after this audit head) and the client-only `mc` symlink.
- OCI license material is under `/licenses/{LICENSE,NOTICE,CREDITS}`.

### Helm chart {#helm}

The inherited `helm/minio` chart, `helm-releases`, root chart index, and reindex helper were removed. The maintained chart is `helm/silo`; the 20260806 release ships chart version `7.0.1` (the audit head still carried `7.0.0`).

Most values deliberately keep their established names, including `minioAPIPort`, `minioConsolePort`, and all `MINIO_*` environment settings. The changes that matter during migration are:

- the server uses `pgsty/silo` and bucket jobs use `pgsty/mc`. For [Chart 7.3.7](/compatibility/versions/#helm-737), pin the two tags separately as shown below.
- generated resource names and labels follow chart name `silo`;
- default service account becomes `silo-sa`;
- certificate/client mount paths move from `/etc/minio/{certs,mc}` to `/etc/silo/{certs,mc}`;
- no insecure `console/console123` user is created by default (`users: []`);
- post-job examples prefer alias `mysilo`, while `myminio` is also registered so inherited `customCommands` can still resolve it;
- the new chart executes `silo`, so an image-only rollback to an old MinIO image is not safe.

To preserve the old Kubernetes object identities while adopting the new chart, start from the exact old values and set at least:

```yaml
nameOverride: minio
fullnameOverride: <the-old-full-release-name>   # for example my-release-minio
serviceAccount:
  name: minio-sa
image:
  repository: pgsty/silo
  tag: RELEASE.2027-01-01T00-00-00Z
mcImage:
  repository: pgsty/mc
  tag: RELEASE.2026-12-16T00-00-00Z
```

Render both charts and compare Services, selectors, StatefulSets/Deployments, PVC templates, Secrets, service account, storage mounts, environment, and ports before applying. Roll back **chart and image together**.

### Archives, provenance, and legal files {#artifacts}

Release archives are named `silo_<version>_<os>_<arch>` and contain the executable, README, LICENSE, and NOTICE. The checksum manifest is `silo_<version>_checksums.txt`; each archive receives an SPDX JSON SBOM, and the checksum set is accompanied by a keyless Sigstore bundle. Static, CGO-disabled, `kqueue`-tagged binaries are published only for Linux, macOS, and Windows on amd64/arm64; formerly compile-checked but unshipped architectures are no longer release gates. RPM/DEB/APK are built for Linux amd64/arm64, with timestamp package versions such as `YYYYMMDDHHMMSS.0.0` (RPM release `1`) and a separate package checksum manifest. Normal builds no longer stamp the build host's GOPATH/GOROOT, improving reproducibility and removing path leakage.

Unlike the upstream baseline Docker recipe, which downloaded and verified a prebuilt `dl.min.io` server, the Silo release image consumes the exact source-built, attested release archive at the selected tag. Image publication is a separate, explicitly dispatched workflow after a GitHub release; build success alone does not publish it.

`CREDITS` is regenerated from the modules actually linked into the server and guarded in CI. It is included in the OCI image; it is intentionally omitted from packages and archives because of its size. Upstream AGPL and copyright notices remain, alongside PGSTY's modification notice.

## Runtime and security behavior changes {#runtime}

These are user-visible changes even when they close a vulnerability. “Stricter” means a request, policy, token, configuration, or corrupted internal message that formerly succeeded or failed differently can now be rejected.

### Authentication, IAM, and request identity {#auth-iam}

| Change                                                                      | Final behavior                                                                                                                                                                                                                                                                                        | Who must act                                                                                                                                                                         |
| :-------------------------------------------------------------------------- | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| OIDC JWT verification (`d24f449e0`)                                         | The client secret is no longer a verification key. Only asymmetric JWKS algorithms `RS256/384/512`, `ES256/384/512`, `RS3256/3384/3512`, and `ES3256/3384/3512` are accepted. `HS256/384/512` tokens fail; unknown `kid` still triggers the established JWKS refresh/retry path                       | An IdP signing Silo tokens with HMAC must migrate to an asymmetric JWKS key                                                                                                          |
| LDAP STS errors (`3b950f8fa`)                                               | Unknown user and bad password share one external `InvalidParameterValue` authentication failure. LDAP infrastructure failures remain server errors and are logged                                                                                                                                     | Clients must not distinguish account existence from response text                                                                                                                    |
| LDAP STS rate limiting (`18b712d49`, `9e10f6d9a`, `f44110890`, `5e40665ac`) | Per-source, per-node in-memory bucket: burst 10, refill one per 6 seconds, idle TTL 15 minutes. Only authentication failures consume tokens; success and infrastructure failures refund them. Exhaustion returns HTTP 429, `ThrottlingException`, `Retry-After: 6`                                    | Proxies should configure `MINIO_IDENTITY_LDAP_STS_TRUSTED_PROXIES`; it is separate from the general source-address setting                                                           |
| LDAP trusted-proxy source                                                   | For an allow-listed socket peer, clean `X-Real-IP` is preferred; otherwise XFF is walked right-to-left past trusted hops. RFC 7239 `Forwarded` is ignored. A proxy **must overwrite** X-Real-IP                                                                                                       | Review ingress header sanitation; the limiter is not a distributed account lockout                                                                                                   |
| LDAP service-account lookup                                                 | “User DN not found” matching is case-insensitive, preserving the intended Admin no-such-user / login-name error classification across dependency message capitalization                                                                                                                               | Only brittle clients that depended on the accidental misclassification see a difference                                                                                              |
| Bucket/object IAM boundary (`97b7d2804`)                                    | Twelve protected bucket-write actions no longer inherit an Allow from only `arn:aws:s3:::bucket/*`; the bare bucket ARN is required. Deny/NotResource and built-in `*` policies retain their semantics                                                                                                | Add `arn:aws:s3:::bucket` to custom policies that legitimately perform protected bucket writes, or use the temporary global escape hatch `MINIO_API_LEGACY_BUCKET_RESOURCE_MATCH=on` |
| Protected actions                                                           | Delete/ForceDelete bucket; put/delete bucket policy; put replication, lifecycle, object-lock, versioning, or CORS; delete CORS; put bucket QoS or inventory configuration                                                                                                                             | Read/list, create bucket, tags, encryption, and notifications keep the inherited matching behavior                                                                                   |
| Effective policy inputs (`2f55347f7`)                                       | Server-derived conditions cannot be shadowed by a same-named header/query parameter. Exact keys win in the policy package. Existing/request tags, storage class, content/copy/checksum, object-lock, signature age, and list parameters are sourced from the value actually consumed by the operation | Policies that accidentally depended on attacker-controlled shadow values stop matching                                                                                               |
| Request tags                                                                | PutObject, CreateMultipartUpload, and PutObjectTagging bind `s3:RequestObjectTag/*` to the parsed input. ExistingObjectTag comes only from stored metadata. Other operation paths keep the inherited header fallback                                                                                  | Re-test tag-conditioned write policies                                                                                                                                               |
| `s3:signatureAge`                                                           | Present only for verified presigned SigV4 requests                                                                                                                                                                                                                                                    | Raw `x-amz-signature-age` injection no longer creates the condition                                                                                                                  |
| `s3:versionid` (`744a9dcd7`)                                                | Absent means absent, whitespace is normalized, and DeleteObject/MultiDelete uses the effective per-object version. A URL version cannot decoy a different XML version                                                                                                                                 | Re-test version-conditioned delete policies and any policy relying on Null                                                                                                           |
| Replication metadata (`56fa63bfd`)                                          | Ordinary PUT/COPY cannot inject internal replication status/time metadata. An authenticated replica request must have `ReplicateObjectAction`; multipart and Snowball replication flows retain their legitimate metadata                                                                              | Custom replication callers must use the authorized replication path                                                                                                                  |
{.wide .expand}

The bucket-boundary escape hatch is startup-global and all-or-nothing. It exists for migration, not as a permanent mixed-policy mode. An empty or unparseable LDAP source is deliberately not placed into one shared limiter bucket; it is not throttled until a usable source can be derived.

### General source-address trust {#trusted-proxies}

`fe6dc4780` adds `MINIO_API_TRUSTED_PROXIES`, because the chosen client address feeds `aws:SourceIp`, audit `remotehost`, event `Host`, admin trace, and node-to-node forwarding.

| Value           | Result                                                                                                                                                                        |
| :-------------- | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| unset           | Exact inherited behavior: trust source headers from any peer; left-most XFF, then X-Real-IP, then `Forwarded`                                                                 |
| `none` or `off` | Ignore all three source-address headers and use the TCP peer                                                                                                                  |
| IP/CIDR list    | Trust headers only when the TCP peer is listed; walk XFF right-to-left past trusted hops (maximum 100), then use the last X-Real-IP line, then walk `Forwarded` right-to-left |
{.wide .expand}

Malformed entries, a non-empty list naming no proxy, or a remote `env://` read failure fail closed and stop startup rather than reverting to trust-any. Invalid values inside a received chain are skipped; no usable address falls back to the peer. Loopback is implicitly trusted only for the FTP/SFTP peer bridge, not skipped as an arbitrary hop inside a client chain.

The inherited `_MINIO_API_XFF_HEADER=off` retains its exact old semantics and initialization timing: it disables only XFF parsing, not X-Real-IP or `Forwarded`, and therefore is not a security boundary. Configure every cluster peer that legitimately forwards requests and ensure edge proxies overwrite or strip client-provided source headers.

### S3 request and response behavior {#s3-behavior}

| Area                           | Change and compatibility effect                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| :----------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Presigned streaming auth       | A query/presigned SigV4 request declaring `STREAMING-UNSIGNED-PAYLOAD-TRAILER` is rejected with `SignatureVersionNotSupported`; it cannot fall through to anonymous authorization. Header SigV4 is verified before body processing                                                                                                                                                                                                                                   |
| Snowball                       | Authorization happens before tar extraction; the streaming-trailer bypass cannot write objects before a later failure                                                                                                                                                                                                                                                                                                                                                |
| S3 Select record limits        | CSV input, JSON Lines input, and output records over 1 MiB return an `OverMaxRecordSize` event. JSON Lines always uses the bounded reader (possibly slower on SIMD-capable CPUs), JSON parse errors use `JSONParsingError`, and already completed records can precede the terminal error                                                                                                                                                                             |
| Streaming responses            | The tracking writer implements `Flush`; Write/Flush records an implicit HTTP 200. ListenBucketNotification/watch streams and S3 Select keepalives reach clients, while audit/status metrics record the committed status correctly                                                                                                                                                                                                                                    |
| Multipart full-object checksum | FULL_OBJECT CRC32/CRC32C/CRC64NVME completion may omit every per-part checksum. If any are supplied they are still checked; COMPOSITE still requires every part. Explicit completion type is validated even without an object checksum value: mismatch is `BadDigest`, unknown type is `InvalidArgument`. CRC64NVME + COMPOSITE is rejected by the later #93/#96 repairs, included in Server 20260903. A zero-byte multipart object's checksum is retained correctly |
| CopyObject checksum response   | CopyObject XML and HTTP headers report the committed checksum using destination encryption context. SSE-C source key A and destination key B remain separate; same-object key rotation reports checksum fields under the new key. Stored data and checksum format are unchanged                                                                                                                                                                                      |
| Multipart part ordering        | Duplicate or non-increasing part numbers fail with `InvalidPartOrder` before assembly. Gaps and a first part other than 1 remain legal; the upload stays available for retry                                                                                                                                                                                                                                                                                         |
| Erasure read pooling           | Correct shard-buffer ownership is restored, avoiding loss of pooling and a wrong-buffer association that could cause hangs, corruption, or severe performance loss                                                                                                                                                                                                                                                                                                   |
| Update buffers                 | Returned download buffers are owned correctly; the public updater was subsequently disabled, so no current supported upgrade path exercises this code                                                                                                                                                                                                                                                                                                                |
{.wide .expand}

### Distributed storage and private APIs {#storage-rest}

These changes are normally invisible to an S3 client but are compatibility changes for mixed clusters, custom internal callers, corrupted disks, and adversarial peers.

- `ReadMultiple` and its private storage-REST `/rmpl` endpoint, client method, exported Go types, and metric were removed. External S3 List/Get operations are unchanged. `storageRESTVersion` remains v63, so do not infer mixed-node compatibility from the version number.
- Every remote StorageAPI path field, nested metadata name, and raw-volume sink is validated at the storage boundary, including peer-S3 Grid messages. Lexical traversal, volume-root aliases, and Windows separator/drive forms are rejected.
- Erasure geometry, non-positive blocks, negative part sizes, and unusable stored erasure metadata are rejected at all decoded sinks and during CheckParts/VerifyFile.
- Internode allocation declarations are bounded: AppendFile caps preallocation at 1 MiB while still accepting the body; DeleteVersions grows as it decodes and rejects negative declarations; legacy ReadFile is capped at 5 GiB.
- Deadline-bounded work converts worker panics into errors and logs a bounded stack instead of taking down the process.
- `ReadParts` keeps the actual backend error across keepalive frames. An empty part list returns a successful empty result without a trace panic or leaked goroutine.
- HTTP stream helpers left orphaned by `ReadMultiple` were deleted later; that cleanup creates no additional public behavior change.

This containment is lexical. It does not resolve filesystem symlinks, and native Windows server CI was not available for the audit. Upgrade every node together and keep untrusted clients away from the internode port even though root credentials and validation protect it.

### Notification configuration and audit output {#notify-audit}

- NATS now registers parser-consumed `user_credentials`, `nkey_seed`, and `tls_handshake_first`; AMQP registers `immediate`. Existing environment variable names stay unchanged.
- The old literal `MINIO_NOTIFY_NATS_USER_CREDENTIALS` remains accepted for NATS only. Precedence is environment, new key, then old migration key.
- AMQP legacy migration maps `immediate` correctly. Invalid notification errors identify names but no longer echo credential values.
- PostgreSQL and MySQL notification configuration uses the canonical `connection_string` or `dsn_string`; explicit strings pass through unchanged. The retained internal PostgreSQL fallback builder quotes values and uses the correct `user` keyword, but discrete fields are not a supported KV input.
- Dangling-object deletion audit events once again include per-drive errors under `merrs`.

The inherited database-notification migration risk is closed by `f1ba68358`: migration no longer writes unregistered discrete connection keys. An enabled pre-KV target without `connection_string` or `dsn_string` now stops startup with a credential-free error. Convert, disable, or remove such targets before upgrading; diagnostic bundles exported before this fix may contain a historical plaintext database password and should be treated accordingly.

## Toolchain, dependencies, and embedded components {#dependencies}

The build declaration moved from Go 1.24 plus a 1.24.8 toolchain to `go 1.26.5`. That can change TLS, HTTP, DNS, scheduler, garbage-collector, and standard-library edge behavior even where no Silo source line changed. Security-sensitive dependencies were also advanced, including Go-Jose, OpenTelemetry, Go crypto/network modules, cloud SDKs, etcd, NATS, and compression libraries.

Observable edge corrections inherited through those updates include Go TLS/X.509/URL/archive fixes; MQTT oversized UTF-8 packet encoding; malformed Azure NTLM challenge handling; Thrift framed transport and 32-bit compilation; NATS authentication, authorization, identity, and denial-of-service fixes; and Prometheus remote-read/write and UI hardening. The jsonparser CVE-2026-32285 investigation produced no patch: the resolved v1.1.2 already contained the fix and no vulnerable reachable symbol was found, so it creates no compatibility delta in this range.

Important deliberate dependency decisions are:

| Component       | Final selection                                                                                                            | Compatibility rationale / effect                                                                                                                                                    |
| :-------------- | :------------------------------------------------------------------------------------------------------------------------- | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Console         | `pgsty/silo-console` v2.1.1 behind `github.com/minio/console`                                                              | Restores the embedded UI, applies Silo branding and bilingual text, adds Metrics V3, removes SUBNET flows, and fixes untranslated metric legends                                    |
| Client library  | `pgsty/mc` behind `github.com/minio/mc`                                                                                    | Keeps Console's import path while consuming the maintained MCLI fork                                                                                                                |
| Shared package  | `pgsty/silo-pkg/v3`, consumed directly at its own module path (v3.14.1; behind `minio/pkg/v3` via `replace` up to v3.12.x) | Breaking module-path move in [v3.13.0](/release/pkg/3.13.0/); supplies the IAM exact-match half, LDAP TLS/StartTLS/deadline/close fixes, certificate-watcher cleanup, and RNG fixes |
| Kafka           | Sarama 1.45.1                                                                                                              | Pinned to avoid a breaking broker-negotiation drift                                                                                                                                 |
| PostgreSQL      | lib/pq 1.10.9                                                                                                              | Pinned to avoid a nil-`[]byte` / PostgreSQL-before-14 behavior regression; generated DSN quoting is fixed in server code                                                            |
| Compression     | klauspost/compress 1.18.7                                                                                                  | Explicit security/correctness upgrade                                                                                                                                               |
| Thrift          | 0.24.0                                                                                                                     | Fixes 32-bit builds                                                                                                                                                                 |
| systemd library | require 22.7, replace with 22.6                                                                                            | Retains NetBSD compilation until the monotonic-clock regression is fixed upstream                                                                                                   |
{.wide .expand}

The LDAP package now honors TLS fields for `ldaps://`, keeps StartTLS active even with `server_insecure`, avoids a nil-TLS panic, applies a StartTLS deadline, and closes a connection after failed StartTLS. Certificate-watcher shutdown no longer leaks; on Windows, polling can delay reload by up to about ten seconds. RNG subkey entropy/reset behavior is corrected, although the server does not exercise the reset path.

For external Go consumers of `silo-pkg`, two changes are broader than this server's own call paths: `xtime.Duration` JSON moves from integer nanoseconds to duration strings, and some AIStor action vocabulary / protected-action helpers differ from upstream. In particular, `Policy.IsAllowedActions` can disagree on protected actions; the server does not call it. The server stores the relevant state through YAML/msgp and does not call the differing AIStor/action helper paths, so no server data migration or authorization delta was found from those library changes.

Generated `String()` files were regenerated under the new toolchain. Valid enum output remains the same; the diff is generator provenance and invalid-value formatting machinery, not a separately claimed S3 behavior change.

## Changes since the 2026-08-06 audit {#since-20260806}

The sections above describe the `219670d3` snapshot. The table below records the behavior changes merged to `main` after it and consolidated in the 20260903 release.

| Area                     | Change                                                                                                                                                                                                                                     | Where                                                                                                                                      |
| :----------------------- | :----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :----------------------------------------------------------------------------------------------------------------------------------------- |
| Authorization            | Explicit version deletes are authorized as `s3:DeleteObjectVersion` and `DeleteObjects` authorizes each entry; user and group status changes require the action matching the target status; policy writes reject bare ARN prefixes         | [#104](https://github.com/pgsty/silo/pull/104), `58735ee38`, `229fe2b3c`, `eee05a17c` (SN-2026-005, -009, -010)                            |
| Replication trust        | Replication-only headers grant replication semantics only with the exact marker and `s3:ReplicateObject` / `s3:ReplicateDelete`; otherwise they are removed after signature verification                                                   | [#101](https://github.com/pgsty/silo/pull/101) (SN-2026-008)                                                                               |
| SSE-C                    | Zero-byte objects and `GetObjectAttributes` authenticate the customer key; null-version and in-place key-rotation copies no longer rewrite objects into unreadable ciphertext; CopyObject reports checksums under the destination key      | `b73581b05`, `474cd5801`, `05df6e70d`, `ffb70eb37`, `e73436c99` (SN-2026-006, -007)                                                        |
| Checksums                | Server-side part checksums, federated `UploadPartCopy`, `ChecksumType` in `CompleteMultipartUpload`, AWS-aligned completion errors, rejection of unknown algorithms and of `CRC64NVME` with `COMPOSITE`                                    | `7fea6d5a5`, `8d76a255c`, `d014a12cf`, `5d152416d`, `7c103389f`, `d28885d0e`                                                               |
| Listing                  | `ListObjects` on a missing bucket returns `NoSuchBucket` on the shortcut paths that previously returned an empty listing                                                                                                                   | `e9c5340be`                                                                                                                                |
| Per-bucket CORS          | Real `?cors` API; a bucket configuration overrides the global policy; the pre-authentication lookup reads resident metadata only and otherwise applies the global policy; site replication converges CORS with a last-writer-wins register | [#71](https://github.com/pgsty/silo/pull/71), [#80](https://github.com/pgsty/silo/pull/80), [#101](https://github.com/pgsty/silo/pull/101) |
| Bucket metadata          | `metadata.lock` serializes every bucket-configuration writer; `ForceCreate` and site adoption keep existing configuration; a locked bucket always carries plain Enabled versioning                                                         | [#103](https://github.com/pgsty/silo/pull/103), `dd3bdb808`                                                                                |
| Site replication         | Object Lock configuration replicates in its own field (the legacy `Tags` carrier is still accepted); status is accounted per site; validity probes verify permissions under the rule prefix                                                | `3861f33cb`, `fb406fdc9`, `c9ad74673`, `5db7be4ee`                                                                                         |
| Configuration            | Legacy database notification targets require a DSN; `MINIO_CONFIG_ENV_FILE` uses a dedicated parser that keeps named targets                                                                                                               | `f1ba68358`, `6b0998157`, `2aea7fe9c`                                                                                                      |
| Toolchain and components | Go 1.27.1; upstream `minio-go` at `0e78d3f18efe` (`silo-go` retired); `silo-pkg` v3.13.2; Console v2.3.0 (see the [Console page](/compatibility/console/)); bundled [mcli 20260903](/release/mc/20260903/)                                 | `43f4bb7ed`, `4d6e1ea8e`, final dependency refresh                                                                                         |
{.wide .expand}

The shared package's own-module move ([v3.13.0](/release/pkg/3.13.0/), a **breaking** change for Go consumers) was already adopted by published Server 20260903: that tag directly requires `github.com/pgsty/silo-pkg/v3 v3.13.2`. The September 13 refresh moved the maintained stack to v3.14.0 and Server 20260916 requires v3.14.1; neither is the first Server adoption of the new path. See the [component matrix](/compatibility/versions/) for each build.

## Changes released in Server 20260916 {#september-2026}

These changes shipped in [Server 20260916](/release/silo/20260916/) and are **not included in Server 20260903**. See the [version matrix](/compatibility/versions/#source-review) for per-repair scope and companion-component status, and the overview IDs for user impact.

| Area                                | Observable change                                                                                                                                                                                                                                                                    | Classification and details                                                                                                                                                                                                                                |
| ----------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| New administration APIs             | `GET /minio/admin/v3/multipart-preflight` checks multipart migration readiness without modifying state. New peer `GET/PUT /minio/admin/v3/site-replication/peer/iam-revisions` operations synchronize revisions and revocations.                                                     | [O06](/compatibility/#o06) / [multipart preflight](/blog/design/list-multipart-uploads/#implementation-20260916); [O07](/compatibility/#o07) / [IAM protocol](/blog/design/iam-revocations/#upgrade)                                                      |
| S3 conditions and multipart listing | Multi-pool conditional writes, multipart completion and version deletion verify metadata more strictly. Strict multipart pages are capped at 1,000 and require explicit opt-in and preparation. Legacy remains the default; its cache path can still exceed the requested page size. | [O04](/compatibility/#o04), [O06](/compatibility/#o06) / [multi-pool consistency](/blog/design/multi-pool-object-consistency/), [listing modes](/blog/design/list-multipart-uploads/#implementation-20260916)                                             |
| Authorization and persistent state  | Self-service password changes and user creation use separate permissions. Persistent IAM revocations and bucket-configuration deletion state affect coordinated upgrades and recovery; general bucket-configuration tombstone export is off by default.                              | [O02](/compatibility/#o02), [O07](/compatibility/#o07) / [password migration](/compatibility/password-permissions/), [IAM upgrades](/operations/replication/iam-upgrade/), [configuration convergence](/blog/design/bucket-metadata-convergence/#rollout) |
| Data and replication                | Further fixes cover multi-pool replicas, tag and Object Lock ordering, delete-marker recovery, SSE-C and federated copies; they do not reconstruct lost historical state automatically.                                                                                              | [G07–G10](/compatibility/#g07) / [replica audit](/operations/replication/replica-metadata-audit/), [version notes](/compatibility/versions/#source-review)                                                                                                |
| HTTP and TLS                        | Request headers use an absolute read deadline. TLS defaults need checking with older proxies and identity providers; bodies retain the existing rolling idle timeout.                                                                                                                | [O03](/compatibility/#o03) / [header timeouts](/blog/design/request-header-timeouts/), [TLS/OIDC](/blog/design/go127-tls-oidc-discovery/)                                                                                                                 |
{.wide .expand}

Distinguish API additions, removals and behavioral changes: per-bucket CORS [implements existing placeholder APIs](#since-20260806); `ReadMultiple` is a [removed private storage operation](#storage-rest); online updates [retain an entry point with the function disabled](#offline-services). `silo healthcheck` and `mcli checksum verify` are new commands that call existing health endpoints and read objects for local auditing, respectively.

### Runtime and observability {#observability}

See [G12](/compatibility/#g12) and [B03](/compatibility/#b03). The `minio_*` namespace and existing metric paths remain, but the metric set and value meanings are not frozen:

- [MRF drop counters](/blog/design/replication-reliability/#mrf) are exposed through administration statistics and Prometheus v2/v3. They count queue entries; several may refer to one object, so they are not counts of lost objects.
- [IAM revocation metrics](/blog/design/iam-revocations/#errors) report retained deletion records, reconciliation failures, duration and last success. Interpret them using each node's collection semantics.
- Bucket-quota metrics report effective quotas, and CPU metric collection gains concurrency protection. These affect monitoring values and runtime stability respectively; no universal speedup is implied.

Review affected dashboards and alerts when upgrading.

## Known residual risks and non-fixes {#limits}

1. **Source IP is still forgeable by default.** Unset `MINIO_API_TRUSTED_PROXIES` deliberately retains upstream trust-any behavior. Set `none` for direct deployments or an exact proxy allowlist for proxied deployments.
2. **Version-condition follow-up.** #104 repaired per-entry governance-bypass version authorization in Server 20260903. The Snowball PAX-version ordering observation concerns a separate path. Some identity conditions still retain present-empty semantics.
3. **Multipart parser defense is not complete.** Handler-level ordering is fixed, but the object layer has no independent uniqueness defense; XML-root validation and the inherited nonnumeric-part error mapping were not changed.
4. **Legacy notification migration remains risky.** Review it as described above.
5. **Storage path validation is lexical.** Symlinks are not resolved; native Windows execution was not independently covered.
6. **Private APIs are not a stable compatibility promise.** `ReadMultiple` proves that a same-numbered storage REST protocol can still lose an operation; combined with bootstrap binary checksum verification, distributed clusters should always be upgraded as one build across all nodes.
7. **Informational HTTP responses remain imperfectly tracked.** The response-tracking layer treats a 1xx response as final. The Flush/implicit-200 change did not introduce this behavior and does not claim to fix it.
8. **Conditional deletion has a release boundary.** Server 20260903 ignores `If-Match` on `DeleteObject`; Server 20260916 implements it through #145/#178, comparing the explicitly addressed version when one is given. `DeleteObjects` still ignores per-item `<ETag>`, and no extra `s3:GetObject` condition permission is implemented. See the [implemented contract](/blog/design/conditional-delete/).
9. **Historical convergence limit for multi-site bucket-configuration deletion.** In earlier versions before [PR #180](https://github.com/pgsty/silo/pull/180) (shipped in [Server 20260916](/release/silo/20260916/)), deleting a bucket policy, SSE, tag, or quota configuration on one site could be restored by a peer that still held it ([#77](https://github.com/pgsty/silo/issues/77)); only per-bucket CORS used a tombstone-aware register at that point. Full deletion recovery requires every node to be upgraded and deletion export (`MINIO_SITE_REPLICATION_METADATA_TOMBSTONES`) to be enabled consistently; see the [bucket configuration convergence record](/blog/design/bucket-metadata-convergence/).

## Migration checklist {#migration}

For a MinIO-to-Silo move, use this order:

1. Record the exact MinIO binary/tag, chart and values, image digest, package payload, service unit, environment files, config directory, data ownership, IAM policies, OIDC/LDAP settings, notification targets, and proxy topology.
2. Back up configuration and IAM metadata. Silo reads existing disks in place, but a rollback still needs the old executable/config/chart and unchanged data ownership available.
3. Replace invocations of the server binary with `silo`; do not assume `/usr/bin/minio` exists. In containers, argv-level `minio server` is translated, but the absolute path is not.
4. Decide the config directory explicitly. Reuse `--config-dir ~/.minio` or let the legacy-only fallback select it; do not create an empty `~/.silo` accidentally and then wonder why the old configuration is ignored.
5. For packages, grant `silo:silo` access to data, certificates, secrets, and logs. Move deliberate overrides into `/etc/default/silo`; understand that it overrides `/etc/default/minio`.
6. For Helm, render the old and new charts with the complete old values, preserve names with `nameOverride` / `fullnameOverride` / `serviceAccount.name` where required, and change chart plus image atomically.
7. Remove updater, callhome, SUBNET-registration, and support-upload automation. Replace it with package/image/orchestrator rollout and your own diagnostic transfer path.
8. Change HMAC-signed OIDC tokens to asymmetric JWKS. Exercise success, bad-password, unknown-user, backend-failure, and rate-limit LDAP paths.
9. Audit custom IAM policies for protected bucket writes (requiring bare bucket ARNs unless `MINIO_API_LEGACY_BUCKET_RESOURCE_MATCH=on`), `s3:DeleteObjectVersion` on versioned deletes, split user/group enable/disable actions, and the [password-permission split](/compatibility/password-permissions/#migration).
10. Set `MINIO_API_TRUSTED_PROXIES=none` or an exact allowlist, sanitize all three source-address headers, and include cluster peers that forward authenticated requests.
11. Test oversized S3 Select records, streaming notifications, unsigned-trailer rejection, multipart full-object checksums, duplicate parts, replication, healing, KMS, every notification target, audit ingestion, and graceful container shutdown.
12. Upgrade all distributed nodes as one build. Keep the old chart and image paired for rollback; never roll back only one of them.
{.steps}

## Verification evidence {#verification}

Verification at the recorded 2026-08-06 snapshot:

| Check                       | Result / boundary                                                                                                                                                                                                                         |
| :-------------------------- | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Commit enumeration          | 96/96 commits classified in the ledger below; `origin/main` accounted for 93 and the local prepared head for three more                                                                                                                   |
| Net diff review             | All 523 changed paths classified across server runtime, internal protocol, dependency, delivery, documentation, tests, or superseded changes                                                                                              |
| Rebrand compatibility guard | Passed; compatibility manifest and delivery/runtime assertions unchanged, including Docker argv tests                                                                                                                                     |
| Go test suite               | Full `go test ./...` passed against `219670d31`, including `cmd`, OIDC, LDAP, notify, event targets, Grid, handlers, hash, and all S3 Select packages                                                                                     |
| Helm migration              | `buildscripts/verify-helm-migration.sh` passed: lint, render, legacy upgrade, archive, and identity comparison across seven rendered resources                                                                                            |
| Package lifecycle           | `buildscripts/package/lifecycle_test.sh` passed; package payload/provenance assertions cover empty DEB conflict metadata, unit/default paths, and legal files                                                                             |
| Site                        | Strict `make check` passed: module verification, warning-fatal Hugo render (617 EN / 615 ZH pages), and 388,962 internal references across 1,084 HTML files; `git diff --check`, bilingual anchors, and 96/96 commit coverage also passed |
{.wide .expand}

Security articles contain deeper threat models and test vectors, but their historical “released/unreleased” labels describe their publication date. Where they conflict with the final snapshot, this page's audited boundary is authoritative.

## Complete commit coverage ledger {#ledger}

The hashes are in graph order. Merge, documentation, test, and CI commits are included because delivery behavior and the strength of a compatibility claim are themselves user-relevant; “no independent runtime delta” means exactly that, not “not reviewed.”

| Class                                        | Commits                                                                                                                                                                                                                                                            | Verified net effect                                                                                                                                                                                                                                                                                |
| :------------------------------------------- | :----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Initial fork, Console, CI, dependency base   | `d4cd4b433`, `8630937e7`, `68521b37f`, `00f3cf74f`, `5abd9a80f`, `377fc616d`, `f2f9a40dc`, `ee55e5391`, `ce1c537eb`, `68e0ba997`, `1869bd30b`, `ff58df949`, `e4fa06394`                                                                                            | Go/SDK evolution; embedded Console restoration/fork; MCLI in OCI; replacement CI; LDAP TLS regression fix; security dependency upgrades. The two merge commits add no delta beyond their parents                                                                                                   |
| April security series                        | `d24f449e0`, `3b950f8fa`, `56fa63bfd`, `3252d5b7f`, `f444b6f37`, `efb6e5b00`, `db4c0fd5e`, `18b712d49`, `9e10f6d9a`, `f44110890`, `f48dbe777`                                                                                                                      | OIDC, LDAP STS, replication metadata, S3 Select, unsigned-trailer/Snowball, Go 1.26.2, limiter accounting/source hardening, and security documentation                                                                                                                                             |
| May–June reliability and private API         | `65795ee1f`, `5e40665ac`, `fd69c89d0`, `73ac52472`, `df627ff89`, `3e61b1d3a`, `d495d30d5`                                                                                                                                                                          | HTTP Flush, final LDAP bucketing, full S3 Select bound, ReadMultiple removal, Go 1.26.4/dependency update, and documentation-link change                                                                                                                                                           |
| Pre-August component integration             | `ce01ccbdc`, `4dfc27ce3`, `b7f52ca43`, `7babc0c39`, `c1aec0518`, `15fcc3c8a`, `3f192f3f0`                                                                                                                                                                          | Historical chart image switch, security dependency upgrade, notification-stream merge, portable dependency pins, compression, MCLI replacement, Console v2.0                                                                                                                                       |
| August runtime correctness/security          | `c8590413f`, `3e14733f1`, `924717926`, `89d346bf5`, `8069a32ac`, `a36fd8fff`, `ca7baa670`, `80e8eaa42`, `b6f70ab08`, `1af351a70`, `38366f654`, `22c1e41fd`, `97b7d2804`, `2f55347f7`, `744a9dcd7`, `fe6dc4780`, `162ded343`, `0c14d8151`, `9dd1dc172`, `2602177ef` | Multipart, erasure buffers, response commits, panic containment, path/metadata/allocation/ReadParts containment, orphan cleanup, IAM/effective values/version ID/source trust, notification/libpq, and audit details                                                                               |
| Chart hardening and audit documentation      | `dfe669862`, `5f4513fd4`, `b42ee4e8a`, `8eae745ab`                                                                                                                                                                                                                 | Secure chart user default, portal/doc routing, maintainer ignore rules, and advisories; only the chart default changes runtime delivery behavior                                                                                                                                                   |
| Release engineering through the 20260804 tag | `9c799f42d`, `10c7670b8`, `cf7df097b`, `32863c852`, `632ade111`, `1814ae52f`, `475236c79`, `11d79fddc`, `3b8a55dee`, `ca674a696`, `4c185d5a6`, `2ca4971d9`, `e064b5555`, `aa5139369`, `021110b45`, `d88f46cce`                                                     | RPM/DEB/APK, provenance, OCI publishing gates, pinned lint/generation, S3 Select test-race fix, broad CI, PID-1 signal fix, published-target cross-builds, safe release dispatch, reproducibility, stale-config removal, systemd location, honest gates, and runtime-image shutdown assertion      |
| Silo cutover and 2026-08-06 prepared head    | `15def34dc`, `77bdc4c0c`, `15ab10833`, `30749911b`, `e071bb77e`, `bd8df5166`, `6613c2a3c`, `fd2ca1c6d`, `c46b16ec6`, `c47733abc`, `f1c77d5a2`, `62717d7bf`, `6740e6978`, `b57275be3`, `05be686b8`, `a6d6d9b02`, `6bd9cf77e`, `219670d31`                           | Removes unpublished MinIO delivery residue; Silo runtime identity/offline boundary; renamed packages, OCI and Helm with migration guards; pinned fixtures; docs/repository cutover; Console 2.1.0 then 2.1.1; Node 24 actions; DCO/legal/docs polish; regenerated CREDITS; LICENSE/NOTICE delivery |
{.wide .expand}

The ledger totals 96 unique commits. Changes replaced inside the range—such as Console 2.0 → 2.1.0 → 2.1.1, the historical `pgsty/minio` image/chart state, and updater-buffer code after the updater was disabled—are described only where they leave a final compatibility consequence.

## See also {#see-also}

- [MCLI](/compatibility/mcli/) — client artifact, config-directory, update, SUBNET, and command compatibility
- [Silo 20260804 release notes](/release/silo/20260804/) — the earlier tagged release boundary, not the full 2026-08-06 audit head
- [Silo Pkg 3.11.0](/release/pkg/3.11.0/) — shared IAM, LDAP, watcher, RNG, and developer-facing changes
- [OIDC JWT hardening](/blog/security/cve-2026-33322/), [LDAP STS hardening](/blog/security/cve-2026-33419/), [replication metadata](/blog/security/cve-2026-34204/), [S3 Select limits](/blog/security/cve-2026-39414/), and [ReadMultiple removal](/blog/security/cve-2026-42600/)
- [Unsigned-trailer query auth](/blog/security/cve-2026-41145/), [Snowball authentication](/blog/security/cve-2026-40344/), and the [jsonparser no-change finding](/blog/security/cve-2026-32285/)
- [Internode path containment](/blog/security/internode-path-containment/), [duplicate multipart parts](/blog/security/duplicate-part-numbers/), [bucket/object IAM boundary](/blog/security/object-grant-bucket-reach/), [version-ID conditions](/blog/security/s3-versionid-conditions/), [source-address trust](/blog/security/source-address-trust/), and [notification key registration](/blog/security/notify-keyspace-registration/)
