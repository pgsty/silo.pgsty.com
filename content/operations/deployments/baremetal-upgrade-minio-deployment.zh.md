---
title: "升级 Silo 部署"
url: "/zh/operations/deployments/baremetal-upgrade-minio-deployment/"
weight: 20
upstream_link: https://github.com/minio/docs/blob/35f2bb81280a3573c64947e8bd979e2c7026d2dd/source/operations/deployments/baremetal-upgrade-minio-deployment.rst
upstream_modified: true
---

<a id="minio" data-td-print-local></a>
<a id="upgrade-a-minio-deployment"></a>
<a id="minio-upgrade"></a>

> [!WARNING]
> **从上游旧版本迁移**
>
> 如果部署仍运行早于 [`RELEASE.2024-03-30T09-41-56Z`](https://github.com/minio/minio/releases/tag/RELEASE.2024-03-30T09-41-56Z) 的上游 MinIO，且启用了 AD/LDAP，请先阅读上游 [`RELEASE.2024-04-18T19-09-19Z`](https://github.com/minio/minio/releases/tag/RELEASE.2024-04-18T19-09-19Z) 的发布说明，并完成其中的迁移步骤，再切换到 Silo。这里的名称与链接用于标识上游发布契约，刻意保留不改。

升级 Silo 时，应先在每个节点安装同一个经过校验的服务端制品，再一次性同时（或近同时）协调重启全部节点。分布式集群在启动引导阶段会校验各节点的二进制校验和，不支持跨版本逐台滚动升级——单独重启第一台新版本节点会因对端校验和不一致持续停留在 `activating` 状态（详见[一个集群只运行一种二进制](/zh/compatibility/migration/#one-binary)）。全量集群重启会造成短暂不可用；应用应重试失败或中断的请求，对象操作的原子性并不能替代重试处理。

本页覆盖由 `systemctl` 管理和手工管理的裸机部署。若服务由 Ansible、Terraform、容器或其他编排器管理，请通过该工具落实同样的发布、校验与重启边界，不要手工修改其管理的文件。

<a id="id2" data-td-print-local></a>

## 升级前准备 {#prerequisites}

### 切换到 20270101 {#cutover-20270101}

先看 [20270101 升级清单](/zh/release/silo/20270101/#before-upgrade)。跨站点按版本 ID 清理删除标记的部署请暂缓升级。暂停批量过期和密钥轮换，按原始 YAML 核对已保存的筛选条件，[重建受影响的任务](/zh/release/silo/20270101/#batch)后再恢复执行。保留旧安装包、配置、IAM、数据卷、通知队列和 KES 密钥历史。

排空流量并停止所有节点，统一安装已核验的同一版本，再整组启动。检查就绪状态、仲裁、历史与加密对象读取、条件写入和通知回放。若验收失败，保持流量关闭，在所有节点恢复上一版已核验的程序和配置，再重复检查。详见[升级与回退](/zh/release/silo/20270101/#upgrade)。

### 切换到 20261226 {#cutover-20261226}

请先阅读[服务端升级清单](/zh/release/silo/20261226/#upgrade)。保存旧安装包与配置、可恢复的备份、KES 后端和通知队列。跨站点按版本精确清理删除标记的部署请暂缓升级。停机前暂停镜像任务，排空流量，在所有节点准备同一份已核验的 Server 版本。

分布式集群整组停止，所有节点切换后整组启动，禁止混跑版本。检查就绪、仲裁、身份策略、历史对象、加密读写，以及重启后第一条匹配通知。逐站核对后再恢复镜像任务。验收失败时，保留原数据卷和完整的密钥历史，全组退回 20261216 后重新核对。程序回退不能保证修复[删除标记分歧](/zh/release/silo/20261226/#replication)或补发漏投事件。

从早于 20261216 的版本升级时，还要完成下面的检查。

### 切换到 20261216 {#cutover-20261216}

1. **停机前。** 按[升级前清单](/zh/release/silo/20261216/#before-upgrade)暂停单向和双向镜像。考虑旧清单可能遗漏的键，复核过期规则、未完成上传的清理期限和剩余配额。保留可恢复的备份，记录现有二进制与卷的对应关系。
2. **维护窗口内。** 在全部节点核验同一目标二进制。排空请求，停止全部旧进程后统一启动新版本。保留原卷顺序、凭据与配置。跨版本滚动升级不受支持。
3. **恢复流量前。** 检查[节点就绪和集群仲裁](/zh/operations/monitoring/healthcheck-probe/#startup-readiness-window)，通过业务入口执行签名写入和回读。验证历史对象、版本列举和分段上传完成。写入超时后，先核实目标版本与校验和，再决定是否重试。
4. **恢复任务前。** 从头盘点两端。确认桶用量已刷新，[复核镜像预览](/zh/release/mc/20261216/#upgrade)，并检查复制和恢复结果。回退二进制无法撤销过期规则或镜像已经执行的删除。
{.steps}

### 跨越旧版本时的要求 {#earlier-releases}

**从早于 [SILO 20261207](/zh/release/silo/20261207/) 的版本升级：**

- 遵循 [20261207 升级检查清单](/zh/release/silo/20261207/#upgrade)，核对 [KMS 密钥范围策略](/zh/administration/identity-access-management/policy-based-access-control/#kms-key-resources)（`arn:minio:kms:::<key-pattern>` 字面匹配且不做文件系统路径规整）、显式 SSE-KMS 上传请求条件、多池 `.minio.sys` 配置读写一致性与受控分布式锁法定多数（[多池配置一致性设计](/zh/blog/design/multi-pool-config-consistency/)）以及内嵌 Console `v2.8.2` 对齐。
- 若跨 `20261112` 升级，请同时核对 [20261112 升级检查清单](/zh/release/silo/20261112/#upgrade)中的服务账号内联策略保留（`SN-2026-021`）、严格策略 JSON 校验（`silo-pkg v3.16.1+`）与显式版本 `DeleteObjects` 顺序执行。

**升级到 [SILO 20261109](/zh/release/silo/20261109/)（从 `20261109` 之前版本跨版升级时同样适用）：**

- 先停止 batch 提交，排空或取消全部未完成作业（包括暂停的作业）。新作业清单和进度报告采用 20261026 不支持的格式；旧格式未完成作业在全部节点升级后需要重新提交，已完成作业保持完成。仍有新作业待执行时不要回退。按[批处理升级与回退清单](/zh/administration/batch-framework/#upgrade-20261109)核对已完成工作。
- 单池的各纠删集不全在同一组主机上时（自动布局通常为 18 台及以上），升级前必须排空流量并确认所有旧进程全部停止后，再启动新版本；不能让新旧进程在重启交错期同时服务，因为旧、新节点的删除和复制锁域不同。
- 升级窗口内暂停新建 `POST ?restore` 恢复任务，直至全部节点完成切换并互通；只要还有旧版本或不可达节点，新节点对 `POST ?restore` 返回 `503`。多池生命周期与 S3 批量删除的完整保护也需要所有服务节点都运行修复版本。
- 保持节点间的启动发现机制；Kubernetes 无头服务保留 `publishNotReadyAddresses: true`。`ready` 不等待存储和 IAM，`cluster` 成功也可能早于该节点挂载远端磁盘。恢复应用前，通过每个节点写小对象，再通过每个节点读取并核对全部已确认对象的字节和版本；设置整体截止时间及单次请求超时。详见[启动窗口与数据面检查](/zh/operations/monitoring/healthcheck-probe/#startup-readiness-window)。
- 若使用 `helm upgrade --reuse-values`，请同时显式设置 `image.tag=RELEASE.2027-01-01T00-00-00Z` 与 `mcImage.tag=RELEASE.2026-12-16T00-00-00Z`，再确认渲染结果。

**升级到 20261026：** 统一升级全部写入节点，并验证内置策略 Reset、LDAP 长 DN 登录、远端分层历史版本读取与分片复制。存储超时和取消保留既有行为；超时不证明底层 I/O 停止，也不保证写入未提交。读仲裁与自愈策略不变，升级不新增分布式 fencing、不修复存量不一致对象。见 [20261026 升级检查](/zh/compatibility/server/#maintenance-20261026)。

1. **备份集群设置。** 使用 [`mc admin cluster bucket export`](/zh/reference/minio-mc-admin/mc-admin-cluster-bucket-export/#command-mc.admin.cluster.bucket.export) 与 [`mc admin cluster iam export`](/zh/reference/minio-mc-admin/mc-admin-cluster-iam-export/#command-mc.admin.cluster.iam.export) 导出存储桶元数据和 IAM 配置。对于带持久 IAM 撤销的版本，还需备份完整后端和加密材料；live export 不含删除历史，详见 [IAM 升级与恢复](/zh/operations/replication/iam-upgrade/)。
2. **选择已经公开发布的 Silo 版本。** 以[下载与安装](/zh/download/#server)、[Silo 发布说明](/zh/release/)和 [GitHub Releases](https://github.com/pgsty/silo/releases)为准。本地标签、分支提交、草稿 Release 或上传到草稿中的制品都不等于公开发布。
3. **校验制品。** 将 SHA-256 摘要与该精确版本随附的校验和核对；所有节点固定到同一个版本。
4. **阅读跨越的全部发布说明。** 特别关注格式、身份认证、配置和降级限制。
5. **在低环境验证完全相同的升级。** 上生产前覆盖代表性的读写、策略、生命周期、复制、通知与恢复流程。
6. **通过软件包或制品升级。** SILO 已永久禁用原地更新；兼容变量 `MINIO_UPDATE` 不能重新启用它。
7. **检查桶级策略中的对象级资源。** 在导出的 IAM 配置里，查找那些把十二个桶级写动作之一（或 `s3:*`）授在含 `/` 的资源模式上、且同一个桶没有裸桶 ARN 的语句。这些语句不再授权那些动作。请在对象模式旁边补上裸桶 ARN，参见[存储桶资源与对象资源](/zh/administration/identity-access-management/policy-based-access-control/#bucket-and-object-resources)。内置策略以及任何使用 `arn:aws:s3:::*` 的语句都不受影响。

> [!CAUTION]
> **不要对 Silo 使用 `mc admin update ALIAS`**
>
> 当前 SILO 拒绝原地更新，不再从上游下载服务端。`MINIO_UPDATE` 仅为配置兼容保留。请按下文替换经过验证的软件包或二进制；客户端 [`mc update`](/zh/reference/minio-mc/mc-update/#command-mc.update) 也已禁用。

<a id="minio-upgrade-systemctl"></a>
<a id="systemctl-minio" data-td-print-local></a>

## `systemctl` 管理的部署 {#update-systemctl-managed-minio-deployments}

1. 从[下载与安装](/zh/download/#server)为每个节点下载同一个公开服务端版本，并校验其摘要。
2. 在 **不提前单独重启部分节点** 的前提下，在每个节点安装软件包或替换二进制（原生 RPM/DEB 升级不会自动重启服务，因此可以逐台预装同一版本软件包，但切勿只重启首台节点）：

   {{< tabs group="rpmrhel-debdebianubuntu-tab3" >}}
   {{< tab label="RPM（RHEL 系）" value="rpmrhel" >}}
   ```shell
   sudo dnf install /path/to/silo.rpm
   ```
   {{< /tab >}}
   {{< tab label="DEB（Debian/Ubuntu）" value="debdebianubuntu" >}}
   ```shell
   sudo dpkg -i /path/to/silo.deb
   ```
   {{< /tab >}}
   {{< tab label="二进制" value="tab3" >}}
   解压前按对应发行版的校验和验证下载的归档。归档的校验和不适用于解压后的可执行文件。验证并解压后安装：

   ```shell
   sudo install -m 0755 ./silo /usr/local/bin/silo
   ```

   如果安装位置不同，请把 `/usr/local/bin/silo` 替换成 `command -v silo` 返回的路径。
   {{< /tab >}}
   {{< /tabs >}}

3. 在每个节点运行 `silo --version`。只有所有节点都报告同一个预期版本时才能继续。
4. 一次性同时（或近同时）协调重启所有服务端进程。管理 API 可用时执行：

   ```shell
   mc admin service restart ALIAS
   ```

   原生软件包使用 `silo.service`；否则通过自动化在所有节点同时执行 `systemctl restart silo`。自定义部署应使用其实际服务单元。不要在分布式集群中跨版本逐台滚动重启；逐节点维护性重启仅适用于同一二进制版本。
5. 使用 [`mc admin info`](/zh/reference/minio-mc-admin/mc-admin-info/#command-mc.admin.info) 检查集群状态，并在恢复业务流量前对每个重启节点执行有界超时的签名 S3 写入与回读校验，详见[重启后的就绪窗口](/zh/operations/monitoring/healthcheck-probe/#startup-readiness-window)。随后验证控制台访问、身份登录以及已配置的复制或通知。
6. 从[下载与安装](/zh/download/#client)单独升级客户端。独立制品使用 `mcli`，源码构建与容器保留 `mc`。

<a id="id8" data-td-print-local></a>
<a id="minio-upgrade-mc-admin-update"></a>

## 手工管理的部署 {#update-non-system-managed-minio-deployments}

对于由用户脚本或其他 supervisor 管理的进程，请在每个节点下载并校验同一个 Silo 二进制，替换 supervisor 实际使用路径上的可执行文件，确认 `silo --version`，再把所有节点作为一次协调操作重启。服务账户必须能够执行新二进制，执行替换的运维用户必须能够写入安装路径。

重启后执行与上文相同的验证。验证完成前保留上一个经过校验的二进制，使任何回滚决定都能遵循目标版本发布说明中的降级限制。
