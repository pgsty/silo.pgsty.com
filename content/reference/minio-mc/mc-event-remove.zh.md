---
title: "mc event rm"
url: "/zh/reference/minio-mc/mc-event-remove/"
weight: 30
upstream_link: https://github.com/minio/docs/blob/35f2bb81280a3573c64947e8bd979e2c7026d2dd/source/reference/minio-mc/mc-event-remove.rst
upstream_modified: true
---

<a id="mc-event-rm"></a>
<a id="minio-mc-event-remove"></a>

<a id="command-mc.event.remove"></a>

<a id="command-mc.event.rm"></a>

<a id="id2" data-td-print-local></a>

## 语法 {#syntax}

`mc event rm`（也可写作 `mc event remove`）移除指定桶的事件通知。[mcli 20261216](/zh/release/mc/20261216/#scripting) 支持以下两种互斥的用法。

```shell
mc [GLOBALFLAGS] event rm ALIAS/BUCKET ARN [--event EVENTS] [--prefix PREFIX] [--suffix SUFFIX]
mc [GLOBALFLAGS] event rm ALIAS/BUCKET --force
```

> [!WARNING]
> `--force` 会移除**桶上的所有通知**，不能与 ARN、`--event`、`--prefix` 或 `--suffix` 一起使用。变更前请先用 [`mc event ls`](/zh/reference/minio-mc/mc-event-list/#command-mc.event.ls) 核对当前配置。没有 `--force` 时，遗漏 ARN 或传入空 ARN 都会报错。

<a id="id3" data-td-print-local></a>

### 参数 {#parameters}

##### `ALIAS` {#mc.event.rm.ALIAS}

指定已配置的[别名](/zh/reference/minio-mc/mc-alias-set/#alias)和桶名，例如 `mysilo/reports`。

##### `ARN` {#mc.event.rm.ARN}

要移除指定目标的通知，请从 `mc event ls ALIAS/BUCKET` 复制完整的通知 ARN，同时保留用于识别该规则的事件类型和键名过滤条件。

##### `--event` {#mc.event.rm.-event}

使用创建规则时指定的[事件类型](/zh/reference/minio-mc/mc-event-add/#mc-event-supported-events)，多个类型用逗号分隔。例如，`get,put` 对应访问和创建两类事件。显式传入空的 `--event` 值无效。找不到匹配规则时会报错。

##### `--force` {#mc.event.rm.-force}

仅与桶路径一起使用，不附加 ARN 或过滤条件。此操作会清空整个桶的通知配置，请先保存现有规则。

##### `--prefix` {#mc.event.rm.-prefix}

匹配规则中配置的对象键名前缀，例如 `reports/`。

##### `--suffix` {#mc.event.rm.-suffix}

匹配规则中配置的对象键名后缀，例如 `.csv`。

<a id="id4" data-td-print-local></a>

### 全局标志 {#global-flags}

此命令支持 [全局标志](/zh/reference/minio-mc/#minio-mc-global-options) 中的任意选项。

<a id="id5" data-td-print-local></a>

## 示例 {#examples}

<a id="id6" data-td-print-local></a>

### 移除桶中的指定通知 {#remove-event-notifications-from-a-bucket}

先查看规则，再填入实际部署返回的 ARN 和过滤条件。下面的示例移除匹配的 Webhook 通知，并重新列举剩余规则。

```shell
mc event ls mysilo/reports
mc event rm mysilo/reports arn:minio:sqs::primary:webhook --event get,put
mc event ls mysilo/reports
```

<a id="id7" data-td-print-local></a>

## 行为 {#behavior}

<a id="s3" data-td-print-local></a>

### S3 兼容性 {#s3-compatibility}

PGSTY mcli 正式支持 SILO 服务端。对上游 MinIO 和其他 S3 服务[尽最大努力兼容](/zh/reference/minio-mc/#command-mc)。
