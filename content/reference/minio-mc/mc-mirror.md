---
title: "mc mirror"
url: "/reference/minio-mc/mc-mirror/"
weight: 240
upstream_link: https://github.com/minio/docs/blob/35f2bb81280a3573c64947e8bd979e2c7026d2dd/source/reference/minio-mc/mc-mirror.rst
upstream_modified: true
---

> [!NOTE]
> Since mcli 20260916, per-object permission errors are recorded and processing continues, even without `--skip-errors`. A finite job with a recorded transfer failure exits 1. In watch mode, listing and watcher errors retain their retry behavior. Explicit `--summary` JSON reports `status: failure` for failed jobs. Text errors go to stderr.
>
> In [mcli 20261216](/release/mc/20261216/#upgrade), a conflict such as `Overwrite not allowed` can leave the destination unchanged and still return exit code 0. Check the error records and compare the inventories before relying on the copy.
>
> **In [mcli 20261207](/release/mc/20261207/):** Empty source directories mirror to S3 targets (`pgsty/mc#83`); finite `mirror --remove` reconciles against the full diff plan without aborting early on partial removal errors, preserves retained S3 versions cleanly, and fixes Unicode-normalized and local atomic replacement paths (`pgsty/mc#88`); and ordinary local downloads stage writes under a signed `restore-target` lock, reclaim copy-only leftover backups on retry while refusing unsigned shells, and recheck destination identity (`LocalID`) before deleting backups (`pgsty/mc#90`). See [mcli Mirror & Removal Safety](/blog/design/mcli-mirror-and-removal-safety/).


## Checking inventory differences {#inventory-checks}

When `reports` and `reports/2025.csv` coexist, two sites may return different inventories for the CSV. An older client can treat an omitted key as absent. Pause mirrors before switching endpoints, reconcile both complete inventories and confirm any differences before resuming. See [upgrade checks](/compatibility/migration/#stored-parents).

In [mcli 20261216](/release/mc/20261216/#mirror), `--remove` checks the exact S3 source key before deleting a target-only entry from the inventory. If the key exists or its status is inconclusive, mcli retains the destination. Create-only transfers use a destination condition on PUT, COPY or multipart completion. If the destination does not advertise conditional COPY on the HEAD miss, a single copy streams through the client. A cross-site check and deletion cannot be atomic. A key omitted by both listings remains undiscovered.

These checks are absent from mcli 20261207, whose `--dry-run` can omit planned removals. With `--active-active`, upgrade both directions together and check the [replication grants for object and bucket replay](/release/mc/20261216/#active-active).

A one-way S3-to-S3 `--watch --overwrite --remove` can negotiate a new inventory after a source peer disconnects. [Other modes need a separate comparison after a gap](/release/mc/20261216/#watch).

**Overwrite policy.** In a one-way job, `--overwrite` lets the source replace a differing destination. Adding `--preserve` preserves supported attributes and bucket policies. It does not choose the newest copy. Verify destination-only changes and version history before running a job with both options. A filesystem cannot store `reports` as a file and `reports/` as a directory at the same path.

**Preview the whole plan.** With [mcli 20261216](/release/mc/20261216/#upgrade), a whole-site `--remove --dry-run` can include every version and delete marker of a destination-only bucket, followed by removal of the bucket. Check `versionId`, `isDeleteMarker` and `eventType` in JSON output. Omit `--summary` to inspect individual actions. An overwrite conflict can be logged even when the process returns 0.

<a id="mc-mirror"></a>

<a id="command-mc.mirror"></a>

## Syntax {#syntax}

The [`mc mirror`](#command-mc.mirror) command synchronizes content to MinIO deployment, similar to the `rsync` utility. [`mc mirror`](#command-mc.mirror) supports filesystems, MinIO deployments, and other S3-compatible hosts as the synchronization source.

> [!NOTE]
> **Note**
>
> [`mc mirror`](#command-mc.mirror) only synchronizes the current object without any version information or metadata. To synchronize an object’s version history and metadata, consider using [`mc replicate`](/reference/minio-mc/mc-replicate/#command-mc.replicate) for [bucket replication](/administration/bucket-replication/#minio-bucket-replication-serverside) or [`mc admin replicate`](/reference/minio-mc-admin/mc-admin-replicate/#command-mc.admin.replicate) for [site replication](/operations/replication/multi-site-replication/#minio-site-replication-overview).

{{< tabs group="example-syntax" >}}
{{< tab label="EXAMPLE" value="example" >}}
The following command synchronizes content from a local filesystem directory to the `mydata` bucket on the `myminio` MinIO deployment.

```shell
mc mirror --watch ~/mydata myminio/mydata
```

The command “watches” for files added or removed on the local filesystem and synchronizes those operations to MinIO until explicitly terminated.

[`mc mirror --watch`](#mc.mirror.-watch) updates files changed on the local filesystem to MinIO (see [`--overwrite`](#mc.mirror.-overwrite)). `--watch` does not remove other files from MinIO not present on the local filesystem (see [`--remove`](#mc.mirror.-remove)).
{{< /tab >}}
{{< tab label="SYNTAX" value="syntax" >}}
The command has the following syntax:

```shell
mc [GLOBALFLAGS] mirror                            \
                 [--active-active]                 \
                 [--attr "string"]                 \
                 [--checksum "value"]              \
                 [--disable-multipart]             \
                 [--dry-run]                       \
                 [--enc-kms "string"]              \
                 [--enc-s3 "string"]               \
                 [--enc-c "string"]                \
                 [--exclude "string"]              \
                 [--exclude-bucket "string"]       \
                 [--exclude-storageclass "string"] \
                 [--limit-download string]         \
                 [--limit-upload string]           \
                 [--max-workers N]                 \
                 [--md5]                           \
                 [--monitoring-address "string"]   \
                 [--newer-than "string"]           \
                 [--older-than "string"]           \
                 [--overwrite]                     \
                 [--preserve]                      \
                 [--region "string"]               \
                 [--remove]                        \
                 [--retry]                         \
                 [--skip-errors]                   \
                 [--storage-class "string"]        \
                 [--summary]                       \
                 [--watch]                         \
                 SOURCE                            \
                 TARGET
```

- Brackets `[]` indicate optional parameters.
- Parameters sharing a line are mutually dependent.
- Parameters separated using the pipe `|` operator are mutually exclusive.

Copy the example to a text editor and modify as-needed before running the command in the terminal/shell.
{{< /tab >}}
{{< /tabs >}}

### Parameters {#parameters}

##### `SOURCE` {#mc.mirror.SOURCE}

*Required*

The file(s) or object(s) to synchronize to the [`TARGET`](#mc.mirror.TARGET) S3 host.

For objects on S3-compatible hosts, specify the path to the object as `ALIAS/PATH`, where:

- `ALIAS` is the [`alias`](/reference/minio-mc/mc-alias/#command-mc.alias) of a configured S3-compatible host, *and*
- `PATH` is the path to the bucket or object. If specifying a bucket, [`mc mirror`](#command-mc.mirror) synchronizes all objects in the bucket.

```shell
mc mirror [FLAGS] play/mybucket/ myminio/mybucket
```

For files on a filesystem, specify the full filesystem path to the file or directory :

```shell
mc mirror [FLAGS] ~/data/ myminio/mybucket
```

If specifying a directory, [`mc mirror`](#command-mc.mirror) synchronizes all files in the directory.

In mcli builds containing commit `59e05d3b`, the scan also copies empty local directories. For example, an empty directory named `logs/` becomes a zero-byte S3 key named `logs/` and downloads as a directory. A zero-byte key named `logs` downloads as a regular file. With `--remove`, the scan deletes empty directories that exist only at the destination. In `--watch` mode, the initial scan includes local empty directories. Run another scan to synchronize empty directories created later. [pgsty/mc#83](https://github.com/pgsty/mc/pull/83)

##### `TARGET` {#mc.mirror.TARGET}

*Required*

The full path to bucket to which [`mc mirror`](#command-mc.mirror) synchronizes SOURCE objects. Specify the `TARGET` as `ALIAS/PATH`, where:

- `ALIAS` is the [`alias`](/reference/minio-mc/mc-alias/#command-mc.alias) of a configured S3-compatible host, *and*
- `PATH` is the path to the bucket.

```shell
mc mirror SOURCE play/mybucket
```

[`mc mirror`](#command-mc.mirror) uses the object or file names from the [`SOURCE`](#mc.mirror.SOURCE) when synchronizing to the `TARGET` bucket.

##### `--active-active` {#mc.mirror.-active-active}

*Optional*

Establish active-active mirror activities between two sites. The command must be repeated on each site.

For example:

On site A, to mirror from A to B

```text
mc mirror --active-active siteA siteB
```

On site B, to mirror from B to A

```text
mc mirror --active-active siteB siteA
```

##### `--attr` {#mc.mirror.-attr}

*Optional*

Add custom metadata for mirrored objects. Specify key-value pairs as `KEY=VALUE\;`. For example, `--attr key1=value1\;key2=value2\;key3=value3`. In [`mcli 20261109`](/release/mc/20261109/) ([pgsty/mc#76](https://github.com/pgsty/mc/pull/76)), `mc mirror` ignores empty metadata entries from trailing or repeated `;` separators instead of failing the mirror operation.

##### `--checksum` {#mc.mirror.-checksum}

*Optional*

> [!NOTE]
> **Added: RELEASE.2024-10-02T08-27-28Z**

Add a checksum to an uploaded object.

Valid values are: - `MD5` - `CRC32` - `CRC32C` - `SHA1` - `SHA256`

The flag requires server trailing headers and works with AWS or MinIO targets.

##### `--disable-multipart` {#mc.mirror.-disable-multipart}

*Optional*

Disables multipart upload for the synchronization session.

##### `--dry-run` {#mc.mirror.-dry-run}

*Optional*

Perform a mock mirror operation. Use this operation to test that the [`mc mirror`](#command-mc.mirror) operation will only mirror the desired objects or buckets.

##### `--enc-kms` {#mc.mirror.-enc-kms}

Encrypt or decrypt objects using server-side [SSE-KMS encryption](/administration/server-side-encryption/#minio-sse) with client-managed keys.

The parameter accepts a key-value pair formatted as `KEY=VALUE`

<table>
  <tbody>
    <tr>
      <td><p><code>KEY</code></p></td>
      <td><p>The full path to the object as <code>alias/bucket/path/object.ext</code>.</p><p>You can specify only the top-level path to use a single encryption key for all operations in that path.</p></td>
    </tr>
    <tr>
      <td><p><code>VALUE</code></p></td>
      <td><p>Specify an existing data key on the external KMS.</p><p>See the <a href="/reference/minio-mc-admin/mc-admin-kms-key/#mc.admin.kms.key.create"><code>mc admin kms key create</code></a> reference for creating data keys.</p></td>
    </tr>
  </tbody>
</table>

For example:

```shell
--enc-kms "myminio/mybucket/prefix/object.obj=mybucketencryptionkey"
```

You can specify multiple encryption keys by repeating the parameter.

Specify the path to a prefix to apply encryption to all matching objects at that path:

```shell
--enc-kms "myminio/mybucket/prefix/=mybucketencryptionkey"
```

##### `--enc-s3` {#mc.mirror.-enc-s3}

*Optional*

Encrypt or decrypt objects using server-side [SSE-S3 encryption](/administration/server-side-encryption/#minio-sse) with KMS-managed keys. Specify the full path to the object as `alias/bucket/prefix/object`.

For example:

```shell
--enc-s3 "myminio/mybucket/prefix/object.obj"
```

You can specify the parameter multiple times to denote different object(s) to encrypt:

```shell
--enc-s3 "myminio/mybucket/foo/fooobject.obj" --enc-s3 "myminio/mybucket/bar/barobject.obj"
```

Specify the path to a prefix to apply encryption to all matching objects at that path:

```shell
--enc-s3 "myminio/mybucket/foo"
```

##### `--enc-c` {#mc.mirror.-enc-c}

*Optional*

Encrypt or decrypt objects using server-side [SSE-C encryption](/administration/server-side-encryption/#minio-sse) with client-managed keys.

The parameter accepts a key-value pair formatted as `KEY=VALUE`

<table>
  <tbody>
    <tr>
      <td><p><code>KEY</code></p></td>
      <td><p>The full path to the object as <code>alias/bucket/path/object.ext</code>.</p><p>You can specify only the top-level path to use a single encryption key for all operations in that path.</p></td>
    </tr>
    <tr>
      <td><p><code>VALUE</code></p></td>
      <td><p>Specify either a 32-byte RawBase64-encoded key <em>or</em> a 64-byte hex-encoded key for use with SSE-C encryption.</p><p>Raw Base64 encoding <strong>rejects</strong> <code>=</code>-padded keys.
Omit the padding or use a Base64 encoder that supports RAW formatting.</p></td>
    </tr>
  </tbody>
</table>

- `KEY` - the full path to the object as `alias/bucket/path/object`.
- `VALUE` - the 32-byte RAW Base64-encoded data key to use for encrypting object(s).

For example:

```shell
# RawBase64-Encoded string "mybucket32byteencryptionkeyssec"
--enc-c "myminio/mybucket/prefix/object.obj=bXlidWNrZXQzMmJ5dGVlbmNyeXB0aW9ua2V5c3NlYwo"
```

You can specify multiple encryption keys by repeating the parameter.

Specify the path to a prefix to apply encryption to all matching objects at that path:

```shell
--enc-c "myminio/mybucket/prefix/=bXlidWNrZXQzMmJ5dGVlbmNyeXB0aW9ua2V5c3NlYwo"
```

> [!NOTE]
> **Note**
>
> MinIO strongly recommends against using SSE-C encryption in production workloads. Use SSE-KMS via the `--enc-kms` or SSE-S3 via `--enc-s3` parameters instead.

##### `--exclude` {#mc.mirror.-exclude}

*Optional*

Exclude object(s) in the [`SOURCE`](#mc.mirror.SOURCE) path that match the specified object [name pattern](/reference/minio-mc/#minio-wildcard-matching).

##### `--exclude-bucket` {#mc.mirror.-exclude-bucket}

*Optional*

> [!NOTE]
> **Added: mc**
>
> RELEASE.2024-03-03T00-13-08Z

Exclude bucket(s) in the [`SOURCE`](#mc.mirror.SOURCE) path that match the specified bucket [name pattern](/reference/minio-mc/#minio-wildcard-matching).

##### `--exclude-storageclass` {#mc.mirror.-exclude-storageclass}

*Optional*

Exclude object(s) on the [`SOURCE`](#mc.mirror.SOURCE) that have the specified storage class. You can use this flag multiple times in a command to exclude objects from more than one storage class.

Use this to exclude objects with storage classes that require rehydration or restoration of objects, such as migrating from an AWS S3 bucket where some objects have the `GLACIER` or `DEEP_ARCHIVE` storage classes.

##### `--limit-download` {#mc.mirror.-limit-download}

*Optional*

Limit client-side download rates to no more than a specified rate in KiB/s, MiB/s, or GiB/s. This affects only the download to the local device running the MinIO Client. Valid units include:

- `B` for bytes
- `K` for kilobytes
- `M` for megabytes
- `G` for gigabytes
- `T` for terabytes
- `Ki` for kibibytes
- `Mi` for mibibytes
- `Gi` for gibibytes
- `Ti` for tebibytes

For example, to limit download rates to no more than 1 GiB/s, use the following:

```text
--limit-download 1G
```

If not specified, MinIO uses an unlimited download rate.

##### `--limit-upload` {#mc.mirror.-limit-upload}

*Optional*

Limit client-side upload rates to no more than the specified rate in KiB/s, MiB/s, or GiB/s. This affects only the upload from the local device running the MinIO Client. Valid units include:

- `B` for bytes
- `K` for kilobytes
- `M` for megabytes
- `G` for gigabytes
- `T` for terabytes
- `Ki` for kibibytes
- `Mi` for mibibytes
- `Gi` for gibibytes
- `Ti` for tebibytes

For example, to limit upload rates to no more than 1 GiB/s, use the following:

```text
--limit-upload 1G
```

If not specified, MinIO uses an unlimited upload rate.

##### `--max-workers` {#mc.mirror.-max-workers}

Limit the number of concurrent copies. The default, `0`, lets mcli select a worker count automatically.

##### `--md5` {#mc.mirror.-md5}

*Optional*

Forces all uploads to calculate MD5 checksums.

##### `--monitoring-address` {#mc.mirror.-monitoring-address}

*Optional*

Creates a [Prometheus](https://prometheus.io/) endpoint for monitoring mirroring activity. Specify the local network adapter and port address on which to create the scraping endpoint. Defaults to `localhost:8081`).

##### `--newer-than` {#mc.mirror.-newer-than}

*Optional*

Mirror object(s) newer than the specified number of days. Specify a string in `#d#hh#mm#ss` format For example: `--newer-than 1d2hh3mm4ss`.

##### `--older-than` {#mc.mirror.-older-than}

*Optional*

Mirror object(s) older than the specified time limit. Specify a string in `#d#hh#mm#ss` format. For example: `--older-than 1d2hh3mm4ss`.

Defaults to `0` (all objects).

##### `--overwrite` {#mc.mirror.-overwrite}

*Optional*

Overwrites object(s) on the [`TARGET`](#mc.mirror.TARGET).

For example, consider an active `mc mirror --overwrite` synchronizing content from Source to Destination.

If an object on Source changes, `mc mirror --overwrite` synchronizes and overwrites any matching file on Destination.

Without `--overwrite`, if an object already exists on the Destination, the mirror process fails to synchronize that object. `mc mirror` logs an error and continues to synchronize other objects.

##### `--preserve, a` {#mc.mirror.-preserve}

*Optional*

Preserve file system attributes and bucket policy rules of the [`SOURCE`](#mc.mirror.SOURCE) on the [`TARGET`](#mc.mirror.TARGET).

##### `--region` {#mc.mirror.-region}

*Optional*

Specify the `string` region when creating new bucket(s) on the target.

Defaults to `"us-east-1"`.

##### `--remove` {#mc.mirror.-remove}

*Optional*

Removes object(s) on the Target that do not exist on the Source.

For a one-shot sync of object contents, [mcli 20261207](/release/mc/20261207/) waits for the source and target listings for that pass to finish before applying its removal plan. An incomplete remote listing stops pending removals for that comparison. With `--skip-errors`, an unreadable local subtree keeps its backup while unrelated entries can still be copied or removed. When an exclusion keeps a target-only bucket, the client reads its versioning settings before deleting a current key. If versioning is enabled or suspended, the client refuses a removal that could destroy a null version. In a bucket that has never had versioning enabled, it permanently deletes eligible objects. Keep the bucket’s versioning settings stable during the run. When an entire target-only bucket is eligible for removal, Object Lock can stop the purge after eligible versions have already been removed. Check the exit status and inspect the remaining versions before retrying. [mcli mirror changes](https://github.com/pgsty/mc/pull/88)

For a local destination, `mcli 20261207` stages ordinary local downloads under a signed `restore-target` lock (`pgsty/mc#90`, `3713ca1e`, opening stage markers read-write before acquiring exclusive `flock` on NFS, recording hostname and PID under `v2-nolock` when `flock` is unsupported so interrupted same-host lockless downloads without an `"original"` backup are reclaimed on retry, refusing unsigned shells, and rechecking `LocalID` before deleting backups) and reports a conflict if a nonempty S3 object has a key ending in `/`, keeping the local backup. Replacing a file with a populated directory requires the filesystem to support a rename that refuses to overwrite a concurrent save. On FreeBSD, NetBSD, OpenBSD, Solaris, and filesystems without this operation, the client reports an error and leaves the original file in place.

Publishing a staged regular file prefers a hard link or a rename that fails if the destination exists (`RENAME_NOREPLACE` / `RENAME_EXCL`). When a filesystem supports neither operation (such as macOS exFAT), `mcli 20261207` (`3713ca1e`) falls back to an anchored atomic rename after `Lstat` verification and emits `--json` success receipts only after publication succeeds (when combining `--overwrite --remove` on macOS exFAT, add `--exclude '._*' --exclude '*/._*'` so macOS-managed AppleDouble sidecars are not swept during overwrites). Because an external writer racing inside that narrow `Lstat`-to-rename window could still be overwritten on a volume lacking exclusive rename, prefer a destination with native exclusive rename (such as APFS, ext4, or XFS) when concurrent external writers share the target directory.

Large copy and deletion queues can spill to temporary files. The filename index for a single flat directory and the names retained for watch exclusions still use memory. Size the process for the largest directory and the number of excluded objects.

Check object names when migrating from another S3 service. On SILO Server 20261207, an upload with consecutive slashes inside the key returns `XMinioInvalidObjectName`. An uploaded key that starts with `/` is listed without its leading slash. Sources that use either spelling need a naming decision before migration.

Use the `--remove` flag to have the same list of objects on both Source and Target.

For example, objects A, B, and C exist on Source. Objects C, D, and E exist on Target.

When running `mc mirror --remove`, objects A and B synchronize to Target and objects D and E are removed from Target. Since an object C already exists on both, nothing moves from Source to Target.

After the action, only objects A, B, and C exist on both the Source and the Target.

`mc mirror --remove` does not verify that the contents of object C are the same on both Source and Target, only that an object called *C* exists on both. To ensure objects on the Source and Target match both names *and* content, use [`--overwrite`](#mc.mirror.-overwrite) or [`--watch`](#mc.mirror.-watch).

> [!NOTE]
> **Changed: RELEASE.2023-05-04T18-10-16Z**
>
> `mc mirror --remove` returns an error if the target path is a local filesystem directory that does not exist.
>
> In prior versions, specifying `/path/to/directory` would result in the removal of the `/path/to` folder if `directory` did not exist.

##### `--retry` {#mc.mirror.-retry}

*Optional*

In case of errors during mirror process, retry on each errored object.

##### `--storage-class, sc` {#mc.mirror.-storage-class}

*Optional*

Set the storage class for the new object(s) on the [`TARGET`](#mc.mirror.TARGET).

See the Amazon documentation on [Storage Classes](https://docs.aws.amazon.com/AmazonS3/latest/dev/storage-class-intro.html) for more information on S3 storage classses.

##### `--skip-errors` {#mc.mirror.-skip-errors}

*Optional*

> [!NOTE]
> **Added: mc**
>
> RELEASE.2024-01-28T16-23-14Z

Continue after per-object errors; recorded failures still make a finite mirror exit 1. In mcli 20260916, per-object permission errors already continue without this flag. Listing/watcher errors retain their cancellation/retry path.

##### `--summary` {#mc.mirror.-summary}

*Optional*

Output final statistics, including failed runs. In mcli 20260916 JSON summaries use `status: failure` on failure; without this flag a failed quiet/JSON mirror emits no trailing statistics record.

##### `--watch, w` {#mc.mirror.-watch}

*Optional*

Use `--watch` flag to mirror objects from Source to Target, where the Target may also have additional objects not present on the Source.

- `--watch` continuously synchronizes files from Source to Target until explicitly terminated
- The Target may have files that do not exist on Source
- `--watch` overwrites objects on the Target if a match exists on Source, like the [`--overwrite`](#mc.mirror.-overwrite) flag

Defaults to `0` (all objects).

For example, object A and B exist on the watched Source. Objects A, B, and C exist on the watched Target.

A client writes object D to Source and removes object B.

After the operation, objects A and D exist on the Source. Objects A, C, and D exist on the Target.

In [mcli 20261207](/release/mc/20261207/) (`3713ca1e`), `--watch` propagates deletions of selected source objects while protecting excluded destination objects even when `--remove` is omitted, enforces baseline listing barriers and name-collision checks before applying watch events, serializes rapid local destination overwrites so the latest write wins cleanly, and resolves symlinked watch roots on macOS.

### Global Flags {#global-flags}

This command supports any of the [global flags](/reference/minio-mc/#minio-mc-global-options).

## Examples {#examples}

### Mirror a Local Directory to an S3-Compatible Host {#mirror-a-local-directory-to-an-s3-compatible-host}

Use [`mc mirror`](#command-mc.mirror) to mirror files from a filesystem to an S3 Host:

```text
mc mirror FILEPATH ALIAS/PATH
```

- Replace [`FILEPATH`](#mc.mirror.SOURCE) with the full file path to the directory to mirror.
- Replace [`ALIAS`](#mc.mirror.TARGET) with the [`alias`](/reference/minio-mc/mc-alias/#command-mc.alias) of a configured S3-compatible host.
- Replace [`PATH`](#mc.mirror.TARGET) with the destination bucket.

### Continuously Mirror a Local Directory to an S3-Compatible Host {#continuously-mirror-a-local-directory-to-an-s3-compatible-host}

Use [`mc mirror`](#command-mc.mirror) with [`--watch`](#mc.mirror.-watch) to continuously mirror files from a filesystem to an S3-compatible host where objects added to or deleted from the filesystem are added to or deleted from the host:

```text
mc mirror --watch FILEPATH ALIAS/PATH
```

- Replace [`FILEPATH`](#mc.mirror.SOURCE) with the full file path to the directory to mirror.
- Replace [`ALIAS`](#mc.mirror.TARGET) with the [`alias`](/reference/minio-mc/mc-alias/#command-mc.alias) of a configured S3-compatible host.
- Replace [`PATH`](#mc.mirror.TARGET) with the destination bucket.

### Continuously Mirror S3 Bucket to an S3-Compatible Host {#continuously-mirror-s3-bucket-to-an-s3-compatible-host}

Use [`mc mirror`](#command-mc.mirror) with [`--watch`](#mc.mirror.-watch) to continuously mirror objects in a bucket on one S3-compatible host to another S3-compatible host where objects added to or deleted from the bucket are added to or deleted from the host.

```text
mc mirror --watch SRCALIAS/SRCPATH TGTALIAS/TGTPATH
```

- Replace [`SRCALIAS`](#mc.mirror.SOURCE) with [`alias`](/reference/minio-mc/mc-alias/#command-mc.alias) of a configured S3-compatible host.
- Replace [`SRCPATH`](#mc.mirror.SOURCE) with the bucket to mirror.
- Replace [`TGTALIAS`](#mc.mirror.TARGET) with the [`alias`](/reference/minio-mc/mc-alias/#command-mc.alias) of a configured S3-compatible host.
- Replace [`TGTPATH`](#mc.mirror.TARGET) with the destination bucket.

### Mirror Objects from AWS S3 to MinIO Skipping Objects in GLACIER {#mirror-objects-from-aws-s3-to-minio-skipping-objects-in-glacier}

Use [`mc mirror`](#command-mc.mirror) with [`--exclude-storageclass`](#mc.mirror.-exclude-storageclass) to mirror objects from AWS S3 to MinIO without mirroring objects in GLACIER or DEEP_ARCHIVE storage.

```text
mc mirror --exclude-storageclass GLACIER  \
   --exclude-storageclass DEEP_ARCHIVE SRCALIAS/SRCPATH TGALIAS/TGPATH
```

- Replace [`SRCALIAS`](#mc.mirror.SOURCE) with the [`alias`](/reference/minio-mc/mc-alias/#command-mc.alias) of a configured S3 host.
- Replace [`SRCPATH`](#mc.mirror.SOURCE) with the bucket to mirror.
- Replace [`TGTALIAS`](#mc.mirror.TARGET) with the [`alias`](/reference/minio-mc/mc-alias/#command-mc.alias) of a configured S3 host.
- Replace [`TGTPATH`](#mc.mirror.TARGET) with the destination bucket.

## Behavior {#behavior}

### Mirror Continues on Failed Object {#mirror-continues-on-failed-object}

If an object of the same name exists on the target, MinIO outputs an error for the duplicate object. `mc mirror` continues to mirror other objects from the source to the destination after the error.

### MinIO Trims Empty Prefixes on Object Removal {#minio-trims-empty-prefixes-on-object-removal}

The [`mc mirror --watch`](#mc.mirror.-watch) command continuously synchronizes the source and destination targets for added and deleted objects. This includes automatically removing objects on the destination if they are removed on the source.

For objects updated on the source to also update on the target, use *–overwrite*. To remove objects from the target that are not on the source, use *–remove*.

[`mc mirror --watch`](#mc.mirror.-watch) relies on the [`mc`](/reference/minio-mc/#command-mc) removal API for deleting objects. As part of removing the last object in a bucket prefix, [`mc`](/reference/minio-mc/#command-mc) also recursively removes each empty part of the prefix up to the bucket root. [`mc`](/reference/minio-mc/#command-mc) only applies the recursive removal to prefixes created *implicitly* as part of object write operations - that is, the prefix was not created using an explicit directory creation command such as [`mc mb`](/reference/minio-mc/mc-mb/#command-mc.mb).

For example, consider a bucket `photos` with the following object prefixes:

- `photos/2021/january/myphoto.jpg`
- `photos/2021/february/myotherphoto.jpg`
- `photos/NYE21/NewYears.jpg`

`photos/NYE21` is the *only* prefix explicitly created using [`mc mb`](/reference/minio-mc/mc-mb/#command-mc.mb). All other prefixes were *implicitly* created as part of writing the object located at that prefix.

If an [`mc`](/reference/minio-mc/#command-mc) command removes `myphoto.jpg`, the removal API automatically trims the empty `/january` prefix. If a subsequent [`mc`](/reference/minio-mc/#command-mc) command removes `myotherphoto.jpg`, the removal API automatically trims both the `/february` prefix *and* the now-empty `/2021` prefix. If an [`mc`](/reference/minio-mc/#command-mc) command removes `NewYears.jpg`, the `/NYE21` prefix remains in place since it was *explicitly* created.

If using [`mc mirror --watch`](#mc.mirror.-watch) for operations on a filesystem, [`mc`](/reference/minio-mc/#command-mc) applies this same behavior by recursively trimming empty directory paths up to the root. However, the [`mc`](/reference/minio-mc/#command-mc) remove API cannot distinguish between an explicitly created directory path and an implicitly created one. If [`mc mirror --watch`](#mc.mirror.-watch) deletes the last object at a filesystem path, [`mc`](/reference/minio-mc/#command-mc) recursively deletes all empty directories within that path up to the root as part of the removal operation.

### S3 Compatibility {#s3-compatibility}

SILO is the supported server for PGSTY mcli; compatibility with upstream MinIO and other S3 services is [best effort](/reference/minio-mc/#command-mc).
