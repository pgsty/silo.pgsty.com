---
title: "mc rm"
url: "/reference/minio-mc/mc-rm/"
weight: 340
upstream_link: https://github.com/minio/docs/blob/35f2bb81280a3573c64947e8bd979e2c7026d2dd/source/reference/minio-mc/mc-rm.rst
upstream_modified: true
---

<a id="mc-rm"></a>

<a id="command-mc.rm"></a>

## Syntax {#syntax}

**[mcli 20261216](/release/mc/20261216/#versions)** `--rewind` on an exact S3 key removes the version selected at that time. Verify the ID with `--dry-run`. The literal ID `null` can identify data or a delete marker. An empty version selector and overlapping recursive removal roots are rejected. A nonempty local directory is excluded from a preview and fails explicit removal.

The [`mc rm`](#command-mc.rm) command [removes objects](/administration/object-management/object-delete/#minio-object-delete) from a bucket on a MinIO deployment. To completely remove a bucket, use [`mc rb`](/reference/minio-mc/mc-rb/#command-mc.rb) instead.

You can also use [`mc rm`](#command-mc.rm) against the local filesystem to produce similar results to the `rm` commandline tool.

For more information on how MinIO performs `DELETE` actions on objects, see [Object Deletion](/administration/object-management/object-delete/#minio-object-delete).

> [!WARNING]
> **Important**
>
> [`mc rm`](#command-mc.rm) supports removing multiple objects *or* files in a single command. Consider using the [`--dry-run`](#mc.rm.-dry-run) option to validate that the operation targets only the desired objects/files.

**Recursive deletion error boundaries (mcli 20261207):** Starting with [mcli 20261207](/release/mc/20261207/) ([`pgsty/mc#91`](https://github.com/pgsty/mc/pull/91)), recursive `mcli rm` continues deleting independent objects after per-object WORM/Object Lock or permission rejections (printing each failed key and version ID and exiting non-zero), stops further batches and remaining buckets on request-level or transport failures while draining already-confirmed deletion receipts, and preserves raw S3 key paths verbatim (including `.`, `..`, and repeated slashes) in delete receipts. See [mcli Mirror & Removal Safety](/blog/design/mcli-mirror-and-removal-safety/).

{{< tabs group="example-syntax" >}}
{{< tab label="EXAMPLE" value="example" >}}
The following command removes multiple objects from the `mydata` bucket on the `myminio` MinIO deployment:

```shell
mc rm --recursive myminio/mydata
```
{{< /tab >}}
{{< tab label="SYNTAX" value="syntax" >}}
The command has the following syntax:

```shell
mc [GLOBALFLAGS] rm  \
                 [--bypass]               \
                 [--dangerous]            \
                 [--dry-run]              \
                 [--force]*               \
                 [--incomplete]           \
                 [--newer-than "string"]  \
                 [--non-current]          \
                 [--older-than "string"]  \
                 [--recursive]            \
                 [--rewind "string"]      \
                 [--stdin]                \
                 [--version-id "string"]* \
                 [--versions]             \
                 ALIAS [ALIAS ...]
```

- Brackets `[]` indicate optional parameters.
- Parameters sharing a line are mutually dependent.
- Parameters separated using the pipe `|` operator are mutually exclusive.

Copy the example to a text editor and modify as-needed before running the command in the terminal/shell.

[`mc rm --force`](#mc.rm.-force) is required by multiple parameters. [`mc rm --version-id`](#mc.rm.-version-id) is mutually exclusive with multiple parameters. See the reference documentation for more information.
{{< /tab >}}
{{< /tabs >}}

### Parameters {#parameters}

##### `ALIAS` {#mc.rm.ALIAS}

*Required*

The [alias](/reference/minio-mc/mc-alias-set/#alias) of a MinIO deployment and the full path to the object to remove. For example:

```shell
mc rm play/mybucket/object.txt
```

You can specify multiple objects on the same or different MinIO deployments. For example:

```shell
mc rm play/mybucket/object.txt play/mybucket/otherobject.txt
```

If specifying the path to a bucket or bucket prefix, you **must** also specify the [`--recursive`](#mc.rm.-recursive) and [`--force`](#mc.rm.-force) arguments. For example:

```shell
mc rm --recursive --force play/mybucket/

mc rm --recursive --force play/mybucket/myprefix/
```

Consider first running the command with the [`--dry-run`](#mc.rm.-dry-run) flag to validate the scope of the recursive delete operation.

For removing a file from a local filesystem, specify the full path to that file:

```shell
mc rm ~/data/myoldobject.txt
```

##### `--bypass` {#mc.rm.-bypass}

*Optional*

Allows removing an object held under [GOVERNANCE](/administration/object-management/object-retention/#minio-object-locking-governance) object locking.

##### `--dangerous` {#mc.rm.-dangerous}

*Optional*

Allows running [`mc rm`](#command-mc.rm) when the [`ALIAS`](#mc.rm.ALIAS) specifies the root (all buckets) on the MinIO deployment.

mcli 20261207 checks the original target against the resolved S3 bucket. It validates all command-line targets before deletion and each `--stdin` target as it is read. An empty or ambiguous bucket component is rejected even with both `--force` and `--dangerous`.

When combined with [`--versions`](#mc.rm.-versions), this flag directs [`mc rm`](#command-mc.rm) to permanently remove all objects *and* versions from the `ALIAS` target.

Consider first running the command with the [`--dry-run`](#mc.rm.-dry-run) to validate the scope of the site-wide delete operation.

> [!CAUTION]
> **Warning**
>
> Running [`mc rm --dangerous`](#mc.rm.-dangerous) with the [`--versions`](#mc.rm.-versions) flag is irreversible. Exercise all possible due diligence in ensuring the command applies to only the desired `ALIAS` targets prior to execution.

##### `--dry-run` {#mc.rm.-dry-run}

*Optional*

Outputs the results of a command without actually removing any files. Use this flag to test that your command configuration removes only the objects you wish to remove.

##### `--force` {#mc.rm.-force}

*Optional*

Allows running [`mc rm`](#command-mc.rm) with any of the following arguments:

- [`--recursive`](#mc.rm.-recursive)
- [`--versions`](#mc.rm.-versions)
- [`--stdin`](#mc.rm.-stdin)

##### `--incomplete, I` {#mc.rm.-incomplete}

*Optional*

Remove incomplete uploads for the specified object.

If any [`ALIAS`](#mc.rm.ALIAS) specifies a bucket, you **must** also specify [`--recursive`](#mc.rm.-recursive) and [`--force`](#mc.rm.-force).

##### `--newer-than` {#mc.rm.-newer-than}

*Optional*

Remove object(s) newer than the specified number of days. Specify a string in `#d#hh#mm#ss` format. For example: `--newer-than 1d2hh3mm4ss`

Defaults to `0` (all objects).

##### `--non-current` {#mc.rm.-non-current}

*Optional*

Removes all [non-current](/administration/object-management/object-versioning/#minio-bucket-versioning-delete) object versions from the specified [`ALIAS`](#mc.rm.ALIAS).

This option has no effect on buckets without [versioning](/administration/object-management/object-versioning/#minio-bucket-versioning) enabled.

##### `--older-than` {#mc.rm.-older-than}

*Optional*

Remove object(s) older than the specified time limit. Specify a string in `#d#h#m#s` format. For example: `--older-than 1d2h3m4s`.

Defaults to `0` (all objects).

##### `--recursive, r` {#mc.rm.-recursive}

*Optional*

Recursively remove the contents of each [`ALIAS`](#mc.rm.ALIAS) bucket or bucket prefix.

If specifying [`--recursive`](#mc.rm.-recursive), you **must** also specify [`--force`](#mc.rm.-force).

For buckets with [versioning](/administration/object-management/object-versioning/#minio-bucket-versioning) enabled, this option by default produces a delete marker for each removed object. Include the [`--versions`](#mc.rm.-versions) flag to recursively remove all objects *and* object versions from the bucket.

Consider first running the command with the [`--dry-run`](#mc.rm.-dry-run) flag to validate the scope of the recursive delete operation.

Mutually exclusive with [`mc rm --version-id`](#mc.rm.-version-id)

##### `--rewind` {#mc.rm.-rewind}

*Optional*

Directs [`mc rm`](#command-mc.rm) to operate only on the object version(s) that existed at specified point-in-time.

- To rewind to a specific date in the past, specify the date as an ISO8601-formatted timestamp. For example: `--rewind "2020.03.24T10:00"`.
- To rewind a duration in time, specify the duration as a string in `#d#hh#mm#ss` format. For example: `--rewind "1d2hh3mm4ss"`.

[`--rewind`](#mc.rm.-rewind) requires that the specified [`ALIAS`](#mc.rm.ALIAS) be an S3-compatible service that supports [Bucket Versioning](/administration/object-management/object-versioning/#minio-bucket-versioning). For MinIO deployments, use [`mc version`](/reference/minio-mc/mc-version/#command-mc.version) to enable or disable bucket versioning.

##### `--stdin` {#mc.rm.-stdin}

*Optional*

Read object names or buckets from `STDIN`.

##### `--versions` {#mc.rm.-versions}

*Optional*

Directs [`mc rm`](#command-mc.rm) to operate on all object versions that exist in the bucket.

[`--versions`](#mc.rm.-versions) requires that the specified [`ALIAS`](#mc.rm.ALIAS) be an S3-compatible service that supports [Bucket Versioning](/administration/object-management/object-versioning/#minio-bucket-versioning). For MinIO deployments, use [`mc version`](/reference/minio-mc/mc-version/#command-mc.version) to enable or disable bucket versioning.

Use [`--versions`](#mc.rm.-versions) and [`--rewind`](#mc.rm.-rewind) together to remove all object versions which existed at a specific point in time.

##### `--version-id, vid` {#mc.rm.-version-id}

*Optional*

Directs [`mc rm`](#command-mc.rm) to operate only on the specified object version.

[`--version-id`](#mc.rm.-version-id) requires that the specified [`ALIAS`](#mc.rm.ALIAS) be an S3-compatible service that supports [Bucket Versioning](/administration/object-management/object-versioning/#minio-bucket-versioning). For MinIO deployments, use [`mc version`](/reference/minio-mc/mc-version/#command-mc.version) to enable or disable bucket versioning.

Mutually exclusive with any of the following flags:

- [`--versions`](#mc.rm.-versions)
- [`--rewind`](#mc.rm.-rewind)
- [`--recursive`](#mc.rm.-recursive)

### Global Flags {#global-flags}

This command supports any of the [global flags](/reference/minio-mc/#minio-mc-global-options).

## Examples {#examples}

### Remove a Single Object {#remove-a-single-object}

```shell
mc rm ALIAS/PATH
```

- Replace [`ALIAS`](#mc.rm.ALIAS) with the [`alias`](/reference/minio-mc/mc-alias/#command-mc.alias) of a configured S3-compatible service.
- Replace [`PATH`](#mc.rm.ALIAS) with the path to the object.

### Recursively Remove a Bucket’s Contents {#recursively-remove-a-bucket-s-contents}

Use [`mc rm`](#command-mc.rm) with the [`--recursive`](#mc.rm.-recursive) and [`--force`](#mc.rm.-force) options to recursively remove a bucket’s contents.

```shell
mc rm --recursive --force ALIAS/PATH
```

- Replace [`ALIAS`](#mc.rm.ALIAS) with the [`alias`](/reference/minio-mc/mc-alias/#command-mc.alias) of a configured S3-compatible service.
- Replace [`PATH`](#mc.rm.ALIAS) with the path to the bucket.

This operation does *not* remove the bucket. Use [`mc rb`](/reference/minio-mc/mc-rb/#command-mc.rb) to remove the bucket along with all contents and associated configurations.

### Remove All Incomplete Upload Files for an Object {#remove-all-incomplete-upload-files-for-an-object}

Use [`mc rm`](#command-mc.rm) with the [`--incomplete`](#mc.rm.-incomplete) option to remove incomplete upload files for an object.

```shell
mc rm --incomplete --recursive --force ALIAS/PATH
```

- Replace [`ALIAS`](#mc.rm.ALIAS) with the [`alias`](/reference/minio-mc/mc-alias/#command-mc.alias) of a configured S3-compatible service.
- Replace [`PATH`](#mc.rm.ALIAS) with the path to the object.

### Roll Object Back To Previous Version {#roll-object-back-to-previous-version}

Use [`mc rm`](#command-mc.rm) with [`--versions`](#mc.rm.-versions) and [`--newer-than`](#mc.rm.-newer-than) to remove all object versions newer than the specified duration of time. This effectively “rolls back” the object to its state at that time.

> [!WARNING]
> **Important**
>
> Removing specific versions of an object is a *destructive* action. You cannot restore the deleted object versions.

```shell
mc rm ALIAS/PATH --versions --newer-than DURATION
```

- Replace [`ALIAS`](#mc.rm.ALIAS) with the [`alias`](/reference/minio-mc/mc-alias/#command-mc.alias) of a configured S3-compatible service.
- Replace [`PATH`](#mc.rm.ALIAS) with the path to the object. For example, `/mybucket/myobject`.
- Replace [`DURATION`](#mc.rm.-newer-than) with the number of days in the past from the current host time from which the operation begins removing versions of the object. For example, to remove all versions of the object created in the last 30 days, specify `"30d"`.

## Behavior {#behavior}

### Deleting Bucket Contents {#deleting-bucket-contents}

Using [`mc rm`](#command-mc.rm) to remove all contents in a bucket does not delete the bucket itself. Any configurations associated to the bucket remain in place, such as [`default object lock settings`](/reference/minio-mc/mc-retention-set/#mc.retention.set.-default).

To completely remove a bucket, use [`mc rb`](/reference/minio-mc/mc-rb/#command-mc.rb) instead of [`mc rm`](#command-mc.rm).

### MinIO Trims Empty Prefixes on Object Removal {#minio-trims-empty-prefixes-on-object-removal}

[`mc rm`](#command-mc.rm) relies on the [`mc`](/reference/minio-mc/#command-mc) removal API for deleting objects. As part of removing the last object in a bucket prefix, [`mc`](/reference/minio-mc/#command-mc) also recursively removes each empty part of the prefix up to the bucket root. [`mc`](/reference/minio-mc/#command-mc) only applies the recursive removal to prefixes created *implicitly* as part of object write operations - that is, the prefix was not created using an explicit directory creation command such as [`mc mb`](/reference/minio-mc/mc-mb/#command-mc.mb).

For example, consider a bucket `photos` with the following object prefixes:

- `photos/2021/january/myphoto.jpg`
- `photos/2021/february/myotherphoto.jpg`
- `photos/NYE21/NewYears.jpg`

`photos/NYE21` is the *only* prefix explicitly created using [`mc mb`](/reference/minio-mc/mc-mb/#command-mc.mb). All other prefixes were *implicitly* created as part of writing the object located at that prefix.

If an [`mc`](/reference/minio-mc/#command-mc) command removes `myphoto.jpg`, the removal API automatically trims the empty `/january` prefix. If a subsequent [`mc`](/reference/minio-mc/#command-mc) command removes `myotherphoto.jpg`, the removal API automatically trims both the `/february` prefix *and* the now-empty `/2021` prefix. If an [`mc`](/reference/minio-mc/#command-mc) command removes `NewYears.jpg`, the `/NYE21` prefix remains in place since it was *explicitly* created.

If using [`mc rm`](#command-mc.rm) for operations on a filesystem, [`mc`](/reference/minio-mc/#command-mc) applies this same behavior by recursively trimming empty directory paths up to the root. However, the [`mc`](/reference/minio-mc/#command-mc) remove API cannot distinguish between an explicitly created directory path and an implicitly created one. If [`mc rm`](#command-mc.rm) deletes the last object at a filesystem path, [`mc`](/reference/minio-mc/#command-mc) recursively deletes all empty directories within that path up to the root as part of the removal operation.

### Delete Operations in Versioned Buckets {#delete-operations-in-versioned-buckets}

MinIO supports keeping multiple [versions](/administration/object-management/object-versioning/#minio-bucket-versioning) of an object in a single bucket. [Deleting](/administration/object-management/object-versioning/#minio-bucket-versioning-delete) an object in a versioned bucket results in a special `DeleteMarker` tombstone that marks an object as deleted while retaining all previous versions of that object.

- To remove a specific object version from a bucket, use [`mc rm --version-id`](#mc.rm.-version-id)
- To remove all versions of an object from a bucket, use [`mc rm --versions`](#mc.rm.-versions)
- To remove all non-current versions of an object from a bucket, use [`mc rm --non-current`](#mc.rm.-non-current)

> [!NOTE]
> **Changed: mc**
>
> RELEASE.2023-03-20T17-17-53Z
>
> The output shows the modification time of versioned files. When used with `--dry-run`, this can help confirm that you selected the correct object(s) for removal.

### PGSTY mcli Safety and Exit Status (`mcli 20261109`) {#mcli-safety}

In [`mcli 20261109`](/release/mc/20261109/):

- `--purge` combined with [`--dry-run`](#mc.rm.-dry-run) (`--fake`) stays read-only and previews the requested prefix without sending `?purge=true` `DELETE` requests.
- Namespace removal protection applies to every command-line target and every [`--stdin`](#mc.rm.-stdin) target. Multi-argument invocations validate all command-line targets up front so a preceding bucket or path cannot bypass [`--dangerous`](#mc.rm.-dangerous) on a later site-wide root target, and `--stdin` enforces `--dangerous` on each target before removing it.
- Batch removals retain permission errors (`mcli 20260916+`) and WORM protection errors ([`mcli 20261109`](/release/mc/20261109/)) in the final exit status (returning exit status `1`) while continuing to remove independent, unprotected objects.

### S3 Compatibility {#s3-compatibility}

SILO is the supported server for PGSTY mcli; compatibility with upstream MinIO and other S3 services is [best effort](/reference/minio-mc/#command-mc).
