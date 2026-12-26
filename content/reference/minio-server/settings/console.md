---
title: "Silo Console Settings"
url: "/reference/minio-server/settings/console/"
weight: 50
upstream_link: https://github.com/minio/docs/blob/35f2bb81280a3573c64947e8bd979e2c7026d2dd/source/reference/minio-server/settings/console.rst
upstream_modified: true
---

<a id="minio-console-settings"></a>
<a id="minio-server-envvar-console"></a>

## Embedded and standalone Console {#embedded-compatibility}

[Server 20261226](/release/silo/20261226/#delivery) embeds **Console 2.8.7**. The separate image is `docker.io/pgsty/silo-console:v2.8.8`. Set `CONSOLE_MINIO_SERVER` to the S3 endpoint reachable from the container. A standalone upgrade leaves the embedded UI unchanged. See [timeouts and paging](/release/console/2.8.8/#listing).

[Server 20261216](/release/silo/20261216/#configuration) embeds [Console 2.8.5](/release/console/2.8.5/). The embedded server can associate the browser address with an LDAP login. Standalone deployments keep their own proxy settings and login flow. The [usage worker](/release/console/2.8.5/#usage) can process more of a slow first page within the existing scan timeout. No new environment variable is required.

<span id="published-20261207"></span>

### Published 20261216 settings {#published-20261216}

[SILO 20261216](/release/silo/20261216/) (`RELEASE.2026-12-16T00-00-00Z`) embeds [Console v2.8.5](/release/console/2.8.5/). Standalone deployments use `docker.io/pgsty/silo-console:v2.8.5`. Updating a standalone Console binary or container does **not** replace the Console embedded inside an older `silo` server binary.

Console `v2.8.5` includes the following runtime and operational capabilities:

- **Go 1.27.5 & inbound HTTPS TLS groups:** Built with Go `1.27.5`, and the inbound HTTPS listener honors Go's default TLS key exchange groups instead of restricting `CurvePreferences` to `CurveP256` ([`silo-console#104`](https://github.com/pgsty/silo-console/pull/104)).
- **IAM & KMS policy alignment:** Adopts [`silo-pkg v3.17.5`](/release/pkg/3.17.5/) for literal KMS key-ARN validation (`arn:minio:kms:::<key-pattern>`), SSE-KMS key-ID normalization, and consistent bare-bucket `Resource`/`NotResource` matching.
- **Buckets table & modal reliability:** Sizes **Buckets** table columns from the rendered table container width (`ResizeObserver`) with symmetric scrollbar gutters ([`silo-console#98`](https://github.com/pgsty/silo-console/issues/98)), and preserves the opening modal dialog across immediate `Escape` dismissal of a previous dialog.
- **Ten UI languages and locale routing (since `v2.7.0`):** Offers ten languages (including Arabic right-to-left layout) in the login menu and command palette ([design record](/blog/design/console-languages/)). Simplified Chinese UI links open `/zh/` documentation; other UI languages open English documentation.
- **API documentation & plain-HTTP actions (since `v2.7.0`):** Serves Redoc 3 documentation at `/api/v1/docs` (routing `/swagger.json` directly to the backend API), enables **Calculate folder sizes** and SSE-C decryption-key copy over plain HTTP (`http://<ip>:9001`), and rejects malformed or truncated multipart uploads with HTTP `400`.
- **Standalone container & usage worker (since `v2.7.0`):** Ships the UBI system CA bundle (`/etc/ssl/certs/ca-certificates.crt`) and a writable `/tmp` directory (`1777`) in `docker.io/pgsty/silo-console:v2.8.5`, and `silo-console usage-worker` accepts `--certs-dir` while counting `CONSOLE_USAGE_SCAN_TIMEOUT` across active listing slices rather than queue wait time ([Usage scans](/administration/console/managing-objects/#usage-scans)).

Local-proxy source attribution ([#147](https://github.com/pgsty/silo/issues/147)) and embedded WebSocket connection limits ([#148](https://github.com/pgsty/silo/issues/148)) apply in current SILO releases as described below.

### Proxy source addresses {#trusted-proxies}

Embedded Console uses `MINIO_API_TRUSTED_PROXIES`; `CONSOLE_TRUSTED_PROXIES` remains standalone-only. Client attribution affects `aws:SourceIp` policies and WebSocket limits.

| Setting               | Trusted Console TCP peers                                        | Forwarded-chain entries skipped |
| --------------------- | ---------------------------------------------------------------- | ------------------------------- |
| Unset or blank        | Loopback (`127.0.0.0/8`, `::1`, including IPv4-mapped addresses) | None                            |
| IP/CIDR list          | Loopback plus listed peers                                       | Explicit list entries only      |
| `none` / `off`        | None                                                             | None                            |
| Invalid or unreadable | Startup error                                                    | None                            |
{.wide .expand}

Separate list entries with commas, semicolons or whitespace. Specify the actual peer addresses of proxies on other hosts or containers. Local proxies need no setting, but must sanitize forwarded source headers: this behavior trusts local processes. A loopback address inside a header does not automatically become a trusted hop. Standalone Console still requires explicit proxy trust.

The Server's S3 policy is unchanged. With `none`/`off`, S3 also ignores the browser address forwarded by embedded Console, so IP policies through Console see the internal peer. WebSocket Origin checks still require a matching authority; loopback trust alone does not allow arbitrary origins.

### WebSocket connection limits {#websocket-limits}

Set these variables in the Server environment or `MINIO_CONFIG_ENV_FILE`:

| Variable                                          | Default |
| ------------------------------------------------- | ------- |
| `CONSOLE_WS_MAX_CONNECTIONS`                      | 1024    |
| `CONSOLE_WS_MAX_CONNECTIONS_PER_CLIENT`           | 256     |
| `CONSOLE_WS_MAX_ANONYMOUS_CONNECTIONS`            | 64      |
| `CONSOLE_WS_MAX_ANONYMOUS_CONNECTIONS_PER_CLIENT` | 8       |
{.wide .expand}

Public browsing uses one WebSocket per tab. NAT clients share an address; IPv6 clients share a budget per /64. For example, set `CONSOLE_WS_MAX_ANONYMOUS_CONNECTIONS_PER_CLIENT=16` to allow more anonymous tabs from one address. Defaults and authenticated capacity reservations remain unchanged.

Values must be integers from 1 to 1048576. Each anonymous cap must be strictly below its corresponding shared cap, and the anonymous per-client cap must not exceed the anonymous total. Unset uses the default; explicitly blank values, literal `env://` references and invalid relationships are errors. Configuration errors exit Server before Console serves requests, although the S3 listener may already have started. Other `CONSOLE_*` operator overrides are still cleared and derived from Server configuration.

## Object sharing {#object-sharing}

> [!NOTE]
> **Console v2.4.1:** [#56](https://github.com/pgsty/silo-console/pull/56) implements the boundary below, released in [v2.4.1](/release/console/2.4.1/). [Server #209](https://github.com/pgsty/silo/pull/209) integrates the corresponding embedded behavior. See the [component notes](/compatibility/versions/#console-sharing).

The fix requires no new setting. Its request restrictions always apply, and normal sharing remains available. `CONSOLE_SHARE_MINIO_URL` continues to select only the generated link format. The anonymous proxy is limited to object-content GET requests:

| Allowed                                                                          | Rejected                                                                                                                                           |
| -------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------- |
| Configured S3 scheme, host and effective port                                    | Other origins, URL user information and fragments                                                                                                  |
| `/valid-bucket/nonempty-object-key`                                              | Root/bucket-only requests, `minio` and `.minio.sys*` system paths, dot path components                                                             |
| Signatures, session tokens, versions, object parts and download response options | Query-selected operations: `acl`, `tagging`, `retention`, `legal-hold`, `attributes`, `uploadId`, `lambdaArn`, `torrent`; malformed query encoding |
| Direct backend responses                                                         | All 3xx return 502 without following the redirect or forwarding `Location`                                                                         |
{.wide .expand}

S3 continues to enforce authorization: unsigned public objects are allowed by their policies; private objects require valid authorization. Original URL encoding and signature parameters are preserved. Manual proxying of bucket listings, object subresources or downloads that depend on redirects no longer works through this endpoint.

The access boundary applies whenever sharing is available. A prototype included
`CONSOLE_SHARE_ENABLED=off`, but that switch and its frontend and embedded-Server
plumbing were removed: disabling an entire feature is a separate product
requirement, while the proxy must enforce its scope without extra configuration.
`CONSOLE_SHARE_MINIO_URL` therefore remains a link-format setting, not an access
control. Requiring signature-shaped parameters would not protect public metrics,
and a separate Console MAC or link registry is not needed for this bounded object
download contract. The encoded URL is not authenticated as Console-issued.

These checks add local parsing and comparisons, without extra S3/IAM requests,
stored tokens, new signing keys or whole-object buffering. New query-selected S3
operations must be reviewed against the deny list and regression tests. The
[issue decision record](https://github.com/pgsty/silo-console/issues/52) documents
the threat model, alternatives and compatibility tradeoffs. Thanks to
[Jiri Pejchal (@jiri-pejchal)](https://github.com/jiri-pejchal) for reporting the
internal-metrics exposure.

## Console settings reference {#settings-reference}

> [!NOTE]
> **Upstream MinIO change: RELEASE.2025-05-24T17-08-30Z**
>
> Upstream MinIO reduced its Console to object browsing. SILO Console retains the administrative interface, including user management; see [Console compatibility](/compatibility/console/).
>
> The inherited settings below must be interpreted for the deployed Server and Console versions.

This page covers settings that manage access and behavior for the MinIO Console.

You can establish or modify settings by defining:

- an *environment variable* on the host system prior to starting or restarting the MinIO Server. Refer to your operating system’s documentation for how to define an environment variable.
- a *configuration setting* using [`mc admin config set`](/reference/minio-mc-admin/mc-admin-config/#mc.admin.config.set).

If you define both an environment variable and the similar configuration setting, MinIO uses the environment variable value.

Some settings have only an environment variable or a configuration setting, but not both.

> [!WARNING]
> **Important**
>
> Each configuration setting controls fundamental MinIO behavior and functionality. MinIO **strongly recommends** testing configuration changes in a lower environment, such as DEV or QA, before applying to production.

## Browser Settings {#browser-settings}

The following settings control behavior for the embedded MinIO Console.

### MinIO Console {#minio-console}

*Optional*

{{< tabs group="environment-variable-configuration-setting" >}}
{{< tab label="Environment Variable" value="environment-variable" >}}
##### `MINIO_BROWSER` {#envvar.MINIO_BROWSER}

*envvar*

Specify `off` to disable the embedded MinIO Console.
{{< /tab >}}
{{< tab label="Configuration Setting" value="configuration-setting" >}}
This setting does not have a configuration variable setting. Use the Environment Variable instead.
{{< /tab >}}
{{< /tabs >}}

### Animation {#animation}

*Optional*

{{< tabs group="environment-variable-configuration-setting" >}}
{{< tab label="Environment Variable" value="environment-variable" >}}
##### `MINIO_BROWSER_LOGIN_ANIMATION` {#envvar.MINIO_BROWSER_LOGIN_ANIMATION}

*envvar*

> [!NOTE]
> **Added: MinIO**
>
> Server RELEASE.2023-05-04T21-44-30Z

Specify `off` to disable the animated login screen for the MinIO Console. Defaults to `on`.
{{< /tab >}}
{{< tab label="Configuration Setting" value="configuration-setting" >}}
This setting does not have a configuration variable setting. Use the Environment Variable instead.
{{< /tab >}}
{{< /tabs >}}

### Browser Redirect {#browser-redirect}

*Optional*

{{< tabs group="environment-variable-configuration-setting" >}}
{{< tab label="Environment Variable" value="environment-variable" >}}
##### `MINIO_BROWSER_REDIRECT` {#envvar.MINIO_BROWSER_REDIRECT}

*envvar*

> [!NOTE]
> **Added: MinIO**
>
> Server RELEASE.2023-09-16T01-01-47Z

Specify whether requests from a web browser automatically redirect to the Console address. Defaults to `true`.
{{< /tab >}}
{{< tab label="Configuration Setting" value="configuration-setting" >}}
This setting does not have a configuration variable setting. Use the Environment Variable instead.
{{< /tab >}}
{{< /tabs >}}

### Browser Redirect URL {#browser-redirect-url}

*Optional*

{{< tabs group="environment-variable-configuration-setting" >}}
{{< tab label="Environment Variable" value="environment-variable" >}}
##### `MINIO_BROWSER_REDIRECT_URL` {#envvar.MINIO_BROWSER_REDIRECT_URL}

*envvar*

Specify the Fully Qualified Domain Name (FQDN) the MinIO Console listens for incoming connections on.

If you want to host the MinIO Console exclusively from a reverse-proxy service, you must specify the hostname managed by that service.

For example, consider a reverse proxy configured to route `https://example.net/minio/` to the MinIO Console. You must set this environment variable to match that hostname for the Console to both listen and respond to requests using that hostname.

If you omit this variable, the Console listens and responds to all IP addresses or hostnames associated to the host machine on which the MinIO Server runs.
{{< /tab >}}
{{< tab label="Configuration Setting" value="configuration-setting" >}}
This setting does not have a configuration variable setting. Use the Environment Variable instead.
{{< /tab >}}
{{< /tabs >}}

### Session Duration {#session-duration}

*Optional*

{{< tabs group="environment-variable-configuration-setting" >}}
{{< tab label="Environment Variable" value="environment-variable" >}}
##### `MINIO_BROWSER_SESSION_DURATION` {#envvar.MINIO_BROWSER_SESSION_DURATION}

*envvar*

> [!NOTE]
> **Added: MinIO**
>
> Server RELEASE.2023-08-23T10-07-06Z

Specify the duration of a browser session for working with the MinIO Console.

MinIO supports the following units of time measurement:

- `s` - seconds, “60s”
- `m` - minutes, “60m”
- `h` - hours, “24h”
- `d` - days, “7d”

Defaults to `12h`.
{{< /tab >}}
{{< tab label="Configuration Setting" value="configuration-setting" >}}
This setting does not have a configuration variable setting. Use the Environment Variable instead.
{{< /tab >}}
{{< /tabs >}}

### Log Query URL {#log-query-url}

*Optional*

{{< tabs group="environment-variable-configuration-setting" >}}
{{< tab label="Environment Variable" value="environment-variable" >}}
##### `MINIO_LOG_QUERY_URL` {#envvar.MINIO_LOG_QUERY_URL}

*envvar*

Specify the URL of a PostgreSQL service to which MinIO writes [Audit logs](/operations/monitoring/minio-logging/#minio-logging-publish-audit-logs). The embedded MinIO Console provides a Log Search tool that allows querying the PostgreSQL service for collected logs.
{{< /tab >}}
{{< tab label="Configuration Setting" value="configuration-setting" >}}
This setting does not have a configuration variable setting. Use the Environment Variable instead.
{{< /tab >}}
{{< /tabs >}}

### Content Security Policy {#content-security-policy}

*Optional*

Configure MinIO Console to generate a [Content-Security-Policy](https://en.wikipedia.org/wiki/Content_Security_Policy) header in HTTP responses. Defaults to `default-src 'self' 'unsafe-eval' 'unsafe-inline';`

{{< tabs group="environment-variable-configuration-setting" >}}
{{< tab label="Environment Variable" value="environment-variable" >}}
##### `MINIO_BROWSER_CONTENT_SECURITY_POLICY` {#envvar.MINIO_BROWSER_CONTENT_SECURITY_POLICY}

*envvar*

```shell
export MINIO_BROWSER_CONTENT_SECURITY_POLICY="default-src 'self' 'unsafe-eval' 'unsafe-inline';"
```
{{< /tab >}}
{{< tab label="Configuration Setting" value="configuration-setting" >}}
##### `browser csp_policy` {#mc-conf.browser.csp_policy}

*mc-conf*

```shell
mc admin config set browser \
   csp_policy="default-src 'self' 'unsafe-eval' 'unsafe-inline';" \
   [ARGUMENT=VALUE ...]
```
{{< /tab >}}
{{< /tabs >}}

### Strict Transport Security {#strict-transport-security}

*Optional*

Configure MinIO console to generate a [Strict-Transport-Security](https://en.wikipedia.org/wiki/HTTP_Strict_Transport_Security) header in HTTP responses.

To generate the header, you **must** set a duration using either [`MINIO_BROWSER_HSTS_SECONDS`](#envvar.MINIO_BROWSER_HSTS_SECONDS) or [`hsts_seconds`](#mc-conf.browser.hsts_seconds). Other HSTS settings are optional.

{{< tabs group="environment-variables-configuration-settings" >}}
{{< tab label="Environment Variables" value="environment-variables" >}}
##### `MINIO_BROWSER_HSTS_SECONDS` {#envvar.MINIO_BROWSER_HSTS_SECONDS}

*envvar*

The `max_age` the configured policy remains in effect, in seconds. Defaults to `0`, disabled. You **must** configure a *non-zero* duration to enable the `Strict-Transport-Security` header.

```shell
export MINIO_BROWSER_HSTS_SECONDS=31536000
```

##### `MINIO_BROWSER_HSTS_INCLUDE_SUB_DOMAINS` {#envvar.MINIO_BROWSER_HSTS_INCLUDE_SUB_DOMAINS}

*envvar*

Set to `on` to also apply the configured HSTS policy to all MinIO Console subdomains. Defaults to `off`.

```shell
export MINIO_BROWSER_HSTS_INCLUDE_SUB_DOMAINS="on"
```

##### `MINIO_BROWSER_HSTS_PRELOAD` {#envvar.MINIO_BROWSER_HSTS_PRELOAD}

*envvar*

Set to `on` to direct the client browser to add the MinIO Console domain to its HSTS preload list. Defaults to `off`.

```shell
export MINIO_BROWSER_HSTS_PRELOAD="on"
```
{{< /tab >}}
{{< tab label="Configuration Settings" value="configuration-settings" >}}
The following configuration settings require a service restart to take effect. To restart the service, use [`mc admin service restart`](/reference/minio-mc-admin/mc-admin-service/#mc.admin.service.restart).

##### `browser hsts_seconds` {#mc-conf.browser.hsts_seconds}

*mc-conf*

The `max_age` the configured policy remains in effect, in seconds. Defaults to `0`, disabled. You **must** configure a *non-zero* duration to enable the `Strict-Transport-Security` header.

```shell
mc admin config set browser \
   hsts_seconds="31536000" \
   [ARGUMENT=VALUE ...]
```

##### `browser hsts_include_subdomains` {#mc-conf.browser.hsts_include_subdomains}

*mc-conf*

Set to `on` to also apply the configured HSTS policy to all MinIO Console subdomains. Defaults to `off`.

```shell
mc admin config set browser \
   hsts_include_subdomains="on" \
   hsts_seconds="31536000" \
   [ARGUMENT=VALUE ...]
```

##### `browser hsts_preload` {#mc-conf.browser.hsts_preload}

*mc-conf*

Set to `on` to direct the client browser to add the MinIO Console domain to its HSTS preload list. Defaults to `off`.

```shell
mc admin config set browser \
   hsts_preload="on" \
   hsts_seconds="31536000" \
   [ARGUMENT=VALUE ...]
```
{{< /tab >}}
{{< /tabs >}}

#### Examples {#examples}

The following examples show the rendered header for the given configuration settings. The equivalent environment variables generate the same result. All examples use a value of `31536000`, which is the number of seconds in a calendar year (365 days).

`hsts_seconds`

> ```shell
> mc admin config set ALIAS browser hsts_seconds=31536000
> ```
>
> ```shell
> Strict-Transport-Security: max-age=31536000
> ```

`hsts_include_subdomains`

> ```shell
> mc admin config set ALIAS browser hsts_seconds=31536000 hsts_include_subdomains=on
> ```
>
> ```shell
> Strict-Transport-Security: max-age=31536000; includeSubDomains
> ```

`hsts_preload`

> ```shell
> mc admin config set ALIAS browser hsts_seconds=31536000 hsts_include_subdomains=on hsts_preload=on
> ```
>
> ```shell
> Strict-Transport-Security: max-age=31536000; includeSubDomains; preload
> ```

### Referrer Policy {#referrer-policy}

*Optional*

Configure MinIO Console to generate a [Referrer-Policy](https://www.w3.org/TR/referrer-policy/) header in HTTP responses. Defaults to `strict-origin-when-cross-origin`.

{{< tabs group="environment-variable-configuration-setting" >}}
{{< tab label="Environment Variable" value="environment-variable" >}}
##### `MINIO_BROWSER_REFERRER_POLICY` {#envvar.MINIO_BROWSER_REFERRER_POLICY}

*envvar*

```shell
export MINIO_BROWSER_REFERRER_POLICY="strict-origin-when-cross-origin"
```
{{< /tab >}}
{{< tab label="Configuration Setting" value="configuration-setting" >}}
##### `browser referrer_policy` {#mc-conf.browser.referrer_policy}

*mc-conf*

```shell
mc admin config set browser \
   referrer_policy="strict-origin-when-cross-origin" \
   [ARGUMENT=VALUE ...]
```
{{< /tab >}}
{{< /tabs >}}

## Prometheus Settings {#prometheus-settings}

The following settings manage how MinIO interacts with your Prometheus service.

### Prometheus URL {#prometheus-url}

*Optional*

{{< tabs group="environment-variable-configuration-setting" >}}
{{< tab label="Environment Variable" value="environment-variable" >}}
##### `MINIO_PROMETHEUS_URL` {#envvar.MINIO_PROMETHEUS_URL}

*envvar*

Specify the URL for a Prometheus service configured to [scrape MinIO metrics](/operations/monitoring/collect-minio-metrics-using-prometheus/#minio-metrics-collect-using-prometheus).

The MinIO Console populates the **Dashboard** with cluster metrics using the `minio-job` Prometheus scraping job.

If you are using a standalone MinIO Console process, this variable corresponds with `CONSOLE_PROMETHEUS_URL`.
{{< /tab >}}
{{< tab label="Configuration Setting" value="configuration-setting" >}}
This setting does not have a configuration variable setting. Use the Environment Variable instead.
{{< /tab >}}
{{< /tabs >}}

### Prometheus Job ID {#prometheus-job-id}

*Optional*

{{< tabs group="environment-variable-configuration-setting" >}}
{{< tab label="Environment Variable" value="environment-variable" >}}
##### `MINIO_PROMETHEUS_JOB_ID` {#envvar.MINIO_PROMETHEUS_JOB_ID}

*envvar*

Specify the custom Prometheus job ID used for [scraping MinIO metrics](/operations/monitoring/collect-minio-metrics-using-prometheus/#minio-metrics-collect-using-prometheus).

MinIO defaults to `minio-job`.

If you are using a standalone MinIO Console process, this variable corresponds with `CONSOLE_PROMETHEUS_JOB_ID`.
{{< /tab >}}
{{< tab label="Configuration Setting" value="configuration-setting" >}}
This setting does not have a configuration variable setting. Use the Environment Variable instead.
{{< /tab >}}
{{< /tabs >}}

### Prometheus Auth Token {#prometheus-auth-token}

*Optional*

{{< tabs group="environment-variable-configuration-setting" >}}
{{< tab label="Environment Variable" value="environment-variable" >}}
##### `MINIO_PROMETHEUS_AUTH_TOKEN` {#envvar.MINIO_PROMETHEUS_AUTH_TOKEN}

*envvar*

Specify the [basic auth token](https://prometheus.io/docs/guides/basic-auth/) the Console should use to connect to a Prometheus service.

For example, a basic auth token you might use could resemble the following:

```text
eyJhbGciOiJIUzUxMiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJwcm9tZXRoZXVzIiwic3ViIjoibWluaW8iLCJleHAiOjQ4NTAwMzg0MDJ9.GZCKR3d0FH2TCvNHSd39HaVfSuQVVV0s8glICBDmhT51V6CQ_hw8gTYlKHJmcpR8aHkqiJwCqcYJhaMmqwe00XY
```

If you are using a standalone MinIO Console process, this variable corresponds with `CONSOLE_PROMETHEUS_AUTH_TOKEN`.
{{< /tab >}}
{{< tab label="Configuration Setting" value="configuration-setting" >}}
This setting does not have a configuration variable setting. Use the Environment Variable instead.
{{< /tab >}}
{{< /tabs >}}
