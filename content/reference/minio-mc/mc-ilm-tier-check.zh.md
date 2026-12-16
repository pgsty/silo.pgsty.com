---
title: "mc ilm tier check"
url: "/zh/reference/minio-mc/mc-ilm-tier-check/"
weight: 20
upstream_link: https://github.com/minio/docs/blob/35f2bb81280a3573c64947e8bd979e2c7026d2dd/source/reference/minio-mc/mc-ilm-tier-check.rst
upstream_modified: true
---

<a id="mc-ilm-tier-check"></a>
<a id="minio-mc-ilm-tier-check"></a>

<a id="command-mc.ilm.tier.check"></a>

## 描述 {#id2}

**[Server 20261216](/zh/release/silo/20261216/#before-upgrade)。** 如果远端策略只允许访问固定的 `probeobject`，请允许在分层前缀下读、写和删除 `probeobject-*`。S3 和 MinIO 层复用有限数量的名称。暂停版本控制的桶在探测后可能保留 `null` 删除标记。

[`mc ilm tier check`](#command-mc.ilm.tier.check) 命令用于显示某个部署上远程层的配置。

## 语法 {#id3}

该命令具有以下语法：

{{< tabs group="example-syntax" >}}
{{< tab label="EXAMPLE" value="example" >}}
以下示例显示 `myminio` 部署上名为 `WARM-TIER` 的现有远程层配置。

```shell
 mc ilm tier check myminio WARM-TIER
```
{{< /tab >}}
{{< tab label="SYNTAX" value="syntax" >}}
该命令具有以下语法：

```shell
mc ilm tier add TARGET TIER_NAME
```

- 方括号 `[]` 表示可选参数。
- 同一行中的参数彼此相互依赖。
- 使用管道符 `|` 分隔的参数彼此互斥。

请先将示例复制到文本编辑器中并按需修改，再在终端 / shell 中运行命令。
{{< /tab >}}
{{< /tabs >}}

### 参数 {#id4}

该命令接受以下参数：

##### `TARGET` {#mc.ilm.tier.check.TARGET}

*必填*

已配置 MinIO 部署的 [`alias`](/zh/reference/minio-mc/mc-alias/#command-mc.alias)，且目标层存在于该部署上。

##### `TIER_NAME` {#mc.ilm.tier.check.TIER_NAME}

*必填*

要显示的现有远程层名称。

**必须** 使用全大写指定该层，例如 `WARM_TIER`。

### 全局标志 {#id7}

此命令支持 [全局标志](/zh/reference/minio-mc/#minio-mc-global-options) 中的任意选项。

## 示例 {#id8}

### 显示现有层的配置 {#id9}

以下示例显示 `myminio` 部署上 `WARM-TIER` 层的配置。

```shell
mc ilm tier check myminio WARM-TIER
```

### S3 兼容性 {#s3}

PGSTY mcli 正式支持 SILO 服务端。对上游 MinIO 和其他 S3 服务[尽最大努力兼容](/zh/reference/minio-mc/#command-mc)。

## 所需权限 {#id10}

有关查看层所需的权限，请参阅父命令中的 [required permissions](/zh/reference/minio-mc/mc-ilm-tier/#minio-mc-ilm-tier-permissions)。
