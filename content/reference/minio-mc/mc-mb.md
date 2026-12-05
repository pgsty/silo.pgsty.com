---
title: "mc mb"
url: "/reference/minio-mc/mc-mb/"
weight: 230
upstream_link: https://github.com/minio/docs/blob/35f2bb81280a3573c64947e8bd979e2c7026d2dd/source/reference/minio-mc/mc-mb.rst
upstream_modified: true
---

<a id="mc-mb"></a>

<a id="command-mc.mb"></a>

## Syntax {#syntax}

The [`mc mb`](#command-mc.mb) command creates a new bucket or directory at the specified path.

You can also use [`mc mb`](#command-mc.mb) against the local filesystem to produce similar results to the `mkdir -p` commandline tool.

{{< tabs group="example-syntax" >}}
{{< tab label="EXAMPLE" value="example" >}}
The following command creates a new bucket `mydata` on the `myminio` MinIO deployment. The command creates the bucket with [object locking enabled](/administration/object-management/object-retention/#minio-object-locking).

```shell
mc mb --with-lock myminio/mydata
```
{{< /tab >}}
{{< tab label="SYNTAX" value="syntax" >}}
The command has the following syntax:

```shell
mc [GLOBALFLAGS] mb                   \
                 [--ignore-existing]  \
                 [--region "string"]  \
                 [--with-lock]        \
                 [--with-versioning]  \
                 ALIAS
```

- Brackets `[]` indicate optional parameters.
- Parameters sharing a line are mutually dependent.
- Parameters separated using the pipe `|` operator are mutually exclusive.

Copy the example to a text editor and modify as-needed before running the command in the terminal/shell.
{{< /tab >}}
{{< /tabs >}}

### Parameters {#parameters}

##### `ALIAS` {#mc.mb.ALIAS}

*mc-cmd*

*Required*

The MinIO or other S3-compatible service on which to create the new bucket.

For creating a bucket on MinIO, specify the [alias](/reference/minio-mc/mc-alias-set/#alias) and the name of the bucket. For example:

```text
mc mb play/mybucket
```

For creating a directory on a local filesystem, specify the full path to that directory. For example:

```text
mc mb ~/mydata/mydir
```

##### `--ignore-existing, p` {#mc.mb.-ignore-existing}

*mc-cmd*

*Optional*

Directs [`mc mb`](#command-mc.mb) to do nothing if the bucket or directory already exists.

On SILO servers that include commit [`0c28e14a8`](https://github.com/pgsty/silo/commit/0c28e14a8) ([PR #375](https://github.com/pgsty/silo/pull/375), after release `20261112`), a retry of `mcli mb --with-lock --ignore-existing` against an existing local bucket checks the stored protection settings.

- `409 BucketAlreadyOwnedByYou` means Object Lock and full-bucket versioning are enabled. `mcli` exits successfully.
- `409 InvalidBucketState` indicates missing or inconsistent protection settings. `mcli` exits with an error. Before using the bucket for backups, [verify its settings](/administration/object-management/object-retention/#verify-bucket-protection).
- `503 SlowDownRead` means the server could not obtain a read quorum for the metadata. Retry after storage recovers.

##### `--region` {#mc.mb.-region}

*mc-cmd*

*Optional*

The region in which to create the specified bucket. Has no effect if the specified [`ALIAS`](#mc.mb.ALIAS) is a filesystem directory.

If not specified, default value is `us-east-1`.

##### `--with-lock, l` {#mc.mb.-with-lock}

*mc-cmd*

*Optional*

Enables [object locking](/administration/object-management/object-retention/#minio-object-locking) on the specified bucket. Object locking requires, and therefore implies, enabling object versioning.

> [!WARNING]
> **Important**
>
> You can *only* enable object locking when creating the bucket. Buckets created without object locking cannot use [Bucket Lifecycle Management](/administration/object-management/object-lifecycle-management/#minio-lifecycle-management) or [Bucket Object Locking](/administration/object-management/object-retention/#minio-object-locking) functionality.

##### `--with-versioning` {#mc.mb.-with-versioning}

*mc-cmd*

*Optional*

Enables [object versioning](/administration/object-management/object-versioning/#minio-bucket-versioning) on the new bucket. With versioning enabled, by default MinIO allows up to the maximum value of an Int64 versions per object, or over 9.2 quintillion. Define [object expiration](/administration/object-management/create-lifecycle-management-expiration-rule/#minio-lifecycle-management-create-expiry-rule) rules to remove versions of objects no longer needed, such as by the number of versions or the date of versions.

Versioning is required for [bucket replication](/administration/bucket-replication/#minio-bucket-replication) or [site replication](/operations/replication/multi-site-replication/#minio-site-replication-overview). Versioning does not imply or require object locking.

### Global Flags {#global-flags}

This command supports any of the [global flags](/reference/minio-mc/#minio-mc-global-options).

## Examples {#examples}

### Create Bucket with Object Locking {#create-bucket-with-object-locking}

Use [`mc mb`](#command-mc.mb) to create a bucket on an S3-compatible host. The [`--with-lock`](#mc.mb.-with-lock) option creates the bucket with locking enabled:

```shell
mc mb --with-lock ALIAS/BUCKET
```

- Replace [`ALIAS`](#mc.mb.ALIAS) with the [`alias`](/reference/minio-mc/mc-alias/#command-mc.alias) of the S3-compatible host.
- Replace [`BUCKET`](#mc.mb.ALIAS) with the bucket to create.

### Create a New Bucket in a Specific Region {#create-a-new-bucket-in-a-specific-region}

Use [`mc mb`](#command-mc.mb) to create a bucket on an S3-compatible host. The [`--region`](#mc.mb.-region) option creates the bucket in a desired region.

```shell
mc mb --region --region=us-west-2 myminio/mynewbucket
```

The above command creates a new bucket, `mynewbucket` on the `myminio` bucket within the `us-west-2` region.

### Create a New Bucket with Versioning Enabled {#create-a-new-bucket-with-versioning-enabled}

```shell
mc mb --with-versioning myminio/myversionedbucket
```

The above command creates a new bucket, `myversionedbucket`, on the `myminio` alias. The new bucket enables [object versioning](/administration/object-management/object-versioning/#minio-bucket-versioning) for all objects in the bucket.

## Behavior {#behavior}

### Bucket Limits Per Deployment {#bucket-limits-per-deployment}

MinIO does not limit the number of buckets you can create on a deployment. However, MinIO recommends no more than 500,000 buckets per deployment as a general guideline.

### Bucket Limits for Non-MinIO S3 Services {#bucket-limits-for-non-minio-s3-services}

Certain S3 services may restrict the number of buckets a given user or account can create. For example, Amazon S3 limits each account to [100 buckets](https://docs.aws.amazon.com/AmazonS3/latest/userguide/BucketRestrictions.html). [`mc mb`](#command-mc.mb) may return an error if the user has reached bucket limits on the target S3 service.

MinIO Object Storage deployments do not place any limits on the number of buckets each user can create.

### Enable Object Locking at Bucket Creation {#enable-object-locking-at-bucket-creation}

MinIO follows [AWS S3 behavior](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock-overview.html#object-lock-bucket-config) where you *must* enable [object locking](/administration/object-management/object-retention/#minio-object-locking) at bucket creation. Buckets created without object locking can *never* enable object retention or locking.

Enabling bucket locking does *not* set any object locking or retention settings. Consider enabling bucket locking as standard practice.

### S3 Compatibility {#s3-compatibility}

SILO is the supported server for PGSTY mcli; compatibility with upstream MinIO and other S3 services is [best effort](/reference/minio-mc/#command-mc).
