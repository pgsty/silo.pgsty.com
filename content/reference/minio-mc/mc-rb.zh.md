---
title: "mc rb"
url: "/zh/reference/minio-mc/mc-rb/"
weight: 300
upstream_link: https://github.com/minio/docs/blob/35f2bb81280a3573c64947e8bd979e2c7026d2dd/source/reference/minio-mc/mc-rb.rst
upstream_modified: true
---

<a id="mc-rb"></a>

<a id="command-mc.rb"></a>

## 语法 {#id2}

[`mc rb`](#command-mc.rb) 命令用于删除 MinIO *或* 其他兼容 S3 服务上的一个或多个存储桶。

如仅需删除存储桶内容，请改用 [`mc rm`](/zh/reference/minio-mc/mc-rm/#command-mc.rm)。

> [!WARNING]
> **重要**
>
> 删除存储桶会永久删除其配置。使用 `--force` 时，mcli 还会尝试删除桶内数据，包括所有[对象版本](/zh/administration/object-management/object-versioning/#minio-bucket-versioning)。桶配置包括 [生命周期管理](/zh/administration/object-management/object-lifecycle-management/#minio-lifecycle-management) 或 [复制](/zh/administration/bucket-replication/#minio-bucket-replication-serverside)。

在 [mcli 20261206](/zh/release/mcli-20261206/)（Draft Release，[`pgsty/mc#87`](https://github.com/pgsty/mc/pull/87)）中，普通 `mcli rb` 请求 SILO 删除空桶，或请求文件系统删除空目录。后端在实际删除时检查目标是否为空。已有的对象版本、删除标记或并发写入均可能使命令失败并保留数据。已发布的 20261112 客户端会先列举目标内容，并可能在已成功删除本地目录后仍报告 `ENOENT` 并退出 1。

{{< tabs group="example-syntax" >}}
{{< tab label="EXAMPLE" value="example" >}}
以下命令删除 `myminio` MinIO 部署上的 `mydata` 存储桶：

```shell
mc rb --force myminio/mydata
```
{{< /tab >}}
{{< tab label="SYNTAX" value="syntax" >}}
命令语法如下：

```shell
mc [GLOBALFLAGS] rb             \
                 [--force]      \
                 [--dangerous]  \
                 ALIAS [ALIAS...]
```

- 方括号 `[]` 表示可选参数。
- 同一行中的参数彼此相互依赖。
- 使用管道符 `|` 分隔的参数彼此互斥。

请先将示例复制到文本编辑器中并按需修改，再在终端 / shell 中运行命令。
{{< /tab >}}
{{< /tabs >}}

### 参数 {#id3}

##### `ALIAS` {#mc.rb.ALIAS}

*mc-cmd*

*必需* MinIO 或其他兼容 S3 服务的 [alias](/zh/reference/minio-mc/mc-alias-set/#alias)，以及要删除的存储桶完整路径。例如：

```text
mc rb --force myminio/mydata
```

省略桶路径时，目标是部署上的所有存储桶。此操作需要同时指定 [`--force`](#mc.rb.-force) 和 [`--dangerous`](#mc.rb.-dangerous)。例如：

```text
mc rb --force --dangerous myminio
```

删除空的本地目录时，指定它的完整路径。要递归删除目录内容，加上 [`--force`](#mc.rb.-force)。

```text
mc rb ~/data/myolddata
```

你可以指定多个 `ALIAS` 目标，目标可以是 MinIO 或本地文件系统目录。 命令会尝试删除 *所有* 指定目标。例如：

```text
mc rb --force myminio/mydata ~/data/myolddata
```

##### `--force` {#mc.rb.-force}

*mc-cmd*

*可选*。允许命令先删除桶或本地目录中的内容，再删除目标。

##### `--dangerous` {#mc.rb.-dangerous}

*mc-cmd*

*可选* 指示 [`mc rb`](#command-mc.rb) 在每个指定的 [`ALIAS`](#mc.rb.ALIAS)（例如 `myminio/`）上执行站点范围的全部存储桶删除。

> [!CAUTION]
> **警告**
>
> 执行 [`mc rb --dangerous`](#mc.rb.-dangerous) 不可逆。 在执行前请尽可能审慎核对，确保命令仅作用于预期的 `ALIAS` 目标。

### 全局标志 {#id4}

此命令支持 [全局标志](/zh/reference/minio-mc/#minio-mc-global-options) 中的任意选项。

## 示例 {#id5}

### 删除存储桶 {#id6}

```shell
mc rb --force ALIAS/PATH
```

- 将 [`ALIAS`](#mc.rb.ALIAS) 替换为已配置的兼容 S3 主机的 [`alias`](/zh/reference/minio-mc/mc-alias/#command-mc.alias)。
- 将 [`PATH`](#mc.rb.ALIAS) 替换为要删除的存储桶路径。

## 行为 {#id7}

### S3 兼容性 {#s3}

**`mc`** 命令行工具以兼容 AWS S3 API 为目标构建，并针对 MinIO 和 AWS S3 进行了测试，以验证预期的功能与行为。

对于其他 S3 兼容服务，MinIO 不提供任何保证，因为这些服务的 S3 API 实现未知， 因此不在支持范围内。虽然 **`mc`** 命令 *可能* 仍能按文档说明工作，但此类 用法需要你自行承担风险。
