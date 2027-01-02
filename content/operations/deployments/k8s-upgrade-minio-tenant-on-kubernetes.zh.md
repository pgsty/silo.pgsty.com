---
title: "升级 Silo Tenant"
url: "/zh/operations/deployments/k8s-upgrade-minio-tenant-on-kubernetes/"
weight: 40
upstream_link: https://github.com/minio/docs/blob/35f2bb81280a3573c64947e8bd979e2c7026d2dd/source/operations/deployments/k8s-upgrade-minio-tenant-on-kubernetes.rst
upstream_modified: true
---

**版本说明：** 本页命令与输出示例以 [SILO Server 20270101](/zh/release/silo/20270101/)（`RELEASE.2027-01-01T00-00-00Z`）为基准；下载与升级要求见[下载页](/zh/download/)和 [20270101 发布说明](/zh/release/silo/20270101/#upgrade)，`helm/silo` `7.3.7` 配置说明见 [SILO 20270101 Helm 说明](/zh/release/silo/20270101/#helm)。

<a id="minio-tenant" data-td-print-local></a>
<a id="upgrade-a-minio-tenant"></a>
<a id="minio-k8s-upgrade-minio-tenant"></a>

以下步骤说明如何使用 Kustomize 或 Helm 升级单个 Silo Tenant，并涵盖独立 [`helm/silo` Chart `7.3.7`](https://github.com/pgsty/silo/tree/chart-7.3.7/helm/silo) 的升级要点（[SILO 20270101 Helm 说明](/zh/release/silo/20270101/#helm)）。请先在非生产集群中测试确切的服务端镜像、Operator/Chart 版本与回滚流程。

> [!CAUTION]
> 服务端镜像必须保持为 `pgsty/silo`，并仅使用 [Silo 下载页](/zh/download/#server) 已发布的标签或摘要。上游 Tenant 默认值使用 MinIO 镜像。SILO 已禁用原地自更新；`MINIO_UPDATE=off` 不会重新启用它。请通过更新 Tenant 或 StatefulSet 的镜像版本执行升级。

如果集群仍运行非常早期的上游版本，切换至 SILO 前请先核对历史上游迁移要求。

> [!WARNING]
> **旧版 AD/LDAP 迁移要求**
>
> 对于运行早于 [RELEASE.2024-03-30T09-41-56Z](https://github.com/minio/minio/releases/tag/RELEASE.2024-03-30T09-41-56Z) 的上游 MinIO 镜像且启用了 [AD/LDAP](/zh/reference/minio-server/settings/iam/ldap/#minio-ldap-config-settings) 的 Tenant，升级到 SILO 前 **必须** 阅读 [RELEASE.2024-04-18T19-09-19Z](https://github.com/minio/minio/releases/tag/RELEASE.2024-04-18T19-09-19Z) 发布说明并完成其中的迁移步骤。

## 升级前准备 {#prerequisites}

### 整组切换至 20270101 {#cutover-20270101}

先看 [20270101 升级清单](/zh/release/silo/20270101/#before-upgrade)。跨站点按版本 ID 清理删除标记的部署请暂缓升级。暂停批量过期和密钥轮换，按原始 YAML 核对已保存的筛选条件，[重建受影响的任务](/zh/release/silo/20270101/#batch)后再恢复执行。保留旧安装包、配置、IAM、数据卷、通知队列和 KES 密钥历史。

使用 [Chart 7.3.7](#standalone-chart) 时，将服务端固定为 20270101，建桶任务固定为 mcli 20261216。保存发布历史、参数、镜像摘要、Pod 标识、PVC UID、绑定卷和挂载顺序。核对渲染结果中的两个镜像。分布式集群需安排整组停机，按 [OnDelete 步骤](#standalone-chart)升级或回退。

### 整组切换至 20261226 {#cutover-20261226}

先阅读[服务端升级清单](/zh/release/silo/20261226/#upgrade)。跨站点按版本精确清理删除标记的部署请暂缓。保留可恢复的备份、KES 后端、IAM 与桶配置、队列、Chart 参数、发布历史和旧镜像摘要。记录所有 Pod、PVC UID、绑定卷和挂载顺序。选取代表性对象，记录版本 ID 与内容摘要。

[Chart 7.3.6](/zh/compatibility/versions/#helm-736) 将 Server 升至 20261226，建桶任务仍使用 mcli 20261216。复用原有参数时尤其要在渲染后核对两处镜像。旧版部署还需执行下面的 20261216 检查。

### 20261216 整组切换 {#cutover-20261216}

- 启动新 Pod 前完成[生命周期、配额与镜像检查](/zh/release/silo/20261216/#before-upgrade)。保留 PVC、卷顺序和资源名称。
- 独立 `helm/silo` Chart 需对照[组件矩阵](/zh/compatibility/versions/#server-20261216)核对 `image.repository`、`image.tag`、`mcImage.repository` 和 `mcImage.tag`。检查渲染后的服务端工作负载和所有客户端任务。`--reuse-values` 可能沿用旧镜像版本。安排停机前先确认两个镜像均可获取。
- 停止全部旧服务端 Pod 后再启动目标版本，避免控制器逐个替换导致混跑。仅在节点发现使用的无头 Service 上保留 `publishNotReadyAddresses: true`。业务流量通过独立 Service 按[节点就绪状态](/zh/operations/monitoring/healthcheck-probe/#node-readiness)接入。
- 分别经各 Pod 和业务 Service 完成签名写入与回读。检查历史对象。恢复镜像前重建两端清单。

<span id="published-20261207"></span>

### 已发布的 20261216 示例 {#published-20261216}

将 Kubernetes Tenant 或独立 `helm/silo` 部署升至 [SILO 20261216](/zh/release/silo/20261216/) 前，请完成以下六项检查。跨版本升级时还要按起点版本核对 [20261207](/zh/release/silo/20261207/#upgrade)、[20261112](/zh/release/silo/20261112/#upgrade) 和 [20261109](/zh/release/silo/20261109/#upgrade) 的检查清单。

1. **按协调窗口一次性切换全部 Pod，而非无中断滚动升级。** 分布式 SILO Pod 在启动引导阶段会校验对端二进制校验和（见[一个集群只运行一种二进制](/zh/compatibility/migration/#one-binary)），在其他 Pod 仍运行旧镜像时，单个新镜像 Pod 无法完成启动。请安排维护窗口将所有 Pod 统一切换到目标镜像（或先将 StatefulSet 缩容至 `0`、确认全部旧 Pod 终止后再拉起新镜像）。尤其对于单个存储池内各纠删集不全共享同一组 Pod/主机的布局（自动布局下通常为 18 个及以上 Pod），从 `20261109` 之前版本升级时**必须**先排空并缩容至 `0` 再启动 `20261216` Pod，确保新旧进程不存在交错期，因为旧版与新版的单池删除和复制锁域（[#298](https://github.com/pgsty/silo/issues/298)）在跨纠删集时无法互斥。
2. **在全部 Pod 完成升级前暂停归档恢复请求。** 只要仍有对端 Pod 运行旧版本或不可达，已升级的 Pod 会对 `POST ?restore` 返回 `503 Service Unavailable`。请暂停发起新的恢复请求，直至全部 Pod 升级到 `20261216` 并恢复互通。完整的多池生命周期保护、S3 批量删除 Object Lock 保护、`.minio.sys` 配置读写一致性与分布式锁法定多数保护同样要求所有服务 Pod 完成升级。
3. **升级前排空批处理作业。** 切换版本前停止提交批处理作业，并排空或取消所有运行中、等待中和暂停中的作业。未完成的旧格式作业需在全部 Pod 升级后重新提交，已完成的作业保持完成状态；在仍有未完成的 `20261109+` 作业时切勿降级。请按[批处理升级与回退清单](/zh/administration/batch-framework/#upgrade-20261109)操作。
4. **核对 KMS 密钥范围策略与多池仲裁健康状态。** 升级到 `20261216` 前，请核对授予 `kms:CreateKey` / `kms:KeyStatus` 的 IAM 策略语句（`arn:minio:kms:::<key-pattern>` 字面匹配，见 [KMS 密钥资源](/zh/administration/identity-access-management/policy-based-access-control/#kms-key-resources)），并确认所有存储池的 `.minio.sys` 仲裁与锁投票节点健康（[多池配置一致性设计](/zh/blog/design/multi-pool-config-consistency/)）。
5. **保留无头服务启动发现并执行数据面校验。** 对端发现无头服务（`*-hl`）必须保留 `publishNotReadyAddresses: true`，以便各 Pod 在启动阶段发现对端。Pod 重启后，恢复业务流量前须对每个 Pod 执行有界超时的签名 S3 写入与回读校验——单凭 `ready` 和 `cluster` 探针无法证明每个远端磁盘已完成重连，详见[重启后的就绪窗口](/zh/operations/monitoring/healthcheck-probe/#startup-readiness-window)。
6. **复核已保存的 Helm 配置。** [SILO Chart 7.3.5](#standalone-chart) 使用 `--reuse-values` 时，请显式设置 `image.tag` 与 `mcImage.tag`。Operator Tenant Chart 的服务端镜像使用 `tenant.image.tag`。

<a id="minio-upgrade-tenant-kustomize"></a>
<a id="minio-upgrade-tenant-plugin"></a>
<a id="kustomize-tenant" data-td-print-local></a>

## 升级独立部署的 SILO Chart {#standalone-chart}

[下载 Chart 7.3.7](/zh/operations/deployments/k8s-deploy-minio-tenant-helm-on-kubernetes/#silo-chart)，核对[发布摘要](/zh/compatibility/versions/#helm-737)。保留发布名、命名空间、凭据、资源名、存储拓扑和 PVC。沿用本部署的参数和原有 Secret 引用。

> [!WARNING]
> 分布式 Chart 默认使用 `RollingUpdate`。更换版本要安排停机窗口，整组替换。使用 `OnDelete` 更新 Pod 模板后，旧 Pod 仍会运行，直到被删除。切换期间暂停业务流量，避免控制器触发滚动更新。

以下示例假设已有分布式发布名为 `silo`，命名空间为 `silo`。记下最后一次已验证的修订号。检查渲染的工作负载和建桶任务。先排空流量、暂停镜像同步，停止提交新的批处理任务，等待在途任务完成。

```sh
helm history silo -n silo
kubectl get sts,pods,pvc -n silo -o wide
kubectl get pvc -n silo -o custom-columns=NAME:.metadata.name,UID:.metadata.uid,PV:.spec.volumeName
helm template silo ./silo-7.3.7.tgz -n silo -f reviewed-values.yaml \
  --set-string statefulSetUpdate.updateStrategy=OnDelete \
  --set-string image.tag=RELEASE.2027-01-01T00-00-00Z \
  --set-string mcImage.tag=RELEASE.2026-12-16T00-00-00Z
```

渲染清单可能含敏感信息，请妥善保护。隔离演练从已使用 `OnDelete` 的 7.3.5 StatefulSet 开始。若当前使用 `RollingUpdate`，先在原版本单独切换并核对更新策略。直接回退到使用 `RollingUpdate` 的修订可能触发逐个替换 Pod。

1. 用 `helm upgrade` 应用已审核的参数及上述三个覆盖项。测试集群已经初始化，用户、桶和策略均不变，因此这一步使用了 `--no-hooks`。实际环境需先核实初始化要求。新装时需要运行建桶任务。
2. 确认 StatefulSet 的更新策略为 `OnDelete`，新模板引用目标 Server 镜像。核对**全部**旧 Pod 身份后，一次性请求整组删除 Pod。保留 StatefulSet 和 PVC，更换版本时不要逐个替换。
3. 等整组就绪，逐一检查新 Pod UID、控制器修订、镜像摘要及程序版本。与保存的清单比对 PVC UID 和绑定卷。通过服务和各端点回读对象，包括按版本 ID 读取。写入第二代测试数据并回读。
4. 验收失败时继续停止业务流量。恢复原先已验证、使用 `OnDelete` 的 Helm 修订。已初始化的测试部署用 `helm rollback silo <revision> -n silo --no-hooks` 回退。再次整组替换，核对 PVC 与两代对象后再恢复流量。

7.3.7 发布包的单机和四副本分布式模板均已离线渲染，结果与签名标签中的源码一致。隔离的四 Pod 集群完成了 7.3.5 → 7.3.6 → 7.3.5，四个 PVC 的身份均未改变。这一过程需要停机。下文的 Operator Tenant 使用不同资源和参数。

## 使用 Kustomize 升级 Tenant {#upgrade-a-tenant-using-kustomize}

以下步骤使用 Kustomize 和 `kubectl` CLI 升级 MinIO Tenant。如果你是通过 [Helm](/zh/operations/deployments/k8s-deploy-minio-tenant-helm-on-kubernetes/#deploy-tenant-helm) 部署 Tenant，请改用[使用 MinIO Helm Chart 升级 Tenant](#minio-upgrade-tenant-helm)步骤。

若 Tenant 最初通过 Operator Console 部署，升级前需先导出基础配置文件；若最初通过 Kustomize 部署，直接使用原部署的 `kustomization` 文件作为基础配置。

请根据 Tenant 的部署方式选择下方标签页：

{{< tabs group="tabs-ff01f39e" default="operator-console-deployed-tenant" >}}
{{< tab label="Operator Console-Deployed Tenant" value="operator-console-deployed-tenant" >}}
1. 创建基础配置文件：

   1. 在工作目录中，使用 `kubectl get` 将当前 Tenant 配置保存到文件：

      ```shell
      kubectl get tenant/my-tenant -n my-tenant-ns -o yaml > my-tenant-base.yaml
      ```

      将 `my-tenant` 和 `my-tenant-ns` 替换为待升级 Tenant 的名称和命名空间。

      编辑该文件，删除集群自动生成的元数据字段：

      - `creationTimestamp:`
      - `resourceVersion:`
      - `uid:`
      - `selfLink:`（如果存在）

      例如，从 `metadata` 中移除上述字段：

      ```yaml
      metadata:
        creationTimestamp: "2024-05-29T21:22:20Z"
        generation: 1
        name: my-tenant
        namespace: my-tenant-ns
        resourceVersion: "4699"
        uid: d5b8e468-3bed-4aa3-8ddb-dfe1ee0362da
      ```

   2. 在同一目录中，创建一个 `kustomization.yaml` 文件，其内容类似如下：

      ```yaml
      apiVersion: kustomize.config.k8s.io/v1beta1
      kind: Kustomization

      resources:
      - my-tenant-base.yaml

      patches:
      - path: upgrade-minio-tenant.yaml
      ```

      如果你在上一步为 `kubectl get` 输出使用了不同的文件名，请将 `my-tenant-base.yaml` 替换为对应文件名。
{{< /tab >}}
{{< tab label="现有 Kustomize 部署 Tenant" value="existing-kustomized-deployed-tenant" >}}
1. 使用原始部署中的 `kustomization` 文件作为基础配置来升级 Tenant。如果已经没有这些文件，请按照 Operator Console-Deployed Tenant 标签页中的说明操作。
{{< /tab >}}
{{< /tabs >}}

2. 创建一个 `upgrade-minio-tenant.yaml` 文件，其内容类似如下：

```yaml
apiVersion: minio.min.io/v2
kind: Tenant

metadata:
  name: my-tenant
  namespace: my-tenant-ns

spec:
  image: docker.io/pgsty/silo:RELEASE.2027-01-01T00-00-00Z
  env:
    - name: MINIO_UPDATE
      value: "off"
```

该文件会指示 Kustomize 使用指定镜像升级 Tenant。该文件名 `upgrade-minio-tenant.yaml` 必须与上一步创建的 `kustomization.yaml` 中 `patches.path` 指定的文件名一致。

将 `my-tenant` 和 `my-tenant-ns` 替换为待升级 Tenant 的名称和命名空间。仅当目标 Silo 版本已公开发布且经过验证时，才替换示例镜像标签。

或者，你也可以按照本地流程直接更新基础配置。更多信息请参阅 [Kustomize Documentation](https://kubernetes.io/docs/tasks/manage-kubernetes-objects/kustomization)。

3. 在与上述文件相同的目录中，使用 `kubectl apply` 将更新后的配置应用到 Tenant：

```shell
kubectl apply -k ./
```

输出类似如下：

```text
tenant.minio.min.io/my-tenant configured
```

<a id="minio-upgrade-tenant-helm"></a>
<a id="minio-helm-chart-tenant" data-td-print-local></a>

## 使用 MinIO Helm Chart 升级 Tenant {#upgrade-the-tenant-using-the-minio-helm-chart}

本步骤使用 Helm Charts 升级现有 MinIO Tenant。

如果你是通过 Kustomize 部署 Tenant，请改用 [使用 Kustomize 升级 Tenant](#minio-upgrade-tenant-kustomize) 步骤。

1. 验证现有 Silo Tenant 安装。

   使用 `kubectl get all -n TENANT_NAMESPACE` 验证所有 Tenant pod 和 service 的健康状态。

   使用 `helm list` 命令查看该命名空间中已安装的 chart：

   ```shell
   helm list -n TENANT_NAMESPACE
   ```

   结果应类似如下：

   ```shell
   NAME            NAMESPACE         REVISION        UPDATED                                 STATUS          CHART           APP VERSION
   CHART_NAME      TENANT_NAMESPACE  1               2023-11-01 15:49:58.810412732 -0400 EDT deployed        tenant-5.0.x   v5.0.x
   ```

2. 更新 Operator 仓库

   使用 `helm repo update minio-operator` 更新 MinIO Operator 仓库。 如果你为 MinIO Operator 仓库设置了不同的别名，请在命令中指定该别名。 你可以使用 `helm repo list` 查看已安装的仓库列表。

   在更新 Operator 仓库后，使用 `helm search` 检查最新可用的 chart 版本：

   ```shell
   helm search repo minio-operator
   ```

   返回结果应类似如下：

   ```shell
   NAME                            CHART VERSION   APP VERSION     DESCRIPTION
   minio-operator/minio-operator   4.3.7           v4.3.7          A Helm chart for MinIO Operator
   minio-operator/operator         7.1.1          v7.1.1         A Helm chart for MinIO Operator
   minio-operator/tenant           7.1.1          v7.1.1         A Helm chart for MinIO Operator
   ```

   `minio-operator/minio-operator` 是旧版 chart，正常情况下 **不应** 安装。
3. 保留并审查 Tenant values

   导出当前发布由用户提供的 values，然后确认该文件保留了所有拓扑、存储、TLS、凭据与调度设置：

   ```shell
   helm get values CHART_NAME -n TENANT_NAMESPACE -o yaml > values.yaml
   ```

   将 `tenant.image.repository` 设为 `docker.io/pgsty/silo`，将 `tenant.image.tag` 固定为 `RELEASE.2027-01-01T00-00-00Z`（或其他经测试的已发布 Silo 版本），并确保 `tenant.env` 包含 `MINIO_UPDATE=off`。不得让 Chart 升级恢复上游镜像默认值。

4. 运行已固定的 `helm upgrade`

   Chart 版本与 Silo 服务端镜像应分别固定，并传入经过审查的 values 文件：

   ```shell
   helm upgrade -n TENANT_NAMESPACE \
     --version 7.1.1 \
     --values values.yaml \
     CHART_NAME minio-operator/tenant
   ```

   未使用 Operator 的 SILO Chart 部署请按[独立 Chart 升级步骤](#standalone-chart)操作。

   命令成功执行后，`REVISION` 值会递增。
5. 验证 Tenant 升级

   检查所有 Service 和 Pod 是否在线，核对实际运行的镜像摘要，并在恢复业务流量前对每个 Pod 执行有界超时的签名 S3 写入与回读检查，详见[重启后的就绪窗口](/zh/operations/monitoring/healthcheck-probe/#startup-readiness-window)。
