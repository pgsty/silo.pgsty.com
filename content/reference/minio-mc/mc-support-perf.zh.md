---
title: "mc support perf"
url: "/zh/reference/minio-mc/mc-support-perf/"
weight: 40
upstream_link: https://github.com/minio/docs/blob/35f2bb81280a3573c64947e8bd979e2c7026d2dd/source/reference/minio-mc/mc-support-perf.rst
upstream_modified: true
---

测速数据发往 `ALIAS` 指定的 SILO 部署。用 `--json` 从标准输出读取结果，或用文本模式将 ZIP 保存在本地。诊断无需 SUBNET 账号。[mcli 兼容性](/zh/compatibility/mcli/#subnet)

<a id="mc-support-perf"></a>

<a id="command-mc.support.perf"></a>

> [!NOTE]
> **变更: RELEASE.2022-07-24T02-25-13Z**
>
> `mc support perf` 替代 `mc admin speedtest` 命令。

<a id="id2" data-td-print-local></a>

## 描述 {#description}

使用 [`mc support perf`](#command-mc.support.perf) 命令可检查 S3 API（读/写）、网络 IO 和存储（磁盘读/写）的性能。

测试结果可为部署在 S3 `GET` 和 `PUT` 请求下的性能提供总体参考，并识别潜在瓶颈。 如需更完整的性能测试，建议结合预发应用环境中的负载测试与 MinIO [WARP](https://github.com/minio/warp)<a id="warp"></a> S3 基准测试工具。

按要测量的对象选择子命令。

- [`drive`](#mc.support.perf.drive) 测量各节点的磁盘读写速度。
- [`object`](#mc.support.perf.object) 测量 S3 PUT 和 GET 吞吐量。
- [`net`](#mc.support.perf.net) 测量分布式部署各节点之间的网络吞吐量。
- [`client`](#mc.support.perf.client) 测量从 mcli 向 SILO 上传数据的吞吐量。
- [`site-replication`](#mc.support.perf.site-replication) 测量已配置复制的站点之间的网络吞吐量。

> [!IMPORTANT]
> SILO 运行 `drive`、`object` 或分布式 `net` 测速时，新到达的 S3 请求需要等待。这三项也在默认组合内，请选择业务可以容忍暂停的时段。

## 结果与退出码 {#results}

`mcli support perf ALIAS` 依次运行 `net`、`drive`、`object` 和 `client`。站点间测速需显式选择 `site-replication`。

下文的结果、退出码、参数校验和客户端上传计时适用于 [mcli 20261207](/zh/release/mcli-20261207/) 及更高版本（在早期的 [mcli 20261112](/zh/release/mcli-20261112/) 中，单节点 SILO 返回 HTTP 501 时，显式运行 `mcli --json support perf net ALIAS` 可能输出 `{}` 并退出 0）。

- **退出 0** 表示所有适用的测试成功，且需要保存的归档已写入。默认组合可以跳过不适用的网络或磁盘测速。

  - `net` 收到 HTTP 501 且完整错误响应中的错误码为 `NotImplemented` 时跳过。单节点 SILO 在鉴权通过后返回这个响应。显式运行 `mcli support perf net ALIAS` 收到同样响应时退出 1。
  - `drive` 的结果流须正常结束且至少包含一块磁盘。每个返回结果的节点都有磁盘记录且无节点错误，每块盘都有路径、错误原文为 `not implemented`，读写吞吐量也均为零时，才跳过该项。显式运行 `mcli support perf drive ALIAS` 会报告盘级错误并退出 1。
- **退出 1** 表示参数有误、测速失败或保存报告失败。参数有误时，命令在测速前结束。请求失败、节点错误、磁盘 I/O 错误、缺少测量值或结果流读取失败都会使该项失败。若部分磁盘可以测速而部分盘报告不支持，`drive` 同样失败。mcli 保留已取得的测量，继续运行后续测试。
- **测速期间取消**会停止本次运行，跳过后续测速、集群信息请求和归档。在交互终端按 `q`、Esc 或 Ctrl+C 退出 130。在 Unix 上，SIGINT 对应 130，SIGTERM 对应 143。

`--json` 按执行顺序向标准输出写入结果，每项已结束或已跳过的测试各一个 JSON 文档。通过管道读取时，每行一个文档。部分失败时，测量值和顶层 `error` 可同时出现。可选字段 `skipped` 说明该项的跳过原因。跳过 `drive` 时，结果中仍保留各盘的记录。JSON 模式省略集群信息请求和 ZIP 归档。

SILO 以流的形式返回 `drive` 和 `object` 测量，没有结束标记。半截数据帧或读取错误会使该项失败。若在收到完整有效帧后恰好读到正常的流结束，客户端只能按已收到的数据判定。

重定向文本输出时，每项都会显示最终状态。跳过的测试显示原因，成功和失败的测试显示已有数据行。`--quiet` 省略表格，将跳过原因和测速错误写入标准错误。两种文本模式都会在保存成功后将路径写入标准输出，包括测速失败但结果已保存的情况。

归档保存在当前目录，文件名为 `ALIAS-perf_YYYYMMDDhhmmss.zip`，使用 UTC 时间，Unix 权限为 `0600`。ZIP 中的测速 JSON 汇总各项结果，其中的 `skipped` 按执行顺序列出所有跳过原因，另一项失败时还会有 `error`。账号有 `admin:ServerInfo` 权限并能取得集群信息时，还包含 `cluster.info`。若无法取得集群信息，mcli 在标准错误中给出警告，省略 `cluster.info`，测速退出码不受影响。若完整的 ZIP 无法移到目标位置（包括遇到同名文件），mcli 退出 1 并给出临时副本的路径。已有报告会保留。

<a id="id3" data-td-print-local></a>

## 示例 {#examples}

<a id="id4" data-td-print-local></a>

### 测量对象速度 {#measure-speed-of-an-object}

在 `minio1` 上测量 S3 PUT 和 GET 的吞吐量及每秒操作数。使用默认选项时，mcli 请求 SILO 自动调节并发数。

```shell
mc support perf object minio1
```

<a id="id5" data-td-print-local></a>

### 在指定时长内测量指定大小对象的速度 {#measure-speed-of-an-object-of-a-specific-size-for-a-specific-duration}

在 `minio1` 上用 128 MiB 的对象测量 S3 PUT 和 GET，每个阶段测量 20 秒。自动调节并发时可能运行多轮。

```shell
mc support perf object minio1 --duration 20s --size 128MiB
```

<a id="id6" data-td-print-local></a>

### 使用默认规格测试所有节点上的全部磁盘速度 {#test-speed-of-all-drives-on-all-nodes-with-default-specifications}

在别名为 `minio1` 的集群上，对所有节点上的所有磁盘执行读写性能测量。 该命令未指定 blocksize，因此使用默认值 4MiB。

```shell
mc support perf drive minio1
```

<a id="id7" data-td-print-local></a>

### 使用自定义规格测试磁盘速度 {#test-drive-speed-measurements-with-custom-specifications}

在别名为 `minio1` 的集群上执行磁盘读写性能测量，指定 blocksize 为 64KiB，且每个磁盘读写数据量为 2GiB。

```shell
mc support perf drive minio1 --blocksize 64KiB --filesize 2GiB
```

<a id="id8" data-td-print-local></a>

### 测试网络吞吐量 {#test-network-throughput}

测量分布式部署 `minio1` 中各节点之间的网络吞吐量。

```shell
mc support perf net minio1
```

<a id="id9" data-td-print-local></a>

### 测试站点复制速度 {#test-site-replication-speed}

测量站点 `minio1` 及其复制对端的网络发送和接收吞吐量。

```shell
mc support perf site-replication minio1
```

<a id="id10" data-td-print-local></a>

## 语法 {#syntax}

#### `mc support perf drive` {#mc.support.perf.drive}

*mc-cmd*

测量集群中磁盘的读写速度。

```shell
mc [GLOBAL FLAGS] support perf drive ALIAS [--filesize SIZE] [--blocksize SIZE] [--serial] [--airgap]
```

#### `mc support perf object` {#mc.support.perf.object}

*mc-cmd*

测量 S3 PUT 和 GET 性能。SILO 自动调节并发数、运行多轮时，mcli 展示最近一个含成员结果的轮次。即使最后一轮看起来正常，先前轮次报告的错误仍会使本项失败。

```shell
mc [GLOBAL FLAGS] support perf object ALIAS [--size SIZE] [--concurrent N] [--duration DURATION] [--verbose] [--airgap]
```

#### `mc support perf net` {#mc.support.perf.net}

*mc-cmd*

测量集群中所有节点的网络吞吐量。

```shell
mc [GLOBAL FLAGS] support perf net ALIAS [--duration DURATION] [--airgap]
```

#### `mc support perf client` {#mc.support.perf.client}

*mc-cmd*

测量本地设备向 SILO 上传数据的吞吐量。上传成功后，mcli 才发起第二个请求，读取服务端报告的等待时间。SILO 要求这两个请求都具备 `admin:BandwidthMonitor` 权限。mcli 计算吞吐量时，以交给传输层的字节数为分子，以开始上传至收到确认的耗时减去该等待时间为分母。两次请求共用会话 cookie。如果负载均衡切换后端，或有其他测速并发运行，服务端记录的最近一次等待时间可能来自另一次测速。

```shell
mc [GLOBAL FLAGS] support perf client ALIAS [--duration DURATION] [--airgap]
```

#### `mc support perf site-replication` {#mc.support.perf.site-replication}

*mc-cmd*

测量 `ALIAS` 所在复制组各站点之间的网络吞吐量。每个站点分别报告发送（TX）和接收（RX）的字节数和耗时（纳秒）。一个方向发生故障时，仍会显示另一方向可计算的速率。

```shell
mc [GLOBAL FLAGS] support perf site-replication ALIAS [--duration DURATION] [--airgap]
```

<a id="id11" data-td-print-local></a>

### 参数 {#parameters}

##### `--airgap` {#mc.support.perf.-airgap}

*mc-cmd*

*Optional*

隔离网络部署的兼容参数。无论是否指定，测速都需要连接目标部署，报告都保存在本地。

##### `--size` {#mc.support.perf.-size}

*mc-cmd*

*Optional*

适用于 [`object`](#mc.support.perf.object) 命令。

指定上传和下载性能测试所使用的对象大小。

未指定时，默认值为 `64MiB`。

使用 `--size <value>`，其中 `<value>` 为数字加存储单位 `KiB`、`MiB` 或 `GiB`。

##### `--concurrent` {#mc.support.perf.-concurrent}

*mc-cmd*

*Optional*

适用于 [`object`](#mc.support.perf.object) 命令。

指定每台服务器用于测试的并发请求数。

默认从每台服务器 32 个并发请求开始，并请求服务端自动调节。显式指定 `--concurrent` 会固定并发数。

使用 `--concurrent <value>`，其中 `<value>` 为数字。

##### `--verbose, -v` {#mc.support.perf.-verbose}

*mc-cmd*

*Optional*

适用于 [`object`](#mc.support.perf.object) 命令。

在文本输出中显示各服务器的 PUT 和 GET 明细。JSON 和 ZIP 已包含各服务器的数据。

##### `--filesize` {#mc.support.perf.-filesize}

*mc-cmd*

*Optional*

适用于 [`drive`](#mc.support.perf.drive) 命令。

指定每个磁盘读取或写入的数据总量。

未指定时，默认值为 `1GiB`。

使用 `--filesize <value>`，其中 `<value>` 为数字和存储单位 `KiB`、`MiB` 或 `GiB`。

##### `--blocksize` {#mc.support.perf.-blocksize}

*mc-cmd*

*Optional*

适用于 [`drive`](#mc.support.perf.drive) 命令。

指定读写块大小。

未指定时，默认值为 `4MiB`。

使用 `--blocksize <value>`，例如 `--blocksize 64KiB`。

##### `--serial` {#mc.support.perf.-serial}

*mc-cmd*

*Optional*

适用于 [`drive`](#mc.support.perf.drive) 命令。

逐个对磁盘执行性能测试。

##### `ALIAS` {#mc.support.perf.ALIAS}

*mc-cmd*

*Required*

默认组合和单项测速都需指定目标部署的[别名](/zh/reference/minio-mc/mc-alias-set/#alias)。在 mcli 20261112 上，如果已配置名为 `client` 的别名，单写 `client` 可能运行默认组合。在 [mcli 20261207](/zh/release/mcli-20261207/) 及更高版本中，子命令缺少别名时退出 1，不发起请求。文本模式显示用法，`--json` 输出一个用法错误。如果别名与子命令同名，在别名末尾加 `/` 即可选择默认组合。例如，`mcli support perf client/` 在别名 `client` 上运行默认组合，`mcli support perf client client` 在该别名上只测上传。

##### `--duration` {#mc.support.perf.-duration}

*mc-cmd*

*Optional*

指定值须为正，默认值为 `10s`。

- `net` 和 `site-replication` 的请求保留小数秒。接收 mcli 请求的 SILO 节点先将时长提高到至少 10 秒，再四舍五入到整秒。指定 `--duration 10.6s` 时，发起站使用 11 秒，对端可能报告不同的时长。
- `object` 的时长分别作用于 PUT 和 GET 阶段。用 `--concurrent` 固定并发数时，时长须大于 1 秒。
- `client` 将上传窗口限制在 5–30 秒。获取凭据、上传和等待确认共用“上传窗口加 10 秒”的期限。上传成功后的计时查询另有 10 秒期限。上传和下载等待限速令牌时，仍受当前请求的取消和截止时间约束。

<a id="id12" data-td-print-local></a>

### 全局标志 {#global-flags}

此命令支持 [全局标志](/zh/reference/minio-mc/#minio-mc-global-options) 中的任意选项。

## 行为说明 {#behavior}

20261109 版修正了终端中 `site-replication` 的吞吐量计算。mcli 按发送、接收各自的实际耗时计算速率，保留小数秒。例如，0.5 秒发送 1 MiB 对应 2 MiB/s。[mcli 20261109 发布说明](/zh/release/mcli-20261109/)
