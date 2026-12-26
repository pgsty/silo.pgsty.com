---
title: "Deploy a Silo Tenant with Helm Charts"
url: "/operations/deployments/k8s-deploy-minio-tenant-helm-on-kubernetes/"
weight: 20
upstream_link: https://github.com/minio/docs/blob/35f2bb81280a3573c64947e8bd979e2c7026d2dd/source/operations/deployments/k8s-deploy-minio-tenant-helm-on-kubernetes.rst
upstream_modified: true
---

**Version scope:** commands and example output use [SILO Server 20261226](/release/silo/20261226/) (`RELEASE.2026-12-26T00-00-00Z`). See [downloads](/download/), the [20261226 upgrade requirements](/release/silo/20261226/#upgrade), and `helm/silo` `7.3.6` notes in [SILO 20261226](/release/silo/20261226/#helm).

<a id="deploy-a-minio-tenant-with-helm-charts"></a>
<a id="deploy-tenant-helm"></a>

## Install SILO without the Operator {#silo-chart}

Use [SILO chart 7.3.6](https://github.com/pgsty/silo/tree/chart-7.3.6/helm/silo) for a standalone or distributed deployment. It runs without the MinIO Operator or Tenant CRDs. With Helm 3.8 or later, fetch the public OCI package in an empty directory. Compare the digest printed by Helm with the [published manifest digest](/compatibility/versions/#helm-735).

```shell
helm pull oci://ghcr.io/pgsty/charts/silo --version 7.3.6
helm show values ./silo-7.3.6.tgz > silo-values.yaml
```

Verify `helm show chart ./silo-7.3.6.tgz` and the [OCI digest and package SHA-256](/compatibility/versions/#helm-736). The chart version is `7.3.6`. Both `appVersion` and `image.tag` are `RELEASE.2026-12-26T00-00-00Z`. The bucket job uses `pgsty/mc:RELEASE.2026-12-16T00-00-00Z`. Check both tags in your rendered manifests.

The README in the signed `chart-7.3.6` source and OCI package still shows 7.3.5 commands. For 7.3.6 use [the installation guide](/operations/deployments/k8s-deploy-minio-tenant-helm-on-kubernetes/#silo-chart) and the [coordinated upgrade procedure](/operations/deployments/k8s-upgrade-minio-tenant-on-kubernetes/#cutover-20261226). Verify Server 20261226 and the 20261216 bucket job image in your rendered manifests.

**Review `silo-values.yaml` before installing.** The default is a distributed cluster of 16 replicas with one drive each. Choose `mode`, `replicas`, `drivesPerNode`, `resources` and `persistence` for your cluster. To use an existing Secret, set `existingSecret` to its name. Create it in the release namespace with the keys `rootUser` and `rootPassword`.

```shell
helm install silo ./silo-7.3.6.tgz \
  --namespace silo --create-namespace --values silo-values.yaml
kubectl -n silo get pods,pvc
```

**GitHub archive.** If your network cannot reach GHCR, extract the chart from the same Git tag instead.

```shell
curl -fL https://codeload.github.com/pgsty/silo/tar.gz/refs/tags/chart-7.3.6 \
  -o silo-chart-7.3.6.tar.gz
tar -xzf silo-chart-7.3.6.tar.gz silo-chart-7.3.6/helm/silo
helm show values ./silo-chart-7.3.6/helm/silo > silo-values.yaml
```

With this download, substitute `./silo-chart-7.3.6/helm/silo` for `./silo-7.3.6.tgz` in the install and upgrade commands.

For an existing cluster, use the [standalone chart upgrade steps](/operations/deployments/k8s-upgrade-minio-tenant-on-kubernetes/#standalone-chart). The rest of this page covers the separate Operator Tenant chart.

## Overview {#overview}

Helm automates application deployment on Kubernetes clusters. A [Helm chart](https://helm.sh/docs/topics/charts/) packages YAML templates and default values for a deployment. The following procedure uses the archived MinIO Operator Tenant Helm chart (`v7.1.1`) to deploy a Tenant managed by the MinIO Operator.

This procedure requires an existing [Operator](/operations/deployments/kubernetes/#deploy-operator-kubernetes) deployment in the Kubernetes cluster. You cannot use the MinIO Operator Tenant chart to deploy a Tenant without the Operator. For standalone Kubernetes deployments without the MinIO Operator, SILO ships the maintained [`helm/silo` chart `7.3.6`](https://github.com/pgsty/silo/tree/chart-7.3.6/helm/silo), which defaults to `pgsty/silo:RELEASE.2026-12-26T00-00-00Z` for the server and `pgsty/mc:RELEASE.2026-12-16T00-00-00Z` for bucket jobs. The chart includes optional startup/readiness/liveness probes, `commonLabels`, `tplRootCredentials`, and OIDC ConfigMap support ([SILO 20261226 Helm notes](/release/silo/20261226/#helm)).

> [!WARNING]
> **Important**
>
> The MinIO Operator Tenant Chart is distinct from SILO's standalone [`helm/silo` chart `7.3.6`](https://github.com/pgsty/silo/tree/chart-7.3.6/helm/silo) (inherited from the server repository's `helm/minio` chart). When upgrading `helm/silo` releases with `helm upgrade --reuse-values`, set both image tags with `--set-string image.tag=RELEASE.2026-12-26T00-00-00Z --set-string mcImage.tag=RELEASE.2026-12-16T00-00-00Z` and verify the rendered manifests. Helm can retain previously stored tags. In this Operator guide, the upstream Operator repository was archived on March 20, 2026, so this procedure pins its final `v7.1.1` chart as a frozen compatibility baseline and overrides `tenant.image` to `docker.io/pgsty/silo`. Silo does not inherit upstream vendor support commitments.

## Prerequisites {#prerequisites}

You must meet the following requirements to install a MinIO Tenant with Helm:

- An existing Kubernetes cluster
- The `kubectl` CLI tool on your local host with version matching the cluster.
- [Helm](https://helm.sh/docs/intro/install/) version 3.8 or greater.
- [yq](https://github.com/mikefarah/yq/#install) version 4.18.1 or greater.
- An existing [MinIO Operator installation](/operations/deployments/kubernetes/#deploy-operator-kubernetes).

This procedure assumes your Kubernetes cluster access grants you broad administrative permissions.

For more about Tenant installation requirements, including supported Kubernetes versions and TLS certificates, see the [Tenant deployment prerequisites](/operations/checklists/hardware/#minio-hardware-checklist-storage).

This procedure assumes familiarity with the referenced Kubernetes concepts and utilities. While this documentation may provide guidance for configuring or deploying Kubernetes-related resources on a best-effort basis, it is not a replacement for the official [Kubernetes Documentation](https://kubernetes.io/docs/).

### Namespace {#namespace}

The tenant must use its own namespace and cannot share a namespace with another tenant. In addition, MinIO strongly recommends using a dedicated namespace for the tenant with no other applications running in the namespace.

<a id="deploy-tenant-helm-repo"></a>

## Deploy a Silo Tenant using Helm Charts {#deploy-a-minio-tenant-using-helm-charts}

The following procedure deploys a MinIO Tenant using the MinIO Operator Chart Repository. This method supports a simplified installation path compared to the [local chart installation](#deploy-tenant-helm-local).

The following procedure uses Helm to deploy a MinIO Tenant with the archived upstream Tenant Chart at `v7.1.1`.

> [!WARNING]
> **Important**
>
> If you use Helm to deploy a MinIO Tenant, you must use Helm to manage or upgrade that deployment. Do not use `kubectl krew`, Kustomize, or similar methods to manage or upgrade the MinIO Tenant.

This procedure is not exhaustive of all possible configuration options available in the [Tenant Chart](/reference/tenant-chart-values/#minio-tenant-chart-values). It provides a baseline from which you can modify and tailor the Tenant to your requirements.

1. Verify your MinIO Operator Repo Configuration

   The archived project's endpoint at [https://operator.min.io](https://operator.min.io) currently serves the `v7.1.1` chart. If the repository does not already exist in your local Helm configuration, add it before continuing:

   ```shell
   helm repo add minio-operator https://operator.min.io
   ```

   You can validate the repo contents using `helm search`:

   ```shell
   helm search repo minio-operator
   ```

   The response should resemble the following:

   ```shell
   NAME                            CHART VERSION   APP VERSION     DESCRIPTION
   minio-operator/minio-operator   4.3.7           v4.3.7          A Helm chart for MinIO Operator
   minio-operator/operator         7.1.1           v7.1.1          A Helm chart for MinIO Operator
   minio-operator/tenant           7.1.1           v7.1.1          A Helm chart for MinIO Operator
   ```

2. Create a local copy of the Helm `values.yaml` for modification

   ```shell
   curl -sLo values.yaml https://raw.githubusercontent.com/minio/operator/v7.1.1/helm/tenant/values.yaml
   ```

   Open `values.yaml` in your preferred text editor. Before continuing, replace the upstream server image defaults and disable the inherited in-place updater:

   ```yaml
   tenant:
     image:
       repository: docker.io/pgsty/silo
       tag: RELEASE.2026-12-26T00-00-00Z
       pullPolicy: IfNotPresent
     env:
       - name: MINIO_UPDATE
         value: "off"
   ```

   Use a newer tag only after it is published on the [Silo download page](/download/#server) and validated for your deployment. Do not leave `quay.io/minio/minio` or `latest` in a Silo production values file.
3. Configure the Tenant topology

   The following fields share the `tenant.pools[0]` prefix and control the number of servers, volumes per server, and storage class of all pods deployed in the Tenant:

   <table>
     <thead>
       <tr>
         <th><p>Field</p></th>
         <th><p>Description</p></th>
       </tr>
     </thead>
     <tbody>
       <tr>
         <td><p><code>servers</code></p></td>
         <td><p>The number of MinIO pods to deploy in the Server Pool.</p></td>
       </tr>
       <tr>
         <td><p><code>volumesPerServer</code></p></td>
         <td><p>The number of persistent volumes to attach to each MinIO pod (<code>servers</code>).
   The Operator generates <code>volumesPerServer x servers</code> Persistent Volume Claims for the Tenant.</p></td>
       </tr>
       <tr>
         <td><p><code>storageClassName</code></p></td>
         <td><p>The Kubernetes storage class to associate with the generated Persistent Volume Claims.</p><p>If no storage class exists matching the specified value <em>or</em> if the specified storage class cannot meet the requested number of PVCs or storage capacity, the Tenant may fail to start.</p></td>
       </tr>
       <tr>
         <td><p><code>size</code></p></td>
         <td><p>The amount of storage to request for each generated PVC.</p></td>
       </tr>
     </tbody>
   </table>
4. Configure Tenant Affinity or Anti-Affinity

   The Tenant Chart supports the following Kubernetes Selector, Affinity and Anti-Affinity configurations:

   - Node Selector (`tenant.nodeSelector`)
   - Node/Pod Affinity or Anti-Affinity (`spec.pools[n].affinity`)

   MinIO recommends configuring Tenants with Pod Anti-Affinity to ensure that the Kubernetes schedule does not schedule multiple pods on the same worker node.

   If you have specific worker nodes on which you want to deploy the tenant, pass those node labels or filters to the `nodeSelector` or `affinity` field to constrain the scheduler to place pods on those nodes.
5. Configure Network Encryption

   The MinIO Tenant CRD provides the following fields with which you can configure tenant TLS network encryption:

   <table>
     <thead>
       <tr>
         <th><p>Field</p></th>
         <th><p>Description</p></th>
       </tr>
     </thead>
     <tbody>
       <tr>
         <td><p><code>tenant.certificate.requestAutoCert</code></p></td>
         <td><p>Enable or disable MinIO <a href="/operations/network-encryption/#minio-tls">automatic TLS certificate generation</a>.</p><p>Defaults to <code>true</code> or enabled if omitted.</p></td>
       </tr>
       <tr>
         <td><p><code>tenant.certificate.certConfig</code></p></td>
         <td><p>Customize the behavior of <a href="/operations/network-encryption/#minio-tls">automatic TLS</a>, if enabled.</p></td>
       </tr>
       <tr>
         <td><p><code>tenant.certificate.externalCertSecret</code></p></td>
         <td><p>Enable TLS for multiple hostnames via Server Name Indication (SNI).</p><p>Specify one or more Kubernetes secrets of type <code>kubernetes.io/tls</code> or <code>cert-manager</code>.</p></td>
       </tr>
       <tr>
         <td><p><code>tenant.certificate.externalCACertSecret</code></p></td>
         <td><p>Enable validation of client TLS certificates signed by unknown, third-party, or internal Certificate Authorities (CA).</p><p>Specify one or more Kubernetes secrets of type <code>kubernetes.io/tls</code> containing the full chain of CA certificates for a given authority.</p></td>
       </tr>
     </tbody>
   </table>
6. Configure Silo Environment Variables

   You can set the server's `MINIO_*` environment variables using the `tenant.configuration` field. These names are MinIO-compatible contracts and must not be renamed.

   <table>
     <thead>
       <tr>
         <th><p>Field</p></th>
         <th><p>Description</p></th>
       </tr>
     </thead>
     <tbody>
       <tr>
         <td><p><code>tenant.configuration</code></p></td>
         <td><p>Specify a Kubernetes opaque secret whose data payload <code>config.env</code> contains each MinIO environment variable you want to set.</p><p>The <code>config.env</code> data payload <strong>must</strong> be a base64-encoded string.
   You can create a local file, set your environment variables, and then use <code>cat LOCALFILE | base64</code> to create the payload.</p></td>
       </tr>
     </tbody>
   </table>

   The YAML includes an object `kind: Secret` with `metadata.name: storage-configuration` that sets the root username, password, erasure parity settings, and enables Tenant Console.

   Modify this as needed to reflect your Tenant requirements.
7. Deploy the Tenant

   Use `helm` to install the Tenant Chart using your `values.yaml` as an override:

   ```shell
   helm install \
   --namespace TENANT-NAMESPACE \
   --create-namespace \
   --version 7.1.1 \
   --values values.yaml \
   TENANT-NAME minio-operator/tenant
   ```

   You can monitor the progress using the following command:

   ```shell
   watch kubectl get all -n TENANT-NAMESPACE
   ```

8. Expose the Tenant MinIO S3 API port

   To test the MinIO Client [`mc`](/reference/minio-mc/#command-mc) from your local machine, forward the MinIO port and create an alias.

   - Forward the Tenant’s MinIO port:

   ```shell
   kubectl port-forward svc/TENANT-NAME-hl 9000 -n TENANT-NAMESPACE
   ```

   - Create an alias for the Tenant service:

   ```shell
   mc alias set myminio https://localhost:9000 minio minio123 --insecure
   ```

   You can use [`mc mb`](/reference/minio-mc/mc-mb/#command-mc.mb) to create a bucket on the Tenant:

   ```shell
   mc mb myminio/mybucket --insecure
   ```

   If you deployed your MinIO Tenant using TLS certificates minted by a trusted Certificate Authority (CA) you can omit the `--insecure` flag.

   See [Connect to the Tenant](/operations/deployments/k8s-deploy-minio-tenant-on-kubernetes/#create-tenant-connect-tenant) for additional documentation on external connectivity to the Tenant.

<a id="deploy-tenant-helm-local"></a>

## Deploy a Tenant using a Local Helm Chart {#deploy-a-tenant-using-a-local-helm-chart}

The following procedure deploys a Tenant using a local copy of the Helm Charts. This method may support easier pre-configuration of the Tenant compared to the [repo-based installation](#deploy-tenant-helm-repo).

1. Download the Helm charts

   On your local host, pull the pinned Tenant chart and extract its default values into a separate override file:

   ```shell
   helm pull minio-operator/tenant --version 7.1.1
   helm show values tenant-7.1.1.tgz > values.yaml
   ```

   Each chart contains a `values.yaml` file you can customize to suit your needs. For details on the options available in the MinIO Tenant `values.yaml`, see [Tenant Helm Charts](/reference/tenant-chart-values/#minio-tenant-chart-values).

   Open `values.yaml` in your preferred text editor. Set `tenant.image.repository` to `pgsty/silo`, pin `tenant.image.tag` to a published Silo release, and add `MINIO_UPDATE=off` to `tenant.env`, exactly as shown in the [repository-based procedure](#deploy-tenant-helm-repo).
2. Configure the Tenant topology

   The following fields share the `tenant.pools[0]` prefix and control the number of servers, volumes per server, and storage class of all pods deployed in the Tenant:

   <table>
     <thead>
       <tr>
         <th><p>Field</p></th>
         <th><p>Description</p></th>
       </tr>
     </thead>
     <tbody>
       <tr>
         <td><p><code>servers</code></p></td>
         <td><p>The number of MinIO pods to deploy in the Server Pool.</p></td>
       </tr>
       <tr>
         <td><p><code>volumesPerServer</code></p></td>
         <td><p>The number of persistent volumes to attach to each MinIO pod (<code>servers</code>).
   The Operator generates <code>volumesPerServer x servers</code> Persistent Volume Claims for the Tenant.</p></td>
       </tr>
       <tr>
         <td><p><code>storageClassName</code></p></td>
         <td><p>The Kubernetes storage class to associate with the generated Persistent Volume Claims.</p><p>If no storage class exists matching the specified value <em>or</em> if the specified storage class cannot meet the requested number of PVCs or storage capacity, the Tenant may fail to start.</p></td>
       </tr>
       <tr>
         <td><p><code>size</code></p></td>
         <td><p>The amount of storage to request for each generated PVC.</p></td>
       </tr>
     </tbody>
   </table>
3. Configure Tenant Affinity or Anti-Affinity

   The Tenant Chart supports the following Kubernetes Selector, Affinity and Anti-Affinity configurations:

   - Node Selector (`tenant.nodeSelector`)
   - Node/Pod Affinity or Anti-Affinity (`spec.pools[n].affinity`)

   MinIO recommends configuring Tenants with Pod Anti-Affinity to ensure that the Kubernetes schedule does not schedule multiple pods on the same worker node.

   If you have specific worker nodes on which you want to deploy the tenant, pass those node labels or filters to the `nodeSelector` or `affinity` field to constrain the scheduler to place pods on those nodes.
4. Configure Network Encryption

   The MinIO Tenant CRD provides the following fields from which you can configure tenant TLS network encryption:

   | Field                                     | Description                                                                                                                                                                                   |
   | ----------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
   | `tenant.certificate.requestAutoCert`      | Enables or disables MinIO [automatic TLS certificate generation](/operations/network-encryption/#minio-tls)                                                                                   |
   | `tenant.certificate.certConfig`           | Controls the settings for [automatic TLS](/operations/network-encryption/#minio-tls). Requires `spec.requestAutoCert: true`                                                                   |
   | `tenant.certificate.externalCertSecret`   | Specify one or more Kubernetes secrets of type `kubernetes.io/tls` or `cert-manager`. MinIO uses these certificates for performing TLS handshakes based on hostname (Server Name Indication). |
   | `tenant.certificate.externalCACertSecret` | Specify one or more Kubernetes secrets of type `kubernetes.io/tls` with the Certificate Authority (CA) chains which the Tenant must trust for allowing client TLS connections.                |
   {.wide .expand}

5. Configure Silo Environment Variables

   You can set the server's `MINIO_*` environment variables using the `tenant.configuration` field. These names remain compatibility contracts.

   The field must specify a Kubernetes opaque secret whose data payload `config.env` contains each MinIO environment variable you want to set.

   The YAML includes an object `kind: Secret` with `metadata.name: storage-configuration` that sets the root username, password, erasure parity settings, and enables Tenant Console.

   Modify this as needed to reflect your Tenant requirements.
6. The following Helm command creates a Silo Tenant using the pinned local chart and reviewed values:

   ```shell
   helm install \
   --namespace TENANT-NAMESPACE \
   --create-namespace \
   --values values.yaml \
   TENANT-NAME tenant-7.1.1.tgz
   ```

   To deploy more than one Tenant, create a Helm chart with the details of the new Tenant and repeat the deployment steps. Redeploying the same chart updates the previously deployed Tenant.
7. Expose the Tenant MinIO port

   To test the MinIO Client [`mc`](/reference/minio-mc/#command-mc) from your local machine, forward the MinIO port and create an alias.

   - Forward the Tenant’s MinIO port:

     ```shell
     kubectl port-forward svc/TENANT-NAME-hl 9000 -n TENANT-NAMESPACE
     ```

   - Create an alias for the Tenant service:

     ```shell
     mc alias set myminio https://localhost:9000 minio minio123 --insecure
     ```

     This example uses HTTPS with a certificate that the local client may not trust, so it includes `--insecure`. If the Tenant presents a certificate trusted by the client, omit that flag. Confirm the service name generated for your Tenant instead of assuming a fixed `svc/minio` name.

   You can use [`mc mb`](/reference/minio-mc/mc-mb/#command-mc.mb) to create a bucket on the Tenant:

   ```shell
   mc mb myminio/mybucket --insecure
   ```

See [Connect to the Tenant](/operations/deployments/k8s-deploy-minio-tenant-on-kubernetes/#create-tenant-connect-tenant) for additional documentation on external connectivity to the Tenant.
