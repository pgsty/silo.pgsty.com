---
title: "mc ilm export"
url: "/zh/reference/deprecated/mc-ilm-export/"
weight: 30
upstream_link: https://github.com/minio/docs/blob/35f2bb81280a3573c64947e8bd979e2c7026d2dd/source/reference/deprecated/mc-ilm-export.rst
upstream_modified: true
---

<a id="mc-ilm-export"></a>
<a id="minio-mc-ilm-export"></a>

<a id="command-mc.ilm.export"></a>

> [!NOTE]
> **变更: RELEASE.2022-12-24T15-21-38Z**
>
> `mc ilm export` 已被 [`mc ilm rule export`](/zh/reference/minio-mc/mc-ilm-rule-export/#command-mc.ilm.rule.export) 替代。

## 语法 {#id2}

[`mc ilm export`](#command-mc.ilm.export) 命令用于导出 MinIO 存储桶的对象生命周期管理配置。

[`mc ilm export`](#command-mc.ilm.export) 命令默认输出到 `STDOUT`。你可以将内容输出到 `.json` 文件中，以便归档或通过 [`mc ilm import`](/zh/reference/deprecated/mc-ilm-import/#command-mc.ilm.import) 导入使用。

{{< tabs group="tab1-tab2" >}}
{{< tab label="示例" value="tab1" >}}
以下命令将 `myminio` 部署上 `mydata` 存储桶的生命周期管理配置 导出到 `mydata-lifecycle-config.json` 文件：

```shell
mc ilm export myminio/mydata > mydata-lifecycle-config.json
```
{{< /tab >}}
{{< tab label="语法" value="tab2" >}}
该命令的语法如下：

```shell
mc [GLOBALFLAGS] ilm export ALIAS > STDOUT
```

- 方括号 `[]` 表示可选参数。
- 同一行中的参数彼此相互依赖。
- 使用管道符 `|` 分隔的参数彼此互斥。

请先将示例复制到文本编辑器中并按需修改，再在终端 / shell 中运行命令。
{{< /tab >}}
{{< /tabs >}}

### 参数 {#id3}

##### `ALIAS` {#mc.ilm.export.ALIAS}

*mc-cmd*

*必需* MinIO 部署的 [alias](/zh/reference/minio-mc/mc-alias-set/#alias) 和存储桶完整路径，用于导出该 存储桶的对象生命周期管理规则。例如：

```text
mc ilm export myminio/mydata > bucket-lifecycle.json
```

### 全局标志 {#id4}

此命令支持 [全局标志](/zh/reference/minio-mc/#minio-mc-global-options) 中的任意选项。

## 示例 {#id5}

### 导出存储桶生命周期管理配置 {#id6}

{{< tabs group="example-syntax" >}}
{{< tab label="Example" value="example" >}}
以下命令将存储桶生命周期管理配置导出到 `bucket-lifecycle.json` 文件：

```shell
mc ilm export myminio/mybucket > bucket-lifecycle.json
```
{{< /tab >}}
{{< tab label="Syntax" value="syntax" >}}
```shell
mc ilm export ALIAS > file.json
```

- 将 `ALIAS` 替换为 MinIO 部署的 [alias](/zh/reference/minio-mc/mc-alias-set/#alias) 和需要导出 对象生命周期管理规则的存储桶：

  `myminio/mydata`
- 将 `file.json` 替换为用于导出生命周期管理规则的文件名。
{{< /tab >}}
{{< /tabs >}}

## 行为 {#id7}

### S3 兼容性 {#s3}

本页保留历史语法。受支持的命令和兼容范围见[当前 mcli 参考](/zh/reference/minio-mc/)。
