---
title: "mc support perf"
url: "/zh/reference/minio-mc/mc-support-perf/"
weight: 40
upstream_link: https://github.com/minio/docs/blob/35f2bb81280a3573c64947e8bd979e2c7026d2dd/source/reference/minio-mc/mc-support-perf.rst
upstream_modified: true
---

**SILO 行为：** `mc support` 诊断在本地直接对 SILO 运行，不要求 SUBNET 订阅，也不会自动上传。`mc license info` 与 `unregister` 仅操作本地状态，`license update` 保留显式文件方式；在线注册、续订与上传均已禁用。下文保留的上游语法不会启用这些在线服务。见 [mcli 兼容性](/zh/compatibility/mcli/#subnet)。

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

[`mc support perf`](#command-mc.support.perf) 包含以下子命令

1. [`drive`](#mc.support.perf.drive)

   测量 MinIO 部署中磁盘的速度。

   [`mc support perf drive`](#mc.support.perf.drive) 在测试期间会临时暂停 S3 API 调用。 命令运行期间，传入请求会保存在队列中。 命令完成或结束后，MinIO 会处理排队请求并恢复正常运行。
2. [`object`](#mc.support.perf.object)

   测量集群中对象读写速度。
3. [`net`](#mc.support.perf.net)

   测量所有节点的网络吞吐量。

   [`mc support perf net`](#mc.support.perf.net) 在测试期间会临时暂停 S3 API 调用。 命令运行期间，传入请求会保存在队列中。 命令完成或结束后，MinIO 会处理排队请求并恢复正常运行。
4. [`client`](#mc.support.perf.client)

   测量客户端向 SILO 上传数据的吞吐量。
5. [`site-replication`](#mc.support.perf.site-replication)

   测量站点复制操作的速度。

## 结果与退出码 {#results}

`mcli support perf ALIAS` 依次运行 `net`、`drive`、`object` 和 `client`。在单节点 SILO 上，网络测速返回 HTTP 501 和错误码 `NotImplemented`。默认组合会跳过该项，显式运行 `mcli support perf net ALIAS` 则退出 1。站点复制测速需显式选择。

- **退出 0** 表示所有适用的测试成功。
- **退出 1** 表示至少一项测速或主报告保存失败。节点或磁盘报错也会使该项失败。已取得的测量仍会保留，后续测试会继续运行。
- **交互取消**时，按 `q`、Esc 或 Ctrl+C 退出 130，停止后续请求和本次归档。进程收到 SIGTERM 时退出 143。

`--json` 按执行顺序向标准输出写入每项的一个 JSON 文档。顶层 `error` 给出测试名和原因，`skipped` 给出默认网络测速的跳过原因。JSON 模式直接输出结果，不生成 ZIP。

文本模式将测量保存在当前目录的 `ALIAS-perf_YYYYMMDDhhmmss.zip` 中。重定向输出时，每项打印最终表格。`--quiet` 省略常规表格。ZIP 包含测速 JSON，能获取集群信息时还包含 `cluster.info`。缺少这份附加信息时，标准错误会给出警告。若同秒内已有同名报告，命令退出 1，并给出本次完整临时 ZIP 的位置。

<a id="id3" data-td-print-local></a>

## 示例 {#examples}

<a id="id4" data-td-print-local></a>

### 测量对象速度 {#measure-speed-of-an-object}

在别名 `minio1` 上，测量某个对象的 S3 读写性能。 MinIO 会自动调优并发度，以获得最大吞吐量和 IOPS（Input/Output Per Second）。

```shell
mc support perf object minio1
```

<a id="id5" data-td-print-local></a>

### 在指定时长内测量指定大小对象的速度 {#measure-speed-of-an-object-of-a-specific-size-for-a-specific-duration}

在别名 `minio1` 上，对大小为 128MiB 的对象运行 20 秒的 S3 读写性能测试。 MinIO 会自动调优并发度以获得最大吞吐量。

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

在别名为 `minio1` 的集群上运行网络吞吐量测试。

```shell
mc support perf net minio1
```

<a id="id9" data-td-print-local></a>

### 测试站点复制速度 {#test-site-replication-speed}

测试站点 `minio1` 到其他已配置对等站点的站点复制操作速度。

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

测量集群中对象读写的 S3 性能。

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

测量本地设备向 SILO 上传数据的吞吐量。客户端统计交给传输层的字节数，从开始上传一直计时到收到服务端确认，再扣除服务端报告的等待时间。两次请求共用会话 cookie。如果负载均衡切换后端，或有另一项测速并发运行，服务端记录的最近一次等待时间可能属于另一次测速。

```shell
mc [GLOBAL FLAGS] support perf client ALIAS [--duration DURATION] [--airgap]
```

#### `mc support perf site-replication` {#mc.support.perf.site-replication}

*mc-cmd*

测量从指定 `ALIAS` 到其他已配置对等站点的站点复制操作速度。

```shell
mc [GLOBAL FLAGS] support perf site-replication ALIAS [--duration DURATION] [--airgap]
```

<a id="id11" data-td-print-local></a>

### 参数 {#parameters}

##### `--airgap` {#mc.support.perf.-airgap}

*mc-cmd*

*Optional*

诊断产物保存在本地；SUBNET 在线服务已禁用。兼容参数不会启用上传。

如果部署本身是 airgapped，但你使用 [minio client](/zh/reference/minio-mc/#minio-client) 的本地设备可以访问网络，则无需使用 `--airgap` 标志。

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

未指定时，默认值为 `32`。

使用 `--concurrent <value>`，其中 `<value>` 为数字。

##### `--verbose, -v` {#mc.support.perf.-verbose}

*mc-cmd*

*Optional*

适用于 [`object`](#mc.support.perf.object) 命令。

在输出中显示每台服务器的统计信息。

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

默认组合及五个子测试均需指定 alias。如果 alias 与子命令同名，运行默认组合时在 alias 后加 `/`，例如 `mcli support perf client/`。要在这个 alias 上只测上传，可运行 `mcli support perf client client`。

MinIO 部署的 [alias](/zh/reference/minio-mc/mc-alias-set/#alias)。

##### `--duration` {#mc.support.perf.-duration}

*mc-cmd*

*Optional*

适用于 `net`、`object`、`client` 和 `site-replication`。默认值为 `10s`，指定值须为正。客户端上传窗口限定为 5–30 秒。对象测速显式指定 `--concurrent` 时，时长必须大于 1 秒。

<a id="id12" data-td-print-local></a>

### 全局标志 {#global-flags}

此命令支持 [全局标志](/zh/reference/minio-mc/#minio-mc-global-options) 中的任意选项。

## 行为说明 {#behavior}

在 [mcli 20261109](/zh/release/mcli-20261109/)（`RELEASE.2026-11-09T00-00-00Z`）中，`mc support perf` 完整保留站点复制与网络测速的小数秒持续时间，不再截断亚秒级或带小数部分的测速时长。
