# SILO 双语文档站

[English](README.md) · [简体中文](README_ZH.md)

本仓库维护 [silo.pgsty.com](https://silo.pgsty.com/)，英文位于 `/`，简体中文位于 `/zh/`。网站使用 Hugo 与固定在 `go.mod` 中的 [OINK 1.9.2](https://github.com/pgsty/oink/tree/v1.9.2)。

## 当前版本

**[SILO 20270101](https://silo.pgsty.com/zh/release/silo/20270101/)** 修复条件写入、批量过期与密钥轮换筛选、通知回放和 S3 Select。[下载与安装](https://silo.pgsty.com/zh/download/)前请阅读[升级清单](https://silo.pgsty.com/zh/release/silo/20270101/#upgrade)。跨站点按版本 ID 清理删除标记的部署请暂缓升级。

[Server 20270101](https://silo.pgsty.com/zh/release/silo/20270101/) 内嵌 Console **2.8.7**、mc **20261216** 和 [silo-pkg 3.17.6](https://silo.pgsty.com/zh/release/pkg/3.17.6/)。标准镜像与 Helm 7.3.7 建桶任务保留 mcli 20261216。独立 [Console 2.8.8](https://silo.pgsty.com/zh/release/console/2.8.8/)、[mcli 20261226](https://silo.pgsty.com/zh/release/mc/20261226/) 和可选 [KES 20261226](https://silo.pgsty.com/zh/release/kes/20261226/) 单独安装。详见[组件版本与摘要](https://silo.pgsty.com/zh/compatibility/versions/#server-20270101)。

| 发布说明                      | English                                           | 简体中文                                        |
| ----------------------------- | ------------------------------------------------- | ----------------------------------------------- |
| Server 20270101               | [Release notes](content/release/silo/20270101.md) | [发布说明](content/release/silo/20270101.zh.md) |
| Server 20261226               | [Release notes](content/release/silo/20261226.md) | [发布说明](content/release/silo/20261226.zh.md) |
| Console 2.8.8                 | [Release notes](content/release/console/2.8.8.md) | [发布说明](content/release/console/2.8.8.zh.md) |
| mcli 20261226                 | [Release notes](content/release/mc/20261226.md)   | [发布说明](content/release/mc/20261226.zh.md)   |
| KES 20261226                  | [Release notes](content/release/kes/20261226.md)  | [发布说明](content/release/kes/20261226.zh.md)  |
| silo-pkg 3.17.6               | [Release notes](content/release/pkg/3.17.6.md)    | [发布说明](content/release/pkg/3.17.6.zh.md)    |
| silo-pkg 3.17.4               | [Release notes](content/release/pkg/3.17.4.md)    | [发布说明](content/release/pkg/3.17.4.zh.md)    |
| Server 20261207               | [Release notes](content/release/silo/20261207.md) | [发布说明](content/release/silo/20261207.zh.md) |
| Console 2.8.2                 | [Release notes](content/release/console/2.8.2.md) | [发布说明](content/release/console/2.8.2.zh.md) |
| mcli 20261207                 | [Release notes](content/release/mc/20261207.md)   | [发布说明](content/release/mc/20261207.zh.md)   |
| KES 20261207                  | [Release notes](content/release/kes/20261207.md)  | [发布说明](content/release/kes/20261207.zh.md)  |
| silo-pkg 3.17.3               | [Release notes](content/release/pkg/3.17.3.md)    | [发布说明](content/release/pkg/3.17.3.zh.md)    |
| Server 20261112               | [Release notes](content/release/silo/20261112.md) | [发布说明](content/release/silo/20261112.zh.md) |
| Console 2.7.2                 | [Release notes](content/release/console/2.7.2.md) | [发布说明](content/release/console/2.7.2.zh.md) |
| Console 2.7.1                 | [Release notes](content/release/console/2.7.1.md) | [发布说明](content/release/console/2.7.1.zh.md) |
| mcli 20261112                 | [Release notes](content/release/mc/20261112.md)   | [发布说明](content/release/mc/20261112.zh.md)   |
| silo-pkg 3.16.1               | [Release notes](content/release/pkg/3.16.1.md)    | [发布说明](content/release/pkg/3.16.1.zh.md)    |
| Server 20261109               | [Release notes](content/release/silo/20261109.md) | [发布说明](content/release/silo/20261109.zh.md) |
| Console 2.7.0                 | [Release notes](content/release/console/2.7.0.md) | [发布说明](content/release/console/2.7.0.zh.md) |
| Console 2.6.0                 | [Release notes](content/release/console/2.6.0.md) | [发布说明](content/release/console/2.6.0.zh.md) |
| mcli 20261109                 | [Release notes](content/release/mc/20261109.md)   | [发布说明](content/release/mc/20261109.zh.md)   |
| silo-pkg 3.16.0               | [Release notes](content/release/pkg/3.16.0.md)    | [发布说明](content/release/pkg/3.16.0.zh.md)    |
| Server / mcli / KES 20261026  | [Release notes](content/release/silo/20261026.md) | [发布说明](content/release/silo/20261026.zh.md) |
| Console 2.5 系列，含 2.5.1    | [Release notes](content/release/console/2.5.1.md) | [发布说明](content/release/console/2.5.1.zh.md) |
| silo-pkg 3.15 系列，含 3.15.2 | [Release notes](content/release/pkg/3.15.2.md)    | [发布说明](content/release/pkg/3.15.2.zh.md)    |

精确源码版本、升级顺序与兼容性边界见[组件矩阵](content/compatibility/versions.zh.md)。

用 `helm pull oci://ghcr.io/pgsty/charts/silo --version 7.3.7` 获取 Helm 7.3.7。分布式集群请按[升级与回退指南](https://silo.pgsty.com/zh/operations/deployments/k8s-upgrade-minio-tenant-on-kubernetes/#cutover-20270101)整组切换。

`data/releases.yaml` 驱动首页与下载页。`server`、`client`、`console`、`kes` 分别设置 `published`。每个组件在公开归档、校验文件及相应镜像标签核实完毕后再将此项设为 `true`。此前继续使用对应的 `published_*` 记录。准备下一版前先更新这些记录。`windows_archive_format` 跟随实际制品。当前 Windows 归档为 ZIP，Linux 与 macOS 为 tar.gz。历史下载链接保留原格式，生产部署另行验收。

## 本地开发与校验

使用 Hugo、Go 1.27.5 或兼容的后续补丁版本、Git 与支持 `venv` 的 Python 3.10+。OINK 自带 CSS 和浏览器端资源，无需另装 Sass 编译器或 Node.js。

CI 使用 Go 1.27.5 和 Hugo 0.172.1。OINK 1.9.2 也支持 Hugo 0.173.1，20270101 文档在本地使用该版本校验。复现构建时请记录 Go 与 Hugo 版本。保留并检查构建警告，接受上游 LibSass 弃用警告，不启用 `--panicOnWarning`。

```bash
make dev     # 内存预览
make build   # 构建静态站点
make check   # 既有测试、Go 模块验证、Hugo 构建和内部链接检查
```

Makefile 禁用本地 Go/Hugo workspace 与主题替换，验证 `go.mod` 固定的已发布主题。构建产物不进入 Git。

## 内容与交付约定

### 贡献者记录

`data/home/contributors.yaml` 中经核对的名单驱动首页展示，并生成中英文贡献者页面、五个软件仓库（Server、Console、mcli、silo-pkg 与 KES）的 `CONTRIBUTORS.md` 及其 README 章节。名册承认代码提交与共同署名、各种状态的 PR、issue、评审、讨论和获准署名的安全报告。通过 SILO 分支历史核对已纳入的工作，并保留原 PR 的实际状态。

先拉取所列仓库的完整分页 GitHub 记录（`gh api --paginate --slurp 'repos/pgsty/REPO/issues?state=all&per_page=100'`）。另行核对 PR 评审、issue 评论、提交的共同作者和 GitHub Discussions。通过 GraphQL 分页读取讨论、评论和回复，在 `discussions` 中记录主题编号，用 `discussionComment: [主题编号, 评论 ID]` 记录代表性回复。讨论主题不计入 issue 或 PR 总数。

私有协作仓库使用 pulls 接口，即使关闭了 issues 也能查询 PR。公开数据只在所属项目的 `privatePRs` 字段记录数量，私有证据保存在 Git 之外。同一人使用多个账号时，从原始贡献核实身份并沿用其署名。

`cardNumber` 是永久保留的四位字符串。待确认公开署名者的卡号保存在维护者的私有记录中，获准后沿用预留卡号。新增贡献者按首次可核实的参与时间（UTC）、忽略大小写的 GitHub 用户名排序，从已分配和预留的最大卡号续编。报告日期缺失时使用 SILO 首次公开致谢日期，并标记 `dateBasis: acknowledgement`。Hugo 使用本地头像生成中英文可下载卡片。

核对描述、自动化账号、PR 状态、仓库总计与核对日期后，在同级软件仓库均已检出且 Python 已安装 PyYAML 的环境中运行以下命令。

```bash
python3 bin/contributors.py
python3 bin/contributor_avatars.py
python3 bin/contributors.py --check
make check
```

在站点目录运行主仓库的工具，可用同一份名单重新生成 README 贡献者合影。输出目录选用已检出的 `codex/repository-cards` 资源分支。

```bash
python3 ../silo/buildscripts/repository-cards/update.py --reviewed-site . --output /path/to/repository-cards
```

若同级仓库位于其他路径，可传入 `--workspace /path/to/checkouts`。涉及新公开页面或头像 URL 时，先发布文档站，再发布引用这些公开 URL 的源码仓库改动。

### 双语目录与归属约定

英文为默认语言，相邻维护中英文文件：

```text
content/operations/concepts/_index.md
content/operations/concepts/_index.zh.md
```

产品首页位于 `/`，文档总览位于 `/docs/`，迁移内容树保留既有的 MinIO 文档 URL 结构：

```text
/
├── operations/
├── administration/
├── developers/
├── reference/
├── integrations/
└── glossary/
```

- 同一分支维护相邻中英文页面，保留一致的章节锚点、组件版本与行为边界。
- 产品、运维、迁移、安全、设计与发布文档归本站；源码仓库保留入口和贡献说明。调查日志、私有安全材料和临时验收文件放在仓库外。
- 实质修改继承页面时在 Front Matter 中设置 `upstream_modified: true`，并保留 `upstream_link`：

```yaml
upstream_link: https://github.com/minio/docs # 页面衍生自的上游素材
upstream_modified: true # 超出格式转换范围的实质修改设为 true
```

- 原创页面（博客、下载与发布页、SILO 专属内容）不声明上游来源；若所在目录通过 cascade 继承了上游字段，使用 `upstream_link: ""` 显式退出。
- 历史版本文章保留原始版本与证据范围，以带日期的补充链接说明后续变化。优先引用固定提交，避免将源码合入、制品验收和生产部署混为一谈。
- 首页 Docker Pulls 指标卡统一指向 [`pgsty/silo`](https://hub.docker.com/r/pgsty/silo)，其数值包含历史 `pgsty/minio` 与当前 `pgsty/silo` 两个仓库的累计拉取量。
- 首页、案例页与文档入口按 `data/home/projects.yaml` 中的公开使用或引用记录统计项目数。首页六行 Logo 墙由 `data/home/wall.yaml` 按项目名选取，项目名不可重复。精选案例由 `data/home/cases.yaml` 从完整索引中单独选取。
- GitHub Stars、Docker Pulls 与服务端正式发布数由 `python3 bin/metrics.py` 生成。发布站点前刷新这些指标并检查差异，再运行 `make check`。
- Cloudflare Pages 发布 `main` 分支。新 URL 先随网站发布，再发布依赖这些路径的源码仓库改动；上线后核对精确提交和中英文页面。

## 署名与许可

本站全部文档内容按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权，部分内容衍生自 [MinIO Object Storage Documentation](https://github.com/minio/docs)（© 2020–Present MinIO, Inc.）并作修改。详见 [LICENSE](LICENSE)、[NOTICE.md](NOTICE.md)、[英文 README](README.md) 及 [AGENTS.md](AGENTS.md)。面向读者的说明发布在 [/zh/about/](https://silo.pgsty.com/zh/about/)：

| 页面                                                                   | 内容                                   |
| :--------------------------------------------------------------------- | :------------------------------------- |
| [/zh/about/license/](https://silo.pgsty.com/zh/about/license/)         | 软件采用 AGPLv3，文档采用 CC BY 4.0    |
| [/zh/about/trademark/](https://silo.pgsty.com/zh/about/trademark/)     | MinIO 名称的使用方式与非关联声明       |
| [/zh/about/attribution/](https://silo.pgsty.com/zh/about/attribution/) | 版权层次、衍生关系、翻译声明与署名格式 |
| [/zh/about/security/](https://silo.pgsty.com/zh/about/security/)       | 漏洞报告方式与安全修复发布渠道         |
