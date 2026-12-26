---
title: "使用 Certbot 为 Silo 生成 Let’s Encrypt 证书"
url: "/zh/integrations/generate-lets-encrypt-certificate-using-certbot-for-minio/"
weight: 60
upstream_link: https://github.com/minio/docs/blob/35f2bb81280a3573c64947e8bd979e2c7026d2dd/source/integrations/generate-lets-encrypt-certificate-using-certbot-for-minio.md
upstream_modified: true
---

本页介绍如何把 Certbot 签发的证书用于 [SILO Server 20261226](/zh/release/silo/20261226/)。示例使用单机和独立的数据目录。现有部署请先阅读[升级清单](/zh/release/silo/20261226/#upgrade)，保留原有用户、挂载点和配置。

<a id="certbot-minio-let-s-encrypt"></a>

## 1. 前置条件 {#id1}

从[下载页](/zh/download/)获取 `silo` 或使用下方容器命令。以运行 SILO 的普通用户登录 Linux 主机，准备好自己的域名。仅在申请和读取证书等需要特权的步骤使用 `sudo`。

## 2. 域名和端口 {#id2}

将下文的 `silo.example.com` 换成解析到这台主机的域名。[Certbot 独立模式](https://eff-certbot.readthedocs.io/en/stable/using.html#standalone)需要占用 TCP 80 端口完成 HTTP-01 验证。确保外部能访问该端口。下方服务端示例使用 HTTPS 9000 端口，容器示例将其映射到主机的 443 端口。

## 3. 配置步骤 {#id3}

### 第 1 步 安装 Certbot {#certbot}

按 [Certbot 安装指南](https://certbot.eff.org/)选择操作系统并安装 Certbot。

### 第 2 步 申请证书 {#let-s-encrypt}

用同一个终端完成以下步骤。在提示时确认域名、联系邮箱和服务条款。

```shell
domain=silo.example.com
sudo certbot certonly --standalone -d "$domain"
```

### 第 3 步 确认证书路径 {#id4}

查看以下输出中的证书链和私钥路径。如果证书名称带有编号，请在下一步使用实际目录。

```shell
sudo certbot certificates
```

### 第 4 步 准备服务端证书目录 {#minio-server-ssl}

这里显式指定证书目录，以免依赖镜像中的主目录。已有部署请使用原来的证书目录。

```shell
src="/etc/letsencrypt/live/$domain"
certs="$HOME/.silo/certs"
install -d -m 0700 "$certs"
```

### 第 5 步 复制证书并设置权限 {#id5}

SILO 需要 `public.crt` 和 `private.key`。证书链来自 `fullchain.pem`。私钥仅供服务账户读取。

```shell
sudo install -o "$(id -u)" -g "$(id -g)" -m 0644 "$src/fullchain.pem" "$certs/public.crt"
sudo install -o "$(id -u)" -g "$(id -g)" -m 0600 "$src/privkey.pem" "$certs/private.key"
```

### 第 6 步 启动 SILO {#https-minio-server}

先通过部署环境设置 `MINIO_ROOT_USER` 和 `MINIO_ROOT_PASSWORD`。下列两种方式任选其一。直接运行二进制时使用 `https://silo.example.com:9000`。

```shell
silo server --certs-dir "$certs" --address ":9000" "$HOME/data"
```

使用 Docker 时，以运行 SILO 的用户身份只读挂载证书，并将主机的 443 端口映射到容器内的 9000 端口。

```shell
mkdir -p "$HOME/data"
export MINIO_ROOT_USER MINIO_ROOT_PASSWORD
: "${MINIO_ROOT_USER:?}" "${MINIO_ROOT_PASSWORD:?}" &&
docker run -d --name silo -p 443:9000 \
  --user "$(id -u):$(id -g)" \
  -e MINIO_ROOT_USER -e MINIO_ROOT_PASSWORD \
  -v "$certs:/certs:ro" -v "$HOME/data:/data" \
  docker.io/pgsty/silo:RELEASE.2026-12-26T00-00-00Z \
  server --certs-dir /certs --address ":9000" /data
```

### 第 7 步 验证 HTTPS 和续期 {#https-myminio-com}

从另一个终端验证容器的 HTTPS 就绪接口。直接运行二进制时在域名后加 `:9000`。另请使用 mcli 实测对象的写入和读回。

```shell
curl -fsSI https://silo.example.com/minio/health/ready
```

Certbot 续期后，复制出的证书文件需要同步更新。可用 [Certbot 的部署钩子](https://eff-certbot.readthedocs.io/en/stable/using.html#renewing-certificates)按第 5 步更新两份文件，保持原服务账户的所有权，并核对线上证书的到期时间。
