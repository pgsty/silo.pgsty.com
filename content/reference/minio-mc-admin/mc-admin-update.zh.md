---
title: "mc admin update"
url: "/zh/reference/minio-mc-admin/mc-admin-update/"
weight: 180
upstream_link: https://github.com/minio/docs/blob/35f2bb81280a3573c64947e8bd979e2c7026d2dd/source/reference/minio-mc-admin/mc-admin-update.rst
upstream_modified: true
---

<a id="mc-admin-update"></a>

<a id="command-mc.admin.update"></a>

## 描述 {#id2}

`mcli admin update` 调用兼容的服务端更新 API。**当前 SILO 永久禁用原地自更新。** `MINIO_UPDATE=on`、镜像地址和 `--yes` 均无法启用此功能。请按[服务端升级流程](/zh/operations/deployments/baremetal-upgrade-minio-deployment/)安装已核验的软件包、二进制文件或容器镜像。

客户端为实现该接口的其他服务端保留了命令语法。对未修改的上游 MinIO 尽最大努力兼容。

> [!CAUTION]
> 20260804 及更早的 SILO 版本仍包含上游更新程序。省略镜像地址时，旧版可能从上游下载并替换服务端。请在这些旧部署上设置 `MINIO_UPDATE=off`，通过已核验的 SILO 制品迁移。

## 注意事项 {#id3}

### 协调重启 {#id4}

在所有节点上准备同一版本，安排维护窗口，暂停写入和镜像任务。停止全部旧进程后，统一启动新版本。分布式集群[不支持跨版本逐节点滚动升级](/zh/compatibility/migration/#one-binary)。请求超时后，先核实写入结果，再决定是否重试。

### 权限 {#id5}

通过软件包或手工替换二进制文件需要相应的操作系统权限。SILO 管理权限无法启用服务端已禁用的更新功能。

## 示例 {#id6}

请从[下载与安装](/zh/download/#server)获取可用制品。升级到 20261216 前先完成[升级检查清单](/zh/release/silo/20261216/#upgrade)。下方语法仅供核对旧脚本。

## 语法 {#id7}

[`mc admin update`](#command-mc.admin.update) 语法如下：

```shell
mc admin update ALIAS         \
                [MIRROR_URL]  \
                [--yes]
```

[`mc admin update`](#command-mc.admin.update) 支持以下参数：

#### `ALIAS` {#mc.admin.update.ALIAS}

要更新的 MinIO 部署的 [`alias`](/zh/reference/minio-mc/mc-alias/#command-mc.alias)。

只有启用该更新接口的服务端才会处理面向整个部署的更新请求。当前 SILO 拒绝此操作。

使用 [`mc alias list`](/zh/reference/minio-mc/mc-alias-list/#command-mc.alias.list) 查看已配置的别名及其对应的 MinIO 部署端点。

#### `MIRROR_URL` {#mc.admin.update.MIRROR_URL}

目标服务端用于定位 `minio` 二进制的发布清单 URL。仅仅提供 URL 并不能使制品自动可信；使用这条兼容路径前必须核验完整的更新与签名契约。Silo 运维应优先使用文档化的软件包或手工升级流程。

#### `--yes, -y` {#mc.admin.update.-yes}

*可选*

在实现该更新接口的服务端上跳过客户端确认提示。此选项无法为 SILO 启用更新。

## 行为 {#id8}

### 二进制压缩 {#id9}

原有协议可以压缩二进制文件，在多个节点之间分发。当前 SILO 不会通过这个接口分发更新。
