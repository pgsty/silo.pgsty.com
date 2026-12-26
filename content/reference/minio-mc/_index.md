---
title: "Silo Client (mcli / mc)"
url: "/reference/minio-mc/"
weight: 10
icon: fa-solid fa-terminal
upstream_link: https://github.com/minio/docs/blob/35f2bb81280a3573c64947e8bd979e2c7026d2dd/source/reference/minio-mc.rst
upstream_modified: true
---

<a id="minio-client"></a>
<a id="id1" data-td-print-local></a>

<a id="command-mc"></a>

The Pigsty-maintained client is distributed as **`mcli`** in standalone archives and Linux packages. Its source build, container entrypoint, configuration directory, module path, and command syntax retain **`mc`** for compatibility. It provides familiar commands such as `ls`, `cat`, `cp`, `mirror`, and `diff` for filesystems and Amazon S3-compatible object storage.

The **`mc`** command-line tool is built for compatibility with the AWS S3 API. It is release-tested with Silo and retains best-effort compatibility with upstream MinIO and other S3-compatible endpoints.

The Silo project cannot guarantee behavior against every other S3-compatible service because implementations differ. Test the operations your workload relies on before treating another service as compatible.

**[mcli 20261226](/release/mc/20261226/).** Check the executable in scheduled jobs as well as your shell. Review [mirror inventories](/reference/minio-mc/mc-mirror/#inventory-checks), [historical versions](/release/mc/20261216/#versions), [script exit codes](/release/mc/20261216/#scripting) and [notification removal](/reference/minio-mc/mc-event-remove/). Use `mcli` for standalone packages and `mc` in the client image. Both spellings appear in the command reference.

Current packages and images are published for [mcli 20261226](/release/mc/20261226/) (`RELEASE.2026-12-26T00-00-00Z`, package `20261226000000.0.0`), built with Go 1.27.5, `silo-pkg` [v3.17.6](/release/pkg/3.17.6/), and upstream SDK `v7.4.2-0.20261224194505-a625da073cc5`. See the [compatibility notes](/compatibility/mcli/#current-release) for behavior changes and the [component matrix](/compatibility/versions/) for Server/Console release boundaries.

This is the standalone client. Server 20261226 still embeds mc 20261216. Its standard image and Helm 7.3.6 bucket jobs also use 20261216. Review [copy metadata and tags](/release/mc/20261226/#metadata) before moving objects.

[`mc`](#command-mc) has the following syntax:

```shell
mc [GLOBALFLAGS] COMMAND --help
```

See [Command Quick Reference](#minio-mc-commands) for a list of supported commands.

<a id="mc-client-versioning"></a>

## Version Alignment with Silo Server {#version-alignment-with-minio-server}

The client releases separately from the Silo server.

For best functionality and compatibility, use a client version released close to your Silo server version. Operation against upstream MinIO is best effort; when using it, test the exact client and server versions together.

You can install a client newer than the server. If the versions skew too far apart, however, administrative features or flags may differ even when core S3 operations such as [`mc cp`](/reference/minio-mc/mc-cp/#command-mc.cp) remain compatible.

<a id="mc-install"></a>

## Quickstart {#quickstart}

### 1) Install the client {#install-mc}

Use [Download & Install](/download/#client) to select a Linux package, an archive for Linux, macOS, or Windows, or the client container. Versioned artifacts and checksums are also available from [GitHub Releases](https://github.com/pgsty/mc/releases).

Standalone archives and Linux packages install the command as **`mcli`**. The container and source build retain **`mc`**. The commands are aliases of the same client; when this reference shows `mc`, substitute `mcli` if that is the name installed on your host.

To run the published multi-architecture container image ([mcli 20261226](/release/mc/20261226/), which retains the pre-created sticky-writable `/.mc` directory introduced in `20261109` for non-root UIDs):

```shell
docker pull pgsty/mc:RELEASE.2026-12-26T00-00-00Z
docker run --rm pgsty/mc:RELEASE.2026-12-26T00-00-00Z --version
docker run --rm pgsty/mc:RELEASE.2026-12-26T00-00-00Z checksum verify --help
```

To build the maintained fork from source:

```shell
git clone --branch RELEASE.2026-12-26T00-00-00Z --depth 1 https://github.com/pgsty/mc.git
cd mc
make build
./mc --version
```

> [!WARNING]
> [`mc update`](/reference/minio-mc/mc-update/#command-mc.update) is intentionally disabled in the Pigsty fork. Upgrade through the [Silo download page](/download/#client), the [Pigsty package repository](https://pigsty.io/docs/repo/infra/list/#object-storage), or [GitHub Releases](https://github.com/pgsty/mc/releases).

The current `pgsty/mc` source retains the `mc license` and `mc support` command trees for script compatibility. Commands for MinIO’s online SUBNET, licensing, upload, call-home and telemetry services are disabled. Invoking a disabled operation reports a stable error and exits `1`. [MCLI client compatibility notes](/compatibility/mcli/#subnet)

Local diagnostics such as `support diag`, `perf`, `profile`, `inspect` and `top` run directly against the target SILO deployment without registration. `support perf` saves a private ZIP in text mode. With `--json`, read the results from stdout. [Performance results and exit status](/reference/minio-mc/mc-support-perf/#results)

### 2) Create an Alias for the S3-Compatible Service {#create-an-alias-for-the-s3-compatible-service}

> [!WARNING]
> **Important**
>
> The example prompts for credentials so they do not appear in the shell command history. Protect the client configuration directory, which stores the alias credentials.

Use the [`mc alias set`](/reference/minio-mc/mc-alias-set/#command-mc.alias.set) command to add an Amazon S3-compatible service to the [`mc`](#command-mc) [configuration](#mc-configuration).

```shell
mcli alias set ALIAS https://silo.example.net
```

- Replace `ALIAS` with a name to associate to the S3 service. [`mc`](#command-mc) commands typically require `ALIAS` as an argument for identifying which S3 service to execute against.
- Replace `https://silo.example.net` with the URL endpoint of the S3 service.
- Enter the access key and secret key for a user on the S3 service when prompted.

Replace each argument with the required values. If you omit the `ACCESS_KEY` and `SECRET_KEY`, the command prompts you to enter those values in the CLI.

Each of the following tabs contains a provider-specific example:

```shell {tab="Silo Server" group="silo-server-aws-s3-storage-google-cloud-storage" value="silo-server"}
mc alias set silo https://silo.example.net ACCESS_KEY SECRET_KEY
```

```shell {tab="AWS S3 Storage" value="aws-s3-storage"}
mc alias set myS3 https://s3.{your-region-code}.amazonaws.com/endpoint ACCESS_KEY SECRET_KEY
```

```shell {tab="Google Cloud Storage" value="google-cloud-storage"}
mc alias set myGCS https://storage.googleapis.com/endpoint ACCESS_KEY SECRET_KEY
```

### 3) Test the Connection {#test-the-connection}

Use the [`mc admin info`](/reference/minio-mc-admin/mc-admin-info/#command-mc.admin.info) command to test the connection to the newly added Silo deployment:

```shell
mc admin info silo
```

The command returns information on the S3 service if successful. If unsuccessful, check each of the following:

- The host machine has connectivity to the S3 service URL (i.e. using `ping` or `traceroute`).
- The specified `ACCESSKEY` and `SECRETKEY` correspond to a user on the S3 service. The user must have permission to perform actions on the service.

  For MinIO deployments, see [Access Management](/administration/identity-access-management/#minio-access-management) for more information on user access permissions. For other S3-compatible services, defer to the documentation for that service.

<a id="minio-mc-commands"></a>

## Command Quick Reference {#command-quick-reference}

The following table lists [`mc`](#command-mc) commands:

> [!NOTE]
> **Note**
>
> The client also includes an administration extension release-tested for Silo. It retains best-effort compatibility with MinIO deployments; see [`mc admin`](/reference/minio-mc-admin/#command-mc.admin) for more complete documentation.
>
> The below table does not include those commands.

<table>
  <thead>
    <tr>
      <th><p>Command</p></th>
      <th><p>Description</p></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><a href="/reference/minio-mc/mc-alias-list/#command-mc.alias.list"><code>mc alias list</code></a><br /><a href="/reference/minio-mc/mc-alias-remove/#command-mc.alias.remove"><code>mc alias remove</code></a><br /><a href="/reference/minio-mc/mc-alias-set/#command-mc.alias.set"><code>mc alias set</code></a><br /><a href="/reference/minio-mc/mc-alias-import/#command-mc.alias.import"><code>mc alias import</code></a><br /><a href="/reference/minio-mc/mc-alias-export/#command-mc.alias.export"><code>mc alias export</code></a><br /></td>
      <td><p>The <a href="/reference/minio-mc/mc-alias/#command-mc.alias"><code>mc alias</code></a> commands provide a convenient interface for managing the list of S3-compatible hosts that <a href="#command-mc"><code>mc</code></a> can connect to and run operations against.</p></td>
    </tr>
    <tr>
      <td><a href="/reference/minio-mc/mc-anonymous-get/#command-mc.anonymous.get"><code>mc anonymous get</code></a><br /><a href="/reference/minio-mc/mc-anonymous-get-json/#command-mc.anonymous.get-json"><code>mc anonymous get-json</code></a><br /><a href="/reference/minio-mc/mc-anonymous-links/#command-mc.anonymous.links"><code>mc anonymous links</code></a><br /><a href="/reference/minio-mc/mc-anonymous-list/#command-mc.anonymous.list"><code>mc anonymous list</code></a><br /><a href="/reference/minio-mc/mc-anonymous-set/#command-mc.anonymous.set"><code>mc anonymous set</code></a><br /><a href="/reference/minio-mc/mc-anonymous-set-json/#command-mc.anonymous.set-json"><code>mc anonymous set-json</code></a><br /></td>
      <td><p>The <a href="/reference/minio-mc/mc-anonymous/#command-mc.anonymous"><code>mc anonymous</code></a> command supports setting or removing anonymous <a href="/administration/identity-access-management/policy-based-access-control/#minio-policy">policies</a> to a bucket and its contents.
Buckets with anonymous policies allow public access where clients can perform any action granted by the policy without <a href="/administration/identity-access-management/#minio-authentication-and-identity-management">authentication</a>.</p></td>
    </tr>
    <tr>
      <td><a href="/reference/minio-mc/mc-batch-describe/#command-mc.batch.describe"><code>mc batch describe</code></a><br /><a href="/reference/minio-mc/mc-batch-generate/#command-mc.batch.generate"><code>mc batch generate</code></a><br /><a href="/reference/minio-mc/mc-batch-list/#command-mc.batch.list"><code>mc batch list</code></a><br /><a href="/reference/minio-mc/mc-batch-start/#command-mc.batch.start"><code>mc batch start</code></a><br /><a href="/reference/minio-mc/mc-batch-status/#command-mc.batch.status"><code>mc batch status</code></a><br /></td>
      <td><p>The <a href="/reference/minio-mc/mc-batch/#command-mc.batch"><code>mc batch</code></a> commands allow you to run one or more job tasks on a MinIO deployment.</p></td>
    </tr>
    <tr>
      <td><p><a href="/reference/minio-mc/mc-cat/#command-mc.cat"><code>mc cat</code></a></p></td>
      <td><p>The <a href="/reference/minio-mc/mc-cat/#command-mc.cat"><code>mc cat</code></a> command concatenates the contents of a file or
object to another file or object. You can also use the command to
display the contents of the specified file or object to <code>STDOUT</code>.
<a href="/reference/minio-mc/mc-cat/#command-mc.cat"><code>cat</code></a> has similar functionality to <code>cat</code>.</p></td>
    </tr>
    <tr>
      <td><p><a href="/reference/minio-mc/mc-checksum-verify/#command-mc.checksum.verify"><code>mc checksum verify</code></a></p></td>
      <td><p>The Silo client extension independently recomputes and compares stored S3 full-object checksums. It is read-only and supports individual objects, recursive prefixes, versions, candidate manifests, dry runs, JSON Lines reports, and explicit failure policies.</p></td>
    </tr>
    <tr>
      <td><p><a href="/reference/minio-mc/mc-cors/#command-mc.cors"><code>mc cors get</code><br /><code>mc cors set</code><br /><code>mc cors remove</code></a></p></td>
      <td><p>Read, replace, or remove a bucket's CORS configuration. Use <code>mcli cors get ALIAS/BUCKET</code>, <code>mcli cors set ALIAS/BUCKET cors.xml</code>, or <code>mcli cors remove ALIAS/BUCKET</code>. The configuration file is XML. See the <a href="/reference/s3-api-compatibility/">S3 API reference</a> for bucket CORS and server-wide fallback behavior.</p></td>
    </tr>
    <tr>
      <td><p><a href="/reference/minio-mc/mc-cp/#command-mc.cp"><code>mc cp</code></a></p></td>
      <td><p>The <a href="/reference/minio-mc/mc-cp/#command-mc.cp"><code>mc cp</code></a> command copies objects to or from a MinIO deployment, where
the source can MinIO <em>or</em> a local filesystem.</p></td>
    </tr>
    <tr>
      <td><p><a href="/reference/minio-mc/mc-diff/#command-mc.diff"><code>mc diff</code></a></p></td>
      <td><p>The <a href="/reference/minio-mc/mc-diff/#command-mc.diff"><code>mc diff</code></a> mc computes the differences between two filesystem directories
or MinIO buckets. <a href="/reference/minio-mc/mc-diff/#command-mc.diff"><code>mc diff</code></a> lists only those objects which are missing or
which differ in size. <a href="/reference/minio-mc/mc-diff/#command-mc.diff"><code>mc diff</code></a> does <strong>not</strong> compare the contents of
objects.</p></td>
    </tr>
    <tr>
      <td><p><a href="/reference/minio-mc/mc-du/#command-mc.du"><code>mc du</code></a></p></td>
      <td><p>The <a href="/reference/minio-mc/mc-du/#command-mc.du"><code>mc du</code></a> command summarizes the disk usage of buckets and folders.
You can also use <a href="/reference/minio-mc/mc-du/#command-mc.du"><code>du</code></a> against the local filesystem to produce similar results as the <code>du</code> command.</p></td>
    </tr>
    <tr>
      <td><a href="/reference/minio-mc/mc-encrypt-clear/#command-mc.encrypt.clear"><code>mc encrypt clear</code></a><br /><a href="/reference/minio-mc/mc-encrypt-info/#command-mc.encrypt.info"><code>mc encrypt info</code></a><br /><a href="/reference/minio-mc/mc-encrypt-set/#command-mc.encrypt.set"><code>mc encrypt set</code></a><br /></td>
      <td><p>The <a href="/reference/minio-mc/mc-encrypt/#command-mc.encrypt"><code>mc encrypt</code></a> commands set, update, or disable the default bucket Server-Side Encryption (SSE) mode.
MinIO automatically encrypts objects using the specified SSE mode.</p></td>
    </tr>
    <tr>
      <td><a href="/reference/minio-mc/mc-event-add/#command-mc.event.add"><code>mc event add</code></a><br /><a href="/reference/minio-mc/mc-event-list/#command-mc.event.ls"><code>mc event ls</code></a><br /><a href="/reference/minio-mc/mc-event-remove/#command-mc.event.rm"><code>mc event rm</code></a><br /></td>
      <td><p>The <a href="/reference/minio-mc/mc-event/#command-mc.event"><code>mc event</code></a> command supports adding, removing, and listing bucket event notifications.</p></td>
    </tr>
    <tr>
      <td><p><a href="/reference/minio-mc/mc-find/#command-mc.find"><code>mc find</code></a></p></td>
      <td><p>The <a href="/reference/minio-mc/mc-find/#command-mc.find"><code>mc find</code></a> command supports searching for objects on a MinIO deployment.
You can also use the command to search for files on a filesystem.</p></td>
    </tr>
    <tr>
      <td><p><a href="/reference/minio-mc/mc-get/#command-mc.get"><code>mc get</code></a></p></td>
      <td><p>The <a href="/reference/minio-mc/mc-get/#command-mc.get"><code>mc get</code></a> command downloads an object from a target S3 deployment to the local file system.</p></td>
    </tr>
    <tr>
      <td><p><a href="/reference/minio-mc/mc-head/#command-mc.head"><code>mc head</code></a></p></td>
      <td><p>The <a href="/reference/minio-mc/mc-head/#command-mc.head"><code>mc head</code></a> command displays the first <code>n</code> lines of an object,
where <code>n</code> is an argument specified to the command.</p></td>
    </tr>
    <tr>
      <td><a href="/reference/minio-mc/mc-idp-ldap-accesskey/#command-mc.idp.ldap.accesskey"><code>mc idp ldap accesskey</code></a><br /><a href="/reference/minio-mc/mc-idp-ldap-accesskey-create-with-login/#command-mc.idp.ldap.accesskey.create-with-login"><code>mc idp ldap accesskey create-with-login</code></a><br /><a href="/reference/minio-mc/mc-idp-ldap-add/#command-mc.idp.ldap.add"><code>mc idp ldap add</code></a><br /><a href="/reference/minio-mc/mc-idp-ldap-disable/#command-mc.idp.ldap.disable"><code>mc idp ldap disable</code></a><br /><a href="/reference/minio-mc/mc-idp-ldap-enable/#command-mc.idp.ldap.enable"><code>mc idp ldap enable</code></a><br /><a href="/reference/minio-mc/mc-idp-ldap-info/#command-mc.idp.ldap.info"><code>mc idp ldap info</code></a><br /><a href="/reference/minio-mc/mc-idp-ldap-ls/#command-mc.idp.ldap.ls"><code>mc idp ldap ls</code></a><br /><a href="/reference/minio-mc/mc-idp-ldap-policy/#command-mc.idp.ldap.policy"><code>mc idp ldap policy</code></a><br /><a href="/reference/minio-mc/mc-idp-ldap-rm/#command-mc.idp.ldap.rm"><code>mc idp ldap rm</code></a><br /><a href="/reference/minio-mc/mc-idp-ldap-update/#command-mc.idp.ldap.update"><code>mc idp ldap update</code></a><br /></td>
      <td><p>The <a href="/reference/minio-mc/mc-idp-ldap/#command-mc.idp.ldap"><code>mc idp ldap</code></a> commands allow you to manage configurations to 3rd party <a href="/administration/identity-access-management/ad-ldap-access-management/#minio-external-identity-management-ad-ldap">Active Directory or LDAP Identity and Access Management (IAM) integrations</a>.</p></td>
    </tr>
    <tr>
      <td><a href="/reference/minio-mc/mc-idp-openid/#mc.idp.openid.add"><code>mc idp openid add</code></a><br /><a href="/reference/minio-mc/mc-idp-openid/#mc.idp.openid.disable"><code>mc idp openid disable</code></a><br /><a href="/reference/minio-mc/mc-idp-openid/#mc.idp.openid.enable"><code>mc idp openid enable</code></a><br /><a href="/reference/minio-mc/mc-idp-openid/#mc.idp.openid.info"><code>mc idp openid info</code></a><br /><a href="/reference/minio-mc/mc-idp-openid/#mc.idp.openid.ls"><code>mc idp openid ls</code></a><br /><a href="/reference/minio-mc/mc-idp-openid/#mc.idp.openid.rm"><code>mc idp openid rm</code></a><br /><a href="/reference/minio-mc/mc-idp-openid/#mc.idp.openid.update"><code>mc idp openid update</code></a><br /></td>
      <td><p>The <a href="/reference/minio-mc/mc-idp-openid/#command-mc.idp.openid"><code>mc idp openid</code></a> commands allow you to manage configurations to 3rd party <a href="/administration/identity-access-management/oidc-access-management/#minio-external-identity-management-openid">OpenID Identity and Access Management (IAM) integrations</a>.</p></td>
    </tr>
    <tr>
      <td><a href="/reference/minio-mc/mc-idp-ldap-policy-attach/#command-mc.idp.ldap.policy.attach"><code>mc idp ldap policy attach</code></a><br /><a href="/reference/minio-mc/mc-idp-ldap-policy-detach/#command-mc.idp.ldap.policy.detach"><code>mc idp ldap policy detach</code></a><br /><a href="/reference/minio-mc/mc-idp-ldap-policy-entities/#command-mc.idp.ldap.policy.entities"><code>mc idp ldap policy entities</code></a><br /></td>
      <td><p>The <a href="/reference/minio-mc/mc-idp-ldap-policy/#command-mc.idp.ldap.policy"><code>mc idp ldap policy</code></a> commands show the mapping relationships between policies and the associated groups or users.</p></td>
    </tr>
    <tr>
      <td><a href="/reference/minio-mc/mc-ilm-restore/#command-mc.ilm.restore"><code>mc ilm restore</code></a><br /><a href="/reference/minio-mc/mc-ilm-rule-add/#command-mc.ilm.rule.add"><code>mc ilm rule add</code></a><br /><a href="/reference/minio-mc/mc-ilm-rule-edit/#command-mc.ilm.rule.edit"><code>mc ilm rule edit</code></a><br /><a href="/reference/minio-mc/mc-ilm-rule-export/#command-mc.ilm.rule.export"><code>mc ilm rule export</code></a><br /><a href="/reference/minio-mc/mc-ilm-rule-import/#command-mc.ilm.rule.import"><code>mc ilm rule import</code></a><br /><a href="/reference/minio-mc/mc-ilm-rule-ls/#command-mc.ilm.rule.ls"><code>mc ilm rule ls</code></a><br /><a href="/reference/minio-mc/mc-ilm-rule-rm/#command-mc.ilm.rule.rm"><code>mc ilm rule rm</code></a><br /><a href="/reference/minio-mc/mc-ilm-tier-add/#command-mc.ilm.tier.add"><code>mc ilm tier add</code></a><br /><a href="/reference/minio-mc/mc-ilm-tier-check/#command-mc.ilm.tier.check"><code>mc ilm tier check</code></a><br /><a href="/reference/minio-mc/mc-ilm-tier-info/#command-mc.ilm.tier.info"><code>mc ilm tier info</code></a><br /><a href="/reference/minio-mc/mc-ilm-tier-ls/#command-mc.ilm.tier.ls"><code>mc ilm tier ls</code></a><br /><a href="/reference/minio-mc/mc-ilm-tier-rm/#command-mc.ilm.tier.rm"><code>mc ilm tier rm</code></a><br /><a href="/reference/minio-mc/mc-ilm-tier-update/#command-mc.ilm.tier.update"><code>mc ilm tier update</code></a><br /></td>
      <td><p>The <a href="/reference/minio-mc/mc-ilm/#command-mc.ilm"><code>mc ilm</code></a> commands manage <a href="/administration/object-management/object-lifecycle-management/#minio-lifecycle-management">object lifecycle management rules</a> and tiering on a MinIO deployment.</p></td>
    </tr>
    <tr>
      <td><a href="/reference/minio-mc/mc-legalhold-clear/#command-mc.legalhold.clear"><code>mc legalhold clear</code></a><br /><a href="/reference/minio-mc/mc-legalhold-info/#command-mc.legalhold.info"><code>mc legalhold info</code></a><br /><a href="/reference/minio-mc/mc-legalhold-set/#command-mc.legalhold.set"><code>mc legalhold set</code></a><br /></td>
      <td><p>The <a href="/reference/minio-mc/mc-legalhold/#command-mc.legalhold"><code>mc legalhold</code></a> command sets, removes, or retrieves the <a href="/administration/object-management/object-retention/#minio-object-locking-legalhold">object legal hold (WORM)</a> settings for object(s).</p></td>
    </tr>
    <tr>
      <td><a href="/reference/minio-mc/mc-license-info/#command-mc.license.info"><code>mc license info</code></a><br /><a href="/reference/minio-mc/mc-license-register/#command-mc.license.register"><code>mc license register</code></a><br /><a href="/reference/minio-mc/mc-license-update/#command-mc.license.update"><code>mc license update</code></a><br /></td>
      <td><p>The <a href="/reference/minio-mc/mc-license/#command-mc.license"><code>mc license</code></a> commands are retained for script compatibility. Local inspection, unregister, and explicit license-file updates remain available; online registration and renewal are disabled.</p></td>
    </tr>
    <tr>
      <td><p><a href="/reference/minio-mc/mc-ls/#command-mc.ls"><code>mc ls</code></a></p></td>
      <td><p>The <a href="/reference/minio-mc/mc-ls/#command-mc.ls"><code>mc ls</code></a> command lists buckets and objects on MinIO or another
S3-compatible service.</p></td>
    </tr>
    <tr>
      <td><p><a href="/reference/minio-mc/mc-mb/#command-mc.mb"><code>mc mb</code></a></p></td>
      <td><p>The <a href="/reference/minio-mc/mc-mb/#command-mc.mb"><code>mc mb</code></a> command creates a new bucket or directory at the
specified path.</p></td>
    </tr>
    <tr>
      <td><p><a href="/reference/minio-mc/mc-mirror/#command-mc.mirror"><code>mc mirror</code></a></p></td>
      <td><p>The <a href="/reference/minio-mc/mc-mirror/#command-mc.mirror"><code>mc mirror</code></a> command synchronizes content to MinIO deployment, similar to the <code>rsync</code> utility.
<a href="/reference/minio-mc/mc-mirror/#command-mc.mirror"><code>mc mirror</code></a> supports filesystems, MinIO deployments, and other S3-compatible hosts as the synchronization source.</p></td>
    </tr>
    <tr>
      <td><p><a href="/reference/minio-mc/mc-mv/#command-mc.mv"><code>mc mv</code></a></p></td>
      <td><p>The <a href="/reference/minio-mc/mc-mv/#command-mc.mv"><code>mc mv</code></a> command moves an object from source to the target, such as
between MinIO deployments <em>or</em> between buckets on the same MinIO deployment.
<a href="/reference/minio-mc/mc-mv/#command-mc.mv"><code>mc mv</code></a> also supports moving objects between a local filesystem and MinIO.</p></td>
    </tr>
    <tr>
      <td><p><a href="/reference/minio-mc/mc-od/#command-mc.od"><code>mc od</code></a></p></td>
      <td><p>The <a href="/reference/minio-mc/mc-od/#command-mc.od"><code>mc od</code></a> command copies a local file to a remote location in a specified number of parts and part sizes.
The command outputs the time it took to upload the file.</p></td>
    </tr>
    <tr>
      <td><p><a href="/reference/minio-mc/mc-ping/#command-mc.ping"><code>mc ping</code></a></p></td>
      <td><p>The <a href="/reference/minio-mc/mc-ping/#command-mc.ping"><code>mc ping</code></a> command performs a liveness check on a specified target.</p></td>
    </tr>
    <tr>
      <td><p><a href="/reference/minio-mc/mc-pipe/#command-mc.pipe"><code>mc pipe</code></a></p></td>
      <td><p>The <a href="/reference/minio-mc/mc-pipe/#command-mc.pipe"><code>mc pipe</code></a> command streams content from <a href="https://www.gnu.org/software/libc/manual/html_node/Standard-Streams.html">STDIN</a> to a target object.</p></td>
    </tr>
    <tr>
      <td><p><a href="/reference/minio-mc/mc-put/#command-mc.put"><code>mc put</code></a></p></td>
      <td><p>The <a href="/reference/minio-mc/mc-put/#command-mc.put"><code>mc put</code></a> uploads an object from the local file system to a bucket on a target S3 deployment.</p></td>
    </tr>
    <tr>
      <td><p><a href="/reference/minio-mc/mc-rb/#command-mc.rb"><code>mc rb</code></a></p></td>
      <td><p>The <a href="/reference/minio-mc/mc-rb/#command-mc.rb"><code>mc rb</code></a> command removes one or more buckets on MinIO <em>or</em>
another S3-compatible service.</p><p>To remove only the contents of a bucket, use <a href="/reference/minio-mc/mc-rm/#command-mc.rm"><code>mc rm</code></a> instead.</p></td>
    </tr>
    <tr>
      <td><p><a href="/reference/minio-mc/mc-ready/#command-mc.ready"><code>mc ready</code></a></p></td>
      <td><p>The <a href="/reference/minio-mc/mc-ready/#command-mc.ready"><code>mc ready</code></a> command checks the status of a cluster and whether the cluster has <code>read</code> and <code>write</code> quorum.</p></td>
    </tr>
    <tr>
      <td><a href="/reference/minio-mc/mc-replicate-add/#command-mc.replicate.add"><code>mc replicate add</code></a><br /><a href="/reference/minio-mc/mc-replicate-backlog/#command-mc.replicate.backlog"><code>mc replicate backlog</code></a><br /><a href="/reference/minio-mc/mc-replicate-export/#command-mc.replicate.export"><code>mc replicate export</code></a><br /><a href="/reference/minio-mc/mc-replicate-import/#command-mc.replicate.import"><code>mc replicate import</code></a><br /><a href="/reference/minio-mc/mc-replicate-ls/#command-mc.replicate.ls"><code>mc replicate ls</code></a><br /><a href="/reference/minio-mc/mc-replicate-resync/#command-mc.replicate.resync"><code>mc replicate resync</code></a><br /><a href="/reference/minio-mc/mc-replicate-rm/#command-mc.replicate.rm"><code>mc replicate rm</code></a><br /><a href="/reference/minio-mc/mc-replicate-status/#command-mc.replicate.status"><code>mc replicate status</code></a><br /><a href="/reference/minio-mc/mc-replicate-update/#command-mc.replicate.update"><code>mc replicate update</code></a><br /></td>
      <td><p>The <a href="/reference/minio-mc/mc-replicate-add/#command-mc.replicate.add"><code>mc replicate</code></a> command configures and manages the <a href="/administration/bucket-replication/#minio-bucket-replication-serverside">Server-Side Bucket Replication</a> for a MinIO deployment, including <a href="/administration/bucket-replication/enable-server-side-two-way-bucket-replication/#minio-bucket-replication-serverside-twoway">active-active replication configurations</a> and <a href="/administration/bucket-replication/#minio-replication-behavior-resync">resynchronization</a>.</p></td>
    </tr>
    <tr>
      <td><a href="/reference/minio-mc/mc-retention-clear/#command-mc.retention.clear"><code>mc retention clear</code></a><br /><a href="/reference/minio-mc/mc-retention-info/#command-mc.retention.info"><code>mc retention info</code></a><br /><a href="/reference/minio-mc/mc-retention-set/#command-mc.retention.set"><code>mc retention set</code></a><br /></td>
      <td><p>The <a href="/reference/minio-mc/mc-retention/#command-mc.retention"><code>mc retention</code></a> command configures the <a href="/administration/object-management/object-retention/#minio-object-locking">Write-Once Read-Many (WORM) locking</a> settings for an object or object(s) in a bucket.
You can also set the default object lock settings for a bucket, where all objects without explicit object lock settings inherit the bucket default.</p></td>
    </tr>
    <tr>
      <td><p><a href="/reference/minio-mc/mc-rm/#command-mc.rm"><code>mc rm</code></a></p></td>
      <td><p>The <a href="/reference/minio-mc/mc-rm/#command-mc.rm"><code>mc rm</code></a> command <a href="/administration/object-management/object-delete/#minio-object-delete">removes objects</a> from a bucket on a MinIO deployment.
To completely remove a bucket, use <a href="/reference/minio-mc/mc-rb/#command-mc.rb"><code>mc rb</code></a> instead.</p></td>
    </tr>
    <tr>
      <td><a href="/reference/minio-mc/mc-share-download/#command-mc.share.download"><code>mc share download</code></a><br /><a href="/reference/minio-mc/mc-share-list/#command-mc.share.ls"><code>mc share ls</code></a><br /><a href="/reference/minio-mc/mc-share-upload/#command-mc.share.upload"><code>mc share upload</code></a><br /></td>
      <td><p>Use the <a href="/reference/minio-mc/mc-share/#command-mc.share"><code>mc share</code></a> commands to manage presigned URLs for downloading and uploading objects to a MinIO bucket.</p></td>
    </tr>
    <tr>
      <td><p><a href="/reference/minio-mc/mc-sql/#command-mc.sql"><code>mc sql</code></a></p></td>
      <td><p>The <a href="/reference/minio-mc/mc-sql/#command-mc.sql"><code>mc sql</code></a> command provides an S3 Select interface for performing sql queries on objects in the specified MinIO deployment.</p></td>
    </tr>
    <tr>
      <td><p><a href="/reference/minio-mc/mc-stat/#command-mc.stat"><code>mc stat</code></a></p></td>
      <td><p>The <a href="/reference/minio-mc/mc-stat/#command-mc.stat"><code>mc stat</code></a> command displays information on objects in a MinIO bucket, including object metadata.
You can also use it to retrieve bucket metadata.</p></td>
    </tr>
    <tr>
      <td><a href="/reference/minio-mc/mc-support-callhome/#command-mc.support.callhome"><code>mc support callhome</code></a><br /><a href="/reference/minio-mc/mc-support-diag/#command-mc.support.diag"><code>mc support diag</code></a><br /><a href="/reference/minio-mc/mc-support-inspect/#command-mc.support.inspect"><code>mc support inspect</code></a><br /><a href="/reference/minio-mc/mc-support-perf/#command-mc.support.perf"><code>mc support perf</code></a><br /><a href="/reference/minio-mc/mc-support-profile/#command-mc.support.profile"><code>mc support profile</code></a><br /><a href="/reference/minio-mc/mc-support-proxy/#command-mc.support.proxy"><code>mc support proxy</code></a><br /><a href="/reference/minio-mc/mc-support-top-api/#command-mc.support.top.api"><code>mc support top api</code></a><br /><a href="/reference/minio-mc/mc-support-top-disk/#command-mc.support.top.disk"><code>mc support top disk</code></a><br /><a href="/reference/minio-mc/mc-support-top-locks/#command-mc.support.top.locks"><code>mc support top locks</code></a><br /><a href="/reference/minio-mc/mc-support-upload/#command-mc.support.upload"><code>mc support upload</code></a><br /></td>
      <td><p>The <a href="/reference/minio-mc/mc-support/#command-mc.support"><code>mc support</code></a> commands provide local tools for analyzing deployment health, performance, and diagnostics against SILO without registration. Online report upload and call-home commands are disabled.</p></td>
    </tr>
    <tr>
      <td><a href="/reference/minio-mc/mc-tag-list/#command-mc.tag.list"><code>mc tag list</code></a><br /><a href="/reference/minio-mc/mc-tag-remove/#command-mc.tag.remove"><code>mc tag remove</code></a><br /><a href="/reference/minio-mc/mc-tag-set/#command-mc.tag.set"><code>mc tag set</code></a><br /></td>
      <td><p>The <a href="/reference/minio-mc/mc-tag/#command-mc.tag"><code>mc tag</code></a> command adds, removes, and lists tags associated to a bucket or object.</p></td>
    </tr>
    <tr>
      <td><p><a href="/reference/minio-mc/mc-tree/#command-mc.tree"><code>mc tree</code></a></p></td>
      <td><p>The <a href="/reference/minio-mc/mc-tree/#command-mc.tree"><code>mc tree</code></a> command lists all prefixes inside a MinIO bucket in a tree
format. The command optionally supports listing all objects inside of bucket
at each prefix, including the bucket root.</p></td>
    </tr>
    <tr>
      <td><p><a href="/reference/minio-mc/mc-undo/#command-mc.undo"><code>mc undo</code></a></p></td>
      <td><p>The <a href="/reference/minio-mc/mc-undo/#command-mc.undo"><code>mc undo</code></a> command reverses changes due to either a <code>PUT</code> or <code>DELETE</code> operation at a specified path.</p></td>
    </tr>
    <tr>
      <td><p><a href="/reference/minio-mc/mc-update/#command-mc.update"><code>mc update</code></a></p></td>
      <td><p>The <a href="/reference/minio-mc/mc-update/#command-mc.update"><code>mc update</code></a> compatibility command reports that self-update is disabled. Upgrade through the Silo download page, the Pigsty package repository, or GitHub Releases.</p></td>
    </tr>
    <tr>
      <td><a href="/reference/minio-mc/mc-version-enable/#command-mc.version.enable"><code>mc version enable</code></a><br /><a href="/reference/minio-mc/mc-version-info/#command-mc.version.info"><code>mc version info</code></a><br /><a href="/reference/minio-mc/mc-version-suspend/#command-mc.version.suspend"><code>mc version suspend</code></a><br /></td>
      <td><p>The <a href="/reference/minio-mc/mc-version/#command-mc.version"><code>mc version</code></a> commands enable, disable, and retrieve the <a href="/administration/object-management/object-versioning/#minio-bucket-versioning">versioning</a> status for a MinIO bucket.</p></td>
    </tr>
    <tr>
      <td><p><a href="/reference/minio-mc/mc-watch/#command-mc.watch"><code>mc watch</code></a></p></td>
      <td><p>The <a href="/reference/minio-mc/mc-watch/#command-mc.watch"><code>mc watch</code></a> command watches for events on the specified MinIO bucket or
local filesystem path. For S3 services, use <a href="/reference/minio-mc/mc-event-add/#command-mc.event.add"><code>mc event add</code></a> to configure
bucket event notifications on S3-compatible services.</p></td>
    </tr>
  </tbody>
</table>

<a id="mc-configuration"></a>

## Configuration File {#configuration-file}

[`mc`](#command-mc) uses a `JSON` formatted configuration file used for storing certain kinds of information, such as the [`aliases`](/reference/minio-mc/mc-alias/#command-mc.alias) for each configured S3-compatible service.

For Linux and macOS, the default configuration file location is `~/.mc/config.json`.

For Windows, [`mc`](#command-mc) attempts to construct a default file path by trying specific environment variables. If a variable is unset, [`mc`](#command-mc) moves to the next variable. If all attempts fail, [`mc`](#command-mc) returns an error. The following list describes each possible file path location in the order [`mc`](#command-mc) checks them:

1. `HOME\.mc\config.json`
2. `USERPROFILE\.mc\config.json`
3. `HOMEDRIVE+HOMEPATH\.mc\config.json`

You can use the [`--config-dir`](#cmdoption-mc-config-dir) flag or the [`MC_CONFIG_DIR`](/reference/minio-mc/minio-client-settings/#envvar.MC_CONFIG_DIR) environment variable to specify an alternate configuration directory. In the `pgsty/mc` container image (`20261109+`), `/.mc` is pre-created with `1777` permissions so arbitrary non-root UIDs can initialize their configuration.

<a id="minio-mc-certificates"></a>

## Certificates {#certificates}

The MinIO Client stores certificates and CAs for deployments to the following paths:

Linux, macOS, and other Unix-like systems:

```shell
~/.mc/certs/ # certificates
~/.mc/certs/CAs/ # Certificate Authorities
```

Windows systems:

```shell
C:\Users\[username]\mc\certs\ # certificates
C:\Users\[username]\mc\certs\CAs\ # Certificate Authorities
```

When creating a new [alias](/reference/minio-mc/mc-alias-set/#minio-mc-alias), the MinIO Client fetches the peer certificate, computes the public key fingerprint, and asks the user whether to accept the deployment’s certificate. If you decide to trust the certificate, the MinIO Client adds the certificate to the certificate authority path listed above.

> [!NOTE]
> **Note**
>
> In testing environments, you can bypass the certificate check for selected MinIO Client commands by passing the `--insecure` flag.

<a id="minio-wildcard-matching"></a>

## Pattern Matching {#pattern-matching}

Some commands and flags allow for pattern matching. When enabled, a pattern can include either of these wildcards for character replacement:

- `*` to represent a string of characters to match, either in the middle or end.
- `?` to represent a single character.

For example, refer to the following examples for wildcard uses and their results.

| Pattern  | Text   | Match Result |
| -------- | ------ | ------------ |
| `abc*`   | ab     | Match        |
| `abc*`   | abd    | Not a match  |
| `abc*c`  | abcd   | Match        |
| `ab*??d` | abxxc  | Match        |
| `ab*??d` | abxc   | Match        |
| `ab??d`  | abxc   | Match        |
| `ab??d`  | abc    | Match        |
| `ab??d`  | abcxdd | Not a match  |
{.wide .expand}

<a id="minio-mc-global-options"></a>

## Global Options {#global-options}

All [commands](#minio-mc-commands) support the following global options. You can also define some of these options using [Environment Variables](/reference/minio-mc/minio-client-settings/#minio-server-envvar-mc).

#### `--config-dir` {#cmdoption-mc-config-dir}

*option*

The path to a `JSON` formatted configuration file that **`mc`** uses for storing data. See [Configuration File](#mc-configuration) for more information on how **`mc`** uses the configuration file.

Alternatively, set the environment variable [`MC_CONFIG_DIR`](/reference/minio-mc/minio-client-settings/#envvar.MC_CONFIG_DIR).

#### `--debug` {#cmdoption-mc-debug}

*option*

Enables verbose output to the console.

For example, the following operation adds verbose output to the [`mc ls`](/reference/minio-mc/mc-ls/#command-mc.ls) command:

```shell
mc --debug ls play
```

Alternatively, set the environment variable [`MC_DEBUG`](/reference/minio-mc/minio-client-settings/#envvar.MC_DEBUG).

<a id="cmdoption-mc-dp"></a>

#### `--disable-pager --dp` {#cmdoption-mc-disable-pager}

*option*

> [!NOTE]
> **Added: mc**
>
> RELEASE.2024-04-29T09-56-05Z

Disable the pager functionality of the MinIO Client in the CLI. When used, output prints to raw `STDOUT` instead.

#### `--insecure` {#cmdoption-mc-insecure}

*option*

Disables TLS/SSL certificate verification. Allows TLS connectivity to servers with invalid certificates. Exercise caution when using this option against untrusted S3 hosts.

Alternatively, set the environment variable [`MC_INSECURE`](/reference/minio-mc/minio-client-settings/#envvar.MC_INSECURE).

#### `--json` {#cmdoption-mc-json}

*option*

Enables [JSON lines](http://jsonlines.org/)<a id="json-lines" data-td-print-local></a> formatted output to the console.

For example, the following operation adds JSON Lines output to the [`mc ls`](/reference/minio-mc/mc-ls/#command-mc.ls) command:

```shell
mc --json ls play
```

Alternatively, set the environment variable [`MC_JSON`](/reference/minio-mc/minio-client-settings/#envvar.MC_JSON).

#### `--no-color` {#cmdoption-mc-no-color}

*option*

Disables the built-in color theme for console output. Useful for dumb terminals.

Alternatively, set the environment variable [`MC_NO_COLOR`](/reference/minio-mc/minio-client-settings/#envvar.MC_NO_COLOR).

#### `--quiet` {#cmdoption-mc-quiet}

*option*

Suppresses console output.

Alternatively, set the environment variable [`MC_QUIET`](/reference/minio-mc/minio-client-settings/#envvar.MC_QUIET).

#### `--resolve` {#cmdoption-mc-resolve}

*option*

> [!NOTE]
> **Added: mc**
>
> RELEASE.2024-08-13T05-33-17Z

Creates a custom DNS mapping to resolve a HOST to a specified IP address.

Use the following syntax:

```text
--resolve HOST[:PORT]=IP
```

For example:

```shell
mc alias set --resolve myminio.example.com:9000=192.168.188.118 'myminio' 'https://myminio.example.com:9000' 'miniouser' 'miniosecret'
```

Repeat the flag multiple times to add additional custom DNS mappings.

#### `--version` {#cmdoption-mc-version}

*option*

Displays the current version of [`mc`](#command-mc).

#### `--help` {#mc.-help}

*Optional*

Displays a summary of command usage on the terminal.
