---
title: "Upgrade a Silo Tenant"
url: "/operations/deployments/k8s-upgrade-minio-tenant-on-kubernetes/"
weight: 40
upstream_link: https://github.com/minio/docs/blob/35f2bb81280a3573c64947e8bd979e2c7026d2dd/source/operations/deployments/k8s-upgrade-minio-tenant-on-kubernetes.rst
upstream_modified: true
---

**Version scope:** commands and example output use [SILO Server 20270101](/release/silo/20270101/) (`RELEASE.2027-01-01T00-00-00Z`). See [downloads](/download/), the [20270101 upgrade requirements](/release/silo/20270101/#upgrade), and `helm/silo` `7.3.7` notes in [SILO 20270101](/release/silo/20270101/#helm).

<a id="upgrade-a-minio-tenant"></a>
<a id="minio-k8s-upgrade-minio-tenant"></a>

The following procedures upgrade a single Silo Tenant using either Kustomize or Helm, and also cover standalone [`helm/silo` chart `7.3.7`](https://github.com/pgsty/silo/tree/chart-7.3.7/helm/silo) upgrades ([SILO 20270101 Helm notes](/release/silo/20270101/#helm)). Test the exact server image, Operator/chart version, and rollback procedure in a non-production cluster first.

> [!CAUTION]
> Keep the server image on `pgsty/silo` and use only a tag or digest published on the [Silo download page](/download/#server). The upstream Tenant defaults use a MinIO image. SILO disables in-place self-update; `MINIO_UPDATE=off` does not re-enable it. Upgrade by changing the Tenant or StatefulSet image version.

Review historical upstream migration requirements when upgrading very old deployments before switching to SILO.

> [!WARNING]
> **Legacy AD/LDAP migrations**
>
> For Tenants running an upstream MinIO image older than [RELEASE.2024-03-30T09-41-56Z](https://github.com/minio/minio/releases/tag/RELEASE.2024-03-30T09-41-56Z) with [AD/LDAP](/reference/minio-server/settings/iam/ldap/#minio-ldap-config-settings) enabled, read the upstream release notes for [RELEASE.2024-04-18T19-09-19Z](https://github.com/minio/minio/releases/tag/RELEASE.2024-04-18T19-09-19Z) and complete those migration steps before upgrading to SILO.

## Before upgrading {#prerequisites}

### Coordinated cutover to 20270101 {#cutover-20270101}

Read the [20270101 checklist](/release/silo/20270101/#before-upgrade). Defer upgrades if you purge delete markers by version ID across sites. Pause batch expiration and key rotation jobs. Compare saved filters with the original YAML and [recreate affected jobs](/release/silo/20270101/#batch) before resuming. Preserve the previous packages, configuration, IAM, volumes, notification queues and KES key history.

With [chart 7.3.7](#standalone-chart), pin the server to 20270101 and bucket jobs to mcli 20261216. Save the release history, values, image digests, pod identities, PVC UIDs, bound volumes and mount order. Verify both images in the rendered manifests. Plan a full stop for distributed clusters. Follow the [OnDelete steps](#standalone-chart) for upgrade and rollback.

### Coordinated cutover to 20261226 {#cutover-20261226}

Read the [Server checklist](/release/silo/20261226/#upgrade). Defer deployments that purge delete markers by exact version across sites. Preserve recoverable backups, the KES backend, IAM and bucket settings, queues, chart values, release history and the previous image digests. Record every pod, PVC UID, bound volume and mount order. Test with representative objects and save their version IDs and checksums.

With [chart 7.3.6](/compatibility/versions/#helm-736), the Server moves to 20261226 and bucket jobs retain mcli 20261216. Check both image references after rendering, especially when reusing values. The following 20261216 checks still apply to older installations.

### 20261216 cutover {#cutover-20261216}

- Review [lifecycle, quota and mirror checks](/release/silo/20261216/#before-upgrade) before any new pod starts. Keep existing PVCs, volume order and resource names.
- For the standalone `helm/silo` chart, check `image.repository`, `image.tag`, `mcImage.repository` and `mcImage.tag` against the [component matrix](/compatibility/versions/#server-20261216). Inspect the rendered server workload and all client jobs. `--reuse-values` can retain earlier image pins. Confirm both images are available before scheduling the outage.
- Stop all previous server pods before starting the target version. Avoid a controller-driven mixed-version rollout. Keep `publishNotReadyAddresses: true` for the headless peer Service only. Route application traffic through a separate Service using [node readiness](/operations/monitoring/healthcheck-probe/#node-readiness).
- Check a signed write and readback through every pod and the client Service. Check historical objects and rebuild both inventories before restarting a mirror.

<span id="published-20261207"></span>

### Published 20261216 examples {#published-20261216}

Before upgrading a Kubernetes Tenant or the standalone `helm/silo` chart to [SILO 20261216](/release/silo/20261216/), complete these six checks. When upgrading from an older build, also follow the relevant [20261207](/release/silo/20261207/#upgrade), [20261112](/release/silo/20261112/#upgrade) and [20261109](/release/silo/20261109/#upgrade) checklists.

1. **Plan a coordinated cutover, not a zero-downtime rolling upgrade.** Distributed SILO pods verify peer binary checksums during bootstrap ([One cluster, one binary](/compatibility/migration/#one-binary)), so a single updated pod cannot finish startup while all peers run an older image. Schedule a maintenance window where all pods move to the target image together (or scale the StatefulSet to `0` and back up after confirming old pods exit). In particular, a single pool whose erasure sets do not all share the same pods/hosts (18 or more pods with automatic layout) upgrading from pre-`20261109` builds **must** drain and scale the StatefulSet to `0` before starting `20261216` pods, because pre-`20261109` and newer single-pool delete and copy lock domains ([#298](https://github.com/pgsty/silo/issues/298)) do not exclude each other across sets.
2. **Pause tier restores until all pods are upgraded.** Upgraded pods return `503 Service Unavailable` to `POST ?restore` while any peer runs an older version or is unreachable. Pause new restore requests until all pods run `20261216` and are reachable. Full multi-pool lifecycle, S3 bulk-delete Object Lock, `.minio.sys` config consistency, and distributed lock quorum protections also require every serving pod to run `20261216`.
3. **Drain batch jobs before changing versions.** Stop batch submissions and drain or cancel all running, pending, and paused jobs before upgrading. Unfinished legacy jobs must be resubmitted after all pods upgrade, whereas completed jobs stay completed. Do not downgrade while unfinished `20261109+` jobs remain. Follow the [batch upgrade and rollback checklist](/administration/batch-framework/#upgrade-20261109).
4. **Review KMS key-scoped policies and multi-pool quorum health.** Before upgrading to `20261216`, verify IAM statements granting `kms:CreateKey` / `kms:KeyStatus` (`arn:minio:kms:::<key-pattern>` literal matching; see [KMS Key Resources](/administration/identity-access-management/policy-based-access-control/#kms-key-resources)) and ensure multi-pool `.minio.sys` quorum and lock voter health across all pools ([Multi-Pool Config Consistency](/blog/design/multi-pool-config-consistency/)).
5. **Preserve headless Service bootstrap and run a data-path check.** Keep `publishNotReadyAddresses: true` on the peer discovery headless Service (`*-hl`) so pods discover peers during startup. After pods restart, run a bounded signed S3 write and readback check through each pod before resuming application traffic; `ready` and `cluster` probes alone do not prove every remote drive is reconnected. See [Startup Readiness Window](/operations/monitoring/healthcheck-probe/#startup-readiness-window).
6. **Review saved Helm values.** For [SILO chart 7.3.5](#standalone-chart), set both `image.tag` and `mcImage.tag` explicitly when using `--reuse-values`. The Operator Tenant chart uses `tenant.image.tag` for the server.

<a id="minio-upgrade-tenant-kustomize"></a>
<a id="minio-upgrade-tenant-plugin"></a>

## Upgrade the SILO chart without the Operator {#standalone-chart}

[Download chart 7.3.7](/operations/deployments/k8s-deploy-minio-tenant-helm-on-kubernetes/#silo-chart) and compare the [published digests](/compatibility/versions/#helm-737). Keep the release name, namespace, credentials, resource names, storage topology and PVCs. Use the values from your existing installation, including its original Secret reference.

> [!WARNING]
> The distributed chart defaults to `RollingUpdate`. A version change requires a maintenance window and coordinated replacement of the entire group. Applying a new pod template with `OnDelete` leaves old pods running until they are removed. Do not serve application traffic during replacement or let a controller start a rolling update.

The following example assumes an existing distributed release named `silo` in namespace `silo`. Record the last known-good revision. Review the rendered workload and bucket jobs. Drain traffic, pause mirrors, stop batch submissions and finish existing work first.

```sh
helm history silo -n silo
kubectl get sts,pods,pvc -n silo -o wide
kubectl get pvc -n silo -o custom-columns=NAME:.metadata.name,UID:.metadata.uid,PV:.spec.volumeName
helm template silo ./silo-7.3.7.tgz -n silo -f reviewed-values.yaml \
  --set-string statefulSetUpdate.updateStrategy=OnDelete \
  --set-string image.tag=RELEASE.2027-01-01T00-00-00Z \
  --set-string mcImage.tag=RELEASE.2026-12-16T00-00-00Z
```

Protect rendered manifests as sensitive. The isolated test started with a 7.3.5 StatefulSet already using `OnDelete`. If you currently use `RollingUpdate`, first stage and verify the policy change at the current version. A rollback to a revision with `RollingUpdate` can otherwise start replacing pods one at a time.

1. Apply the reviewed values and the same three overrides with `helm upgrade`. For an already initialized cluster with no changes to users, buckets or policies, the test used `--no-hooks` for this step. Review your own initialization requirements before skipping any hooks. A fresh install needs the bucket job.
2. Confirm that the StatefulSet update strategy is `OnDelete` and the new template references the expected Server image. Check the identities of **all** old pods before requesting their removal together. Keep the StatefulSet and PVCs. Never replace one pod at a time for this version change.
3. Wait for the entire group to become Ready. Check that every pod has a new UID, the intended controller revision, the expected image digest and version. Compare PVC UIDs and bound volumes with the saved list. Verify reads through the Service and each endpoint, including by version ID. Write a second generation of test data and read it back.
4. If a check fails, keep traffic drained. Restore the verified Helm revision with its original `OnDelete` strategy. In the initialized test deployment we used `helm rollback silo <revision> -n silo --no-hooks`. Replace the group together again and recheck PVCs and both generations of objects before resuming traffic.

For 7.3.7, the standalone and four-replica distributed manifests from the published chart matched the tagged source in offline rendering tests. In an isolated four-pod cluster, the 7.3.5 → 7.3.6 → 7.3.5 exercise retained all four PVC identities. This does not establish zero downtime. The Operator Tenant procedures below use different resources and values.

## Upgrade a Tenant using Kustomize {#upgrade-a-tenant-using-kustomize}

The following procedure upgrades a MinIO Tenant using Kustomize and the `kubectl` CLI. If you deployed the Tenant using [Helm](/operations/deployments/k8s-deploy-minio-tenant-helm-on-kubernetes/#deploy-tenant-helm), use the [Upgrade the Tenant using the MinIO Helm Chart](#minio-upgrade-tenant-helm) procedure instead.

If the tenant was deployed with Operator Console, create a base configuration file before upgrading. If the tenant was deployed with Kustomize, use your existing `kustomization` files as the base configuration.

Choose a tab below depending on how the tenant was deployed:

{{< tabs group="tabs-35d63cca" default="operator-console-deployed-tenant" >}}
{{< tab label="Operator Console-Deployed Tenant" value="operator-console-deployed-tenant" >}}
1. Create the base configuration file:

   1. In a working directory, save the current Tenant configuration to a file using `kubectl get`:

      ```shell
      kubectl get tenant/my-tenant -n my-tenant-ns -o yaml > my-tenant-base.yaml
      ```

      Replace `my-tenant` and `my-tenant-ns` with the name and namespace of the Tenant to upgrade.

      Edit the file to remove cluster-generated metadata fields:

      - `creationTimestamp:`
      - `resourceVersion:`
      - `uid:`
      - `selfLink:` (if present)

      For example, remove those fields from `metadata`:

      ```yaml
      metadata:
        creationTimestamp: "2024-05-29T21:22:20Z"
        generation: 1
        name: my-tenant
        namespace: my-tenant-ns
        resourceVersion: "4699"
        uid: d5b8e468-3bed-4aa3-8ddb-dfe1ee0362da
      ```

   2. In the same directory, create a `kustomization.yaml` file with contents resembling the following:

      ```yaml
      apiVersion: kustomize.config.k8s.io/v1beta1
      kind: Kustomization

      resources:
      - my-tenant-base.yaml

      patches:
      - path: upgrade-minio-tenant.yaml
      ```

      If you used a different filename for the `kubectl get` output in the previous step, replace `my-tenant-base.yaml` with the name of that file.
{{< /tab >}}
{{< tab label="Existing Kustomized-deployed Tenant" value="existing-kustomized-deployed-tenant" >}}
1. Upgrade the tenant using the `kustomization` files from the original deployment as the base configuration. If you no longer have these files, follow the instructions in the Operator Console-Deployed Tenant tab.
{{< /tab >}}
{{< /tabs >}}

2. Create an `upgrade-minio-tenant.yaml` file with contents resembling the following:

```yaml
apiVersion: minio.min.io/v2
kind: Tenant

metadata:
  name: my-tenant
  namespace: my-tenant-ns

spec:
  image: docker.io/pgsty/silo:RELEASE.2027-01-01T00-00-00Z
  env:
    - name: MINIO_UPDATE
      value: "off"
```

This file instructs Kustomize to upgrade the tenant using the specified image. The name of this file, `upgrade-minio-tenant.yaml`, must match the `patches.path` filename specified in the `kustomization.yaml` file created in the previous step.

Replace `my-tenant` and `my-tenant-ns` with the name and namespace of the Tenant to upgrade. Replace the sample image tag only with a published Silo release that you have validated.

Alternatively, you can update the base configuration directly, according to your local procedures. Refer to the [Kustomize Documentation](https://kubernetes.io/docs/tasks/manage-kubernetes-objects/kustomization) for more information.

3. From the same directory as the above files, apply the updated configuration to the Tenant with `kubectl apply`:

```shell
kubectl apply -k ./
```

The output resembles the following:

```text
tenant.minio.min.io/my-tenant configured
```

<a id="minio-upgrade-tenant-helm"></a>

## Upgrade the Tenant using the MinIO Helm Chart {#upgrade-the-tenant-using-the-minio-helm-chart}

This procedure upgrades an existing MinIO Tenant using Helm Charts.

If you deployed the Tenant using Kustomize, use the [Upgrade a Tenant using Kustomize](#minio-upgrade-tenant-kustomize) procedure instead.

1. Verify the existing Silo Tenant installation.

   Use `kubectl get all -n TENANT_NAMESPACE` to verify the health and status of all Tenant pods and services.

   Use the `helm list` command to view the installed charts in the namespace:

   ```shell
   helm list -n TENANT_NAMESPACE
   ```

   The result should resemble the following:

   ```shell
   NAME            NAMESPACE         REVISION        UPDATED                                 STATUS          CHART           APP VERSION
   CHART_NAME      TENANT_NAMESPACE  1               2023-11-01 15:49:58.810412732 -0400 EDT deployed        tenant-5.0.x   v5.0.x
   ```

2. Update the Operator Repository

   Use `helm repo update minio-operator` to update the MinIO Operator repo. If you set a different alias for the MinIO Operator repository, specify that to the command. You can use `helm repo list` to review your installed repositories.

   Use `helm search` to check the latest available chart version after updating the Operator Repo:

   ```shell
   helm search repo minio-operator
   ```

   The response should resemble the following:

   ```shell
   NAME                            CHART VERSION   APP VERSION     DESCRIPTION
   minio-operator/minio-operator   4.3.7           v4.3.7          A Helm chart for MinIO Operator
   minio-operator/operator         7.1.1          v7.1.1         A Helm chart for MinIO Operator
   minio-operator/tenant           7.1.1          v7.1.1         A Helm chart for MinIO Operator
   ```

   The `minio-operator/minio-operator` is a legacy chart and should **not** be installed under normal circumstances.
3. Preserve and review the Tenant values

   Export the release's current user-supplied values, then verify that the file retains all topology, storage, TLS, credentials, and scheduling settings:

   ```shell
   helm get values CHART_NAME -n TENANT_NAMESPACE -o yaml > values.yaml
   ```

   Set `tenant.image.repository` to `docker.io/pgsty/silo`, pin `tenant.image.tag` to `RELEASE.2027-01-01T00-00-00Z` (or another tested published Silo release), and ensure `tenant.env` includes `MINIO_UPDATE=off`. Never allow a chart upgrade to restore the upstream image default.

4. Run the pinned `helm upgrade`

   Pin the chart version separately from the Silo server image and pass the reviewed values file:

   ```shell
   helm upgrade -n TENANT_NAMESPACE \
     --version 7.1.1 \
     --values values.yaml \
     CHART_NAME minio-operator/tenant
   ```

   For the SILO chart without the Operator, follow [the separate chart procedure](#standalone-chart).

   The command returns success and increments `REVISION`.
5. Validate the Tenant Upgrade

   Check that all services and pods are online, confirm the running image digest, and run a bounded signed S3 write and readback check through each pod before resuming application traffic; see [Startup Readiness Window](/operations/monitoring/healthcheck-probe/#startup-readiness-window).
