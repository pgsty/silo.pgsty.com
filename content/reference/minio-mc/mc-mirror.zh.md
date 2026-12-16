---
title: "mc mirror"
url: "/zh/reference/minio-mc/mc-mirror/"
weight: 240
upstream_link: https://github.com/minio/docs/blob/35f2bb81280a3573c64947e8bd979e2c7026d2dd/source/reference/minio-mc/mc-mirror.rst
upstream_modified: true
---

> [!NOTE]
> 自 mcli 20260916 起，逐对象权限错误会记录在案，后续对象继续处理，无需指定 `--skip-errors`。有限任务一旦记录传输失败就以状态码 1 退出。持续监听时，列举和监听错误沿用原有重试行为。失败任务显式指定 `--summary` 时，JSON 的 `status` 为 `failure`。文本错误写入标准错误流。
>
> [mcli 20261216](/zh/release/mc/20261216/#upgrade) 遇到 `Overwrite not allowed` 等冲突时，可能保留原目标并以状态码 0 退出。确认备份完成前，还要查看错误记录并核对两端清单。
>
> **[mcli 20261207](/zh/release/mc/20261207/) 新增：** 支持将源端空目录镜像至 S3 目标（`pgsty/mc#83`）；有限 `mirror --remove` 改为基于完整差异计划执行清理且不在局部删除失败时提前中断，正确处理受保留期保护的 S3 版本，并修复 Unicode 归一化与本地原子替换路径（`pgsty/mc#88`）；普通本地下载统一在带签名的 `restore-target` 锁下暂存写入，重试时回收仅复制遗留备份并拒绝无签名空壳，且在删除备份前重检目标身份（`LocalID`，`pgsty/mc#90`）。详见 [mcli Mirror 与删除安全设计](/zh/blog/design/mcli-mirror-and-removal-safety/)。

## 列举差异与镜像复核 {#inventory-checks}

当普通对象 `reports` 与 `reports/2025.csv` 共存时，两个站点可能对 CSV 给出不同的列举结果。旧版客户端可能将未列出的键误判为不存在。请在端点切换之前暂停镜像，待两端完整盘点并确认差异后再恢复。[升级检查](/zh/compatibility/migration/#stored-parents)

[mcli 20261216](/zh/release/mc/20261216/#mirror) 执行 `--remove` 时，会在删除清单中仅目标端存在的条目前，按完整键名复查 S3 源。若源键仍在或无法确认状态，保留目标。仅创建新对象的任务在 PUT、COPY 或完成分段上传时检查目标条件。HEAD 查不到目标且服务端未声明支持条件 COPY 时，单次复制改由客户端流式传输。跨站检查和删除无法组成原子操作，两端都漏列的键仍无法发现。

mcli 20261207 缺少这些检查，其 `--dry-run` 也可能漏掉实际删除项。使用 `--active-active` 时应同时升级两个方向的任务，并核对[对象和桶操作回放所需的复制权限](/zh/release/mc/20261216/#active-active)。

单向 S3 到 S3 的 `--watch --overwrite --remove` 可以与源端协商，在对端节点订阅中断后重新盘点。[其他模式仍需在中断后单独对账](/zh/release/mc/20261216/#watch)。

**覆盖策略。** 单向任务使用 `--overwrite` 时，源对象可以替换内容不同的目标对象。加上 `--preserve` 可保留支持的属性和桶策略，但不会自动选择较新的副本。两个选项同时使用前，请核对目标端独有的修改和版本历史。普通文件系统无法在同一路径同时保存文件 `reports` 和目录 `reports/`。

**预览完整计划。** 使用 [mcli 20261216](/zh/release/mc/20261216/#upgrade) 做整站 `--remove --dry-run` 时，预览可能先列出目标端独有桶的所有版本和删除标记，再列出删除桶的动作。核对 JSON 中的 `versionId`、`isDeleteMarker` 和 `eventType`。逐项检查时省略 `--summary`。即使进程返回 0，也要查看是否记录了覆盖冲突。

<a id="mc-mirror"></a>

<a id="command-mc.mirror"></a>

<a id="id2" data-td-print-local></a>

## 语法 {#syntax}

[`mc mirror`](#command-mc.mirror) 命令用于将内容同步到 MinIO 部署，类似于 `rsync` 工具。 [`mc mirror`](#command-mc.mirror) 支持以文件系统、MinIO 部署和其他 S3 兼容主机作为同步源。

> [!NOTE]
> **说明**
>
> [`mc mirror`](#command-mc.mirror) 仅同步当前对象，不包含任何版本信息或元数据。 若要同步对象的版本历史和元数据，可考虑对 [bucket replication](/zh/administration/bucket-replication/#minio-bucket-replication-serverside) 使用 [`mc replicate`](/zh/reference/minio-mc/mc-replicate/#command-mc.replicate)，或对 [site replication](/zh/operations/replication/multi-site-replication/#minio-site-replication-overview) 使用 [`mc admin replicate`](/zh/reference/minio-mc-admin/mc-admin-replicate/#command-mc.admin.replicate)。

{{< tabs group="example-syntax" >}}
{{< tab label="EXAMPLE" value="example" >}}
以下命令将本地文件系统目录中的内容同步到 `myminio` MinIO 部署上的 `mydata` 存储桶。

```shell
mc mirror --watch ~/mydata myminio/mydata
```

该命令会“监视”本地文件系统中新增或删除的文件，并将这些操作同步到 MinIO，直到显式终止。

[`mc mirror --watch`](#mc.mirror.-watch) 会把本地文件系统中发生变更的文件更新到 MinIO（参见 [`--overwrite`](#mc.mirror.-overwrite)）。 `--watch` 不会删除 MinIO 中本地文件系统不存在的其他文件（参见 [`--remove`](#mc.mirror.-remove)）。
{{< /tab >}}
{{< tab label="SYNTAX" value="syntax" >}}
命令语法如下：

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

- 方括号 `[]` 表示可选参数。
- 同一行中的参数彼此相互依赖。
- 使用管道符 `|` 分隔的参数彼此互斥。

请先将示例复制到文本编辑器中并按需修改，再在终端 / shell 中运行命令。
{{< /tab >}}
{{< /tabs >}}

<a id="id3" data-td-print-local></a>

### 参数 {#parameters}

##### `SOURCE` {#mc.mirror.SOURCE}

*必填*

要同步到 [`TARGET`](#mc.mirror.TARGET) S3 主机的文件或对象。

对于 S3 兼容主机上的对象，请将对象路径指定为 `ALIAS/PATH`，其中：

- `ALIAS` 是已配置 S3 兼容主机的 [`alias`](/zh/reference/minio-mc/mc-alias/#command-mc.alias)，*并且*
- `PATH` 是存储桶或对象路径。若指定存储桶，[`mc mirror`](#command-mc.mirror) 会同步该存储桶中的所有对象。

```shell
mc mirror [FLAGS] play/mybucket/ myminio/mybucket
```

对于文件系统中的文件，请指定文件或目录的完整文件系统路径：

```shell
mc mirror [FLAGS] ~/data/ myminio/mybucket
```

若指定的是目录，[`mc mirror`](#command-mc.mirror) 会同步该目录中的所有文件。

包含提交 `59e05d3b` 的 mcli 也会在扫描时同步本地空目录。例如，空目录 `logs/` 上传后是一个名为 `logs/` 的零字节 S3 对象，下载后仍是目录。名为 `logs` 的零字节对象下载后是普通文件。使用 `--remove` 时，扫描会删除仅存在于目标端的空目录。`--watch` 会在初始扫描时同步本地空目录，监听期间新建的空目录需要再次扫描才能同步。[pgsty/mc#83](https://github.com/pgsty/mc/pull/83)

##### `TARGET` {#mc.mirror.TARGET}

*必填*

[`mc mirror`](#command-mc.mirror) 用于同步 SOURCE 对象的目标存储桶完整路径。将 `TARGET` 指定为 `ALIAS/PATH`，其中：

- `ALIAS` 是已配置 S3 兼容主机的 [`alias`](/zh/reference/minio-mc/mc-alias/#command-mc.alias)，*并且*
- `PATH` 是存储桶路径。

```shell
mc mirror SOURCE play/mybucket
```

[`mc mirror`](#command-mc.mirror) 在同步到 `TARGET` 存储桶时，会使用 [`SOURCE`](#mc.mirror.SOURCE) 中对象或文件的名称。

##### `--active-active` {#mc.mirror.-active-active}

*可选*

在两个站点之间建立 active-active 镜像活动。 必须在每个站点上重复执行该命令。

例如：

在站点 A 上，将 A 镜像到 B

```text
mc mirror --active-active siteA siteB
```

在站点 B 上，将 B 镜像到 A

```text
mc mirror --active-active siteB siteA
```

##### `--attr` {#mc.mirror.-attr}

*可选*

为镜像对象添加自定义元数据。将键值对指定为 `KEY=VALUE\;`。例如：`--attr key1=value1\;key2=value2\;key3=value3`。在 [`mcli 20261109`](/zh/release/mc/20261109/)（[pgsty/mc#76](https://github.com/pgsty/mc/pull/76)）中，`mc mirror` 会忽略尾部或连续 `;` 分隔符产生的空元数据项，不会因此导致镜像操作失败。

##### `--checksum` {#mc.mirror.-checksum}

*可选*

> [!NOTE]
> **新增: RELEASE.2024-10-02T08-27-28Z**

为上传对象添加校验和。

有效值为： - `MD5` - `CRC32` - `CRC32C` - `SHA1` - `SHA256`

该标志要求服务端支持 trailing headers，并适用于 AWS 或 MinIO 目标。

##### `--disable-multipart` {#mc.mirror.-disable-multipart}

*可选*

为本次同步会话禁用 multipart 上传。

##### `--dry-run` {#mc.mirror.-dry-run}

*可选*

执行一次模拟镜像操作。 使用该操作可测试 [`mc mirror`](#command-mc.mirror) 是否只会镜像预期的对象或存储桶。

##### `--enc-kms` {#mc.mirror.-enc-kms}

使用客户端管理的密钥，通过服务端 [SSE-KMS 加密](/zh/administration/server-side-encryption/#minio-sse) 对对象进行加密或解密。

该参数接受格式为 `KEY=VALUE` 的键值对。

<table>
  <tbody>
    <tr>
      <td><p><code>KEY</code></p></td>
      <td><p>对象的完整路径，格式为 <code>alias/bucket/path/object.ext</code>。</p><p>你也可以只指定顶层路径，以便对该路径下的所有操作使用同一个加密密钥。</p></td>
    </tr>
    <tr>
      <td><p><code>VALUE</code></p></td>
      <td><p>指定外部 KMS 上已有的数据密钥。</p><p>关于如何创建数据密钥，请参见 <a href="/zh/reference/minio-mc-admin/mc-admin-kms-key/#mc.admin.kms.key.create"><code>mc admin kms key create</code></a> 参考文档。</p></td>
    </tr>
  </tbody>
</table>

例如：

```shell
--enc-kms "myminio/mybucket/prefix/object.obj=mybucketencryptionkey"
```

你可以通过重复该参数来指定多个加密密钥。

也可以指定某个前缀路径，对该路径下所有匹配对象应用加密：

```shell
--enc-kms "myminio/mybucket/prefix/=mybucketencryptionkey"
```

##### `--enc-s3` {#mc.mirror.-enc-s3}

*可选*

使用 KMS 管理的密钥，通过服务端 [SSE-S3 加密](/zh/administration/server-side-encryption/#minio-sse) 对对象进行加密或解密。 指定对象的完整路径，格式为 `alias/bucket/prefix/object`。

例如：

```shell
--enc-s3 "myminio/mybucket/prefix/object.obj"
```

你可以多次指定该参数，以表示不同的待加密对象：

```shell
--enc-s3 "myminio/mybucket/foo/fooobject.obj" --enc-s3 "myminio/mybucket/bar/barobject.obj"
```

也可以指定某个前缀路径，对该路径下所有匹配对象应用加密：

```shell
--enc-s3 "myminio/mybucket/foo"
```

##### `--enc-c` {#mc.mirror.-enc-c}

*可选*

使用客户端管理的密钥，通过服务端 [SSE-C 加密](/zh/administration/server-side-encryption/#minio-sse) 对对象进行加密或解密。

该参数接受格式为 `KEY=VALUE` 的键值对。

<table>
  <tbody>
    <tr>
      <td><p><code>KEY</code></p></td>
      <td><p>对象的完整路径，格式为 <code>alias/bucket/path/object.ext</code>。</p><p>你也可以只指定顶层路径，以便对该路径下的所有操作使用同一个加密密钥。</p></td>
    </tr>
    <tr>
      <td><p><code>VALUE</code></p></td>
      <td><p>指定用于 SSE-C 加密的密钥，可以是 32 字节 RawBase64 编码密钥，
<em>也可以是</em> 64 字节十六进制编码密钥。</p><p>Raw Base64 编码 <strong>不接受</strong> 带 <code>=</code> 填充的密钥。
请去掉填充，或使用支持 RAW 格式的 Base64 编码器。</p></td>
    </tr>
  </tbody>
</table>

- `KEY` - 对象的完整路径，格式为 `alias/bucket/path/object`。
- `VALUE` - 用于加密对象的 32 字节 RAW Base64 编码数据密钥。

例如：

```shell
# RawBase64-Encoded string "mybucket32byteencryptionkeyssec"
--enc-c "myminio/mybucket/prefix/object.obj=bXlidWNrZXQzMmJ5dGVlbmNyeXB0aW9ua2V5c3NlYwo"
```

你可以通过重复该参数来指定多个加密密钥。

也可以指定某个前缀路径，对该路径下所有匹配对象应用加密：

```shell
--enc-c "myminio/mybucket/prefix/=bXlidWNrZXQzMmJ5dGVlbmNyeXB0aW9ua2V5c3NlYwo"
```

> [!NOTE]
> **说明**
>
> MinIO 强烈不建议在生产负载中使用 SSE-C 加密。 请改用 `--enc-kms` 参数启用 SSE-KMS，或使用 `--enc-s3` 参数启用 SSE-S3。

##### `--exclude` {#mc.mirror.-exclude}

*可选*

排除 [`SOURCE`](#mc.mirror.SOURCE) 路径中与指定对象 [name pattern](/zh/reference/minio-mc/#minio-wildcard-matching) 匹配的对象。

##### `--exclude-bucket` {#mc.mirror.-exclude-bucket}

*可选*

> [!NOTE]
> **新增: mc**
>
> RELEASE.2024-03-03T00-13-08Z

排除 [`SOURCE`](#mc.mirror.SOURCE) 路径中与指定存储桶 [name pattern](/zh/reference/minio-mc/#minio-wildcard-matching) 匹配的存储桶。

##### `--exclude-storageclass` {#mc.mirror.-exclude-storageclass}

*可选*

排除 [`SOURCE`](#mc.mirror.SOURCE) 上具有指定存储类的对象。 可在同一命令中多次使用该标志，以排除多个存储类中的对象。

可用于排除需要重新水化或恢复的存储类对象，例如从 AWS S3 存储桶迁移时，某些对象使用 `GLACIER` 或 `DEEP_ARCHIVE` 存储类。

##### `--limit-download` {#mc.mirror.-limit-download}

*可选*

将客户端侧下载速率限制为不超过指定值，单位可以是 KiB/s、MiB/s 或 GiB/s。 这只影响下载到运行 MinIO Client 的本地设备的速度。 有效单位包括：

- `B` 表示字节
- `K` 表示千字节
- `M` 表示兆字节
- `G` 表示吉字节
- `T` 表示太字节
- `Ki` 表示二进制千字节
- `Mi` 表示二进制兆字节
- `Gi` 表示二进制吉字节
- `Ti` 表示二进制太字节

例如，如需将下载速率限制为不超过 1 GiB/s，请使用以下命令：

```text
--limit-download 1G
```

如果未指定，MinIO 将使用不受限制的下载速率。

##### `--limit-upload` {#mc.mirror.-limit-upload}

*可选*

将客户端侧上传速率限制为不超过指定值，单位可以是 KiB/s、MiB/s 或 GiB/s。 这只影响从运行 MinIO Client 的本地设备发起的上传速度。 有效单位包括：

- `B` 表示字节
- `K` 表示千字节
- `M` 表示兆字节
- `G` 表示吉字节
- `T` 表示太字节
- `Ki` 表示二进制千字节
- `Mi` 表示二进制兆字节
- `Gi` 表示二进制吉字节
- `Ti` 表示二进制太字节

例如，如需将上传速率限制为不超过 1 GiB/s，请使用以下命令：

```text
--limit-upload 1G
```

如果未指定，MinIO 将使用不受限制的上传速率。

##### `--max-workers` {#mc.mirror.-max-workers}

限制并发复制的任务数。默认值 `0` 表示由 mcli 自动选择并发数。

##### `--md5` {#mc.mirror.-md5}

*可选*

强制所有上传计算 MD5 校验和。

##### `--monitoring-address` {#mc.mirror.-monitoring-address}

*可选*

创建一个用于监控镜像活动的 [Prometheus](https://prometheus.io/) endpoint。 指定创建抓取 endpoint 的本地网络适配器和端口地址。 默认为 `localhost:8081`)。

##### `--newer-than` {#mc.mirror.-newer-than}

*可选*

仅镜像比指定天数更新的对象。 以 `#d#hh#mm#ss` 格式指定字符串 例如：`--newer-than 1d2hh3mm4ss`。

##### `--older-than` {#mc.mirror.-older-than}

*可选*

仅镜像早于指定时间阈值的对象。 以 `#d#hh#mm#ss` 格式指定字符串。 例如：`--older-than 1d2hh3mm4ss`。

默认为 `0`（所有对象）。

##### `--overwrite` {#mc.mirror.-overwrite}

*可选*

覆盖 [`TARGET`](#mc.mirror.TARGET) 上的对象。

例如，设想一个正在运行的 `mc mirror --overwrite`，将内容从 Source 同步到 Destination。

如果 Source 上的对象发生变更，`mc mirror --overwrite` 会同步并覆盖 Destination 上的同名文件。

如果不使用 `--overwrite`，当对象已存在于 Destination 时，镜像进程将无法同步该对象。 `mc mirror` 会记录错误并继续同步其他对象。

##### `--preserve, a` {#mc.mirror.-preserve}

*可选*

在 [`TARGET`](#mc.mirror.TARGET) 上保留 [`SOURCE`](#mc.mirror.SOURCE) 的文件系统属性和存储桶策略规则。

##### `--region` {#mc.mirror.-region}

*可选*

在目标端创建新存储桶时，指定 `string` 区域。

默认为 `"us-east-1"`。

##### `--remove` {#mc.mirror.-remove}

*可选*

删除 Target 上 Source 中不存在的对象。

单次同步对象内容时，[mcli 20261207](/zh/release/mc/20261207/) 会先完成本轮源端和目标端的列举，再执行删除计划。远端清单不完整时，客户端会停止本次比较中待处理的删除。使用 `--skip-errors` 时，无法读取的本地子目录会保留对应备份，其他条目仍可复制或删除。若排除项使仅存在于目标端的桶得以保留，客户端会在删除当前对象前读取桶的版本控制设置。若桶已启用或已暂停版本控制，客户端会拒绝可能导致 null 版本丢失的删除操作。若桶从未启用版本控制，符合删除条件的对象会被永久删除。请在运行期间保持桶的版本控制设置稳定。若某个桶仅存在于目标端且符合整桶清理条件，对象锁定可能在部分可删除版本已被清理后阻止操作完成。重试前请检查退出码和剩余版本。[mcli mirror 变更](https://github.com/pgsty/mc/pull/88)

下载到本地文件系统时，`mcli 20261207` 会在带签名的 `restore-target` 锁下暂存普通本地下载写入（`pgsty/mc#90`、`3713ca1e`：在 NFS 上先以读写方式打开暂存标记再申请排他 `flock`；底层不支持 `flock` 时通过 `v2-nolock` 记录主机名与 PID，以便重试时回收未接管原文件的同机中断下载；拒绝无签名空壳并在删除备份前重检 `LocalID`）；若一个非空 S3 对象的键以 `/` 结尾，客户端会报告冲突并保留本地备份。用含有条目的目录替换文件时，文件系统必须支持在目标名称已被占用时拒绝重命名，以保护并发保存的文件。在 FreeBSD、NetBSD、OpenBSD、Solaris 及缺少该操作的文件系统上，客户端会报错并将原文件保留在原处。

发布暂存的普通文件时，客户端优先使用硬链接或目标已存在即失败的排他重命名（`RENAME_NOREPLACE` / `RENAME_EXCL`）。在同时缺乏这两种操作的文件系统（例如 macOS 的 exFAT 卷）上，`mcli 20261207`（`3713ca1e`）会在 `Lstat` 核验目标状态后回退至锚定原子重命名，且仅在目标发布成功后才输出 `--json` 成功回执（在 macOS exFAT 上联用 `--overwrite --remove` 时，建议传入 `--exclude '._*' --exclude '*/._*'` 以排除系统自动改写的 AppleDouble 元数据伴生文件）。由于缺少排他重命名的卷在极窄的 `Lstat` 至重命名窗口内仍可能与外部并发写入竞态，若目标目录存在外部并发写入，建议优先选用原生支持排他重命名的卷（如 APFS、ext4 或 XFS）。

大规模镜像的复制和删除队列可溢出到临时文件。单个平铺目录中的文件名索引，以及 `--watch` 为排除规则保留的名称，仍会占用内存。估算内存时应考虑单目录条目数和被排除的对象数。

从其他 S3 服务迁移前，请检查对象名。向 SILO Server 20261207 上传时，键中间若含连续斜杠，会返回 `XMinioInvalidObjectName`。键以 `/` 开头时，上传后列出的名称会少掉开头的斜杠。源端使用这两类名称的对象，需要在迁移前确认目标名称。

使用 `--remove` 标志可使 Source 和 Target 拥有相同的对象列表。

例如，Source 上存在对象 A、B、C。 Target 上存在对象 C、D、E。

运行 `mc mirror --remove` 时，对象 A 和 B 会同步到 Target，对象 D 和 E 会从 Target 删除。 由于对象 C 在两端都已存在，不会有任何内容从 Source 移动到 Target。

操作完成后，Source 和 Target 上都只存在对象 A、B、C。

`mc mirror --remove` 不会校验对象 C 在 Source 和 Target 上的内容是否一致，只检查两端是否都存在名为 *C* 的对象。 若要确保 Source 与 Target 上对象的名称和内容都一致，请使用 [`--overwrite`](#mc.mirror.-overwrite) 或 [`--watch`](#mc.mirror.-watch)。

> [!NOTE]
> **变更: RELEASE.2023-05-04T18-10-16Z**
>
> 如果目标路径是不存在的本地文件系统目录，`mc mirror --remove` 会返回错误。
>
> 在早期版本中，如果 `directory` 不存在，指定 `/path/to/directory` 会导致删除 `/path/to` 文件夹。

##### `--retry` {#mc.mirror.-retry}

*可选*

镜像过程中出现错误时，对每个出错对象执行重试。

##### `--storage-class, sc` {#mc.mirror.-storage-class}

*可选*

为 [`TARGET`](#mc.mirror.TARGET) 上的新对象设置存储类。

有关 S3 存储类的更多信息，请参阅 Amazon 文档：[Storage Classes](https://docs.aws.amazon.com/AmazonS3/latest/dev/storage-class-intro.html)。

##### `--skip-errors` {#mc.mirror.-skip-errors}

*可选*

> [!NOTE]
> **新增: mc**
>
> RELEASE.2024-01-28T16-23-14Z

逐对象出错后继续，已记录的失败仍使有限任务退出码为 1。mcli 20260916 的逐对象权限错误不需要此参数也会继续；列举/监听错误保留取消重试路径。

##### `--summary` {#mc.mirror.-summary}

*可选*

输出结束统计，包括失败任务。mcli 20260916 的失败 JSON 摘要使用 `status: failure`；未指定时，失败的 quiet/JSON mirror 不输出尾部统计记录。

##### `--watch, w` {#mc.mirror.-watch}

*可选*

使用 `--watch` 标志可将对象从 Source 镜像到 Target，且 Target 也可以包含 Source 中不存在的其他对象。

- `--watch` 会持续将文件从 Source 同步到 Target，直到显式终止
- Target 可以包含 Source 中不存在的文件
- 若 Source 中存在同名对象，`--watch` 会覆盖 Target 上的对象，行为类似 [`--overwrite`](#mc.mirror.-overwrite)

默认为 `0`（所有对象）。

例如，被监视的 Source 上存在对象 A 和 B。 被监视的 Target 上存在对象 A、B、C。

某客户端向 Source 写入对象 D，并删除对象 B。

操作后，Source 上存在对象 A 和 D。 Target 上存在对象 A、C、D。

在 [mcli 20261207](/zh/release/mc/20261207/)（`3713ca1e`）中，`--watch` 会传播已选中源对象的删除，同时即使未传入 `--remove` 也会保护被排除的目标端对象，并在处理监听事件前强制完成基线列举屏障与名称冲突检查、串行化针对同一本地目标路径的连续快速改写，以及修复 macOS 符号链接监听根目录解析。

<a id="id8" data-td-print-local></a>

### 全局标志 {#global-flags}

此命令支持 [全局标志](/zh/reference/minio-mc/#minio-mc-global-options) 中的任意选项。

<a id="id9" data-td-print-local></a>

## 示例 {#examples}

<a id="s3" data-td-print-local></a>

### 将本地目录镜像到 S3 兼容主机 {#mirror-a-local-directory-to-an-s3-compatible-host}

使用 [`mc mirror`](#command-mc.mirror) 将文件从文件系统镜像到 S3 主机：

```text
mc mirror FILEPATH ALIAS/PATH
```

- 将 [`FILEPATH`](#mc.mirror.SOURCE) 替换为要镜像目录的完整文件路径。
- 将 [`ALIAS`](#mc.mirror.TARGET) 替换为已配置 S3 兼容主机的 [`alias`](/zh/reference/minio-mc/mc-alias/#command-mc.alias)。
- 将 [`PATH`](#mc.mirror.TARGET) 替换为目标存储桶。

<a id="id10" data-td-print-local></a>

### 持续将本地目录镜像到 S3 兼容主机 {#continuously-mirror-a-local-directory-to-an-s3-compatible-host}

将 [`mc mirror`](#command-mc.mirror) 与 [`--watch`](#mc.mirror.-watch) 一起使用，可持续将文件从文件系统镜像到 S3 兼容主机；文件系统中新增或删除的对象会在主机端同步新增或删除：

```text
mc mirror --watch FILEPATH ALIAS/PATH
```

- 将 [`FILEPATH`](#mc.mirror.SOURCE) 替换为要镜像目录的完整文件路径。
- 将 [`ALIAS`](#mc.mirror.TARGET) 替换为已配置 S3 兼容主机的 [`alias`](/zh/reference/minio-mc/mc-alias/#command-mc.alias)。
- 将 [`PATH`](#mc.mirror.TARGET) 替换为目标存储桶。

<a id="s3-s3" data-td-print-local></a>

### 持续将 S3 存储桶镜像到 S3 兼容主机 {#continuously-mirror-s3-bucket-to-an-s3-compatible-host}

将 [`mc mirror`](#command-mc.mirror) 与 [`--watch`](#mc.mirror.-watch) 一起使用，可持续将一个 S3 兼容主机上某个存储桶中的对象镜像到另一个 S3 兼容主机；存储桶中新增或删除的对象会同步到目标主机。

```text
mc mirror --watch SRCALIAS/SRCPATH TGTALIAS/TGTPATH
```

- 将 [`SRCALIAS`](#mc.mirror.SOURCE) 替换为已配置 S3 兼容主机的 [`alias`](/zh/reference/minio-mc/mc-alias/#command-mc.alias)。
- 将 [`SRCPATH`](#mc.mirror.SOURCE) 替换为要镜像的存储桶。
- 将 [`TGTALIAS`](#mc.mirror.TARGET) 替换为已配置 S3 兼容主机的 [`alias`](/zh/reference/minio-mc/mc-alias/#command-mc.alias)。
- 将 [`TGTPATH`](#mc.mirror.TARGET) 替换为目标存储桶。

<a id="aws-s3-minio-glacier" data-td-print-local></a>

### 将对象从 AWS S3 镜像到 MinIO，并跳过 GLACIER 中的对象 {#mirror-objects-from-aws-s3-to-minio-skipping-objects-in-glacier}

将 [`mc mirror`](#command-mc.mirror) 与 [`--exclude-storageclass`](#mc.mirror.-exclude-storageclass) 一起使用，可将对象从 AWS S3 镜像到 MinIO，同时不镜像 GLACIER 或 DEEP_ARCHIVE 存储中的对象。

```text
mc mirror --exclude-storageclass GLACIER  \
   --exclude-storageclass DEEP_ARCHIVE SRCALIAS/SRCPATH TGALIAS/TGPATH
```

- 将 [`SRCALIAS`](#mc.mirror.SOURCE) 替换为已配置 S3 主机的 [`alias`](/zh/reference/minio-mc/mc-alias/#command-mc.alias)。
- 将 [`SRCPATH`](#mc.mirror.SOURCE) 替换为要镜像的存储桶。
- 将 [`TGTALIAS`](#mc.mirror.TARGET) 替换为已配置 S3 主机的 [`alias`](/zh/reference/minio-mc/mc-alias/#command-mc.alias)。
- 将 [`TGTPATH`](#mc.mirror.TARGET) 替换为目标存储桶。

<a id="id11" data-td-print-local></a>

## 行为 {#behavior}

<a id="id12" data-td-print-local></a>

### 对象失败时镜像继续执行 {#mirror-continues-on-failed-object}

如果目标上存在同名对象，MinIO 会为重复对象输出错误。 发生错误后，`mc mirror` 会继续将其他对象从源端镜像到目标端。

<a id="minio" data-td-print-local></a>

### 对象删除时 MinIO 会裁剪空前缀 {#minio-trims-empty-prefixes-on-object-removal}

[`mc mirror --watch`](#mc.mirror.-watch) 命令会持续同步源端和目标端中新增与删除的对象。 这也包括在源端删除对象时，自动删除目标端对应对象。

如需将源端更新的对象同步更新到目标端，请使用 *–overwrite*。 如需删除目标端中源端不存在的对象，请使用 *–remove*。

[`mc mirror --watch`](#mc.mirror.-watch) 依赖 [`mc`](/zh/reference/minio-mc/#command-mc) 的删除 API 来移除对象。在删除存储桶前缀中的最后一个对象时， [`mc`](/zh/reference/minio-mc/#command-mc) 还会递归删除直到存储桶根为止的每一个空前缀。[`mc`](/zh/reference/minio-mc/#command-mc) 只会对在对象写入 操作过程中 *隐式* 创建的前缀执行这种递归删除，也就是说，该前缀不是通过 [`mc mb`](/zh/reference/minio-mc/mc-mb/#command-mc.mb) 这类显式目录创建命令创建的。

例如，假设存储桶 `photos` 中有以下对象前缀：

- `photos/2021/january/myphoto.jpg`
- `photos/2021/february/myotherphoto.jpg`
- `photos/NYE21/NewYears.jpg`

`photos/NYE21` 是 *唯一* 通过 [`mc mb`](/zh/reference/minio-mc/mc-mb/#command-mc.mb) 显式创建的前缀。其余所有前缀 都是在向该前缀写入对象时 *隐式* 创建的。

如果某个 [`mc`](/zh/reference/minio-mc/#command-mc) 命令删除了 `myphoto.jpg`，删除 API 会自动裁剪空的 `/january` 前缀。如果后续某个 [`mc`](/zh/reference/minio-mc/#command-mc) 命令又删除了 `myotherphoto.jpg`， 删除 API 会自动裁剪 `/february` 前缀，以及此时已经为空的 `/2021` 前缀。 如果某个 [`mc`](/zh/reference/minio-mc/#command-mc) 命令删除了 `NewYears.jpg`，由于 `/NYE21` 是 *显式* 创建的，因此该前缀会保留不变。

如果将 [`mc mirror --watch`](#mc.mirror.-watch) 用于文件系统操作，[`mc`](/zh/reference/minio-mc/#command-mc) 也会采用相同行为，递归裁剪直到 根目录的所有空目录。不过，[`mc`](/zh/reference/minio-mc/#command-mc) 的删除 API 无法区分某个目录路径是显式 创建的，还是隐式创建的。如果 [`mc mirror --watch`](#mc.mirror.-watch) 删除了某个文件系统路径上的最后一个对象， [`mc`](/zh/reference/minio-mc/#command-mc) 会在删除过程中递归删除从该路径向上直到根目录的所有空目录。

### S3 兼容性 {#s3-compatibility}

SILO 是 PGSTY mcli 支持的服务端；与上游 MinIO 及其他 S3 服务的兼容性属于[尽力而为](/zh/reference/minio-mc/#command-mc)。
