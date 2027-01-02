---
title: "SILO：Pigsty 持续维护的 S3 兼容对象存储"
description: "由 Pigsty 持续维护的 S3 兼容对象存储，提供安全更新、版本化发行、完整控制台与现有部署的运维连续性。"
url: "/zh/"
weight: 1
type: home
cascade:
  type: docs
upstream_link: https://github.com/minio/docs
upstream_modified: true
body_class: landing-page
---

**[SILO 20270101](/zh/release/silo/20270101/)** 修复条件写入、批量过期与密钥轮换筛选、通知回放和 S3 Select。[下载与安装](/zh/download/)前请阅读[升级清单](/zh/release/silo/20270101/#upgrade)。跨站点按版本 ID 清理删除标记的部署请暂缓升级。

[Server 20270101](/zh/release/silo/20270101/) 内嵌 Console **2.8.7**、mc **20261216** 和 [silo-pkg 3.17.6](/zh/release/pkg/3.17.6/)。标准镜像与 Helm 7.3.7 建桶任务保留 mcli 20261216。独立 [Console 2.8.8](/zh/release/console/2.8.8/)、[mcli 20261226](/zh/release/mc/20261226/) 和可选 [KES 20261226](/zh/release/kes/20261226/) 单独安装。详见[组件版本与摘要](/zh/compatibility/versions/#server-20270101)。

> [!WARNING]
> **SILO 是由 Pigsty 社区维护的 MinIO 分支。** 本项目并非 MinIO, Inc. 的关联项目，也未获得其认可、赞助或背书。“MinIO” 是 MinIO, Inc. 的商标，此处仅用于标识上游项目。源码与许可信息详见[归属与署名](/zh/about/attribution/)。

SILO 在保留 S3 API、配置与磁盘存储契约的同时，为现有 MinIO 部署提供开放的发行与安全维护路径。本站覆盖安装、迁移、管理、开发、版本发布与兼容边界。

案例库收录了 [{{< adoption-count "projects" >}} 个公开使用或引用 SILO 的项目](/zh/case/#wall)。其中的 [{{< adoption-count "stories" >}} 个精选案例](/zh/case/#stories)展示了部署、测试和打包的具体做法。

## 快速开始 {#quickstart}

{{< tabs group="quickstart" >}}
{{< tab label="Docker" value="docker" >}}
使用 [Server 20270101 标准镜像](/zh/release/silo/20270101/#delivery)。本地试用前，在当前终端设置 `MINIO_ROOT_USER` 和 `MINIO_ROOT_PASSWORD`，使用独立的用户名和随机长密码，并妥善保存在密码管理器中。示例只在本机开放 API 和控制台。

使用 Bash 时，执行 `read -r MINIO_ROOT_USER` 后输入用户名并回车。再执行 `read -rs MINIO_ROOT_PASSWORD`，输入密码并回车，输入时不会回显。在同一终端执行 `export MINIO_ROOT_USER MINIO_ROOT_PASSWORD`。有权查看容器配置的人可以读取其中的环境变量。

{{% steps %}}

### 启动 SILO {#quickstart-start}

```shell
export MINIO_ROOT_USER MINIO_ROOT_PASSWORD
: "${MINIO_ROOT_USER:?}" "${MINIO_ROOT_PASSWORD:?}" &&
docker run -d --name silo \
  -p 127.0.0.1:9000:9000 -p 127.0.0.1:9001:9001 \
  -e MINIO_ROOT_USER \
  -e MINIO_ROOT_PASSWORD \
  -v silo-data:/data \
  docker.io/pgsty/silo:RELEASE.2027-01-01T00-00-00Z \
  server /data --console-address :9001
```

### 检查就绪状态 {#quickstart-check}

```shell
docker exec silo silo healthcheck ready &&
printf '%s\n%s\n' "$MINIO_ROOT_USER" "$MINIO_ROOT_PASSWORD" | docker exec -i silo mcli alias set local http://127.0.0.1:9000 &&
docker exec silo mcli mb local/demo &&
printf 'silo-ok\n' | docker exec -i silo mcli pipe local/demo/hello.txt &&
docker exec silo mcli cat local/demo/hello.txt
```

在同一终端执行以上命令。若服务尚在启动，请等就绪检查通过后重试。最后一条命令应输出 `silo-ok`。示例使用新建的演示桶。

SILO 20270101 的 `silo healthcheck ready` 会检查[启动状态与仲裁](/zh/operations/monitoring/healthcheck-probe/#startup-readiness-window)。继续用 mcli 验证建桶和实际对象读写。

### 打开管理控制台 {#quickstart-console}

访问 [http://127.0.0.1:9001](http://127.0.0.1:9001)，使用上面的 root 凭据登录。投入生产前，请启用 TLS、配置独立强凭据、固定经过验证的镜像标签或摘要，并测试备份恢复。

{{% /steps %}}

持久化宿主机路径、Distroless 镜像变体、服务管理与生产注意事项见[容器部署指南](/zh/operations/deployments/baremetal-deploy-minio-as-a-container/)。
{{< /tab >}}
{{< tab label="Linux 软件包" value="linux" >}}
在[下载与安装](/zh/download/#server)页面选择对应架构的 RPM、DEB、APK 或独立归档。正式发布制品附带 SHA-256 校验和、SPDX SBOM、Sigstore 签名包与构建溯源证明。

原生软件包将服务端安装为 `/usr/bin/silo`，并沿用 `MINIO_*` 环境变量契约。替换现有 `minio` 软件包前，请阅读[二进制与软件包兼容说明](/zh/compatibility/binary/)。
{{< /tab >}}
{{< tab label="现有 MinIO" value="minio" >}}
替换镜像或二进制前，请先阅读[迁移指南](/zh/compatibility/migration/)与 [20270101 升级检查](/zh/compatibility/server/#maintenance-20270101)。保留数据卷与配置，暂停批处理任务并按原始 YAML 核对筛选条件，停止所有运行旧二进制的节点，再统一启动同一固定版本的 SILO。切勿对需要保留的数据卷执行 `docker compose down -v`。
{{< /tab >}}
{{< tab label="Kubernetes" value="kubernetes" >}}
使用 Helm 3.8 或更高版本，在空目录中下载 [SILO Chart 7.3.7](/zh/operations/deployments/k8s-deploy-minio-tenant-helm-on-kubernetes/#silo-chart)。

```shell
helm pull oci://ghcr.io/pgsty/charts/silo --version 7.3.7
helm show values ./silo-7.3.7.tgz > silo-values.yaml
```

先按实际环境修改 `silo-values.yaml` 中的副本数（默认 16）、存储、资源和凭据。确认配置后，再执行以下命令创建新集群。

```shell
helm install silo ./silo-7.3.7.tgz \
  --namespace silo --create-namespace --values silo-values.yaml
kubectl -n silo get pods,pvc
```

升级已有集群前请查看[整组切换流程](/zh/operations/deployments/k8s-upgrade-minio-tenant-on-kubernetes/#standalone-chart)。已使用 MinIO Operator 的站点请参考 [Tenant 指南](/zh/operations/deployments/k8s-deploy-minio-tenant-helm-on-kubernetes/#overview)。
{{< /tab >}}
{{< /tabs >}}
