---
title: "健康检查 API"
url: "/zh/operations/monitoring/healthcheck-probe/"
weight: 30
upstream_link: https://github.com/minio/docs/blob/35f2bb81280a3573c64947e8bd979e2c7026d2dd/source/operations/monitoring/healthcheck-probe.rst
upstream_modified: true
---

<a id="api"></a>
<a id="healthcheck-api"></a>
<a id="minio-healthcheck-api"></a>

MinIO 提供无需身份验证的端点，用于探测节点在线状态以及集群 [高可用性](/zh/operations/concepts/erasure-coding/#minio-ec-parity)，从而执行简单健康检查。这些端点返回一个 HTTP 状态码，用于表示底层资源是否健康，或是否满足读写仲裁。MinIO 不会通过这些端点暴露任何其他数据。

<a id="id2" data-td-print-local></a>

## 原生探针与应用启动 {#native-probe}

SILO 内置 `silo healthcheck` 子命令，可直接探测本地 `/minio/health/*` HTTP 端点，无需在容器内提供 `curl`、`mc` 或 shell：

```shell
silo healthcheck [FLAGS] [live|ready|cluster|cluster-read]
```

- `CHECK` 选择探测目标端点：`live`（默认）、`ready`、`cluster` 或 `cluster-read`。
- `--address`（或 `MINIO_ADDRESS`，默认 `:9000`，空主机名解析为 `127.0.0.1`）指定目标 `HOST:PORT`；当 `--certs-dir` 中存在 `public.crt` 与 `private.key` 时自动切换为 HTTPS。
- `--url`（或 `MINIO_HEALTHCHECK_URL`）使用显式 `http[s]://HOST:PORT` 基址覆盖 `--address` 与 TLS 自动判定。
- `--maintenance` 仅适用于 `cluster`，附加 `?maintenance=true`，并在服务端返回 HTTP `412 Precondition Failed` 时以退出码 `1` 结束。
- `--timeout` 设置探测总超时（`live` 与 `ready` 默认 `5s`；`cluster` 与 `cluster-read` 默认 `15s`）。
- 全局参数 `--certs-dir`、`--json` 与 `--quiet` 控制证书查找与输出格式。探测健康时退出码为 `0`，其余情况均为 `1`。

`silo healthcheck ready` 调用本节点的 `/minio/health/ready`。请按[对应版本的就绪条件](#node-readiness)解读结果。Kubernetes 用于发现对端的无头 Service 必须保留 `publishNotReadyAddresses: true`。应用流量应使用单独的 Service。请勿将 `cluster` 用作容器存活探针或节点互联的前置条件。

`-distroless` 容器镜像将内置 `HEALTHCHECK` 配置为 `/usr/bin/silo healthcheck ready`。因此，Docker Compose 的 `depends_on: condition: service_healthy` 仅确认该就绪探针通过，不代表 S3 数据面已可读写。即使改查 `cluster`，仍存在下文说明的远端磁盘重连窗口。需要立即访问对象的依赖应用必须执行有界超时的签名 S3 写入与回读检查，并在失败时中止启动或升级流程。请使用专用存储桶和唯一探测对象键，并在校验完成后清理。

## 节点存活 {#node-liveness}

使用以下端点测试 SILO 服务端 HTTP 监听器是否正在处理请求：

```shell
curl -I https://minio.example.net:9000/minio/health/live
```

将 `https://minio.example.net:9000` 替换为待检查服务端的 DNS 主机名和端口。

HTTP 监听器启动后，即使对象层尚未完成加载，`/minio/health/live` 也会立即返回 `200 OK`（存储初始化期间响应头包含 `x-minio-server-status: offline`）。当排队请求数超过 API 请求池容量上限时，该端点返回 `503 Service Unavailable`。由于存活检查失败在 Kubernetes 中会触发 Pod 重启，`/minio/health/live` 不访问任何外部系统（不访问 KMS，也不访问 `etcd`），避免在磁盘初始化缓慢或外部服务故障期间误重启容器。

存活探针仅检查当前客户端能否连通服务端 HTTP 监听器以及请求队列是否有余量。建议配置 Prometheus [告警](/zh/operations/monitoring/metrics-and-alerts/#minio-metrics-and-alerts)，使用 [指标 v3](/zh/operations/monitoring/metrics-and-alerts/#minio-available-v3-cluster-metrics) 的 `minio_cluster_health_nodes_offline_count` 或 [指标 v2](/zh/operations/monitoring/metrics-v2/#minio-available-cluster-metrics) 的 `minio_cluster_nodes_offline_total` 检测集群离线节点。

## 节点就绪 {#node-readiness}

使用以下端点测试进程就绪状态及已配置的外部依赖：

```shell
curl -I https://minio.example.net:9000/minio/health/ready
```

将 `https://minio.example.net:9000` 替换为待检查服务端的 DNS 主机名和端口。

所有版本均检查 HTTP 请求队列容量以及已配置的 KMS 和 `etcd`。SILO 20261207 在对象层或 IAM 加载完成之前也可能返回 `200 OK`，即使响应头显示 `x-minio-server-status: offline`。

**SILO 20261216** 还会等待对象层、桶元数据和 IAM 初始加载完成，并检查服务是否已解冻。接收请求的节点需要能连接到每个纠删组所需的写入磁盘数。分布式部署还需要足够的锁服务连接。条件未满足时返回 `503`。可查看 `x-minio-server-status` 区分 `iam-loading`、`frozen` 和 `storage-offline`。探针读取已有连接状态，不向磁盘写入对象。节点互联仍可在启动期间建立。

<a id="id3" data-td-print-local></a>

<a id="minio-cluster-write-quorum"></a>

## 集群写仲裁 {#cluster-write-quorum}

使用以下端点测试 MinIO 集群是否具备 [写仲裁](/zh/operations/concepts/erasure-coding/#minio-ec-parity)：

```shell
curl -I https://minio.example.net:9000/minio/health/cluster
```

将 `https://minio.example.net:9000` 替换为待检查 MinIO 集群中某个节点的 DNS 主机名。 对于使用负载均衡器管理传入连接的集群，请指定负载均衡器的主机名。

返回 `200 OK` 表示 MinIO 集群当前有足够的 MinIO server 在线，可满足写仲裁。 返回 `503 Service Unavailable` 表示集群当前不具备写仲裁。

单靠 healthcheck probe 无法判断某个 MinIO server 是否离线，也无法判断其是否正在正常处理写操作。 它只能根据配置的 [纠删码校验值](/zh/operations/concepts/erasure-coding/#minio-ec-parity) 判断当前是否有足够的 MinIO server 在线，以满足写仲裁要求。 建议配置 Prometheus [告警](/zh/operations/monitoring/metrics-and-alerts/#minio-metrics-and-alerts)，使用以下指标检测 MinIO 集群中的潜在问题或错误：

- `minio_cluster_nodes_offline_total`：在一个或多个 MinIO 节点离线时触发告警。
- `minio_node_drive_free_bytes`：在集群可用磁盘空间不足时触发告警。

<a id="id4" data-td-print-local></a>

## 集群读仲裁 {#cluster-read-quorum}

使用以下端点测试 MinIO 集群是否具备 [读仲裁](/zh/operations/concepts/erasure-coding/#minio-ec-parity)：

```shell
curl -I https://minio.example.net:9000/minio/health/cluster/read
```

将 `https://minio.example.net:9000` 替换为待检查 MinIO 集群中某个节点的 DNS 主机名。 对于使用负载均衡器管理传入连接的集群，请指定负载均衡器的主机名。

返回 `200 OK` 表示 MinIO 集群当前有足够的 MinIO server 在线，可满足读仲裁。 返回 `503 Service Unavailable` 表示集群当前不具备读仲裁。

单靠 healthcheck probe 无法判断某个 MinIO server 是否离线，也无法判断其是否正在正常处理读操作。 它只能根据配置的 [纠删码校验值](/zh/operations/concepts/erasure-coding/#minio-ec-parity) 判断当前是否有足够的 MinIO server 在线，以满足读仲裁要求。 建议配置 Prometheus [告警](/zh/operations/monitoring/metrics-and-alerts/#minio-metrics-and-alerts)，使用 `minio_cluster_nodes_offline_total` 指标检测一个或多个 MinIO 节点是否离线。

<a id="id5" data-td-print-local></a>

## 集群维护检查 {#cluster-maintenance-check}

使用以下端点测试在将指定 MinIO server 下线维护时， MinIO 集群是否仍能同时维持 [读](/zh/operations/concepts/erasure-coding/#minio-ec-parity) 和 [写](/zh/operations/concepts/erasure-coding/#minio-ec-parity)：

```shell
curl -I https://minio.example.net:9000/minio/health/cluster?maintenance=true
```

将 `https://minio.example.net:9000` 替换为待检查 MinIO 集群中某个节点的 DNS 主机名。 对于使用负载均衡器管理传入连接的集群，请指定负载均衡器的主机名。

返回 `200 OK` 表示 MinIO 集群当前有足够的 MinIO server 在线，可满足写仲裁。 返回 `412 Precondition Failed` 表示如果该 MinIO server 离线，集群将失去仲裁。

单靠 healthcheck probe 无法判断某个 MinIO server 是否离线。 它只能判断在该节点因维护而下线后，是否仍有足够的 MinIO server 在线，以根据配置的 [纠删码校验值](/zh/operations/concepts/erasure-coding/#minio-ec-parity) 满足读写仲裁要求。 建议配置 Prometheus [告警](/zh/operations/monitoring/metrics-and-alerts/#minio-metrics-and-alerts)，使用 `minio_cluster_nodes_offline_total` 指标检测一个或多个 MinIO 节点是否离线。

## 重启后的就绪窗口 {#startup-readiness-window}

[SILO 20261109](/zh/release/silo/20261109/) 保留这一机制：[集群健康检查实现](https://github.com/pgsty/silo/blob/d998292387ccf1d2907749e0fb1575ef5fb93fda/cmd/erasure-server-pool.go#L3162)根据各对端节点上报的磁盘状态评估仲裁。恢复业务流量前，请先检查两个集群端点，再验证真实 S3 读写。完整的探针规格见[健康检查探针语义](/zh/compatibility/feature/healthcheck/)。

在 SILO 20261207 上，每个节点汇报本地磁盘状态。刚重启的节点可能尚未连上足够的远端磁盘，即使集群已满足仲裁、`ready` 也成功，写入仍可能返回 `503 SlowDownWrite`。SILO 20261216 增加了节点本地检查。Kubernetes 的 Service 路由和外部负载均衡器仍可能晚于 Pod 就绪。

切换前执行两轮连续成功的端到端检查。

1. 使用专用探测桶，设置固定的总截止时间。禁用 SDK 自动重试，按剩余时间限制每次请求。
2. 通过每个重启节点和应用实际使用的入口，分别签名写入一个小对象。每轮、每个入口使用不同的键。
3. 从每个入口回读所有已确认的对象，核对正文和版本 ID（如已启用版本控制）。扩容后用 LIST 核对已有的已知对象。
4. 连接失败或返回可重试的 `503` 时，短暂退避后重新开始两轮检查。超时、内容不符或漏列时保持流量关闭，检查 Service 后端地址和各节点状态。核对超时写入可能留下的版本，按探测桶的生命周期策略清理。

分别记录探针就绪和应用入口读写成功的时间。这一抽查只覆盖探测键所在的纠删组。

### 停下一台节点前

四节点集群有三台在线时可能已经能读写。此时再停一台，部分纠删组就可能失去写仲裁。滚动维护时，每次只停一台，等上一个节点恢复后再做以下检查。

1. 通过各节点的直连别名执行 `mcli admin info ALIAS`，对照部署清单，确认预期的节点和磁盘全部在线，离线盘为零。
2. 重复上面的两轮跨节点读写。检查期间如果节点或磁盘再次离线，从第一步重新开始。
3. 对下一台准备停机的节点直连执行[维护检查](#cluster-maintenance-check)。仅在返回 `200` 时继续。升级失败需要回退时也执行相同的检查。
