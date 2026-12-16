---
title: "Thresholds and Limits"
url: "/operations/concepts/thresholds/"
weight: 60
upstream_link: https://github.com/minio/docs/blob/35f2bb81280a3573c64947e8bd979e2c7026d2dd/source/operations/concepts/thresholds.rst
upstream_modified: true
math: true
---

<a id="thresholds-and-limits"></a>
<a id="minio-server-limits"></a>

This page reflects limits and thresholds that apply to MinIO.

Refer to the [hardware](/operations/checklists/hardware/#minio-hardware-checklist) and [software](/operations/checklists/software/#minio-software-checklists) for related recommendations and requirements.

## S3 API Limits {#s3-api-limits}

<table>
  <thead>
    <tr>
      <th><p>Item</p></th>
      <th><p>Specification</p></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><p>Maximum object size</p></td>
      <td><p>50 TiB</p></td>
    </tr>
    <tr>
      <td><p>Minimum object size</p></td>
      <td><p>0 B</p></td>
    </tr>
    <tr>
      <td><p>Maximum object size per PUT operation</p></td>
      <td>5 TiB for non-multipart upload<br />50 TiB for multipart upload<br /></td>
    </tr>
    <tr>
      <td><p>Maximum number of parts per upload</p></td>
      <td><p>10,000</p></td>
    </tr>
    <tr>
      <td><p>Part size range</p></td>
      <td><p>5 MiB to 5 GiB. Last part can be 0 B to 5 GiB</p></td>
    </tr>
    <tr>
      <td><p>Maximum number of parts returned per list parts request</p></td>
      <td><p>10,000</p></td>
    </tr>
    <tr>
      <td><p>Maximum number of objects returned per list objects request</p></td>
      <td><p>1,000</p></td>
    </tr>
    <tr>
      <td><p>Maximum number of multipart uploads returned per list multipart uploads request</p></td>
      <td><p>1,000</p></td>
    </tr>
    <tr>
      <td><p>Maximum length for bucket names</p></td>
      <td><p>63</p></td>
    </tr>
    <tr>
      <td><p>Maximum length for object names</p></td>
      <td><p>1024</p></td>
    </tr>
    <tr>
      <td><p>Maximum length for each <code>/</code> separated segment of an object name</p></td>
      <td><p>255</p></td>
    </tr>
    <tr>
      <td><p>Maximum number of object versions for a unique object</p></td>
      <td><p>10000 (Configurable)</p></td>
    </tr>
  </tbody>
</table>

## Erasure Code Limits {#erasure-code-limits}

| Item                                                               | Specification                                                                                                                       |
| ------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------- |
| Maximum number of servers per cluster                              | no limit                                                                                                                            |
| Minimum number of servers                                          | 1                                                                                                                                   |
| Minimum number of drives per server when server count is 1         | 1 (for <abbr title="Single-Node Single-Drive">SNSD</abbr> deployments, which do not provide additional reliability or availability) |
| Minimum number of drives per server when server count is 2 or more | 1                                                                                                                                   |
| Maximum number of drives per server                                | no limit                                                                                                                            |
| Minimum number of drives per multi-drive erasure set               | 2                                                                                                                                   |
| Maximum number of drives per erasure set                           | 16                                                                                                                                  |
| Object read quorum                                                 | `K=N-M`                                                                                                                             |
| Object write quorum                                                | `K` when `K>M`; `K+1` when `K=M`                                                                                                    |
{.wide .expand}

Here `N` is the number of drives in one erasure set, `M` is the object's parity shard count, and `K` is its data shard count. These formulas describe ordinary, non-empty objects stored locally; reads also require intact shards and the applicable [metadata quorum](/operations/concepts/availability-and-resiliency/#minio-availability-resiliency). New writes may use increased parity in a degraded set. The formulas `N/2` and `N/2+1` apply only when `K=M=N/2`. A single-drive `EC:0` deployment has no erasure-code redundancy; a two-drive `EC:1` set requires 1 drive to read and 2 to write.

## Object Name Limitations {#object-name-limitations}

### Filesystem and Operating System Restrictions {#filesystem-and-operating-system-restrictions}

Object Names in MinIO are restricted primarily by the local operating system and filesystem. Windows and some other operating systems restrict file systems with certain special characters, such as `^`, `*`, `|`, `\`, `/`, `&`, `"`, or `;`.

This list is not exhaustive and may not apply to your operating system and filesystem combination.

On Unix-like operating systems, objects with a path name of `.`, `..`, or `/` return an error of `file access denied`.

Consult your operating system vendor or filesystem documentation for a comprehensive list for your situation.

MinIO recommends using a Linux operating system with an XFS based filesystem for production workloads.

### Conflicting Objects {#conflicting-objects}

A bucket can contain both `reports` and `reports/2025.csv`. The first key has no trailing slash. A folder marker `reports/` alongside `reports/2025.csv` does not create this conflict. Neither do `reports` and `reports-old/2025.csv`.

In SILO 20261207 and affected MinIO versions, both PUT requests can succeed in either order. GET and HEAD can still find each object while LIST omits the child. On a recursive walk of the same erasure set, an older server can stop at the stored parent. A delete marker on the parent can leave enough version metadata to trigger the same omission.

[SILO 20261216](/release/silo/20261216/#listing) lists both live objects ([#396](https://github.com/pgsty/silo/pull/396)). A root listing with delimiter `/` returns `reports` in `Contents` and `reports/` in `CommonPrefixes`. Listing with `Prefix=reports/` returns the child. The background scanner also visits previously skipped objects. Review the [inventory, mirror and expiration checks](/compatibility/migration/#stored-parents) before upgrading.

For filesystem backups or compatibility with older endpoints, consider naming the index `reports/index.json` or `reports.json`. A regular filesystem cannot store a file named `reports` and a directory named `reports/` at the same location. Do not delete a parent object to make an older server list its children.
