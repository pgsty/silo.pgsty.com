---
title: "mc support perf"
url: "/reference/minio-mc/mc-support-perf/"
weight: 40
upstream_link: https://github.com/minio/docs/blob/35f2bb81280a3573c64947e8bd979e2c7026d2dd/source/reference/minio-mc/mc-support-perf.rst
upstream_modified: true
---

**SILO behavior:** `mc support` diagnostics run locally against SILO without SUBNET registration or automatic uploads. `mc license info` and `unregister` operate on local state, while `license update` retains the explicit-file path; online registration, renewal, and uploads are disabled. Retained upstream syntax below does not enable those online services. See [mcli compatibility](/compatibility/mcli/#subnet).


<a id="mc-support-perf"></a>

<a id="command-mc.support.perf"></a>

> [!NOTE]
> **Changed: RELEASE.2022-07-24T02-25-13Z**
>
> `mc support perf` replaces the `mc admin speedtest` command.

## Description {#description}

Use the [`mc support perf`](#command-mc.support.perf) command to review the performance of the S3 API (read/write), network IO, and storage (drive read/write).

The resulting tests can provide general guidance of deployment performance under S3 `GET` and `PUT` requests and identify any potential bottlenecks. For more complete performance testing, consider using a combination of load-testing using your staging application environments and the MinIO [WARP](https://github.com/minio/warp)<a id="warp"></a> S3 benchmarking tool.

[`mc support perf`](#command-mc.support.perf) has the following subcommands

1. [`drive`](#mc.support.perf.drive)

   Measure the speed of drives in a MinIO deployment.

   [`mc support perf drive`](#mc.support.perf.drive) temporarily suspends S3 API calls during the test. Incoming requests are held in a queue while the command runs. When the command completes or ends, MinIO processes the queued requests and resumes normal operations.
2. [`object`](#mc.support.perf.object)

   Measure the speed of reading and writing objects in a cluster.
3. [`net`](#mc.support.perf.net)

   Measure the network throughput of all nodes.

   [`mc support perf net`](#mc.support.perf.net) temporarily suspends S3 API calls during the test. Incoming requests are held in a queue while the command runs. When the command completes or ends, MinIO processes the queued requests and resumes normal operations.
4. [`client`](#mc.support.perf.client)

   Measure upload throughput from the client to SILO.
5. [`site-replication`](#mc.support.perf.site-replication)

   Measure the speed of site replication operations.

## Results and exit status {#results}

`mcli support perf ALIAS` runs `net`, `drive`, `object` and `client` in that order. On standalone SILO, the network test returns HTTP 501 with the code `NotImplemented`. The default run skips that test. Explicit `mcli support perf net ALIAS` exits 1 for the same response. Select `site-replication` explicitly to test replication.

- **Exit 0** means all applicable tests succeeded.
- **Exit 1** means a benchmark or the primary report save failed. A node or disk error fails its test. Available measurements are retained and subsequent tests still run.
- **Interactive cancellation** with `q`, Esc or Ctrl+C exits 130, stops further requests and skips the archive. SIGTERM exits 143.

With `--json`, stdout contains one JSON document per test in execution order. The top-level `error` names the failed test and its cause. The optional `skipped` field explains a default network skip. JSON mode writes results directly to stdout and creates no ZIP.

Text mode saves the results in `ALIAS-perf_YYYYMMDDhhmmss.zip` in the current directory. Redirected output prints a final table for each test. Use `--quiet` to suppress routine tables. The ZIP contains the benchmark JSON and includes `cluster.info` when the account can retrieve cluster information. Missing metadata produces a warning on stderr. If a report with the same name already exists, the command exits 1 and reports the path to the completed temporary ZIP for this run.

## Examples {#examples}

### Measure Speed of an Object {#measure-speed-of-an-object}

Measure the performance of S3 read/write of an object on the alias `minio1`. MinIO autotunes concurrency to obtain maximum throughput and IOPS (Input/Output Per Second).

```shell
mc support perf object minio1
```

### Measure Speed of an Object of a Specific Size for a Specific Duration {#measure-speed-of-an-object-of-a-specific-size-for-a-specific-duration}

Run object the S3 read/write performance of an object for 20 seconds with object size of 128MiB on alias `minio1`. MinIO autotunes concurrency to obtain maximum throughput.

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

Run a network throughput test on a cluster with alias `minio1`.

```shell
mc support perf net minio1
```

### Test Site Replication Speed {#test-site-replication-speed}

Run a test on the speed of site replication operations from the `minio1` site to other configured peers.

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

Measure the S3 performance of reading and writing objects in a cluster.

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

Measure upload throughput from the local device to SILO. The client counts bytes supplied to the transport and measures elapsed time through the server's acknowledgement, then subtracts the server's reported wait. Both requests share the session's cookies. If a load balancer switches backends or another benchmark runs concurrently, the server's most recent wait can belong to a different run.

```shell
mc [GLOBAL FLAGS] support perf client ALIAS [--duration DURATION] [--airgap]
```

#### `mc support perf site-replication` {#mc.support.perf.site-replication}

*mc-cmd*

Measure the speed of site replication operations from the specified `ALIAS` to other configured peers.

```shell
mc [GLOBAL FLAGS] support perf site-replication ALIAS [--duration DURATION] [--airgap]
```

### Parameters {#parameters}

##### `--airgap` {#mc.support.perf.-airgap}

*mc-cmd*

*Optional*

Diagnostic output stays local; SUBNET online services are disabled. Compatibility flags do not enable uploads.

If the deployment is airgapped, but the local device where you are using the [minio client](/reference/minio-mc/#minio-client) has network access, you do not need to use the `--airgap` flag.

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

If not specified, the default value is `32`.

Use `--concurrent <value>` where `<value>` is a number.

##### `--verbose, -v` {#mc.support.perf.-verbose}

*mc-cmd*

*Optional*

Applies to the [`object`](#mc.support.perf.object) command.

Show per-server stats in the output.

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

The default run and each of the five subcommands require an alias. If the alias has the same name as a subcommand, append `/` to run the default suite, for example `mcli support perf client/`. To run only the upload test on that alias, use `mcli support perf client client`.

The [alias](/reference/minio-mc/mc-alias-set/#alias) of the MinIO deployment.

##### `--duration` {#mc.support.perf.-duration}

*mc-cmd*

*Optional*

Applies to `net`, `object`, `client` and `site-replication`. The default is `10s`. Specify a positive duration. The client upload window is limited to 5–30 seconds. Object tests with explicit `--concurrent` require a duration greater than one second.

### Global Flags {#global-flags}

This command supports any of the [global flags](/reference/minio-mc/#minio-mc-global-options).

## Behavior {#behavior}

In [mcli 20261109](/release/mcli-20261109/) (`RELEASE.2026-11-09T00-00-00Z`), `mc support perf` retains fractional site-replication and network speed-test durations instead of truncating sub-second or fractional durations.
