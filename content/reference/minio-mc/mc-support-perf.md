---
title: "mc support perf"
url: "/reference/minio-mc/mc-support-perf/"
weight: 40
upstream_link: https://github.com/minio/docs/blob/35f2bb81280a3573c64947e8bd979e2c7026d2dd/source/reference/minio-mc/mc-support-perf.rst
upstream_modified: true
---

The benchmark sends traffic to the SILO deployment selected by `ALIAS`. Read the results from stdout with `--json` or save a local ZIP in text mode. Diagnostics require no SUBNET account. [mcli compatibility](/compatibility/mcli/#subnet)


<a id="mc-support-perf"></a>

<a id="command-mc.support.perf"></a>

> [!NOTE]
> **Changed: RELEASE.2022-07-24T02-25-13Z**
>
> `mc support perf` replaces the `mc admin speedtest` command.

## Description {#description}

Use the [`mc support perf`](#command-mc.support.perf) command to review the performance of the S3 API (read/write), network IO, and storage (drive read/write).

The resulting tests can provide general guidance of deployment performance under S3 `GET` and `PUT` requests and identify any potential bottlenecks. For more complete performance testing, consider using a combination of load-testing using your staging application environments and the MinIO [WARP](https://github.com/minio/warp)<a id="warp"></a> S3 benchmarking tool.

Choose a test by what you want to measure.

- [`drive`](#mc.support.perf.drive) measures disk reads and writes on each node.
- [`object`](#mc.support.perf.object) measures S3 PUT and GET throughput.
- [`net`](#mc.support.perf.net) measures network throughput between nodes in a distributed deployment.
- [`client`](#mc.support.perf.client) measures upload throughput from mcli to SILO.
- [`site-replication`](#mc.support.perf.site-replication) measures network throughput between sites configured for replication.

> [!IMPORTANT]
> SILO makes incoming S3 requests wait while `drive`, `object` or distributed `net` is measuring. These tests also run in the default suite. Choose a time when the workload can tolerate the pause.

## Results and exit status {#results}

`mcli support perf ALIAS` runs `net`, `drive`, `object` and `client` in that order. Select `site-replication` explicitly.

The results, exit codes, argument checks and client-upload timing described below apply to [mcli 20261207](/release/mcli-20261207/) and later. (In the earlier [mcli 20261112](/release/mcli-20261112/) release, an explicit `mcli --json support perf net ALIAS` could print `{}` and exit 0 when standalone SILO returned HTTP 501.)

- **Exit 0** means all applicable tests succeeded and any requested archive was saved. The default suite can skip an unavailable network or drive test.

  - `net` is skipped for HTTP 501 with a complete error response carrying the code `NotImplemented`. Standalone SILO returns this after authorization. Explicit `mcli support perf net ALIAS` exits 1 for that response.
  - `drive` is skipped after a clean stream with at least one disk, if each reporting node has disk rows and no node error, and every disk reports a path, the exact error `not implemented` and zero read and write throughput. Explicit `mcli support perf drive ALIAS` exits 1 and reports the disk errors.
- **Exit 1** covers invalid arguments, a failed test or a failed report save. Invalid arguments stop the command before testing. A failed request, a node or disk I/O error, a missing measurement or an unreadable stream fails that test. A mix of measured and unsupported disks also fails `drive`. mcli keeps available measurements and continues with the remaining tests.
- **Cancellation during a test** stops the run before later tests, cluster information and archiving. In an interactive terminal, `q`, Esc and Ctrl+C exit 130. On Unix, SIGINT exits 130 and SIGTERM exits 143.

`--json` writes one document to stdout per completed or skipped test, in order. When piped, each document occupies one line. A partial result can contain both measurements and a top-level `error`. The optional `skipped` field gives the reason for a skipped test. A skipped `drive` result retains the individual disk rows. JSON mode omits the cluster information request and the ZIP.

SILO streams `drive` and `object` results without an end marker. A partial frame or a read error fails the test. After a complete usable frame, a clean end of stream can look identical to normal completion.

Redirected text output shows each test’s final status. Skipped tests show the reason. Successful and failed tests show the available rows. `--quiet` suppresses the tables and sends skip reasons and failures to stderr. Both text modes print the saved path on stdout, including when a benchmark failed and its results were saved.

The archive in the current directory is named `ALIAS-perf_YYYYMMDDhhmmss.zip` (UTC, mode `0600` on Unix). Its benchmark JSON combines the results. Its `skipped` field lists all skip reasons in execution order and can appear alongside an `error` from another test. The ZIP includes `cluster.info` when the account can retrieve cluster information with `admin:ServerInfo`. If cluster information is unavailable, mcli warns on stderr and omits `cluster.info` without changing the benchmark exit status. If the completed ZIP cannot be moved into place, including when the name already exists, mcli exits 1 and reports the path to its temporary copy. An existing report keeps its contents.

## Examples {#examples}

### Measure Speed of an Object {#measure-speed-of-an-object}

Measure S3 PUT and GET throughput and operations per second on `minio1`. With the default options, mcli asks SILO to tune concurrency automatically.

```shell
mc support perf object minio1
```

### Measure Speed of an Object of a Specific Size for a Specific Duration {#measure-speed-of-an-object-of-a-specific-size-for-a-specific-duration}

Measure S3 PUT and GET on `minio1` with 128 MiB objects and a 20-second interval per phase. Automatic concurrency tuning can run more than one round.

```shell
mc support perf object minio1 --duration 20s --size 128MiB
```

### Test Speed of All Drives on All Nodes with Default Specifications {#test-speed-of-all-drives-on-all-nodes-with-default-specifications}

Run drive read/write performance measurements on all drive on all nodes for a cluster with alias `minio1`. The command does not specify the blocksize, so the default of 4MiB is used.

```shell
mc support perf drive minio1
```

### Test Drive Speed Measurements with Custom Specifications {#test-drive-speed-measurements-with-custom-specifications}

Run drive read/write performance measurements on a cluster with alias `minio1` specifying a blocksize of 64KiB and data read/written from each drive of 2GiB.

```shell
mc support perf drive minio1 --blocksize 64KiB --filesize 2GiB
```

### Test Network Throughput {#test-network-throughput}

Measure throughput between the nodes of the distributed deployment `minio1`.

```shell
mc support perf net minio1
```

### Test Site Replication Speed {#test-site-replication-speed}

Measure the transmit and receive throughput of `minio1` and its configured replication peers.

```shell
mc support perf site-replication minio1
```

## Syntax {#syntax}

#### `mc support perf drive` {#mc.support.perf.drive}

*mc-cmd*

Measure the read/write speed of the drives in a cluster.

```shell
mc [GLOBAL FLAGS] support perf drive ALIAS [--filesize SIZE] [--blocksize SIZE] [--serial] [--airgap]
```

#### `mc support perf object` {#mc.support.perf.object}

*mc-cmd*

Measure S3 PUT and GET performance. When SILO tunes concurrency over several rounds, mcli reports the latest round that contains member results. An error from an earlier round still fails the test, even if the last round looks healthy.

```shell
mc [GLOBAL FLAGS] support perf object ALIAS [--size SIZE] [--concurrent N] [--duration DURATION] [--verbose] [--airgap]
```

#### `mc support perf net` {#mc.support.perf.net}

*mc-cmd*

Measure the network throughput of all nodes in a cluster.

```shell
mc [GLOBAL FLAGS] support perf net ALIAS [--duration DURATION] [--airgap]
```

#### `mc support perf client` {#mc.support.perf.client}

*mc-cmd*

Measure upload throughput from the local device to SILO. After a successful upload, mcli makes a second request for the server’s wait time. SILO requires `admin:BandwidthMonitor` for both requests. mcli calculates throughput by dividing the bytes supplied to the transport by the elapsed time from upload start to acknowledgement, after subtracting the server’s wait time. Both requests share the session’s cookies. If a load balancer switches backends or benchmarks run concurrently, the server’s latest wait can belong to another run.

```shell
mc [GLOBAL FLAGS] support perf client ALIAS [--duration DURATION] [--airgap]
```

#### `mc support perf site-replication` {#mc.support.perf.site-replication}

*mc-cmd*

Measure network throughput between the replication sites configured for `ALIAS`. Each site reports bytes and elapsed time (nanoseconds) for TX and RX separately. A one-direction failure can leave a usable rate in the other direction.

```shell
mc [GLOBAL FLAGS] support perf site-replication ALIAS [--duration DURATION] [--airgap]
```

### Parameters {#parameters}

##### `--airgap` {#mc.support.perf.-airgap}

*mc-cmd*

*Optional*

Compatibility flag for air-gapped deployments. With or without this flag, benchmarks contact the target deployment and reports stay local.

##### `--size` {#mc.support.perf.-size}

*mc-cmd*

*Optional*

Applies to the [`object`](#mc.support.perf.object) command.

Specify the size of the object to use for upload and download performance test.

If not specified, the default value is `64MiB`.

Use `--size <value>` where `<value>` is a number and the storage unit, `KiB`, `MiB`, or `GiB`.

##### `--concurrent` {#mc.support.perf.-concurrent}

*mc-cmd*

*Optional*

Applies to the [`object`](#mc.support.perf.object) command.

Specify the number of concurrent requests to test per server.

By default, object tests start with 32 concurrent requests per server and request automatic tuning. Setting `--concurrent` fixes the concurrency for the test.

Use `--concurrent <value>` where `<value>` is a number.

##### `--verbose, -v` {#mc.support.perf.-verbose}

*mc-cmd*

*Optional*

Applies to the [`object`](#mc.support.perf.object) command.

Show per-server PUT and GET details in text output. JSON and ZIP results already include per-server data.

##### `--filesize` {#mc.support.perf.-filesize}

*mc-cmd*

*Optional*

Applies to the [`drive`](#mc.support.perf.drive) command.

Specify the total size of data to read or write to each drive.

If not specified, the default value is `1GiB`.

Use `--filesize <value>` where `<value>` is a number and storage unit, `KiB`, `MiB`, or `GiB`.

##### `--blocksize` {#mc.support.perf.-blocksize}

*mc-cmd*

*Optional*

Applies to the [`drive`](#mc.support.perf.drive) command.

Specify the read/write block size.

If not specified, the default value is `4MiB`.

Use `--blocksize <value>`, for example `--blocksize 64KiB`.

##### `--serial` {#mc.support.perf.-serial}

*mc-cmd*

*Optional*

Applies to the [`drive`](#mc.support.perf.drive) command.

Run performance tests on drive(s) one by one.

##### `ALIAS` {#mc.support.perf.ALIAS}

*mc-cmd*

*Required*

Supply the [alias](/reference/minio-mc/mc-alias-set/#alias) of the target deployment for both the default suite and individual tests. On mcli 20261112, a bare `client` can run the default suite if an alias named `client` is configured. In [mcli 20261207](/release/mcli-20261207/) and later, a subcommand without an alias exits 1 before any request. Text mode shows usage and `--json` emits one usage error. If the alias has the same name as a subcommand, append `/` to select the default suite. For an alias named `client`, use `mcli support perf client/` for the suite or `mcli support perf client client` for just the upload test.

##### `--duration` {#mc.support.perf.-duration}

*mc-cmd*

*Optional*

Specify a positive duration. The default is `10s`.

- `net` and `site-replication` include the fractional seconds in the request. SILO applies a 10-second minimum and rounds to the nearest second at the node receiving the mcli request. With `--duration 10.6s`, the initiating site uses 11 seconds. Peers can report different intervals.
- `object` uses the duration for each PUT and GET phase. Fixed `--concurrent` requires a duration greater than one second.
- `client` clamps the upload window to 5–30 seconds. Credential retrieval, upload and acknowledgement share a deadline of that window plus 10 seconds. After a successful upload, the timing request has its own 10-second deadline. Upload and download rate-limit waits observe the active request’s cancellation and deadline.

### Global Flags {#global-flags}

This command supports any of the [global flags](/reference/minio-mc/#minio-mc-global-options).

## Behavior {#behavior}

The 20261109 release fixed how the terminal displays `site-replication` throughput. mcli divides bytes by the actual measured duration of each direction, including fractions of a second. Sending 1 MiB in 0.5 seconds yields 2 MiB/s. [mcli 20261109 release notes](/release/mcli-20261109/)
