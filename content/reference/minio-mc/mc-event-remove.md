---
title: "mc event rm"
url: "/reference/minio-mc/mc-event-remove/"
weight: 30
upstream_link: https://github.com/minio/docs/blob/35f2bb81280a3573c64947e8bd979e2c7026d2dd/source/reference/minio-mc/mc-event-remove.rst
upstream_modified: true
---

<a id="mc-event-rm"></a>
<a id="minio-mc-event-remove"></a>

<a id="command-mc.event.remove"></a>

<a id="command-mc.event.rm"></a>

## Syntax {#syntax}

Use `mc event rm` (alias `mc event remove`) to remove notifications from one bucket. In [mcli 20261216](/release/mc/20261216/#scripting), choose one of these forms.

```shell
mc [GLOBALFLAGS] event rm ALIAS/BUCKET ARN [--event EVENTS] [--prefix PREFIX] [--suffix SUFFIX]
mc [GLOBALFLAGS] event rm ALIAS/BUCKET --force
```

> [!WARNING]
> `--force` removes **all notifications on the bucket**. It cannot be combined with an ARN, `--event`, `--prefix` or `--suffix`. Review [`mc event ls`](/reference/minio-mc/mc-event-list/#command-mc.event.ls) before making changes. A missing or empty ARN without `--force` is an error.

### Parameters {#parameters}

##### `ALIAS` {#mc.event.rm.ALIAS}

Specify the configured [alias](/reference/minio-mc/mc-alias-set/#alias) and bucket, for example `mysilo/reports`.

##### `ARN` {#mc.event.rm.ARN}

For a specific target, copy its complete notification ARN from `mc event ls ALIAS/BUCKET`. Keep the event and key filters that identify the rule.

##### `--event` {#mc.event.rm.-event}

Use the [event types](/reference/minio-mc/mc-event-add/#mc-event-supported-events) used to create the rule, separated by commas. For example, `get,put` selects the access and creation types. An explicitly empty `--event` value is invalid. A missing match returns an error.

##### `--force` {#mc.event.rm.-force}

Use only with the bucket path, without an ARN or filters. It clears the whole bucket notification configuration. Save a copy of the rules first.

##### `--prefix` {#mc.event.rm.-prefix}

Match the configured object key prefix, for example `reports/`.

##### `--suffix` {#mc.event.rm.-suffix}

Match the configured object key suffix, for example `.csv`.

### Global Flags {#global-flags}

This command supports any of the [global flags](/reference/minio-mc/#minio-mc-global-options).

## Examples {#examples}

### Remove a notification from a bucket {#remove-event-notifications-from-a-bucket}

First list the rules. Substitute the ARN and filters returned by your deployment. The example removes the matching webhook notification and lists the remaining rules.

```shell
mc event ls mysilo/reports
mc event rm mysilo/reports arn:minio:sqs::primary:webhook --event get,put
mc event ls mysilo/reports
```

## Behavior {#behavior}

### S3 Compatibility {#s3-compatibility}

SILO is the supported server for PGSTY mcli; compatibility with upstream MinIO and other S3 services is [best effort](/reference/minio-mc/#command-mc).
