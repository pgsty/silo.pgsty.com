---
title: "mc admin kms key"
url: "/reference/minio-mc-admin/mc-admin-kms-key/"
weight: 90
upstream_link: https://github.com/minio/docs/blob/35f2bb81280a3573c64947e8bd979e2c7026d2dd/source/reference/minio-mc-admin/mc-admin-kms-key.rst
upstream_modified: true
---

<a id="mc-admin-kms-key"></a>

<a id="command-mc.admin.kms.key"></a>

## Description {#description}

Use [`mcli admin kms key`](#command-mc.admin.kms.key) to create, list or check master keys through the SILO server’s configured KMS. Pass a SILO alias in `TARGET`. For [PGSTY KES](/operations/server-side-encryption/configure-minio-kes/), SILO contacts the configured KES endpoints on your behalf.

> [!NOTE]
> **Server compatibility**
>
> The supported server for [`mcli admin`](/reference/minio-mc-admin/#command-mc.admin) is SILO. Compatibility with unmodified upstream MinIO is best effort; general S3 compatibility alone does not provide these administrative APIs.

## Syntax {#syntax}

#### `mc admin kms key create` {#mc.admin.kms.key.create}

Ask SILO to create a master key in its configured KMS. Supply a name for the new key. The backend must support key creation.

The command has the following syntax:

```shell
mc admin kms key create TARGET [KEY_NAME]
```

The command accepts the following arguments:

#### `TARGET` {#mc.admin.kms.key.create.TARGET}

Specify the [`alias`](/reference/minio-mc/mc-alias/#command-mc.alias) of the configured SILO deployment.

#### `KEY_NAME` {#mc.admin.kms.key.create.KEY_NAME}

Specify the name of the new master key.

#### `mc admin kms key status` {#mc.admin.kms.key.status}

In [Server 20261216](/release/silo/20261216/#configuration), KES endpoint status also reflects whether the backing store is reachable and available. Use the key status command below to check the chosen key, then [verify both an old encrypted read and a new write](/release/kes/20261216/#upgrade).

Ask the server to test the master key. Check both the key generation and decryption results.

The command has the following syntax:

```shell
mc admin kms key status TARGET [KEY_NAME]
```

The command accepts the following arguments:

#### `TARGET` {#mc.admin.kms.key.status.TARGET}

Specify the [`alias`](/reference/minio-mc/mc-alias/#command-mc.alias) of the configured SILO deployment.

#### `KEY_NAME` {#mc.admin.kms.key.status.KEY_NAME}

Specify the name of a master key on the KMS.

Omit this argument to check the default master key on the [`TARGET`](#mc.admin.kms.key.status.TARGET) deployment.

#### `mc admin kms key list` {#mc.admin.kms.key.list}

List KMS keys returned by SILO that the caller is authorized to see. The result can be a subset of the backend inventory.

The command has the following syntax:

```shell
mc admin kms key list TARGET
```

The command accepts the following argument:

#### `TARGET` {#mc.admin.kms.key.list.TARGET}

Specify the [`alias`](/reference/minio-mc/mc-alias/#command-mc.alias) of the configured SILO deployment.
