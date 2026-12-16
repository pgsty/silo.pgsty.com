---
title: "阈值与限制"
url: "/zh/operations/concepts/thresholds/"
weight: 60
upstream_link: https://github.com/minio/docs/blob/35f2bb81280a3573c64947e8bd979e2c7026d2dd/source/operations/concepts/thresholds.rst
upstream_modified: true
math: true
---

<a id="minio-server-limits"></a>
<a id="id1" data-td-print-local></a>

本页列出了适用于 MinIO 的阈值与限制。

有关相关建议和要求，请参阅 [hardware](/zh/operations/checklists/hardware/#minio-hardware-checklist) 和 [software](/zh/operations/checklists/software/#minio-software-checklists)。

<a id="s3-api" data-td-print-local></a>

## S3 API 限制 {#s3-api-limits}

<table>
  <thead>
    <tr>
      <th><p>项目</p></th>
      <th><p>规格</p></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><p>最大对象大小</p></td>
      <td><p>50 TiB</p></td>
    </tr>
    <tr>
      <td><p>最小对象大小</p></td>
      <td><p>0 B</p></td>
    </tr>
    <tr>
      <td><p>单次 PUT 操作的最大对象大小</p></td>
      <td>非 multipart upload 为 5 TiB<br />multipart upload 为 50 TiB<br /></td>
    </tr>
    <tr>
      <td><p>每次上传的最大分片数</p></td>
      <td><p>10,000</p></td>
    </tr>
    <tr>
      <td><p>分片大小范围</p></td>
      <td><p>5 MiB 到 5 GiB。最后一个分片可为 0 B 到 5 GiB</p></td>
    </tr>
    <tr>
      <td><p>每次 list parts 请求返回的最大分片数</p></td>
      <td><p>10,000</p></td>
    </tr>
    <tr>
      <td><p>每次 list objects 请求返回的最大对象数</p></td>
      <td><p>1,000</p></td>
    </tr>
    <tr>
      <td><p>每次 list multipart uploads 请求返回的最大 multipart upload 数</p></td>
      <td><p>1,000</p></td>
    </tr>
    <tr>
      <td><p>存储桶名称最大长度</p></td>
      <td><p>63</p></td>
    </tr>
    <tr>
      <td><p>对象名称最大长度</p></td>
      <td><p>1024</p></td>
    </tr>
    <tr>
      <td><p>对象名称中每个以 <code>/</code> 分隔段的最大长度</p></td>
      <td><p>255</p></td>
    </tr>
    <tr>
      <td><p>单个唯一对象允许的最大版本数</p></td>
      <td><p>10000（可配置）</p></td>
    </tr>
  </tbody>
</table>

<a id="id3" data-td-print-local></a>

## 纠删码限制 {#erasure-code-limits}

| 项目                                              | 规格                                                                                  |
| ------------------------------------------------- | ------------------------------------------------------------------------------------- |
| 每个集群的最大服务器数                            | 无限制                                                                                |
| 最小服务器数                                      | 1                                                                                     |
| 当服务器数为 1 时，每台服务器的最少驱动器数       | 1（适用于 <abbr title="单机单盘">SNSD</abbr> 部署，此类部署不提供额外可靠性或可用性） |
| 当服务器数为 2 或更多时，每台服务器的最少驱动器数 | 1                                                                                     |
| 每台服务器的最大驱动器数                          | 无限制                                                                                |
| 每个多盘纠删集合的最少磁盘数                      | 2                                                                                     |
| 每个纠删集合的最多磁盘数                          | 16                                                                                    |
| 对象读仲裁                                        | `K=N-M`                                                                               |
| 对象写仲裁                                        | `K>M` 时为 `K`；`K=M` 时为 `K+1`                                                      |
{.wide .expand}

其中，`N` 是单个纠删集合的磁盘数，`M` 是对象的校验分片数，`K` 是数据分片数。上述公式用于保存在本地的普通非空对象；读取还要求分片完好并满足相应的 [元数据仲裁](/zh/operations/concepts/availability-and-resiliency/#minio-availability-resiliency)。降级集合中的新写入可能采用更高的校验值。只有在 `K=M=N/2` 时，读写仲裁才分别为 `N/2` 和 `N/2+1`。单盘 `EC:0` 不提供纠删码冗余；双盘 `EC:1` 读取需要 1 盘，写入需要 2 盘。

<a id="id4" data-td-print-local></a>

## 对象名称限制 {#object-name-limitations}

<a id="id5" data-td-print-local></a>

### 文件系统和操作系统限制 {#filesystem-and-operating-system-restrictions}

MinIO 中的对象名称主要受本地操作系统和文件系统限制。 Windows 和某些其他操作系统会限制包含特定特殊字符的文件系统名称，例如 `^`、`*`、`|`、`\`、`/`、`&`、`"` 或 `;`。

此列表并不完整，也不一定适用于你的操作系统和文件系统组合。

在类 Unix 操作系统上，路径名为 `.`、`..` 或 `/` 的对象会返回 `file access denied` 错误。

请查阅你的操作系统供应商或文件系统文档，以获得适用于当前环境的完整列表。

MinIO 建议生产工作负载使用基于 XFS 文件系统的 Linux 操作系统。

<a id="id6" data-td-print-local></a>

### 冲突对象 {#conflicting-objects}

同一个桶可以分别存有普通对象 `reports` 和 `reports/2025.csv`。这里的 `reports` 不带尾斜杠。仅有目录标记 `reports/` 和 `reports/2025.csv`，或只有 `reports` 与 `reports-old/2025.csv` 时，没有这种冲突。

在 SILO 20261207 和有这一限制的 MinIO 版本中，即使两次 PUT 都成功，GET 和 HEAD 也都能找到对象，LIST 仍可能漏掉子键。先写哪一个都可能触发。旧版在同一个纠删组内递归列举时遇到父对象就可能停止向下查找。即使父对象的当前版本是删除标记，历史元数据也可能造成相同影响。

[SILO 20261216](/zh/release/silo/20261216/#listing) 会列出两个可见对象（[#396](https://github.com/pgsty/silo/pull/396)）。以 `/` 为分隔符列桶根时，`Contents` 包含 `reports`，`CommonPrefixes` 包含 `reports/`。按 `Prefix=reports/` 列举时可以看到子键。后台扫描也会处理以前遗漏的对象。升级前请查看[清单、镜像和过期规则检查](/zh/compatibility/migration/#stored-parents)。

需要同步到文件系统或保留旧版兼容性时，建议将索引对象命名为 `reports/index.json` 或 `reports.json`。普通文件系统无法在同一位置同时保存文件 `reports` 和目录 `reports/`。不要为了让旧版列出子键而删除父对象。
