---
title: "mc quota info"
url: "/zh/reference/deprecated/mc-quota-info/"
weight: 20
upstream_link: https://github.com/minio/docs/blob/35f2bb81280a3573c64947e8bd979e2c7026d2dd/source/reference/deprecated/mc-quota-info.rst
upstream_modified: true
---

<a id="mc-quota-info"></a>

<a id="command-mc.quota.info"></a>

> [!NOTE]
> **变更: RELEASE.2022-12-13T00-23-28Z**
>
> `mc quota info` 替代了 `mc admin bucket quota`。

> [!NOTE]
> **变更: RELEASE.2024-07-31T15-58-33Z**
>
> `mc quota info` 已弃用。

## 说明 {#id2}

[`mc quota info`](#command-mc.quota.info) 命令显示存储桶当前配置的配额。

## 示例 {#id3}

### 获取存储桶配额配置 {#id4}

使用 [`mc quota info`](#command-mc.quota.info) 获取存储桶当前的配额配置：

```shell
mc quota info TARGET/BUCKET
```

将 `TARGET` 替换为已配置 MinIO 部署的 [`alias`](/zh/reference/minio-mc/mc-alias/#command-mc.alias)。 将 `BUCKET` 替换为要查询配额的存储桶名称。

## 语法 {#id5}

[`mc quota info`](#command-mc.quota.info) 的语法如下：

```shell
mc quota info TARGET
```

[`mc quota info`](#command-mc.quota.info) 支持以下参数：

#### `TARGET` {#mc.quota.info.TARGET}

*mc-cmd*

*Required*

要为其创建配额的存储桶完整路径。 指定 MinIO 部署的 [`alias`](/zh/reference/minio-mc/mc-alias/#command-mc.alias) 作为路径前缀。 例如：

```shell
mc quota play/mybucket
```

### 全局标志 {#id6}

此命令支持 [全局标志](/zh/reference/minio-mc/#minio-mc-global-options) 中的任意选项。

### S3 兼容性 {#s3}

本页保留历史语法。受支持的命令和兼容范围见[当前 mcli 参考](/zh/reference/minio-mc/)。
