---
title: "Key Encryption Service Settings"
url: "/reference/minio-server/settings/kes/"
weight: 100
upstream_link: https://github.com/minio/docs/blob/35f2bb81280a3573c64947e8bd979e2c7026d2dd/source/reference/minio-server/settings/kes.rst
upstream_modified: true
---

<a id="key-encryption-service-settings"></a>
<a id="minio-server-envvar-kes"></a>

SILO includes three groups of environment variables to manage how the MinIO Server interacts with the Key Encryption Service (KES), Key Management Service (KMS), or static key files. You may only define one of the three sets. If more than one type of environment variable sets is defined, MinIO returns an error.

> [!NOTE]
> **Note**
>
> These settings do not have configuration setting options for use with [`mc admin config set`](/reference/minio-mc-admin/mc-admin-config/#mc.admin.config.set).

Define any one set of these environment variables in the host system prior to starting or restarting the MinIO process. Refer to your operating system’s documentation for how to define an environment variable.

> [!WARNING]
> **Important**
>
> Each configuration setting controls fundamental MinIO behavior and functionality. MinIO **strongly recommends** testing configuration changes in a lower environment, such as DEV or QA, before applying to production.

## Key Encryption Service {#key-encryption-service}

For [PGSTY KES 20261216](/release/kes/20261216/#cache), also check the connection from each KES instance to its key store. Encryption, key generation, HMAC and key descriptions read the store directly. A cached decryption can still succeed during a backend interruption. The [KES upgrade checks](/operations/server-side-encryption/configure-minio-kes/#upgrade-20261216) cover both paths.

Use these variables to connect SILO to [PGSTY KES](/operations/server-side-encryption/configure-minio-kes/). The maintained integration uses OpenBao KV v2 behind KES; KES runs as a separate service. The `MINIO_KMS_KES_*` names are retained for configuration compatibility.

#### `MINIO_KMS_KES_ENDPOINT` {#envvar.MINIO_KMS_KES_ENDPOINT}

*envvar*

The endpoint(s) for the MinIO Key Encryption Service (KES) process to use for supporting SSE-S3 and MinIO backend encryption operations. Separate multiple KES endpoints with a `,`.

#### `MINIO_KMS_KES_KEY_NAME` {#envvar.MINIO_KMS_KES_KEY_NAME}

*envvar*

The name of an external key on the Key Management system (KMS) configured on the KES server and used for performing en/decryption operations. MinIO uses this key for the following:

- Encrypting backend data ([IAM](/administration/identity-access-management/#minio-authentication-and-identity-management), server configuration).
- The default encryption key for Server-Side Encryption with [SSE-KMS](/administration/server-side-encryption/server-side-encryption-sse-kms/#minio-encryption-sse-kms).
- The encryption key for Server-Side Encryption with [SSE-S3](/administration/server-side-encryption/server-side-encryption-sse-s3/#minio-encryption-sse-s3).

> [!WARNING]
> **Important**
>
> Enabling <abbr title="Server-Side Encryption">SSE</abbr> on a MinIO deployment automatically encrypts the backend data for that deployment using the default encryption key.
>
> MinIO *requires* access to KES and the external KMS to decrypt the backend and start normally. The KMS **must** maintain and provide access to the [`MINIO_KMS_KES_KEY_NAME`](#envvar.MINIO_KMS_KES_KEY_NAME). Keep a working decryption path for all existing encrypted data. Clearing a bucket default does not decrypt existing objects or backend data, and does not make removing KES safe.

#### `MINIO_KMS_KES_API_KEY` {#envvar.MINIO_KMS_KES_API_KEY}

*envvar*

Preferred method for authenticating with the encryption service using the KES API key obtained from the [kes identity new](https://github.com/minio/kes-docs/blob/67cc5e56909035aad851f2d031a295a8ad9efe57/content/cli/kes-identity/new.md) command.

This environment variable is mutually exclusive with the [`MINIO_KMS_KES_KEY_FILE`](#envvar.MINIO_KMS_KES_KEY_FILE) and [`MINIO_KMS_KES_CERT_FILE`](#envvar.MINIO_KMS_KES_CERT_FILE) environment variables.

#### `MINIO_KMS_KES_KEY_FILE` {#envvar.MINIO_KMS_KES_KEY_FILE}

*envvar*

The private key associated with the [`MINIO_KMS_KES_CERT_FILE`](#envvar.MINIO_KMS_KES_CERT_FILE) X.509 certificate used when authenticating to the KES server. The KES server requires clients to present their certificate for mutual TLS (mTLS).

See the [KES wiki](https://github.com/minio/kes/wiki/Configuration#policy-configuration) for more complete documentation on KES access control.

You must also set the [`MINIO_KMS_KES_CERT_FILE`](#envvar.MINIO_KMS_KES_CERT_FILE). This variable is mutually exclusive with [`MINIO_KMS_KES_API_KEY`](#envvar.MINIO_KMS_KES_API_KEY).

#### `MINIO_KMS_KES_CERT_FILE` {#envvar.MINIO_KMS_KES_CERT_FILE}

*envvar*

The x.509 certificate to present to the KES server. The KES server requires clients to present their certificate for performing mutual TLS (mTLS).

The KES server computes an [identity](https://github.com/minio/kes/wiki/Configuration#policy-configuration) from the certificate and compares it to its configured policies. The KES server grants the [`minio`](/reference/minio-server/#command-minio) server access to only those operations explicitly granted by the policy.

See the [KES wiki](https://github.com/minio/kes/wiki/Configuration#policy-configuration) for more complete documentation on KES access control.

You must also set the [`MINIO_KMS_KES_KEY_FILE`](#envvar.MINIO_KMS_KES_KEY_FILE). This variable is mutually exclusive with [`MINIO_KMS_KES_API_KEY`](#envvar.MINIO_KMS_KES_API_KEY).

#### `MINIO_KMS_KES_CAPATH` {#envvar.MINIO_KMS_KES_CAPATH}

*envvar*

*Optional*

Allows validation of the KES Server Certificate for a Self-Signed or Third-Party <abbr title="Certificate Authority">CA</abbr>. Specify the path to the location of the <abbr title="Certificate Authority">CA</abbr> certificate for your KES deployment.

This variable is not required if you use a public certificate authority.

#### `MINIO_KMS_KES_KEY_PASSWORD` {#envvar.MINIO_KMS_KES_KEY_PASSWORD}

*envvar*

*Optional*

The password used to encrypt and decrypt the TLS private key, if used.

## MinIO Key Management Server (KMS) {#minio-key-management-server-kms}

These retained variables select the separate MinIO KMS protocol. They are not the PGSTY KES configuration and do not connect SILO directly to OpenBao or Vault. Use the KES variables above for the maintained OpenBao integration.

#### `MINIO_KMS_SERVER` {#envvar.MINIO_KMS_SERVER}

*envvar*

The endpoint(s) for the MinIO Key Management Service (KMS) process to use for supporting SSE-S3 and MinIO backend encryption operations. Separate multiple KMS endpoints with a `,`.

#### `MINIO_KMS_ENCLAVE` {#envvar.MINIO_KMS_ENCLAVE}

*envvar*

The MinIO KMS Enclave where the key and identity exist.

#### `MINIO_KMS_SSE_KEY` {#envvar.MINIO_KMS_SSE_KEY}

*envvar*

The default key to use for SSE-S3 encryption when a call does not specify a key identity.

#### `MINIO_KMS_API_KEY` {#envvar.MINIO_KMS_API_KEY}

*envvar*

The credential used to authenticate with the MinIO KMS service.

## Static Key Files {#static-key-files}

> [!CAUTION]
> **Warning**
>
> These settings support early development and evaluation of Server-Side Encryption of Objects without depending on an external KMS. Do not use these settings in any extended development, QA, or production environments. See [Server-Side Object Encryption with KES](/operations/server-side-encryption/configure-minio-kes/#minio-sse-vault) for guidance on deploying SSE using MinIO Key Encryption Service (KES) and an external KMS.

Provide a static KMS key or key file to use for encryption.

#### `MINIO_KMS_SECRET_KEY` {#envvar.MINIO_KMS_SECRET_KEY}

*envvar*

The base64 form of the static KMS key in the form `<key-name>:<base64-32byte-key>`. Implements a subset of KMS APIs.

#### `MINIO_KMS_SECRET_KEY_FILE` {#envvar.MINIO_KMS_SECRET_KEY_FILE}

*envvar*

Path to a file containing the same `<key-name>:<base64-32byte-key>` value as `MINIO_KMS_SECRET_KEY`. Set only one of these two variables.
