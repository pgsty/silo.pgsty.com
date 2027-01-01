---
title: Design Records
linkTitle: Design
description: Architecture notes, S3 compatibility contracts, replication invariants, and engineering decisions for PGSTY SILO.
weight: 40
icon: fa-solid fa-pen-ruler
sidebar_expanded: true
blog_index: list
cascade:
  images: [/images/blog/silo-design.webp]
---

Design records document the engineering decisions behind PGSTY SILO: root causes, S3 and IAM protocol invariants, trade-offs against rejected alternatives, operational limits, and regression coverage.

## January 1, 2027 · Server behavior and regression tests {#january-2027}

These records describe changes on server main. Each links to the implementation and identifies remaining limits so readers can check a deployed build.

- [How S3 Select handles empty input, missing fields and NULL](/blog/design/select-record-semantics/) follows four rows through aggregates and predicates, then checks how a nested object fits in one CSV field.
- [Can the next S3 request use the value it just received?](/blog/design/s3-response-values/) checks an encrypted POST against HEAD, a copied cache deadline against the metadata directive and each multipart range against its part number.
- [Bucket traffic and scan age](/blog/design/bucket-metrics-v3/) explains the direction and unit corrections in Metrics V3 and how to retire dashboard workarounds.
- [Conditional writes and concurrent LIST](/blog/design/conditional-create-and-list/) separates the evidence required to create a key once from the evidence needed to checkpoint a sequential log.
- [Which objects qualify for deletion or replication?](/blog/design/object-operation-scope/) examines directory boundaries, per-entry ETags, long expiration intervals and multi-tag filters.

## December 12, 2026 · Delete replication completion {#delete-replication}

- [Repeated DELETE and a pending marker](/blog/design/replication-reliability/#pending-delete-marker) explains why a task with zero results must leave source progress intact ([#391](https://github.com/pgsty/silo/issues/391)).
- [When can replication purge a source version?](/blog/design/multi-target-delete-replication/) explains how partial receipts preserve outstanding targets and how retries repair split writes across pools ([#400](https://github.com/pgsty/silo/issues/400)).

<span id="maintenance-candidates"></span>

## December 2026: Coordinated Release Engineering Records {#december-2026-release}

Design records for changes shipped in the December 2026 coordinated release ([SILO Server 20261207](/release/silo/20261207/), [Console 2.8.2](/release/console/2.8.2/), [mcli 20261207](/release/mc/20261207/), and [silo-pkg v3.17.3](/release/pkg/3.17.3/)):

- [Multi-Pool Internal Configuration Consistency](/blog/design/multi-pool-config-consistency/) (`d156ce55b`, [PR #384](https://github.com/pgsty/silo/pull/384), [PR #387](https://github.com/pgsty/silo/pull/387)): Why `.minio.sys` lookups, conditional writes, body reads, and rewrites require pre-quorum per-drive absence proofs (`ceil(N/2)` missing drives), newest-active-pool rewrite placement, monotonic rewrite timestamps, strict decommissioning isolation, and bounded namespace lock waits during voter outages (`#386`).
- [KMS Key-Scoped Authorization, IAM Bucket Resource Matching, and SSE-KMS Upload Conditions](/blog/design/kms-key-scope-and-iam-matching/) ([silo-pkg v3.17.3](/release/pkg/3.17.3/), [PR #381](https://github.com/pgsty/silo/pull/381), `1dfbdd27a`): Why KMS key creation and status routes enforce literal `arn:minio:kms:::<key>` resources without path normalization, how unqualified wildcard rejection and `NotAction` namespace isolation work across IAM and bucket policies, how bucket-level `Resource`/`NotResource` matching preserves `SN-2026-004`, and how upload SSE-KMS conditions bind once from explicit request headers or signed `POST` form fields.
- [S3 Listing Pagination: Full Markers, Directory-Object Collisions, and Exact Prefix Matches](/blog/design/list-pagination-markers/) ([#363](https://github.com/pgsty/silo/issues/363), [#373](https://github.com/pgsty/silo/issues/373), [PR #376](https://github.com/pgsty/silo/pull/376)): Why cold markers, `max-keys=1` folder-marker collisions, exact prefix leaves, and cached block boundaries terminated listings early, and how exclusive bytewise-successor lower bounds and one-entry lookahead fix all six paths.
- [Split Overwrite Recovery](/blog/design/split-overwrite-heal/) ([#361](https://github.com/pgsty/silo/issues/361), [PR #360](https://github.com/pgsty/silo/pull/360), [PR #377](https://github.com/pgsty/silo/pull/377)): How targeted heal verifies cross-generation shards across two partial writes before staging and publishing a repair while keeping prefix `LIST` failures visible.
- [mcli Safe Removals, Mirror Reconciliation, and Staged Local Replacements](/blog/design/mcli-mirror-and-removal-safety/) ([mc#83](https://github.com/pgsty/mc/pull/83), [mc#87](https://github.com/pgsty/mc/pull/87), [mc#88](https://github.com/pgsty/mc/pull/88), [mc#90](https://github.com/pgsty/mc/issues/90), [mc#91](https://github.com/pgsty/mc/pull/91), [mc#93](https://github.com/pgsty/mc/pull/93)): Why plain `rb` uses non-recursive deletion with all-target preflight and `./<alias>` local path preservation, how recursive `rm` preserves per-object WORM errors and drains confirmed deletions, and how `mirror --remove` reconciles complete plans and stages local downloads under signed recovery locks.
- [Failure Reporting and Archive Handling for `mcli support perf`](/blog/design/mcli-support-perf-results/) ([mc#87](https://github.com/pgsty/mc/pull/87)): How `mcli support perf` distinguishes unsupported 501/Darwin skips from measurement failures, binds per-operation credentials and transfer deadlines, handles TTY cancellation, and writes collision-safe `0600` local archives.

## November 11: Pre-Release Audit Repairs {#november-11-pre-release-audit}

All server design records in this section shipped in [SILO Server 20261112](/release/silo/20261112/) (`RELEASE.2026-11-12T00-00-00Z`).

- [Site Replication Healing: Lock-Free Snapshots to Prevent Re-Entrant RWMutex Deadlocks](/blog/design/site-replication-lock-snapshots/) ([#341](https://github.com/pgsty/silo/issues/341)): Why `healIAMSystem` re-acquiring `siteReplicationSys.Lock.RLock()` inside six active read-lock scopes permanently deadlocks IAM healing and configuration writes when a writer queues on Go's `sync.RWMutex`, and why snapshotting in-memory peer state before cluster storage I/O is necessary and sufficient.
- [Pool Decommission: Monotonic Physical Progress, Quorum-Safe Offline Drives, and Corrupted Metadata Guards](/blog/design/pool-decommission-physical-progress/) ([#334](https://github.com/pgsty/silo/issues/334), [PR #335](https://github.com/pgsty/silo/pull/335), [#340](https://github.com/pgsty/silo/issues/340)): Why parent objects (`a/b`) occluding nested child keys (`a/b/c`) stall pool decommission and concurrent sibling-version deletes strand already-migrated versions on source drives, why `checkAfterDecomBucket` failed on offline drives within erasure read tolerance, and how quorum-tolerant physical checks preserve strict corruption guards on online drives.
- [Multi-Pool CopyObject: Cross-Pool Historical Version Self-Copy, Moving-Pool Authority, and Compression Indexes](/blog/design/multi-pool-copy-placement/) ([#343](https://github.com/pgsty/silo/issues/343)): Why rolling back to a historical version in another server pool failed with `404 NoSuchVersion`, why `prepareCopyObject` must separate authoritative in-place updates on moving pools from active-pool stream rewrites before encryption/compression transforms, and why pooled rewrites forward `IndexCB`.
- [Batch Key Rotation: Persisting KMS Associated-Data Context and Guarding UTF-8 Round-Trips](/blog/design/batch-keyrotate-kms-context/) ([#346](https://github.com/pgsty/silo/issues/346)): Why a value-receiver `Validate()` and unpersisted `msg:"-"` field silently dropped `encryption.context` on every SSE-KMS batch key rotation since 2023, why stateless decoding from persisted job options survives retries and restarts, and why invalid UTF-8 is rejected before sealing KMS keys.

## November 10: Found in Release Review {#november-10-found-in-release-review}

- [Lifecycle History: One Version Under the Headers of Two Releases](/blog/design/lifecycle-history-old-headers/) ([#332](https://github.com/pgsty/silo/pull/332)): Why lifecycle expiry of data written by a MinIO release before 2024-04-28 is refused for good once some drives of its erasure set were replaced, and why taking two release-dependent header fields out of the revision key is the minimum complete repair.

## November 9: Console Languages {#november-9-console-languages}

- [Adding Multilingual Support to SILO](/blog/design/console-languages/): Ten UI languages shipped in [Console 2.7.0](/release/console/2.7.0/) and embedded in [SILO Server 20261109](/release/silo/20261109/) ([Console 2.6.0](/release/console/2.6.0/) shipped English and Chinese only; includes Portuguese from [#83](https://github.com/pgsty/silo-console/pull/83) and Turkish requested in [silo#277](https://github.com/pgsty/silo/issues/277)), maintenance tiers, English fallback, and Arabic RTL, with measured gzip and cache tradeoffs behind per-language assets and eager loading.

## November 6: Found in Release Acceptance {#november-6-found-in-release}

- [A Partial View Must Not Report an Existing Object as Missing](/blog/design/partial-view-read-404/) (shipped in [SILO Server 20261109](/release/silo/20261109/)): Why a node that reaches only some drives can answer 404 for an object that exists, and why "not found" must require an answer from every drive.
- [A Failed Multipart Completion Can Strand the Upload](/blog/design/multipart-complete-retry/) (deferred past [SILO Server 20261109](/release/silo/20261109/)): Why a completion that misses write quorum can strand the upload until stale-upload cleanup, and why the repair is deferred past `SILO Server 20261109` alongside storage RPC fencing.

## November 4: Release-Blocking Lifecycle Fixes {#november-4-release-blocking-lifecycle}

All server design records in this section shipped in [SILO Server 20261109](/release/silo/20261109/); the Console quota validation repair shipped in standalone [Console 2.6.0](/release/console/2.6.0/) and [Console 2.7.0](/release/console/2.7.0/) and embedded in [SILO Server 20261109](/release/silo/20261109/).

- [Multi-Pool Lifecycle Expiry: Decide on the Whole Object](/blog/design/multi-pool-lifecycle-expiry/) ([#278](https://github.com/pgsty/silo/issues/278), [#279](https://github.com/pgsty/silo/pull/279)): Why an expiry decided on the versions of one pool hides, deletes, or resurrects versions in another pool, and why a recheck on the merged version list under the object lock is the minimum complete repair.
- [Restored Copies: Expire the Copy, Not the Object](/blog/design/restored-copy-expiry/) ([#281](https://github.com/pgsty/silo/issues/281), [#282](https://github.com/pgsty/silo/pull/282)): Why the expiry of a restored current version hid the object or stripped an older null version, and which storage and native-restore safeguards ship with the exact-version fix.
- [Native Restore in Two Phases](/blog/design/native-restore-two-phase/) ([#284](https://github.com/pgsty/silo/issues/284)): Why a native restore held the object lock for its whole tier download, why the first #281 safeguards also stranded failed ordinary uploads, and how staging outside the lock with a short, checked commit replaces the private upload.
- [Audit Webhooks After a Peer Reload](/blog/design/audit-webhook-peer-reload/) ([#259](https://github.com/pgsty/silo/issues/259)): Why a runtime audit_webhook change leaves every server but the serving one with a stopped target, which logger subsystems share it, and why building logger targets on the server context plus opening the queue store first is the minimum complete repair.
- [Failed Writes and Phantom Empty Prefixes](/blog/design/failed-rename-empty-prefix/) ([#285](https://github.com/pgsty/silo/issues/285), [#286](https://github.com/pgsty/silo/pull/286)): Why a write whose staged data vanished before the remote rename leaves an empty object directory that later lists as an empty prefix, and why removing it on both rename failure paths is sufficient.
- [Heal Dry Run Must Not Delete Data](/blog/design/heal-dry-run-safety/) (from [#280](https://github.com/pgsty/silo/pull/280)): Why a dry-run heal could delete the last metadata copies of a dangling object and run a real bucket heal on remote nodes, and why an early return plus forwarding the dry-run flag to peers closes both paths.
- [Lifecycle Delete-All Must Stay on One Key](/blog/design/ilm-delete-all-exact-key/) (found during review of [#278](https://github.com/pgsty/silo/issues/278)): Why ExpiredObjectAllVersions, DelMarkerExpiration, and the default batch-expiration purge delete every other key under the expired key's name, and why purging the key's own versions by ID after a recheck is the minimum safe repair.
- [Bucket Quota in the Console: List Display and Numeric Validation](/blog/design/console-quota-numeric-validation/) ([silo-console#72](https://github.com/pgsty/silo-console/issues/72), [silo-console#73](https://github.com/pgsty/silo-console/issues/73)): Why a Console-set quota showed as "-" in the bucket list, why bucket creation could turn a huge quota into one byte, where both came from, and what shipped in standalone [Console 2.6.0](/release/console/2.6.0/) and [Console 2.7.0](/release/console/2.7.0/) and embedded in [SILO Server 20261109](/release/silo/20261109/).
- [Lock Domains of Large Single-Pool Clusters](/blog/design/single-pool-lock-domains/): Why DELETE and CopyObject fail to exclude PUT on the same key in single-pool clusters of 18 or more hosts, which layouts that covers, and the routing change that closes it.

## November 1: Pool Migration Integrity Review {#november-1-pool-migration-integrity}

All pool-migration and tier-cleanup fixes in this section shipped in [SILO Server 20261109](/release/silo/20261109/).

- [Pool Migration Integrity Review: #261, #263, and #265](/blog/design/pool-migration-integrity-review/): A maintainer review of three reports and their fixes, including the contributor merge of #266 and maintainer follow-up #276.
- [Mixed EC Layouts and Migration Listing](/blog/design/mixed-ec-migration-listing/) ([#261](https://github.com/pgsty/silo/issues/261), [#262](https://github.com/pgsty/silo/pull/262)): Why a readable object can disappear from decommission and rebalance listings after an interrupted degraded overwrite, and why the narrow recount in #262 is sufficient.
- [Tier Free Versions Are Internal Cleanup Records](/blog/design/tier-free-version-semantics/) ([#263](https://github.com/pgsty/silo/issues/263), [#264](https://github.com/pgsty/silo/pull/264)): Why a free version must stay visible to healing but must not become a user-visible delete marker or a migration version.
- [ILM Expiry and Pool Migration Ordering](/blog/design/ilm-migration-ordering/) ([#265](https://github.com/pgsty/silo/issues/265), [#266](https://github.com/pgsty/silo/pull/266), [#276](https://github.com/pgsty/silo/pull/276)): Why a versioned Expiration marker must not cause the current version to be skipped, and how the maintainer follow-up preserves tier cleanup and completion semantics.

## October 24: FULL_OBJECT Checksum Replication {#october-24-full-object-checksum}

- [FULL_OBJECT Checksum Replication: Preserve the Type at Upload Initiation](/blog/design/replication-full-object-checksum/) (`#254`, `#255`): Why dropping the checksum type makes valid multipart CRC objects fail replication, how one shared header fix also restores the existing CopyObject path, and the source-upgrade and acceptance boundaries.

## October 24: Multi-Pool Deletion and Placement {#october-24-multi-pool-deletion}

- [Multi-Pool Deletion: Preserve the Latest Copy on Failure](/blog/design/multi-pool-delete-safety/) (`#256`, `#257`): Why an online-drive preflight cannot protect against later I/O failures, how staged cleanup preserves each item's authoritative copy, and the retry, tier-reference, performance, and compatibility boundaries of the merged fix.

- [Overwrite Pool Affinity: Why #245 Was Not Adopted](/blog/design/overwrite-pool-affinity/) (`#245`): The original placement problem, request-aware quorum and health improvements, unversioned-only scope, two rounds of m3 performance measurements, and the decision to stop after small-object overwrite regressions remained. The experimental changes were not merged.

## October 23: Alias Regions {#october-23-alias-regions}

- [Alias regions](/blog/design/alias-region/): Persistent per-alias regions, client-cache isolation, and upgrade, downgrade and credential-rotation boundaries, reconciled with mcli 20261109.

## October 23 IAM & KMS Design Notes {#october-23-iam-kms-design}

- [LDAP Long DNs: Restoring Login Without Hiding Revocation Errors](/blog/design/ldap-long-dn/) (`#250`): How `\xx` hex escaping in `NormalizeDN` triggers the 255-byte single-component filename limit on the object IAM backend, and why `loadIAMConfigBytesWithMetadata` classifies only impossible pure-ASCII path components (`> 255` bytes) as `errConfigNotFound`.
- [IAM Policy Reloads: Lock Scope, Cancellation, and Time Budgets](/blog/design/iam-policy-cancellation/) (`#251`): Moving policy reload and KMS decryption outside the authentication-cache lock while retaining `writeMu`, threading request cancellation end-to-end to `KES.Decrypt`, and keeping `etcd` 30-second RPC deadlines separate from total decryption budgets.

## Server 20261018 Key Design Notes {#server-20261018-key-design-notes}

For the [Server 20261018 release](/release/silo/20261018/), see these core architecture notes:

- [Object Lock Governance & Overwrite Protection](/blog/design/governance-retention-bypass-repair/) (`SN-2026-015`, `SN-2026-016`)
- [IAM Admin Credential Authorization](/blog/design/iam-admin-authorization/) (`SN-2026-017`)
- [Durable IAM & Scoped STS Revocations](/blog/design/iam-revocations/#scoped-sts-20261018) (`SN-2026-013`)
- [LIST Recovery Lock Cost](/blog/design/listing-recovery-lock-cost/)
- [ListMultipartUploads Rollback & Capacity Boundaries](/blog/design/list-multipart-uploads/#implementation)
- [Multi-Pool Consistency & Rebalance Protection](/blog/design/multi-pool-object-consistency/#migration-20261018)
- [KES & OpenBao Integration](/blog/design/kes-openbao/)
