---
title: "mc ilm tier ls"
url: "/zh/reference/minio-mc/mc-ilm-tier-ls/"
weight: 40
upstream_link: https://github.com/minio/docs/blob/35f2bb81280a3573c64947e8bd979e2c7026d2dd/source/reference/minio-mc/mc-ilm-tier-ls.rst
upstream_modified: true
---

<a id="mc-ilm-tier-ls"></a>
<a id="minio-mc-ilm-tier-ls"></a>

<a id="command-mc.ilm.tier.list"></a>

<a id="command-mc.ilm.tier.ls"></a>

> [!NOTE]
> **变更: RELEASE.2022-12-24T15-21-38Z**
>
> [`mc ilm tier ls`](#command-mc.ilm.tier.ls) replaces `mc admin tier ls`.

## 描述 {#id2}

[`mc ilm tier ls`](#command-mc.ilm.tier.ls) 命令显示某个部署上已配置的远程层级。

[`mc ilm tier list`](#command-mc.ilm.tier.list) 命令与 [`mc ilm tier ls`](#command-mc.ilm.tier.ls) 功能等效。

## 语法 {#id3}

该命令的语法如下：

{{< tabs group="tab1-tab2" >}}
{{< tab label="示例" value="tab1" >}}
以下示例输出 `myminio` 部署上现有远程层级的列表。

```shell
 mc ilm tier ls myminio
```
{{< /tab >}}
{{< tab label="语法" value="tab2" >}}
该命令的语法如下：

```shell
mc ilm tier ls TARGET TIER_NAME
```
{{< /tab >}}
{{< /tabs >}}

### 参数 {#id4}

该命令接受以下参数：

##### `TARGET` {#mc.ilm.tier.ls.TARGET}

*mc-cmd*

*Required*

已配置 MinIO 部署的 [`alias`](/zh/reference/minio-mc/mc-alias/#command-mc.alias)，且目标层级存在于该部署上。

### 全局标志 {#id5}

此命令支持 [全局标志](/zh/reference/minio-mc/#minio-mc-global-options) 中的任意选项。

### S3 兼容性 {#s3}

PGSTY mcli 正式支持 SILO 服务端。对上游 MinIO 和其他 S3 服务[尽最大努力兼容](/zh/reference/minio-mc/#command-mc)。

## 所需权限 {#id6}

有关查看层级所需的权限，请参阅父命令中的 [required permissions](/zh/reference/minio-mc/mc-ilm-tier/#minio-mc-ilm-tier-permissions)。
