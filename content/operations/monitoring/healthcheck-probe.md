---
title: "Healthcheck API"
url: "/operations/monitoring/healthcheck-probe/"
weight: 30
upstream_link: https://github.com/minio/docs/blob/35f2bb81280a3573c64947e8bd979e2c7026d2dd/source/operations/monitoring/healthcheck-probe.rst
upstream_modified: true
---

<a id="healthcheck-api"></a>
<a id="minio-healthcheck-api"></a>

MinIO exposes unauthenticated endpoints for probing node uptime and cluster [high availability](/operations/concepts/erasure-coding/#minio-ec-parity) for simple healthchecks. These endpoints return an HTTP status code indicating whether the underlying resource is healthy or satisfies read/write quorum. MinIO exposes no other data through these endpoints.

## Native Probes and Application Startup {#native-probe}

SILO includes a built-in `silo healthcheck` subcommand that probes the local `/minio/health/*` HTTP endpoints without requiring `curl`, `mc`, or a shell inside the container:

```shell
silo healthcheck [FLAGS] [live|ready|cluster|cluster-read]
```

- `CHECK` selects the target endpoint: `live` (default), `ready`, `cluster`, or `cluster-read`.
- `--address` (or `MINIO_ADDRESS`, default `:9000` with an empty host resolved to `127.0.0.1`) sets the target `HOST:PORT` and switches to HTTPS automatically when `public.crt` and `private.key` exist in `--certs-dir`.
- `--url` (or `MINIO_HEALTHCHECK_URL`) overrides `--address` and TLS auto-detection with an explicit `http[s]://HOST:PORT` base URL.
- `--maintenance` applies to `cluster` only, appends `?maintenance=true`, and exits `1` when the server returns HTTP `412 Precondition Failed`.
- `--timeout` sets the probe deadline (`5s` by default for `live` and `ready`; `15s` by default for `cluster` and `cluster-read`).
- Global flags `--certs-dir`, `--json`, and `--quiet` control certificate lookup and output formatting. The command exits `0` when healthy and `1` otherwise.

`silo healthcheck ready` calls `/minio/health/ready` on the local node. Check the [readiness conditions for your version](#node-readiness). On Kubernetes, keep `publishNotReadyAddresses: true` on the headless Service used for peer discovery. Route application traffic through a separate Service. Never use `cluster` for container liveness or as a prerequisite for peer discovery.

The `-distroless` container image sets its built-in `HEALTHCHECK` to `/usr/bin/silo healthcheck ready`. Docker Compose `depends_on: condition: service_healthy` therefore confirms only that readiness probe, not S3 data-path availability. Switching to `cluster` still leaves the remote-drive reconnection window described below. Any dependent application that immediately accesses objects must run a bounded signed S3 write and readback check and stop startup or rollout on failure. Use a dedicated bucket and unique probe keys, and delete them after verification.

## Node Liveness {#node-liveness}

Use the following endpoint to test whether a SILO server HTTP listener is serving requests:

```shell
curl -I https://minio.example.net:9000/minio/health/live
```

Replace `https://minio.example.net:9000` with the DNS hostname and port of the server to check.

`/minio/health/live` returns `200 OK` as soon as the HTTP listener starts, even before the object layer loads. While storage initializes, the response includes `x-minio-server-status: offline`. The endpoint returns `503 Service Unavailable` when queued requests exceed the API request pool capacity. Because a failed liveness check restarts pods in Kubernetes, `/minio/health/live` contacts no external systems (neither KMS nor `etcd`), preventing restarts during slow drive initialization or external service outages.

The liveness probe checks only whether the current client can reach the server HTTP listener and whether its request queue has capacity. Configure a Prometheus [alert](/operations/monitoring/metrics-and-alerts/#minio-metrics-and-alerts) using `minio_cluster_health_nodes_offline_count` for [metrics v3](/operations/monitoring/metrics-and-alerts/#minio-available-v3-cluster-metrics) or `minio_cluster_nodes_offline_total` for [metrics v2](/operations/monitoring/metrics-v2/#minio-available-cluster-metrics) to detect offline cluster nodes.

## Node Readiness {#node-readiness}

Use the following endpoint to test process readiness and configured external dependencies:

```shell
curl -I https://minio.example.net:9000/minio/health/ready
```

Replace `https://minio.example.net:9000` with the DNS hostname and port of the server to check.

All versions check HTTP queue capacity, KMS key generation and `etcd` health where configured. SILO 20261207 can return `200 OK` before object storage or IAM finishes loading, even with `x-minio-server-status: offline`.

**SILO 20261216** also waits for object storage, bucket metadata and IAM initialization, and for a frozen service to thaw. The receiving node must see enough drives in each erasure set for a write, plus a quorum of lock connections in distributed mode. Until then it returns `503`. Look for `iam-loading`, `frozen` or `storage-offline` in `x-minio-server-status`. The probe checks existing connections without writing an object. Peer discovery can still proceed during startup.

<a id="minio-cluster-write-quorum"></a>

## Cluster Write Quorum {#cluster-write-quorum}

Use the following endpoint to test if a MinIO cluster has [write quorum](/operations/concepts/erasure-coding/#minio-ec-parity):

```shell
curl -I https://minio.example.net:9000/minio/health/cluster
```

Replace `https://minio.example.net:9000` with the DNS hostname of a node in the MinIO cluster to check. For clusters using a load balancer to manage incoming connections, specify the hostname for the load balancer.

A response code of `200 OK` indicates that the MinIO cluster has sufficient MinIO servers online to meet write quorum. A response code of `503 Service Unavailable` indicates the cluster does not currently have write quorum.

The healthcheck probe alone cannot determine if a MinIO server is offline or processing write operations normally - only whether enough MinIO servers are online to meet write quorum requirements based on the configured [erasure code parity](/operations/concepts/erasure-coding/#minio-ec-parity). Consider configuring a Prometheus [alert](/operations/monitoring/metrics-and-alerts/#minio-metrics-and-alerts) using one of the following metrics to detect potential issues or errors on the MinIO cluster:

- `minio_cluster_nodes_offline_total` to alert if one or more MinIO nodes are offline.
- `minio_node_drive_free_bytes` to alert if the cluster is running low on free drive space.

## Cluster Read Quorum {#cluster-read-quorum}

Use the following endpoint to test if a MinIO cluster has [read quorum](/operations/concepts/erasure-coding/#minio-ec-parity):

```shell
curl -I https://minio.example.net:9000/minio/health/cluster/read
```

Replace `https://minio.example.net:9000` with the DNS hostname of a node in the MinIO cluster to check. For clusters using a load balancer to manage incoming connections, specify the hostname for the load balancer.

A response code of `200 OK` indicates that the MinIO cluster has sufficient MinIO servers online to meet read quorum. A response code of `503 Service Unavailable` indicates the cluster does not currently have read quorum.

The healthcheck probe alone cannot determine if a MinIO server is offline or processing read operations normally - only whether enough MinIO servers are online to meet read quorum requirements based on the configured [erasure code parity](/operations/concepts/erasure-coding/#minio-ec-parity). Consider configuring a Prometheus [alert](/operations/monitoring/metrics-and-alerts/#minio-metrics-and-alerts) using the `minio_cluster_nodes_offline_total` metric to detect whether one or more MinIO nodes are offline.

## Cluster Maintenance Check {#cluster-maintenance-check}

Use the following endpoint to test if the MinIO cluster can maintain both [read](/operations/concepts/erasure-coding/#minio-ec-parity) and [write](/operations/concepts/erasure-coding/#minio-ec-parity) if the specified MinIO server is taken down for maintenance:

```shell
curl -I https://minio.example.net:9000/minio/health/cluster?maintenance=true
```

Replace `https://minio.example.net:9000` with the DNS hostname of a node in the MinIO cluster to check. For clusters using a load balancer to manage incoming connections, specify the hostname for the load balancer.

A response code of `200 OK` indicates that the MinIO cluster has sufficient MinIO servers online to meet write quorum. A response code of `412 Precondition Failed` indicates the cluster will lose quorum if the MinIO server goes offline.

The healthcheck probe alone cannot determine if a MinIO server is offline - only whether enough MinIO servers will be online after taking the node down for maintenance to meet read and write quorum requirements based on the configured [erasure code parity](/operations/concepts/erasure-coding/#minio-ec-parity). Consider configuring a Prometheus [alert](/operations/monitoring/metrics-and-alerts/#minio-metrics-and-alerts) using the `minio_cluster_nodes_offline_total` metric to detect whether one or more MinIO nodes are offline.

## Startup Readiness Window {#startup-readiness-window}

[SILO 20261109](/release/silo/20261109/) retains this behavior: the [cluster health implementation](https://github.com/pgsty/silo/blob/d998292387ccf1d2907749e0fb1575ef5fb93fda/cmd/erasure-server-pool.go#L3162) evaluates reported drive quorum across peers. Check both cluster endpoints, then verify actual S3 reads and writes before you resume application workloads. For the full probe specification, see [Healthcheck Probe Semantics](/compatibility/feature/healthcheck/).

In SILO 20261207 each peer reports its local drives. A restarting node can still lack remote drives even when cluster quorum and `ready` both pass. Writes through that node may return `503 SlowDownWrite`. SILO 20261216 checks the receiving node as well. Kubernetes Service routing and external load balancers can still lag behind Pod readiness.

Require two consecutive successful rounds before resuming traffic.

1. Use a dedicated probe bucket and a fixed overall deadline. Disable automatic SDK retries and limit each request to the remaining budget.
2. Send a signed PUT through each restarted node and through the endpoint the application actually uses. Use a unique key for each endpoint and round.
3. Read every acknowledged object through every endpoint. Compare bytes and, where versioning is enabled, version IDs. After expansion, also LIST a known set of existing keys.
4. On connection failure or a retryable `503`, back off briefly and restart the two rounds. Keep traffic paused if the deadline expires, contents differ or keys are missing. Check the Service backends and individual nodes. Account for versions left by timed-out writes and expire probes using the test bucket’s lifecycle policy.

Record probe readiness separately from successful application I/O. These samples cover only the erasure sets reached by the probe keys.

### Before stopping the next node

A four-node cluster can serve reads and writes with three nodes online. Stopping another node at that point can leave an erasure set without write quorum. During rolling maintenance, stop one node at a time. After the previous node returns, check the following before continuing.

1. Run `mcli admin info ALIAS` directly against each node. Compare the results with the deployment inventory. All expected nodes and drives should be online, with zero offline drives.
2. Repeat both rounds of cross-node writes and reads above. If a node or drive goes offline again, start over at step 1.
3. Run the [maintenance check](#cluster-maintenance-check) directly against the next node to stop. Proceed only on HTTP `200`. Use the same checks during a rollback.
