---
title: "Silo 服务端（silo）"
url: "/zh/reference/minio-server/"
weight: 30
aliases:
  - "/reference/minio-server/minio-server/"
icon: fa-solid fa-database
upstream_link: https://github.com/minio/docs/blob/35f2bb81280a3573c64947e8bd979e2c7026d2dd/source/reference/minio-server/minio-server.rst
upstream_modified: true
---

<a id="minio" data-td-print-local></a>

<a id="command-minio"></a>

<a id="minio-server" data-td-print-local></a>

## Silo 服务端 {#id1}

[`silo server`](#command-minio.server) 命令用于启动 SILO 服务端进程。官方可执行文件名为 `silo`；本页保留历史 URL 和锚点，以保持已有文档链接有效：

```shell
silo server /mnt/disk{1...4}
```

有关在裸金属环境中部署 [`silo server`](#command-minio.server) 的示例，请参阅 [安装与管理](/zh/operations/deployments/installation/#minio-installation)。

有关在 Kubernetes 环境中部署 [`silo server`](#command-minio.server) 的示例，请参阅 [部署 Silo Tenant](/zh/operations/deployments/k8s-deploy-minio-tenant-on-kubernetes/#minio-k8s-deploy-minio-tenant)。

<a id="id2" data-td-print-local></a>
<a id="minio-server-parameters"></a>

### 语法 {#command-minio.server}

启动 `silo` 服务端进程。

该命令语法如下：

```shell
silo server [FLAGS] HOSTNAME/DIRECTORIES [HOSTNAME/DIRECTORIES..]
```

该命令接受以下参数：

##### `HOSTNAME` {#minio.server.HOSTNAME}

*mc-cmd*

[`silo server`](#command-minio.server) 进程的主机名。

对于单机部署，此字段为 *可选*。 仅使用 [`DIRECTORIES`](#minio.server.DIRECTORIES) 参数即可启动一个单机 [`server`](#command-minio.server) 进程。

对于分布式部署，请指定部署中每个 [`silo server`](#command-minio.server) 的主机名。 这一组 [`silo server`](#command-minio.server) 进程共同表示一个 [服务器池](/zh/operations/concepts/#minio-intro-server-pool)。

[`HOSTNAME`](#minio.server.HOSTNAME) 支持扩展记法 `{x...y}`，用于表示按顺序排列的一组主机名。单个池也可以显式列出端点；通过命令行添加多个池时，每个池参数都需要使用扩展记法。

例如，`https://minio{1...4}.example.net` 会扩展为：

- `https://minio1.example.net`
- `https://minio2.example.net`
- `https://minio3.example.net`
- `https://minio4.example.net`

你必须在 服务器池 中每台主机上，使用 *相同* 的 [`HOSTNAME`](#minio.server.HOSTNAME) 和 [`DIRECTORIES`](#minio.server.DIRECTORIES) 组合来运行 [`silo server`](#command-minio.server) 命令。

使用扩展记法时，每个以空格分隔的 `HOSTNAME/DIRECTORIES` 参数定义一个服务器池，池内再划分纠删码集合。有关服务器池的更多信息，请参阅 [服务器池](/zh/operations/concepts/#minio-intro-server-pool)。

##### `DIRECTORIES` {#minio.server.DIRECTORIES}

*mc-cmd*

*Required*

[`silo server`](#command-minio.server) 进程用作存储后端的目录或驱动器。

[`DIRECTORIES`](#minio.server.DIRECTORIES) 支持扩展记法 `{x...y}`，用于表示按顺序排列的一组文件夹或驱动器。例如，`/mnt/disk{1...4}` 会扩展为：

- `/mnt/disk1`
- `/mnt/disk2`
- `/mnt/disk3`
- `/mnt/disk4`

首次启动 [`silo`](#command-minio.server) 进程时，[`DIRECTORIES`](#minio.server.DIRECTORIES) 路径 *必须* 为空。

SILO 至少使用 2 个驱动器或目录端点即可启用 [纠删码](/zh/operations/concepts/erasure-coding/#minio-erasure-coding)。双盘集合默认采用 `EC:1`，即 1 个数据分片和 1 个校验分片，读仲裁为 1，写仲裁为 2。运行中失去一盘后，只要剩余盘上的对象数据和元数据完好，仍可读取既有对象，但无法继续写入。单盘部署使用 `EC:0`，不提供纠删码冗余。

> [!WARNING]
> **重要**
>
> Silo 建议使用本地直连驱动器，即 [`DIRECTORIES`](#minio.server.DIRECTORIES) 路径指向主机上的各个驱动器。除非已验证完整技术栈，应避免把网络附加存储用作主对象数据存储，因为其网络延迟和故障语义与本地直连存储不同。
>
> 在开发或评估场景中，你可以在单个物理卷上指定多个逻辑目录或分区，以便在部署中启用纠删码。
>
> 对于生产环境，**不要** 把同一物理磁盘上的多个逻辑目录或分区当作独立故障域。表面上的驱动器数量不能提供物理磁盘冗余。

##### `--config` {#minio.server.-config}

*mc-cmd*

*Optional*

指定 YAML 服务端配置文件路径（支持 `version: v1` 或 `version: v2`）。也可通过 `MINIO_CONFIG` 环境变量指定该路径。

该 YAML 配置文件可定义存储池、网络监听地址（`--address`、`--console-address`）、TLS 证书目录（`--certs-dir`）、根凭据以及 FTP 或 SFTP 监听器选项。当 YAML 文件已定义存储池时，可在命令行中省略 `HOSTNAME/DIRECTORIES`。

##### `--address` {#minio.server.-address}

*mc-cmd*

*Optional*

将 [`silo`](#command-minio.server) server 进程绑定到特定网络地址和端口号。 将地址和端口指定为 `ADDRESS:PORT`，其中 `ADDRESS` 是 IP 地址或主机名，`PORT` 是主机系统上有效且开放的端口。 MinIO 同时支持 IPv4 和 IPv6 寻址，前提是指定地址可路由且可解析。

若要为主机上配置的所有 IP 地址或主机名修改端口号，仅指定 `:PORT` 即可，其中 `PORT` 是主机上有效且开放的端口。

> [!NOTE]
> **变更: RELEASE.2023-01-02T09-40-09Z**
>
> 你可以通过配置 hosts 文件，让 MinIO 仅监听特定 IP。 例如，如果机器的 */etc/hosts* 文件包含以下内容：
>
> ```shell
> 127.0.1.1       minioip
> 127.0.1.2       minioip
> ```
>
> 类似下面的命令会在两个已配置 IP 地址的 `9000` 端口上监听 API 调用。
>
> ```shell
> silo server --address "minioip:9000" ~/miniodirectory
> ```

若省略该参数，[`silo`](#command-minio.server) 会绑定到主机上所有已配置 IPv4 地址、IPv6 地址和主机名的 `9000` 端口。

##### `--console-address` {#minio.server.-console-address}

*mc-cmd*

*Optional*

为内置 MinIO Console 指定静态端口。

省略时，MinIO 会在 server 启动时生成动态端口。 MinIO server 会将该端口输出到系统日志。

##### `--ftp` {#minio.server.-ftp}

*mc-cmd*

*Optional*

启用并配置 File Transfer Protocol（`FTP`）或 File Transfer Protocol over SSL/TLS（`FTPS`）服务器。 多次使用该 flag 可按键值对指定地址端口、被动端口范围或 TLS 证书与密钥。

有效键如下：

- `address` 设置本地控制连接的监听地址与端口，例如 `--ftp="address=:8021"`。
- [SILO 20261216](/zh/release/silo/20261216/#configuration) 支持可选的 `public-ip`。在 NAT 后部署时，用它设置 PASV 应答通告的外部 IPv4 地址，例如 `--ftp="public-ip=192.0.2.10"`。请将示例地址替换为客户端可达的地址。EPSV 应答只包含端口。另行映射被动模式的端口范围。
- *(Optional)* `passive-port-range`，用于限制服务器可用于传输数据的端口范围，例如防火墙规则较严格、限制 FTP 服务器可为连接请求端口时
- *(Optional)* `tls-private-key`，用于指定用户私钥路径，以便通过 TLS 访问 MinIO 部署

  与 `tls-public-cert` 配合使用。
- *(Optional)* `tls-public-cert`，用于指定证书路径，以便通过 TLS 访问 MinIO 部署

  与 `tls-private-key` 配合使用。

对于已启用 TLS 的 MinIO 部署，省略 `tls-private-key` 和 `tls-public-key`，可让 MinIO 使用部署默认 TLS 密钥。 更多信息请参阅 [网络加密（TLS）](/zh/operations/network-encryption/#minio-tls)。 仅当你要使用与 MinIO 默认值不同的一组 TLS 证书和密钥时，才需要指定证书与私钥（例如使用不同域名）。

例如：

```shell
silo server http://server{1...4}/disk{1...4} \
--ftp="address=:8021"                         \
--ftp="passive-port-range=30000-40000"        \
--ftp="tls-private-key=path/to/private.key"   \
--ftp="tls-public-cert=path/to/public.crt"    \
...
```

##### `--sftp` {#minio.server.-sftp}

*mc-cmd*

*Optional*

启用并配置 SSH File Transfer Protocol（`SFTP`）服务器。 可多次使用以指定所需的每个键值对。

下表列出有效键。

<table>
  <thead>
    <tr>
      <th><p>键</p></th>
      <th><p>说明</p></th>
      <th><p>有效值</p></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><p><code>address</code></p></td>
      <td><p>用于连接到 SFTP 的端口。</p></td>
      <td><p>任意有效端口号，通常为 <code>8022</code>。</p></td>
    </tr>
    <tr>
      <td><p><code>ssh-private-key</code></p></td>
      <td><p>用户私钥文件路径。</p></td>
      <td><p>用于密钥文件的绝对路径，或相对于当前位置的相对路径。</p></td>
    </tr>
    <tr>
      <td><p><code>trusted-user-ca-key</code></p></td>
      <td><p>指定一个文件，其中包含受信任证书颁发机构的公钥，该机构可对用于身份验证的用户证书签名。
文件必须包含 <a href="https://man.openbsd.org/ssh-keygen#CERTIFICATES">user principals list</a>，且列表必须包含可使用该密钥进行身份验证的用户。</p></td>
      <td><p>用户受信任证书颁发机构公钥文件的绝对路径，或相对于当前位置的相对路径。</p></td>
    </tr>
    <tr>
      <td><p><code>pub-key-algos</code></p></td>
      <td><p>以逗号分隔的公钥算法列表。</p></td>
      <td><pre><code class="language-text">ssh-ed25519
sk-ssh-ed25519@openssh.com
sk-ecdsa-sha2-nistp256@openssh.com
ecdsa-sha2-nistp256
ecdsa-sha2-nistp384
ecdsa-sha2-nistp521
rsa-sha2-256
rsa-sha2-512
ssh-rsa
ssh-dss</code></pre></td>
    </tr>
    <tr>
      <td><p><code>kex-algos</code></p></td>
      <td><p>按优先级顺序排列的、以逗号分隔的密钥交换算法列表。</p></td>
      <td><pre><code class="language-text">curve25519-sha256
curve25519-sha256@libssh.org
ecdh-sha2-nistp256
ecdh-sha2-nistp384
ecdh-sha2-nistp521
diffie-hellman-group14-sha256
diffie-hellman-group16-sha512
diffie-hellman-group14-sha1
diffie-hellman-group1-sha1</code></pre></td>
    </tr>
    <tr>
      <td><p><code>cipher-algos</code></p></td>
      <td><p>以逗号分隔的支持的加密算法列表</p></td>
      <td><pre><code class="language-text">aes128-ctr
aes192-ctr
aes256-ctr
aes128-gcm@openssh.com
aes256-gcm@openssh.com
chacha20-poly1305@openssh.com
arcfour256
arcfour128
arcfour
aes128-cbc
3des-cbc</code></pre></td>
    </tr>
    <tr>
      <td><p><code>mac-algos</code></p></td>
      <td><p>按优先级顺序排列的、以逗号分隔的 MAC 算法列表。
基于 <a href="https://www.rfc-editor.org/rfc/rfc4253">RFC 4253 section 6.4</a>，但 <code>hmac-md5</code> 变体除外（已终止生命周期）。</p></td>
      <td><pre><code class="language-text">hmac-sha2-256-etm@openssh.com
hmac-sha2-512-etm@openssh.com
hmac-sha2-256
hmac-sha2-512
hmac-sha1
hmac-sha1-96</code></pre></td>
    </tr>
    <tr>
      <td><p><code>disable-password-auth</code></p></td>
      <td><p>禁用密码认证。</p></td>
      <td><p><code>true</code></p></td>
    </tr>
  </tbody>
</table>

例如：

```shell
silo server http://server{1...4}/disk{1...4}                                 \
--sftp="address=:8022" --sftp="ssh-private-key=/home/miniouser/.ssh/id_rsa"   \
--sftp="kex-algos=diffie-hellman-group14-sha256,curve25519-sha256@libssh.org" \
...
```

##### `--certs-dir, -S` {#minio.server.-certs-dir}

*mc-cmd*

*Optional*

指定包含证书的文件夹路径，[`silo`](#command-minio) 进程使用该路径中的证书配置 TLS/SSL 连接。

指定文件夹的内容必须符合 [default path structure](/zh/operations/network-encryption/#minio-tls-user-generated)。 例如，`--certs-dir /etc/silo/certs` 的路径内容应类似如下：

```shell
/etc/silo/certs
  private.key
  public.crt
  domain.tld/
    private.key
    public.crt
  CAs/
    full-chain-ca.crt
```

未显式指定目录时，新安装使用：

- Linux/macOS：`${HOME}/.silo/certs`
- Windows：`%USERPROFILE%\.silo\certs`

如果用户主目录中只有旧的 `.minio` 目录而没有 `.silo`，SILO 会继续使用 `.minio/certs`。两者都存在时使用 `.silo/certs`，并输出警告。对于服务账户，建议显式配置 `--certs-dir`，避免依赖交互用户的主目录。

[SILO 20261109](/zh/release/silo/20261109/)（`RELEASE.2026-11-09T00-00-00Z`）仍接受已弃用的 `--config-dir` / `-C` 参数。使用该参数且未设置 `--certs-dir` 时，证书目录为 `<config-dir>/certs`；显式 `--certs-dir` 优先。上游 MinIO 某些版本移除此参数的说明不能直接套用于 SILO。

有关 TLS 配置的更多信息，请参阅 [网络加密（TLS）](/zh/operations/network-encryption/#minio-tls)。

##### `--quiet` {#minio.server.-quiet}

*mc-cmd*

*Optional*

禁用启动信息输出。

##### `--anonymous` {#minio.server.-anonymous}

*mc-cmd*

*Optional*

在日志中隐藏敏感信息。

##### `--json` {#minio.server.-json}

*mc-cmd*

*Optional*

以 `JSON` 格式输出 server 日志和启动信息。

> [!NOTE]
> **说明**
>
> 你可以通过在 [`MINIO_OPTS`](/zh/reference/minio-server/settings/core/#envvar.MINIO_OPTS) 环境变量中设置上述任意 `minio` 参数来定义它们。 该变量的值是一个字符串，包含你希望在启动 MinIO Server 时设置的上述参数及其对应取值。

## Silo 健康检查 {#command-silo.healthcheck}

`silo healthcheck` 子命令用于探测 SILO 服务端健康检查端点，并通过进程退出码报告探测结果。容器镜像、编排平台及维护脚本可直接运行 `silo healthcheck`，无需依赖 `curl` 等外部 HTTP 工具。

### 语法 {#silo.healthcheck.syntax}

```shell
silo healthcheck [FLAGS] [CHECK]
```

##### `CHECK` {#silo.healthcheck.CHECK}

*Optional*

选择要探测的健康检查端点。省略时，`silo healthcheck` 默认执行 `live` 检查。

| 检查项         | 端点                         | 说明                                                                              |
| -------------- | ---------------------------- | --------------------------------------------------------------------------------- |
| `live`         | `/minio/health/live`         | 默认检查项。确认 HTTP 监听器正在处理请求，不访问任何外部系统。                    |
| `ready`        | `/minio/health/ready`        | 检查本节点及已配置的 KMS 和 `etcd`。20261216 还检查初始化状态及本地写入与锁仲裁。 |
| `cluster`      | `/minio/health/cluster`      | 检查所有纠删码集合上的集群级写仲裁状态。                                          |
| `cluster-read` | `/minio/health/cluster/read` | 检查所有纠删码集合上的集群级读仲裁状态。                                          |
{.wide .expand}

[20261216 的就绪检查](/zh/operations/monitoring/healthcheck-probe/#node-readiness)中，`live` 用于存活探测，`ready` 用于决定是否接入业务流量。请逐台直连检查。维护期间停止下一台节点前，还要检查磁盘恢复情况、维护探测结果和实际业务读写。单独通过 `ready` 无法确认剩余冗余。

##### `--address` {#silo.healthcheck.-address}

*Optional*

探测绑定到 `ADDRESS:PORT` 的服务端（环境变量 `MINIO_ADDRESS`，默认值为 `:9000`）。主机部分为空时默认探测 `127.0.0.1`，并在证书目录中同时存在 `public.crt` 与 `private.key` 时自动选用 `https`。

##### `--url` {#silo.healthcheck.-url}

*Optional*

探测显式指定的 `http://HOST:PORT` 或 `https://HOST:PORT` 基础 URL（环境变量 `MINIO_HEALTHCHECK_URL`），而不再根据 `--address` 与 `--certs-dir` 推导目标地址。

##### `--maintenance` {#silo.healthcheck.-maintenance}

*Optional*

仅可与 `cluster` 检查配合使用。向请求追加 `?maintenance=true`，检查将当前目标节点下线是否仍能维持写仲裁。当服务端返回 HTTP `412 Precondition Failed` 时，进程以状态码 `1` 退出。

##### `--timeout` {#silo.healthcheck.-timeout}

*Optional*

设置单次探测的总超时时间。`live` 与 `ready` 默认值为 `5s`；`cluster` 与 `cluster-read` 默认值为 `15s`。

##### `--certs-dir, -S` {#silo.healthcheck.-certs-dir}

*Optional*

指定未设置 `--url` 时用于检测 HTTPS 的证书目录路径（环境变量 `MINIO_CERTS_DIR`）。未指定 `--certs-dir` 但设置了 `--config-dir` 时，`silo healthcheck` 会检查 `<config-dir>/certs`。

##### `--json` {#silo.healthcheck.-json}

*Optional*

输出单个 JSON 对象，包含 `check`、`healthy`、`status`、`durationMs`、`serverStatus`、`writeQuorum`、`readQuorum`、`healingDrives` 和 `error` 字段。

##### `--quiet, -q` {#silo.healthcheck.-quiet}

*Optional*

探测健康时抑制标准输出。

### 行为与退出码 {#silo.healthcheck.behavior}

`silo healthcheck` 发送匿名 `GET` 请求，绕过 `HTTP_PROXY` 与 `HTTPS_PROXY`，并跳过 TLS 证书校验，以与 kubelet 的 HTTPS 探针行为保持一致。当目标端点返回 HTTP `200 OK` 时（含 `--maintenance` 确认节点可安全下线的情形）退出码为 `0`，其余情况退出码均为 `1`。

有关启动就绪语义及数据路径可用性校验说明，请参阅 [健康检查 API：原生探针与应用启动](/zh/operations/monitoring/healthcheck-probe/#native-probe)。

<a id="id3" data-td-print-local></a>

## 设置 {#settings}

你可以通过定义额外的 [Configuration Values](/zh/reference/minio-server/settings/#minio-server-configuration-options) 或 [Environment Variables](/zh/reference/minio-server/settings/#minio-server-environment-variables)，对 MinIO 服务端进程执行其他自定义配置。

许多配置值和环境变量定义的是同一个值。 如果同时设置配置值及其对应环境变量，MinIO 使用环境变量中的值。
