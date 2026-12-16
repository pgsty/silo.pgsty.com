---
title: "mc alias remove"
url: "/zh/reference/minio-mc/mc-alias-remove/"
weight: 20
upstream_link: https://github.com/minio/docs/blob/35f2bb81280a3573c64947e8bd979e2c7026d2dd/source/reference/minio-mc/mc-alias-remove.rst
upstream_modified: true
---

<a id="mc-alias-remove"></a>
<a id="minio-mc-alias-remove"></a>

<a id="command-mc.alias.remove"></a>

## 语法 {#id2}

[`mc alias remove`](#command-mc.alias.remove) 从本地 **`mc`** 配置中移除一个已存在的别名。

{{< tabs group="tab1-tab2" >}}
{{< tab label="示例" value="tab1" >}}
以下命令会从主机上移除 MinIO 部署的 `myminio` [alias](/zh/reference/minio-mc/mc-alias-set/#alias)：

```shell
mc alias remove myminio
```
{{< /tab >}}
{{< tab label="语法" value="tab2" >}}
[`mc alias remove`](#command-mc.alias.remove) 命令的语法如下：

```shell
mc [GLOBALFLAGS] alias remove ALIAS
```

- 方括号 `[]` 表示可选参数。
- 同一行中的参数彼此相互依赖。
- 使用管道符 `|` 分隔的参数彼此互斥。

请先将示例复制到文本编辑器中并按需修改，再在终端 / shell 中运行命令。
{{< /tab >}}
{{< /tabs >}}

### 参数 {#id3}

##### `ALIAS` {#mc.alias.remove.ALIAS}

*mc-cmd*

*必填* 要从本地 **`mc`** 配置中移除的别名。

### 全局参数 {#id4}

此命令支持 [全局标志](/zh/reference/minio-mc/#minio-mc-global-options) 中的任意选项。

## 示例 {#id5}

### 从 `mc` 配置中移除别名 {#mc}

使用 [`mc alias remove`](#command-mc.alias.remove) 从 **`mc`** 配置中移除一个已存在的别名：

{{< tabs group="tab1-tab2" >}}
{{< tab label="示例" value="tab1" >}}
以下命令会移除 `myminio` 别名。

```shell
mc alias remove myminio
```
{{< /tab >}}
{{< tab label="语法" value="tab2" >}}
```shell
mc alias remove ALIAS
```

将 `ALIAS` 替换为要移除的别名名称。
{{< /tab >}}
{{< /tabs >}}

### 行为 {#id6}

### S3 兼容性 {#s3}

PGSTY mcli 正式支持 SILO 服务端。对上游 MinIO 和其他 S3 服务[尽最大努力兼容](/zh/reference/minio-mc/#command-mc)。
