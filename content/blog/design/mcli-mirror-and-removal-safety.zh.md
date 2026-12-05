---
title: "mcli 安全删除、镜像对账与本地暂存替换边界"
linkTitle: "mcli 删除与镜像安全"
date: 2026-12-05
author: "PGSTY SILO 维护团队"
description: "说明 mcli 20261206 中普通 rb 非递归删除、递归 rm 保留逐对象 WORM 失败、mirror --remove 完整计划对账与原子本地替换的工程契约与平台边界。"
tags: [设计, mcli, 镜像, 安全, 存储]
weight: 10
url: "/zh/blog/design/mcli-mirror-and-removal-safety/"
---

**已合入 `pgsty/mc` `main` 分支（[PR #83](https://github.com/pgsty/mc/pull/83)、[PR #87](https://github.com/pgsty/mc/pull/87)、[PR #88](https://github.com/pgsty/mc/pull/88)、[PR #91](https://github.com/pgsty/mc/pull/91)），并已打标进入 [mcli 20261206](/zh/release/mcli-20261206/)（`RELEASE.2026-12-06T00-00-00Z`，[`81296ef3fe79`](https://github.com/pgsty/mc/commit/81296ef3fe79c95bd906641429ed2fdb1278a020)）。**

`mcli rb`、`mcli rm` 与 `mcli mirror --remove` 暴露出的四类数据安全缺口指向同一个根因：破坏性操作要么依赖过期的前置检查、要么在未排干已确认结果前提前退出、要么在尚未看清完整源端状态时就改动备份目标。2026 年 12 月的 `mcli` 维护合集为这三条命令建立了严格、可回归验证的数据保护契约。

## 1. 普通 `rb` 改为非递归空桶/空目录删除（`PR #87`） {#plain-rb}

此前不带 `--force` 执行 `mcli rb ALIAS/BUCKET` 时，客户端会先探测桶是否为空再走删除路径，容易与并发写入发生竞态或误触非空状态。

- **单一非递归删除（`51db0395`、`c9686dc0`）**：不带 `--force` 的 `rb` 现在直接发起非递归的 S3 删桶请求或本地目录非递归删除（`os.Remove`）。一旦并发写入新增了对象，或桶中仍存在历史版本与删除标记，服务端或操作系统会直接拒绝，命令返回非零退出码并保全数据。
- **保留显式升级开关**：确实需要清空内容的脚本必须传入 `--force`；删除整个 S3 别名下的所有桶继续要求同时传入 `--force --dangerous`。

## 2. 递归 `rm` 的逐对象 WORM 失败保留与请求边界（`PR #91`） {#recursive-rm}

面对包含 Object Lock 受保护对象的桶，递归 `rm` 曾出现单个受保护对象中断无关对象删除、丢失已确认删除回执、以及包含连续或尾部斜杠的对象键回执失真等问题。

- **对象级拒绝继续执行，请求级失败立即止步（`e72b1834`、`3479a041`）**：每条删除流一次仅保留一个在途 SDK 删除请求，对不兼容批量 XML 的键改为单对象提交，确保被拒条目保留原始键与版本号。逐对象 S3 `DeleteResult` 错误（例如 WORM 锁定或对象级 `AccessDenied`）输出对应键与版本号、置非零退出码，同时继续删除其余独立对象；传输、凭据或整批 HTTP 请求失败则停止后续批次且不再进入下一个桶。
- **排干已确认回执与版本流（`e25b8d36`）**：遇到取消或致命错误时，先取消列表再关闭未完成输入，排干已被服务端确认的删除回执（不冲刷尚未提交的半成品批次），并排干 SDK 缓冲的版本页防止后台生产者卡死。
- **原样保留 S3 对象键回执（`afc07947`）**：单对象与递归 `rm` 共享回执格式化逻辑，原样拼接服务端确认的 S3 键名，保留目录标记、重复斜杠与点段。

## 3. `mirror --remove` 完整对账与本地替换边界（`PR #83`、`PR #88`） {#mirror-reconciliation}

在 S3 与本地文件系统之间执行 `mirror --remove`（或 `--watch`）时，边列表边删除可能因列表截断而误删完好备份，在大小写/Unicode 规范化不敏感文件系统上引发别名碰撞，或在“文件替换为目录”时覆盖并发保存的本地文件。

| 风险场景 | `mcli 20261206` 强制契约 |
| --- | --- |
| 源端或目标端列表被截断 | `mirror --remove` 先完成全部对象比对（大型计划通过 `cmd/mirror-plan.go` 溢出到临时磁盘）再执行排队的复制与删除；截断列表直接丢弃比对结果，绝不误删现有备份。 |
| 别名根镜像与排除桶 | 镜像别名根时先对账存储桶再同步对象。被 `--exclude` 保留的桶完整保留其历史版本与删除标记（含 `null` 版本）。清理整个孤儿桶时，仍可能在返回 Object Lock 错误前先删掉未锁定版本。 |
| 本地空目录往返（`#83`） | 将本地空目录映射为以 `/` 结尾的零字节 S3 目录标记，下载回文件系统时重建空目录，同时与零字节普通文件严格区分。 |
| 同名别名冲突与 Unicode 规范化 | 当被排除名称与被选中名称指向同一份本地备份时，保留备份并在冲突覆盖或文件改目录时退出 `1`。从规范化不敏感文件系统重复上传时，复用 S3 中已有的等价 Unicode 拼写；若多个不同 S3 键折叠到同一个本地源条目，则报错拒绝。 |
| 带数据且以 `/` 结尾的 S3 键 | 下载到文件系统时，非空且以 `/` 结尾的 S3 键无法表示为本地目录，`mirror` 报告冲突并保留原本地备份。 |
| 并发本地保存与暂存目录恢复 | 本地“文件替换为目录”先在带所有权标记的暂存目录中准备（`cmd/mirror-local.go`），确认目标未被并发保存覆盖，且仅在最后一次计划复制完成后释放暂存目录。Linux 与 Darwin 通过不覆盖重命名原语（`RENAME_NOREPLACE` / `renameatx_np` `RENAME_EXCL`）保护并发保存；在 FreeBSD、NetBSD、OpenBSD、Solaris 及缺乏该原语的文件系统上，`mirror` 保守报错并原样保留旧文件。 |
| 监听模式预检与排除复核 | 仅在桶与 watch 预检通过后启动工作协程与状态统计，安全关闭未读的监听通知，并在 watch 模式删除备份前复核源端当前对象。 |
{.wide .expand}

## 验证与平台限制 {#verification}

- **测试覆盖**：`cmd/rb-main_test.go`（`TestRbWithoutForceOnlyDeletesEmptyBucket`、`TestRbLocalDirectoryChangesAfterStat`）、`cmd/rm-regression_test.go`、`cmd/client-s3-sdk-regression_test.go`、`cmd/mirror-plan_test.go`、`cmd/mirror-local_test.go` 与 `cmd/mirror_test.go`。
- **平台限制**：BSD/Solaris 及缺乏非覆盖原子重命名的文件系统上拒绝自动执行“文件替换为目录”是有意为之的安全边界，避免静默丢失并发本地修改；此类环境需先人工处理类型冲突再重新镜像。大型 `--remove` 计划需要可用的临时磁盘空间（进程退出时清理溢出文件）。

[mcli 20261206 发布说明](/zh/release/mcli-20261206/) · [mc PR #87](https://github.com/pgsty/mc/pull/87) · [mc PR #88](https://github.com/pgsty/mc/pull/88) · [mc PR #91](https://github.com/pgsty/mc/pull/91) · [mcli 兼容性说明](/zh/compatibility/mcli/)
