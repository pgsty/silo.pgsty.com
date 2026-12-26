---
title: "Deployment and Upgrades"
description: "Choose a deployment model, install SILO, and plan upgrades using the exact component versions."
url: "/operations/deployments/"
weight: 20
---

**[SILO 20261226](/release/silo/20261226/).** The installation guides use published binaries and images. Before upgrading, review the [component versions](/compatibility/versions/#server-20261226) and follow the [bare-metal](/operations/deployments/baremetal-upgrade-minio-deployment/#cutover-20261226) or [Kubernetes](/operations/deployments/k8s-upgrade-minio-tenant-on-kubernetes/#cutover-20261226) checklist. Plan a coordinated restart for each distributed cluster.

[Server 20261226](/release/silo/20261226/) embeds Console **2.8.7**, mc **20261216** and [silo-pkg 3.17.6](/release/pkg/3.17.6/). The standard image and Helm 7.3.6 bucket jobs keep mcli 20261216. Install [Console 2.8.8](/release/console/2.8.8/), [mcli 20261226](/release/mc/20261226/) and optional [KES 20261226](/release/kes/20261226/) separately. [Component versions and digests](/compatibility/versions/#server-20261226).

- [Installation and package management](/operations/deployments/installation/)
- [Bare-metal deployment](/operations/deployments/baremetal/)
- [Kubernetes deployment](/operations/deployments/kubernetes/)
- [Upgrade a bare-metal deployment](/operations/deployments/baremetal-upgrade-minio-deployment/)
- [Upgrade a Kubernetes deployment](/operations/deployments/k8s-upgrade-minio-tenant-on-kubernetes/)
- [Component versions and upgrade boundaries](/compatibility/versions/)

Inherited MinIO Operator instructions do not establish release acceptance for arbitrary upstream versions. The maintained stack is SILO, SILO Console, mcli, and silo-pkg; upstream compatibility is best effort.
