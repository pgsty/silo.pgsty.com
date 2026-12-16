---
title: "Deployment and Upgrades"
description: "Choose a deployment model, install SILO, and plan upgrades using the exact component versions."
url: "/operations/deployments/"
weight: 20
---

**[SILO 20261216](/release/silo/20261216/).** The installation guides use published binaries and images. Before upgrading, review the [component versions](/compatibility/versions/#server-20261216) and follow the [bare-metal](/operations/deployments/baremetal-upgrade-minio-deployment/#cutover-20261216) or [Kubernetes](/operations/deployments/k8s-upgrade-minio-tenant-on-kubernetes/#cutover-20261216) checklist. Plan a coordinated restart for each distributed cluster.

Choose a deployment model, install SILO, and plan upgrades using the exact component versions. The current release stack uses [SILO Server 20261216](/release/silo/20261216/) (`RELEASE.2026-12-16T00-00-00Z`, package `20261216000000.0.0`, standalone `helm/silo` chart `7.3.5`), paired with [Console 2.8.5](/release/console/2.8.5/), [mcli 20261216](/release/mc/20261216/), [silo-pkg `v3.17.5`](/release/pkg/3.17.5/), and optional [KES 20261216](/release/kes/20261216/).

- [Installation and package management](/operations/deployments/installation/)
- [Bare-metal deployment](/operations/deployments/baremetal/)
- [Kubernetes deployment](/operations/deployments/kubernetes/)
- [Upgrade a bare-metal deployment](/operations/deployments/baremetal-upgrade-minio-deployment/)
- [Upgrade a Kubernetes deployment](/operations/deployments/k8s-upgrade-minio-tenant-on-kubernetes/)
- [Component versions and upgrade boundaries](/compatibility/versions/)

Inherited MinIO Operator instructions do not establish release acceptance for arbitrary upstream versions. The maintained stack is SILO, SILO Console, mcli, and silo-pkg; upstream compatibility is best effort.
