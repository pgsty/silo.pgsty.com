---
title: "部署与升级"
description: "选择部署方式，安装 SILO，并按实际组件版本安排升级。"
url: "/zh/operations/deployments/"
weight: 20
---

选择部署方式，安装 SILO，并按实际组件版本安排升级。当前正式发布基线为 [SILO Server 20261112](/zh/release/silo-20261112/)（`RELEASE.2026-11-12T00-00-00Z`，软件包版本 `20261112000000.0.0`，独立 `helm/silo` Chart `7.0.5`），配套 [Console 2.7.2](/zh/release/console-2.7.2/)、[mcli 20261112](/zh/release/mcli-20261112/) 与 [silo-pkg `v3.16.1`](/zh/release/pkg-3.16.1/)。**[silo-pkg `v3.17.0`](/zh/release/pkg-3.17.0/)** 已发布，**[SILO 20261206](/zh/release/silo-20261206/)**（`main` 分支 `helm/silo` Chart `7.2.0`，[mcli 20261206](/zh/release/mcli-20261206/) 与 [Console 2.8.0](/zh/release/console-2.8.0/) 处于 Draft Release）正处于发布准备阶段。

- [安装与软件包管理](/zh/operations/deployments/installation/)
- [裸机部署](/zh/operations/deployments/baremetal/)
- [Kubernetes 部署](/zh/operations/deployments/kubernetes/)
- [升级裸机部署](/zh/operations/deployments/baremetal-upgrade-minio-deployment/)
- [升级 Kubernetes 部署](/zh/operations/deployments/k8s-upgrade-minio-tenant-on-kubernetes/)
- [组件版本与升级边界](/zh/compatibility/versions/)

继承的 MinIO Operator 指南不构成对任意上游版本的发布验收承诺。正式维护组合为 SILO、SILO Console、mcli 和 silo-pkg；上游兼容性尽最大努力提供。
