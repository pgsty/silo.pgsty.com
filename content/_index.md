---
title: "SILO: S3-Compatible Object Storage by Pigsty"
description: "S3-compatible object storage, forked from MinIO and maintained by the Pigsty community: versioned releases, signed packages, the full web console, and security fixes with public advisories."
url: "/"
weight: 1
type: home
cascade:
  type: docs
upstream_link: https://github.com/minio/docs
upstream_modified: true
body_class: landing-page
---

**[SILO 20270101](/release/silo/20270101/)** fixes conditional writes, batch expiration and key rotation filters, notification replay and S3 Select. [Download](/download/) or review the [upgrade checklist](/release/silo/20270101/#upgrade). Defer upgrades if you purge delete markers by version ID across sites.

[Server 20270101](/release/silo/20270101/) embeds Console **2.8.7**, mc **20261216** and [silo-pkg 3.17.6](/release/pkg/3.17.6/). The standard image and Helm 7.3.7 bucket jobs keep mcli 20261216. Install [Console 2.8.8](/release/console/2.8.8/), [mcli 20261226](/release/mc/20261226/) and optional [KES 20261226](/release/kes/20261226/) separately. [Component versions and digests](/compatibility/versions/#server-20270101).

> [!WARNING]
> **SILO is a MinIO fork maintained by the Pigsty community.** It is not affiliated with, endorsed by, or sponsored by MinIO, Inc. “MinIO” is a trademark of MinIO, Inc., used here only to identify the upstream project. See [Attribution](/about/attribution/) for source and licensing details.

SILO gives existing MinIO deployments an open release and security-maintenance path while preserving the S3 API, configuration, and on-disk storage contracts that make migration practical. This site covers installation, migration, administration, development, releases, and compatibility boundaries.

The case index lists [{{< adoption-count "projects" >}} projects that publicly use or reference SILO](/case/#wall). Explore [{{< adoption-count "stories" >}} featured cases](/case/#stories) for examples of deployment, testing and packaging.

## Quickstart {#quickstart}

{{< tabs group="quickstart" >}}
{{< tab label="Docker" value="docker" >}}
Use the standard [Server 20270101 image](/release/silo/20270101/#delivery). For a local test, set `MINIO_ROOT_USER` and `MINIO_ROOT_PASSWORD` in the current shell. Use a unique username and a long random password. Keep both in a password manager. The example publishes the API and Console on this host only.

In Bash, enter the username with `read -r MINIO_ROOT_USER`. Then run `read -rs MINIO_ROOT_PASSWORD` and enter the password at the hidden prompt. Run `export MINIO_ROOT_USER MINIO_ROOT_PASSWORD` in the same shell. Anyone with access to the container configuration can read its environment.

{{% steps %}}

### Start SILO {#quickstart-start}

```shell
export MINIO_ROOT_USER MINIO_ROOT_PASSWORD
: "${MINIO_ROOT_USER:?}" "${MINIO_ROOT_PASSWORD:?}" &&
docker run -d --name silo \
  -p 127.0.0.1:9000:9000 -p 127.0.0.1:9001:9001 \
  -e MINIO_ROOT_USER \
  -e MINIO_ROOT_PASSWORD \
  -v silo-data:/data \
  docker.io/pgsty/silo:RELEASE.2027-01-01T00-00-00Z \
  server /data --console-address :9001
```

### Check readiness {#quickstart-check}

```shell
docker exec silo silo healthcheck ready &&
printf '%s\n%s\n' "$MINIO_ROOT_USER" "$MINIO_ROOT_PASSWORD" | docker exec -i silo mcli alias set local http://127.0.0.1:9000 &&
docker exec silo mcli mb local/demo &&
printf 'silo-ok\n' | docker exec -i silo mcli pipe local/demo/hello.txt &&
docker exec silo mcli cat local/demo/hello.txt
```

Run these commands in the same shell. If the server is starting, wait for readiness before retrying. The last command should print `silo-ok`. These commands assume a new demo bucket.

In SILO 20270101, `silo healthcheck ready` checks [startup state and quorum](/operations/monitoring/healthcheck-probe/#startup-readiness-window). Use mcli to confirm bucket access and object writes and reads.

### Open the Console {#quickstart-console}

Open [http://127.0.0.1:9001](http://127.0.0.1:9001) and sign in with the root credentials above. Before production use, enable TLS, configure unique credentials, pin a verified image tag or digest, and test backup restoration.

{{% /steps %}}

See the [container deployment guide](/operations/deployments/baremetal-deploy-minio-as-a-container/) for persistent host paths, distroless images, service management, and production considerations.
{{< /tab >}}
{{< tab label="Linux packages" value="linux" >}}
Use [Download & Install](/download/#server) to select the RPM, DEB, APK, or standalone archive for your architecture. Published release assets include SHA-256 checksums, SPDX SBOMs, Sigstore bundles, and build-provenance attestations.

Native packages install the server as `/usr/bin/silo`; the service retains the `MINIO_*` environment-variable contract. Review the [binary and package compatibility notes](/compatibility/binary/) before replacing an existing `minio` package.
{{< /tab >}}
{{< tab label="Existing MinIO" value="minio" >}}
Read the [migration guide](/compatibility/migration/) and [20270101 upgrade checks](/compatibility/server/#maintenance-20270101) before changing images or binaries. Preserve data volumes and configuration, pause batch jobs and verify saved filters against the original YAML, stop every node running the old binary, and start every node on the same pinned SILO release. Never run `docker compose down -v` on volumes you intend to keep.
{{< /tab >}}
{{< tab label="Kubernetes" value="kubernetes" >}}
Download [SILO chart 7.3.7](/operations/deployments/k8s-deploy-minio-tenant-helm-on-kubernetes/#silo-chart) in an empty directory with Helm 3.8 or later.

```shell
helm pull oci://ghcr.io/pgsty/charts/silo --version 7.3.7
helm show values ./silo-7.3.7.tgz > silo-values.yaml
```

Review the replica count (16 by default), storage, resources and credentials in `silo-values.yaml`. For a new cluster, run the following commands after adjusting these settings.

```shell
helm install silo ./silo-7.3.7.tgz \
  --namespace silo --create-namespace --values silo-values.yaml
kubectl -n silo get pods,pvc
```

Before updating an existing cluster, review the [coordinated cutover](/operations/deployments/k8s-upgrade-minio-tenant-on-kubernetes/#standalone-chart). If you already use the MinIO Operator, follow the [Tenant guide](/operations/deployments/k8s-deploy-minio-tenant-helm-on-kubernetes/#overview).
{{< /tab >}}
{{< /tabs >}}
