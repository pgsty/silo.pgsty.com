---
title: "mc admin kms key"
url: "/zh/reference/minio-mc-admin/mc-admin-kms-key/"
weight: 90
upstream_link: https://github.com/minio/docs/blob/35f2bb81280a3573c64947e8bd979e2c7026d2dd/source/reference/minio-mc-admin/mc-admin-kms-key.rst
upstream_modified: true
---

<a id="mc-admin-kms-key"></a>

<a id="command-mc.admin.kms.key"></a>

## 描述 {#id2}

[`mcli admin kms key`](#command-mc.admin.kms.key) 通过 SILO 服务端配置的 KMS 创建、列举或检查主密钥。`TARGET` 填写 SILO 服务端的别名。使用 [PGSTY KES](/zh/operations/server-side-encryption/configure-minio-kes/) 时，由 SILO 连接配置的 KES 端点。

> [!NOTE]
> **服务端兼容性**
>
> [`mcli admin`](/zh/reference/minio-mc-admin/#command-mc.admin) 的正式支持对象是 SILO。对未修改的上游 MinIO 尽最大努力兼容。其他 S3 服务未必提供这些管理 API。

## 语法 {#id3}

#### `mc admin kms key create` {#mc.admin.kms.key.create}

请求 SILO 在已配置的 KMS 上创建主密钥。请指定新密钥的名称。后端必须支持创建操作。

该命令语法如下：

```shell
mc admin kms key create TARGET [KEY_NAME]
```

该命令接受以下参数：

#### `TARGET` {#mc.admin.kms.key.create.TARGET}

指定已配置的 SILO 部署的 [`alias`](/zh/reference/minio-mc/mc-alias/#command-mc.alias)。

#### `KEY_NAME` {#mc.admin.kms.key.create.KEY_NAME}

指定新主密钥的名称。

#### `mc admin kms key status` {#mc.admin.kms.key.status}

在 [Server 20261216](/zh/release/silo/20261216/#configuration) 中，KES 端点状态还反映后端存储是否可达、可用。使用下方命令检查选定密钥后，请[分别验证历史加密对象读取和新加密写入](/zh/release/kes/20261216/#upgrade)。

请求服务端对主密钥执行检查。核对生成和解密探测的结果。

该命令语法如下：

```shell
mc admin kms key status TARGET [KEY_NAME]
```

该命令接受以下参数：

#### `TARGET` {#mc.admin.kms.key.status.TARGET}

指定已配置的 SILO 部署的 [`alias`](/zh/reference/minio-mc/mc-alias/#command-mc.alias)。

#### `KEY_NAME` {#mc.admin.kms.key.status.KEY_NAME}

指定 KMS 上主密钥的名称。

省略此参数时，服务端检查 [`TARGET`](#mc.admin.kms.key.status.TARGET) 所指部署上的默认主密钥。

#### `mc admin kms key list` {#mc.admin.kms.key.list}

列出 SILO 返回的、调用者有权查看的 KMS 密钥。结果受授权范围限制，不能直接当作后端存储的完整清单。

该命令语法如下：

```shell
mc admin kms key list TARGET
```

该命令接受以下参数：

#### `TARGET` {#mc.admin.kms.key.list.TARGET}

指定已配置的 SILO 部署的 [`alias`](/zh/reference/minio-mc/mc-alias/#command-mc.alias)。
