---
title: "mc ilm import"
url: "/zh/reference/deprecated/mc-ilm-import/"
weight: 40
upstream_link: https://github.com/minio/docs/blob/35f2bb81280a3573c64947e8bd979e2c7026d2dd/source/reference/deprecated/mc-ilm-import.rst
upstream_modified: true
---

<a id="mc-ilm-import"></a>
<a id="minio-mc-ilm-import"></a>

<a id="command-mc.ilm.import"></a>

> [!NOTE]
> **变更: RELEASE.2022-12-24T15-21-38Z**
>
> `mc ilm import` 已被 [`mc ilm rule import`](/zh/reference/minio-mc/mc-ilm-rule-import/#command-mc.ilm.rule.import) 替代。

## 语法 {#id2}

[`mc ilm import`](#command-mc.ilm.import) 命令会导入对象生命周期管理配置，并将其应用到 MinIO 存储桶。

[`mc ilm import`](#command-mc.ilm.import) 命令默认从 `STDIN` 导入。你可以从 `.json` 文件输入内容， 例如由 [`mc ilm export`](/zh/reference/deprecated/mc-ilm-export/#command-mc.ilm.export) 生成的文件。

{{< tabs group="tab1-tab2" >}}
{{< tab label="示例" value="tab1" >}}
以下命令从 `mydata-lifecycle-config.json` 导入生命周期管理配置，并将其 应用到 `myminio` 部署上的 `mydata` 存储桶：

```shell
mc ilm import myminio/mydata < mydata-lifecycle-config.json
```
{{< /tab >}}
{{< tab label="语法" value="tab2" >}}
该命令语法如下：

```shell
mc [GLOBALFLAGS] ilm import ALIAS < STDIN
```

- 方括号 `[]` 表示可选参数。
- 同一行中的参数彼此相互依赖。
- 使用管道符 `|` 分隔的参数彼此互斥。

请先将示例复制到文本编辑器中并按需修改，再在终端 / shell 中运行命令。
{{< /tab >}}
{{< /tabs >}}

### 参数 {#id3}

##### `ALIAS` {#mc.ilm.import.ALIAS}

*mc-cmd*

*必需* 用于导入对象生命周期管理规则的 MinIO 部署 [alias](/zh/reference/minio-mc/mc-alias-set/#alias) 和存储桶完整路径。例如：

```text
mc ilm import myminio/mydata < bucket-lifecycle.json
```

### 全局标志 {#id4}

此命令支持 [全局标志](/zh/reference/minio-mc/#minio-mc-global-options) 中的任意选项。

## 示例 {#id5}

### 导入存储桶生命周期管理配置 {#id6}

{{< tabs group="tab1-tab2" >}}
{{< tab label="示例" value="tab1" >}}
以下命令从 `bucket-lifecycle.json` 文件导入存储桶生命周期管理配置：

```shell
mc ilm import myminio/mybucket < bucket-lifecycle.json
```
{{< /tab >}}
{{< tab label="语法" value="tab2" >}}
```shell
mc ilm import ALIAS < file.json
```

- 将 `ALIAS` 替换为 MinIO 部署的 [alias](/zh/reference/minio-mc/mc-alias-set/#alias) 和要导入对象 生命周期管理规则的存储桶：

  `myminio/mydata`
- 将 `file.json` 替换为要从中导入生命周期管理规则的文件名。
{{< /tab >}}
{{< /tabs >}}

## 行为 {#id7}

### 导入配置会覆盖现有规则 {#id8}

[`mc ilm import`](#command-mc.ilm.import) 会将当前存储桶生命周期管理规则替换为导入的 JSON 配置中定义 的规则。

### S3 兼容性 {#s3}

本页保留历史语法。受支持的命令和兼容范围见[当前 mcli 参考](/zh/reference/minio-mc/)。
