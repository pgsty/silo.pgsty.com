---
title: "ILM Settings"
url: "/reference/minio-server/settings/ilm/"
weight: 90
upstream_link: https://github.com/minio/docs/blob/35f2bb81280a3573c64947e8bd979e2c7026d2dd/source/reference/minio-server/settings/ilm.rst
upstream_modified: true
---

<a id="ilm-settings"></a>
<a id="minio-server-envvar-ilm"></a>

This page covers settings that control Information Lifecycle Management (ILM) for the MinIO process.

You can establish or modify settings by defining:

- an *environment variable* on the host system prior to starting or restarting the MinIO Server. Refer to your operating system’s documentation for how to define an environment variable.
- a *configuration setting* using [`mc admin config set`](/reference/minio-mc-admin/mc-admin-config/#mc.admin.config.set).

If you define both an environment variable and the similar configuration setting, MinIO uses the environment variable value.

Some settings have only an environment variable or a configuration setting, but not both.

> [!WARNING]
> **Important**
>
> Each configuration setting controls fundamental MinIO behavior and functionality. MinIO **strongly recommends** testing configuration changes in a lower environment, such as DEV or QA, before applying to production.

## Incomplete upload expiry {#upload-expiry}

[Server 20261216](/release/silo/20261216/#multipart) applies [bucket prefix rules](/administration/object-management/create-lifecycle-management-expiration-rule/#abort-incomplete) during the existing upload cleanup sweep. The two global controls belong to the `api` subsystem.

| Environment variable                       | `api` setting                    | Default | Purpose                                   |
| ------------------------------------------ | -------------------------------- | ------- | ----------------------------------------- |
| `MINIO_API_STALE_UPLOADS_EXPIRY`           | `stale_uploads_expiry`           | `24h`   | Fallback age when no upload rule matches. |
| `MINIO_API_STALE_UPLOADS_CLEANUP_INTERVAL` | `stale_uploads_cleanup_interval` | `6h`    | Time between periodic cleanup passes.     |
{.wide .expand}

An applicable prefix rule can keep an upload for longer than the global age. Changing the number of object expiration workers does not change that deadline.

## Expiration Workers {#expiration-workers}

{{< tabs group="environment-variable-configuration-setting" >}}
{{< tab label="Environment Variable" value="environment-variable" >}}
#### `MINIO_ILM_EXPIRATION_WORKERS` {#envvar.MINIO_ILM_EXPIRATION_WORKERS}

*envvar*
{{< /tab >}}
{{< tab label="Configuration Setting" value="configuration-setting" >}}
#### `ilm expiration_workers` {#mc-conf.ilm.expiration_workers}

*mc-conf*
{{< /tab >}}
{{< /tabs >}}

> [!NOTE]
> **Added: MinIO**
>
> Server RELEASE.2024-03-03T17-50-39Z

Set the number of workers to use for [expiring objects](/administration/object-management/object-lifecycle-management/#minio-lifecycle-management-expiration). Valid values are `1` to `500`.

The default value is `100`.
