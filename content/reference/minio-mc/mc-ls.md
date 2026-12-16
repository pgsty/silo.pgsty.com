---
title: "mc ls"
url: "/reference/minio-mc/mc-ls/"
weight: 220
upstream_link: https://github.com/minio/docs/blob/35f2bb81280a3573c64947e8bd979e2c7026d2dd/source/reference/minio-mc/mc-ls.rst
upstream_modified: true
---

<a id="mc-ls"></a>

<a id="command-mc.ls"></a>

## Syntax {#syntax}

**[mcli 20261216](/release/mc/20261216/#scripting)** Summary counts honor filters and version selection. Use `--storage-class CLASS` to filter by storage class and `--zip` for an archive listing on compatible servers. After a server cutover, restart [full inventories](/release/silo/20261216/#listing) from the first page.

The [`mc ls`](#command-mc.ls) command lists buckets and objects on MinIO or another S3-compatible service.

You can also use [`mc ls`](#command-mc.ls) against the local filesystem to produce similar results as the `ls` command.

{{< tabs group="example-syntax" >}}
{{< tab label="EXAMPLE" value="example" >}}
The following command lists all objects *and* object versions in the `mydata` bucket on the `myminio` MinIO deployment:

```shell
mc ls --recursive --versions myminio/mydata
```

The output resembles the following:

```shell
[2022-11-08 11:30:24 PST]    52MB  STANDARD log-data.csv
[2022-11-09 12:20:18 PST]    120MB WARM videos/event-2022-11-09.mp4
```

- `STANDARD` marks objects stored on the MinIO deployment
- `WARM` marks objects stored on the remote tier with matching name
- `videos/` indicates the prefix for the object
{{< /tab >}}
{{< tab label="SYNTAX" value="syntax" >}}
The command has the following syntax:

```shell
mc [GLOBALFLAGS] ls              \
                 [--incomplete]  \
                 [--recursive]   \
                 [--rewind]      \
                 [--versions]    \
                 [--sort=size]   \
                 [--summarize]   \
                 ALIAS [ALIAS ...]
```

- Brackets `[]` indicate optional parameters.
- Parameters sharing a line are mutually dependent.
- Parameters separated using the pipe `|` operator are mutually exclusive.

Copy the example to a text editor and modify as-needed before running the command in the terminal/shell.
{{< /tab >}}
{{< /tabs >}}

### Parameters {#parameters}

##### `ALIAS` {#mc.ls.ALIAS}

*Required* The object or objects to copy.

For listing objects on MinIO, specify the [alias](/reference/minio-mc/mc-alias-set/#alias) and the full path to that object (e.g. bucket and path to object). For example:

```text
mc ls play/mybucket/object.txt
```

For listing objects on a local filesystem, specify the full path to that object. For example:

```text
mc ls ~/mydata/object.txt
```

If you specify a directory or bucket to [`ALIAS`](#mc.ls.ALIAS), you must also specify [`--recursive`](#mc.ls.-recursive) to recursively list the contents of that directory or bucket. If you omit the `--recursive` argument, [`ls`](#command-mc.ls) only lists objects in the top level of the specified directory or bucket.

##### `incomplete, -I` {#mc.ls.incomplete}

*Optional* Returns any incomplete uploads on the specified [`ALIAS`](#mc.ls.ALIAS) bucket.

##### `--recursive, r` {#mc.ls.-recursive}

*Optional* Recursively lists the contents of each bucket or directory in the [`ALIAS`](#mc.ls.ALIAS).

##### `--rewind` {#mc.ls.-rewind}

*Optional*

Directs [`mc ls`](#command-mc.ls) to operate only on the object version(s) that existed at specified point-in-time.

- To rewind to a specific date in the past, specify the date as an ISO8601-formatted timestamp. For example: `--rewind "2020.03.24T10:00"`.
- To rewind a duration in time, specify the duration as a string in `#d#hh#mm#ss` format. For example: `--rewind "1d2hh3mm4ss"`.

[`--rewind`](#mc.ls.-rewind) requires that the specified [`ALIAS`](#mc.ls.ALIAS) be an S3-compatible service that supports [Bucket Versioning](/administration/object-management/object-versioning/#minio-bucket-versioning). For MinIO deployments, use [`mc version`](/reference/minio-mc/mc-version/#command-mc.version) to enable or disable bucket versioning.

Use [`--rewind`](#mc.ls.-rewind) and [`--versions`](#mc.ls.-versions) together to display on those object versions which existed at a specific point in time.

##### `--versions` {#mc.ls.-versions}

*Optional*

Directs [`mc ls`](#command-mc.ls) to operate on all object versions that exist in the bucket.

[`--versions`](#mc.ls.-versions) requires that the specified [`ALIAS`](#mc.ls.ALIAS) be an S3-compatible service that supports [Bucket Versioning](/administration/object-management/object-versioning/#minio-bucket-versioning). For MinIO deployments, use [`mc version`](/reference/minio-mc/mc-version/#command-mc.version) to enable or disable bucket versioning.

Use [`--versions`](#mc.ls.-versions) and [`--rewind`](#mc.ls.-rewind) together to display on those object versions which existed at a specific point in time.

##### `--sort=size` {#mc.ls.-sort}

*Optional*

This option requires [mcli 20261207](/release/mc/20261207/) or later ([pgsty/mc@ecba86cd](https://github.com/pgsty/mc/commit/ecba86cdc134281684b7a05bfae497969a5dec18)).

SILO `mcli` lists entries in descending order by their reported size in bytes. Equal-sized entries keep their ordinary listing order. With `--versions`, each version is ranked by its own size.

```shell
mcli ls --recursive --sort=size store/backups/
```

The client buffers all matching entries for one target in memory before printing its first object row. Multiple targets are processed in argument order, each with its own sorted list and optional summary. Omit the flag to stream entries as usual.

If a later page fails, the client still prints the entries it received, in size order. Any summary covers only the entries received. The command exits with a nonzero status. With `--json`, an error record can appear before the first sorted entry.

##### `--summarize` {#mc.ls.-summarize}

*Optional* Displays summarized information for the specified `ALIAS` path.

On a versioned bucket, `--rewind --summarize` counts all matching versions of each key toward the object count and total size. By default the listing shows only the newest matching version per key. Add `--versions` to see every version included in the summary.

### Global Flags {#global-flags}

This command supports any of the [global flags](/reference/minio-mc/#minio-mc-global-options).

## Examples {#examples}

### List Bucket Contents {#list-bucket-contents}

Use [`mc ls`](#mc.ls.ALIAS) to list the contents of a bucket:

```shell
mc ls [--recursive] ALIAS/PATH
```

- Replace [`ALIAS`](#mc.ls.ALIAS) with the [`alias`](/reference/minio-mc/mc-alias/#command-mc.alias) of the S3-compatible host.
- Replace [`PATH`](#mc.ls.ALIAS) with the path to the bucket on the S3-compatible host.

  If specifying the path to the S3 root (`ALIAS` only), include the [`--recursive`](#mc.ls.-recursive) option.

### List Object Versions {#list-object-versions}

Use [`mc ls --versions`](#mc.ls.-versions) to list all versions of an object:

```shell
mc ls --versions ALIAS/PATH
```

- Replace [`ALIAS`](#mc.ls.ALIAS) with the [`alias`](/reference/minio-mc/mc-alias/#command-mc.alias) of the S3-compatible host.
- Replace [`PATH`](#mc.ls.ALIAS) with the path to the bucket or object on the S3-compatible host.

> [!NOTE]
> **Requires Versioning**
>
> [`mc ls`](#command-mc.ls) requires [bucket versioning](/administration/object-management/object-versioning/#minio-bucket-versioning) to use this feature. Use [`mc version`](/reference/minio-mc/mc-version/#command-mc.version) to enable versioning on a bucket.

### List Bucket Contents at Point in Time {#list-bucket-contents-at-point-in-time}

Use [`mc ls --versions`](#mc.ls.-versions) to list all versions of an object:

```shell
mc ls --rewind DURATION ALIAS/PATH
```

- Replace [`ALIAS`](#mc.ls.ALIAS) with the [`alias`](/reference/minio-mc/mc-alias/#command-mc.alias) of the S3-compatible host.
- Replace [`PATH`](#mc.ls.ALIAS) with the path to the bucket or object on the S3-compatible host.
- Replace [`DURATION`](#mc.ls.-rewind) with the point-in-time in the past at which the command returns the object. For example, specify `30d` to return the version of the object 30 days prior to the current date.

> [!NOTE]
> **Requires Versioning**
>
> [`mc ls`](#command-mc.ls) requires [bucket versioning](/administration/object-management/object-versioning/#minio-bucket-versioning) to use this feature. Use [`mc version`](/reference/minio-mc/mc-version/#command-mc.version) to enable versioning on a bucket.

## Behavior {#behavior}

### S3 Compatibility {#s3-compatibility}

SILO is the supported server for PGSTY mcli; compatibility with upstream MinIO and other S3 services is [best effort](/reference/minio-mc/#command-mc).
