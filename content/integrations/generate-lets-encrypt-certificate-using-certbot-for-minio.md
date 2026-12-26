---
title: "Generate a Let’s Encrypt Certificate for Silo with Certbot"
url: "/integrations/generate-lets-encrypt-certificate-using-certbot-for-minio/"
weight: 60
upstream_link: https://github.com/minio/docs/blob/35f2bb81280a3573c64947e8bd979e2c7026d2dd/source/integrations/generate-lets-encrypt-certificate-using-certbot-for-minio.md
upstream_modified: true
---

This guide configures HTTPS for [SILO Server 20261226](/release/silo/20261226/) with a certificate obtained through Certbot. It uses a single server and a dedicated data directory. For existing deployments, review the [upgrade checklist](/release/silo/20261226/#upgrade) and preserve your service account, mounts and configuration.

<a id="generate-let-s-encrypt-certificate-using-certbot-for-minio"></a>

## 1. Prerequisites {#prerequisites}

Use the `silo` binary from the [download page](/download/) or the container below. Sign in to Linux as the unprivileged account that runs SILO. Use a domain you control and run privileged certificate operations with `sudo`.

## 2. DNS and ports {#dependencies}

Replace `silo.example.com` with a DNS name pointing to the host. [Certbot standalone mode](https://eff-certbot.readthedocs.io/en/stable/using.html#standalone) needs public access to TCP port 80 for HTTP-01 validation. SILO listens on HTTPS port 9000 in these examples. Docker publishes it on host port 443.

## 3. Configuration {#recipe-steps}

### Step 1. Install Certbot {#step-1-install-certbot}

Follow the [Certbot instructions](https://certbot.eff.org/) for your operating system.

### Step 2. Request a certificate {#step-2-generate-let-s-encrypt-cert}

Run the commands in one shell. Confirm the domain, contact address and terms when prompted.

```shell
domain=silo.example.com
sudo certbot certonly --standalone -d "$domain"
```

### Step 3. Confirm the certificate paths {#step-3-verify-certificates}

Check the paths to the certificate chain and private key. Use the actual directory below if the certificate name has a numeric suffix.

```shell
sudo certbot certificates
```

### Step 4. Prepare a certificate directory {#step-4-set-up-ssl-on-minio-server-with-the-certificates}

Set the certificate directory explicitly so that the container home directory does not affect certificate discovery. Keep the current directory on existing installations.

```shell
src="/etc/letsencrypt/live/$domain"
certs="$HOME/.silo/certs"
install -d -m 0700 "$certs"
```

### Step 5. Copy the files and set permissions {#step-5-change-ownership-of-certificates}

SILO expects `public.crt` and `private.key`. Copy the full certificate chain and restrict the private key to the service account.

```shell
sudo install -o "$(id -u)" -g "$(id -g)" -m 0644 "$src/fullchain.pem" "$certs/public.crt"
sudo install -o "$(id -u)" -g "$(id -g)" -m 0600 "$src/privkey.pem" "$certs/private.key"
```

### Step 6. Start SILO {#step-6-start-minio-server-using-https}

Set `MINIO_ROOT_USER` and `MINIO_ROOT_PASSWORD` through the deployment environment first. Choose one of the following methods. Running the binary serves `https://silo.example.com:9000`.

```shell
silo server --certs-dir "$certs" --address ":9000" "$HOME/data"
```

For Docker, mount certificates read-only, run as the service account and map host port 443 to container port 9000.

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

### Step 7. Verify HTTPS and plan renewals {#step-7-visit-https-myminio-com-in-the-browser}

From another shell, check the Docker deployment over HTTPS. Append `:9000` to the hostname for the binary. Use mcli to confirm an object write and readback as well.

```shell
curl -fsSI https://silo.example.com/minio/health/ready
```

The copied files need updating after renewal. A [Certbot deploy hook](https://eff-certbot.readthedocs.io/en/stable/using.html#renewing-certificates) can repeat step 5 with the original service account as owner. Check the expiry date of the certificate served by SILO after renewal.
