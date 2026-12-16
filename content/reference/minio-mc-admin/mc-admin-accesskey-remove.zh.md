---
title: "mc admin accesskey rm"
url: "/zh/reference/minio-mc-admin/mc-admin-accesskey-remove/"
weight: 70
upstream_link: https://github.com/minio/docs/blob/35f2bb81280a3573c64947e8bd979e2c7026d2dd/source/reference/minio-mc-admin/mc-admin-accesskey-remove.rst
upstream_modified: true
---

<a id="mc-admin-accesskey-rm"></a>
<a id="minio-mc-admin-accesskey-remove"></a>

<a id="command-mc.admin.accesskey.remove"></a>

<a id="command-mc.admin.accesskey.rm"></a>

## 语法 {#id2}

[`mc admin accesskey rm`](#command-mc.admin.accesskey.rm) 命令用于删除部署中与某个用户关联的访问密钥。

[`mc admin accesskey remove`](#command-mc.admin.accesskey.remove) 命令与 [`mc admin accesskey rm`](#command-mc.admin.accesskey.rm) 的功能等效。

> [!CAUTION]
> **警告**
>
> 删除后，应用程序将无法再使用该访问密钥进行身份验证。

{{< tabs group="tab1-tab2" >}}
{{< tab label="示例" value="tab1" >}}
以下命令会删除指定的访问密钥：

```shell
mc admin accesskey rm myminio myuserserviceaccount
```
{{< /tab >}}
{{< tab label="语法" value="tab2" >}}
命令语法如下：

```shell
mc [GLOBALFLAGS] admin accesskey rm                \
                                 ALIAS             \
                                 ACCESSKEYTOREMOVE
```

- 方括号 `[]` 表示可选参数。
- 同一行中的参数彼此相互依赖。
- 使用管道符 `|` 分隔的参数彼此互斥。

请先将示例复制到文本编辑器中并按需修改，再在终端 / shell 中运行命令。
{{< /tab >}}
{{< /tabs >}}

### 参数 {#id3}

##### `ALIAS` {#mc.admin.accesskey.rm.ALIAS}

*mc-cmd*

*Required*

MinIO 部署的 [`alias`](/zh/reference/minio-mc/mc-alias/#command-mc.alias)。

##### `ACCESSKEYTOREMOVE` {#mc.admin.accesskey.rm.ACCESSKEYTOREMOVE}

*mc-cmd*

*Required*

要删除的访问密钥。

### 全局标志 {#id4}

此命令支持 [全局标志](/zh/reference/minio-mc/#minio-mc-global-options) 中的任意选项。

## 行为 {#id5}

### S3 兼容性 {#s3}

PGSTY mcli 正式支持 SILO 服务端。对上游 MinIO 和其他 S3 服务[尽最大努力兼容](/zh/reference/minio-mc/#command-mc)。
