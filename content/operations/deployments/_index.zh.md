---
title: "部署与升级"
description: "选择部署方式，安装 SILO，并按实际组件版本安排升级。"
url: "/zh/operations/deployments/"
weight: 20
---

**准备升级到 [SILO 20261226](/zh/release/silo/20261226/)。** 安装指南使用已发布的二进制和镜像。升级前请核对[组件版本](/zh/compatibility/versions/#server-20261226)与[裸机](/zh/operations/deployments/baremetal-upgrade-minio-deployment/#cutover-20261226)或 [Kubernetes](/zh/operations/deployments/k8s-upgrade-minio-tenant-on-kubernetes/#cutover-20261226) 检查清单，为每个分布式集群安排统一重启。

[Server 20261226](/zh/release/silo/20261226/) 内嵌 Console **2.8.7**、mc **20261216** 和 [silo-pkg 3.17.6](/zh/release/pkg/3.17.6/)。标准镜像与 Helm 7.3.6 建桶任务保留 mcli 20261216。独立 [Console 2.8.8](/zh/release/console/2.8.8/)、[mcli 20261226](/zh/release/mc/20261226/) 和可选 [KES 20261226](/zh/release/kes/20261226/) 单独安装。详见[组件版本与摘要](/zh/compatibility/versions/#server-20261226)。

- [安装与软件包管理](/zh/operations/deployments/installation/)
- [裸机部署](/zh/operations/deployments/baremetal/)
- [Kubernetes 部署](/zh/operations/deployments/kubernetes/)
- [升级裸机部署](/zh/operations/deployments/baremetal-upgrade-minio-deployment/)
- [升级 Kubernetes 部署](/zh/operations/deployments/k8s-upgrade-minio-tenant-on-kubernetes/)
- [组件版本与升级边界](/zh/compatibility/versions/)

继承的 MinIO Operator 指南不构成对任意上游版本的发布验收承诺。正式维护组合为 SILO、SILO Console、mcli 和 silo-pkg；上游兼容性尽最大努力提供。
