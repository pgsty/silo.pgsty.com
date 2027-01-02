---
title: "Upgrade a Silo Deployment"
url: "/operations/deployments/baremetal-upgrade-minio-deployment/"
weight: 20
upstream_link: https://github.com/minio/docs/blob/35f2bb81280a3573c64947e8bd979e2c7026d2dd/source/operations/deployments/baremetal-upgrade-minio-deployment.rst
upstream_modified: true
---

<a id="upgrade-a-minio-deployment"></a>
<a id="minio-upgrade"></a>

> [!WARNING]
> **Legacy upstream upgrades**
>
> If the deployment still runs an upstream MinIO release older than [`RELEASE.2024-03-30T09-41-56Z`](https://github.com/minio/minio/releases/tag/RELEASE.2024-03-30T09-41-56Z) with AD/LDAP enabled, read the upstream notes for [`RELEASE.2024-04-18T19-09-19Z`](https://github.com/minio/minio/releases/tag/RELEASE.2024-04-18T19-09-19Z) and complete its migration steps before moving to Silo. These names and links identify upstream release contracts and are intentionally retained.

Upgrade Silo by installing the same verified server artifact on every node, then restarting all nodes simultaneously (or near-simultaneously) in one coordinated pass. Distributed bootstrap verifies peer binary checksums, so upgrading nodes one by one does not work: the first upgraded node waits in `activating` until peers run the same binary (see [One cluster, one binary](/compatibility/migration/#one-binary)). A full-cluster restart creates a brief availability interruption; applications should retry failed or interrupted requests, as operation atomicity does not remove the need for retry handling.

This page covers `systemctl`-managed and manually managed bare-metal deployments. When Ansible, Terraform, containers, or another orchestrator owns the service, apply the same release, verification, and restart boundaries through that tool instead of editing its managed files by hand.

## Before You Upgrade {#prerequisites}

### Switching to 20270101 {#cutover-20270101}

Read the [20270101 checklist](/release/silo/20270101/#before-upgrade). Defer upgrades if you purge delete markers by version ID across sites. Pause batch expiration and key rotation jobs. Compare saved filters with the original YAML and [recreate affected jobs](/release/silo/20270101/#batch) before resuming. Preserve the previous packages, configuration, IAM, volumes, notification queues and KES key history.

Drain traffic, stop all nodes and install the same verified version everywhere. Restart the group together. Check readiness, quorum, historical and encrypted reads, conditional writes and notification replay. If validation fails, keep traffic drained, restore the previous verified binary and configuration on every node, then repeat the checks. [Upgrade and rollback](/release/silo/20270101/#upgrade)

### Switching to 20261226 {#cutover-20261226}

Read the [Server upgrade checklist](/release/silo/20261226/#upgrade). Keep the previous packages and configuration, a recoverable backup, the KES key store and notification queues. Defer the upgrade if you purge delete markers by version across sites. Before stopping, pause mirror jobs and drain traffic. Prepare one verified Server build on all nodes.

Stop the entire distributed cluster, switch every node to that build and start the group together. Do not mix versions. Check readiness, quorum, identity policies, historical and encrypted reads, an encrypted write and the first matching event after restart. Check each site before resuming mirrors. If a check fails, retain the same volumes and complete key history, restore 20261216 across the cluster and recheck the data. A rollback cannot guarantee recovery of [divergent markers](/release/silo/20261226/#replication) or missing events.

For installations older than 20261216, also apply the following checks.

### Switching to 20261216 {#cutover-20261216}

1. **Before stopping.** Follow the [pre-upgrade checklist](/release/silo/20261216/#before-upgrade). Pause both one-way and reciprocal mirror jobs. Review expiration rules, incomplete-upload deadlines and quota headroom for keys older listings may have missed. Keep a recoverable backup and record the current binaries and volume assignments.
2. **During the window.** Verify the same target binary on every node. Drain requests and stop all old processes before starting the new version. Keep the existing volume order, credentials and configuration. Cross-version rolling upgrades are unsupported.
3. **Before reopening traffic.** Check [node readiness and cluster quorum](/operations/monitoring/healthcheck-probe/#startup-readiness-window), then exercise signed object writes and reads through the application endpoint. Test a historical object, version listing and multipart completion. After a timeout, inspect the intended version and checksum before resending a write.
4. **Before resuming jobs.** Rebuild inventories from the beginning at both endpoints. Verify the refreshed bucket usage, [review mirror previews](/release/mc/20261216/#upgrade) and check replication and restore results. A binary rollback cannot undo data already removed by expiration or a mirror.
{.steps}

### Earlier release requirements {#earlier-releases}

**Upgrading from a release before [SILO 20261207](/release/silo/20261207/):**

- Follow the [20261207 upgrade checklist](/release/silo/20261207/#upgrade) to review [KMS key-scoped policies](/administration/identity-access-management/policy-based-access-control/#kms-key-resources) (`arn:minio:kms:::<key-pattern>` literal matching without filesystem path normalization), explicit SSE-KMS upload request conditions, multi-pool `.minio.sys` config consistency and bounded distributed lock quorum ([Multi-Pool Config Consistency](/blog/design/multi-pool-config-consistency/)), and embedded Console `v2.8.2` alignment.
- When upgrading across `20261112`, also follow the [20261112 upgrade checklist](/release/silo/20261112/#upgrade) for service-account inline policy preservation (`SN-2026-021`), strict policy JSON validation (`silo-pkg v3.16.1+`), and sequential explicit-version `DeleteObjects`.

**Upgrading to [SILO 20261109](/release/silo/20261109/) (also applies when upgrading from pre-20261109 builds):**

- Stop batch submissions and drain or cancel every unfinished job, including paused jobs. New manifests and progress reports use formats unsupported by 20261026; unfinished legacy jobs need resubmission after every node upgrades, while completed jobs remain completed. Do not roll back with new jobs pending. Reconcile completed work using the [batch upgrade and rollback checklist](/administration/batch-framework/#upgrade-20261109).
- A single pool whose erasure sets do not all share the same hosts (typically 18 or more hosts with automatic layout) requires draining traffic and confirming every old process has stopped before starting any new process. Old and new nodes use different lock domains for deletes and copies, so overlapping restarts are unsafe.
- Pause new `POST ?restore` requests until every node is upgraded and reachable; upgraded nodes return `503` while any peer is unreachable or still running an older build. Full multi-pool lifecycle and S3 bulk-delete protection also require all serving nodes to run the fixed version.
- Preserve peer discovery during bootstrap; Kubernetes headless services must retain `publishNotReadyAddresses: true`. `ready` does not wait for storage and IAM, and `cluster` can succeed before a restarted node mounts its remote drives. Before resuming applications, write a small object through each node, then read every acknowledged object through every node and verify bytes and versions, using an overall deadline and per-request timeouts. See the [startup window and data-path checks](/operations/monitoring/healthcheck-probe/#startup-readiness-window).
- When using `helm upgrade --reuse-values`, explicitly set both `image.tag=RELEASE.2027-01-01T00-00-00Z` and `mcImage.tag=RELEASE.2026-12-16T00-00-00Z` and check the rendered manifests.

**Upgrading to 20261026:** Upgrade all writer nodes and verify built-in policy Reset, LDAP long-DN login, remote-tier historical reads and multipart replication. Storage timeout and cancellation behavior is retained; a timeout does not prove that underlying I/O stopped or that the write did not commit. Read-quorum and healing rules are unchanged; this release does not add distributed fencing or repair pre-existing inconsistent objects. See the [20261026 upgrade checks](/compatibility/server/#maintenance-20261026).

1. **Back up cluster settings.** Export bucket metadata and IAM configuration with [`mc admin cluster bucket export`](/reference/minio-mc-admin/mc-admin-cluster-bucket-export/#command-mc.admin.cluster.bucket.export) and [`mc admin cluster iam export`](/reference/minio-mc-admin/mc-admin-cluster-iam-export/#command-mc.admin.cluster.iam.export). For versions with durable IAM revocation, also back up complete backend storage and encryption material: live exports omit deletion history. Follow [IAM upgrade and recovery](/operations/replication/iam-upgrade/).
2. **Choose a published Silo release.** Use [Download & Install](/download/#server), [Silo release notes](/release/), and [GitHub Releases](https://github.com/pgsty/silo/releases). A local tag, branch commit, draft release, or uploaded draft asset is not a published release.
3. **Verify the artifact.** Check its SHA-256 digest against the checksum published with that exact release. Pin one release across all nodes.
4. **Read every intervening release note.** Pay particular attention to format, identity, configuration, and downgrade warnings.
5. **Test the exact upgrade in a lower environment.** Exercise representative reads, writes, policies, lifecycle rules, replication, notifications, and recovery procedures before production.
6. **Upgrade through packages or artifacts.** SILO permanently disables in-place updates; the compatibility variable `MINIO_UPDATE` cannot re-enable them.
7. **Check bucket-scoped policies for object-only resources.** In the exported IAM configuration, look for statements that grant one of twelve bucket-level write actions — or `s3:*` — on a resource pattern containing `/`, with no bare bucket ARN for the same bucket. Those statements no longer authorize those actions. Add the bare ARN alongside the object pattern; see [Bucket and Object Resources](/administration/identity-access-management/policy-based-access-control/#bucket-and-object-resources). Built-in policies and any statement using `arn:aws:s3:::*` are unaffected.

> [!CAUTION]
> **Do not use `mc admin update ALIAS` for Silo**
>
> Current SILO rejects in-place updates and does not download an upstream server. `MINIO_UPDATE` remains only for configuration compatibility. Replace verified packages or binaries as described below; the client command [`mc update`](/reference/minio-mc/mc-update/#command-mc.update) is also disabled.

<a id="minio-upgrade-systemctl"></a>

## `systemctl`-Managed Deployments {#update-systemctl-managed-minio-deployments}

1. Download the same published server release for every node from [Download & Install](/download/#server), then verify its checksum.
2. Install the package or replace the binary on every node **before restarting any node** (native RPM/DEB upgrades do not restart the running service, so staging packages node by node is safe, but restarting a single upgraded node first will stall bootstrap on the binary checksum check):

   {{< tabs group="rpm-rhel-family-deb-debianubuntu-binary" >}}
   {{< tab label="RPM (RHEL family)" value="rpm-rhel-family" >}}
   ```shell
   sudo dnf install /path/to/silo.rpm
   ```
   {{< /tab >}}
   {{< tab label="DEB (Debian/Ubuntu)" value="deb-debianubuntu" >}}
   ```shell
   sudo dpkg -i /path/to/silo.deb
   ```
   {{< /tab >}}
   {{< tab label="Binary" value="binary" >}}
   Verify the downloaded archive against its release checksum before extracting it. The archive checksum does not apply to the extracted executable. Then install it:

   ```shell
   sudo install -m 0755 ./silo /usr/local/bin/silo
   ```

   Replace `/usr/local/bin/silo` with the path returned by `command -v silo` when your installation uses a different location.
   {{< /tab >}}
   {{< /tabs >}}

3. Run `silo --version` on every node. Do not proceed until every node reports the same intended release.
4. Restart all server processes simultaneously (or near-simultaneously) as one coordinated operation. Where the admin API is available, use:

   ```shell
   mc admin service restart ALIAS
   ```

   Native packages use `silo.service`; otherwise coordinate `systemctl restart silo` across all nodes at once through your automation. Custom installations should use their actual unit name. Do not upgrade a distributed cluster one node at a time; routine node-by-node restarts apply only to maintenance of the *same* binary.
5. Check cluster status with [`mc admin info`](/reference/minio-mc-admin/mc-admin-info/#command-mc.admin.info), and run a bounded signed S3 write and readback check through each restarted node before you resume application traffic; see [Startup Readiness Window](/operations/monitoring/healthcheck-probe/#startup-readiness-window). Then verify Console access, identity login, and any configured replication or notifications.
6. Upgrade the client separately from [Download & Install](/download/#client). Standalone artifacts use `mcli`; source builds and the container retain `mc`.

<a id="minio-upgrade-mc-admin-update"></a>

## Manually Managed Deployments {#update-non-system-managed-minio-deployments}

For a process managed by a user script or another supervisor, download and verify the same Silo binary on every node, replace the executable at the path used by that supervisor, confirm `silo --version`, and restart all nodes as one coordinated operation. The service account must be able to execute the new binary; the operator performing the replacement must be able to write its installation path.

After restart, run the same validation described above. Preserve the previous verified binary until validation completes so that any rollback decision can follow the target release's documented downgrade constraints.
