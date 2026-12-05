---
title: "mc rb"
url: "/reference/minio-mc/mc-rb/"
weight: 300
upstream_link: https://github.com/minio/docs/blob/35f2bb81280a3573c64947e8bd979e2c7026d2dd/source/reference/minio-mc/mc-rb.rst
upstream_modified: true
---

<a id="mc-rb"></a>

<a id="command-mc.rb"></a>

## Syntax {#syntax}

The [`mc rb`](#command-mc.rb) command removes one or more buckets on MinIO *or* another S3-compatible service.

To remove only the contents of a bucket, use [`mc rm`](/reference/minio-mc/mc-rm/#command-mc.rm) instead.

> [!WARNING]
> **Important**
>
> Removing a bucket permanently removes its configuration. With `--force`, mcli also attempts to remove its contents, including [object versions](/administration/object-management/object-versioning/#minio-bucket-versioning). Bucket configuration includes [lifecycle management](/administration/object-management/object-lifecycle-management/#minio-lifecycle-management) or [replication](/administration/bucket-replication/#minio-bucket-replication-serverside).

In [mcli 20261206](/release/mcli-20261206/) (Draft Release, [`pgsty/mc#87`](https://github.com/pgsty/mc/pull/87)), plain `mcli rb` asks SILO to remove an empty bucket, or the filesystem to remove an empty directory. The backend checks emptiness at removal time. Existing versions, delete markers or a concurrent write can cause the command to fail and preserve the data. The published 20261112 client checks a listing before proceeding. A local directory can disappear successfully and the command can still exit 1 with `ENOENT` on that release.

{{< tabs group="example-syntax" >}}
{{< tab label="EXAMPLE" value="example" >}}
The following command removes the `mydata` bucket on the `myminio` MinIO deployment:

```shell
mc rb --force myminio/mydata
```
{{< /tab >}}
{{< tab label="SYNTAX" value="syntax" >}}
The command has the following syntax:

```shell
mc [GLOBALFLAGS] rb             \
                 [--force]      \
                 [--dangerous]  \
                 ALIAS [ALIAS...]
```

- Brackets `[]` indicate optional parameters.
- Parameters sharing a line are mutually dependent.
- Parameters separated using the pipe `|` operator are mutually exclusive.

Copy the example to a text editor and modify as-needed before running the command in the terminal/shell.
{{< /tab >}}
{{< /tabs >}}

### Parameters {#parameters}

##### `ALIAS` {#mc.rb.ALIAS}

*mc-cmd*

*Required* The [alias](/reference/minio-mc/mc-alias-set/#alias) of a MinIO or other S3-compatible service and the full path to the bucket to remove. For example:

```text
mc rb --force myminio/mydata
```

Omitting the bucket path targets every bucket on the deployment. This operation requires both [`--force`](#mc.rb.-force) and [`--dangerous`](#mc.rb.-dangerous). For example:

```text
mc rb --force --dangerous myminio
```

To remove an empty local directory, give its full path. Add [`--force`](#mc.rb.-force) to remove its contents recursively.

```text
mc rb ~/data/myolddata
```

You can specify multiple `ALIAS` targets consisting of either MinIO or local filesystem directories. The command attempts to remove *all* specified targets. For example:

```text
mc rb --force myminio/mydata ~/data/myolddata
```

##### `--force` {#mc.rb.-force}

*mc-cmd*

*Optional*. Authorizes removal of bucket contents or local directory contents before removing the target.

##### `--dangerous` {#mc.rb.-dangerous}

*mc-cmd*

*Optional* Directs [`mc rb`](#command-mc.rb) to perform a site-wide removal of all buckets on each specified [`ALIAS`](#mc.rb.ALIAS) (e.g. `myminio/`).

> [!CAUTION]
> **Warning**
>
> Running [`mc rb --dangerous`](#mc.rb.-dangerous) is irreversible. Exercise all possible due diligence in ensuring the command applies to only the desired `ALIAS` targets prior to execution.

### Global Flags {#global-flags}

This command supports any of the [global flags](/reference/minio-mc/#minio-mc-global-options).

## Example {#example}

### Remove a Bucket {#remove-a-bucket}

```shell
mc rb --force ALIAS/PATH
```

- Replace [`ALIAS`](#mc.rb.ALIAS) with the [`alias`](/reference/minio-mc/mc-alias/#command-mc.alias) of a configured S3-compatible host.
- Replace [`PATH`](#mc.rb.ALIAS) with the path to the bucket to remove.

## Behavior {#behavior}

### S3 Compatibility {#s3-compatibility}

SILO is the supported server for PGSTY mcli; compatibility with upstream MinIO and other S3 services is [best effort](/reference/minio-mc/#command-mc).
