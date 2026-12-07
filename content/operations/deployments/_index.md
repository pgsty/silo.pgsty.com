---
title: "Deployment and Upgrades"
description: "Choose a deployment model, install SILO, and plan upgrades using the exact component versions."
url: "/operations/deployments/"
weight: 20
---

Choose a deployment model, install SILO, and plan upgrades using the exact component versions. The current release stack uses [SILO Server 20261207](/release/silo-20261207/) (`RELEASE.2026-12-07T07-00-00Z`, package `20261207070000.0.0`, standalone `helm/silo` chart `7.3.0`), paired with [Console 2.8.2](/release/console-2.8.2/), [mcli 20261207](/release/mcli-20261207/), [silo-pkg `v3.17.3`](/release/pkg-3.17.3/), and optional [KES 20261207](/release/kes-20261207/).

- [Installation and package management](/operations/deployments/installation/)
- [Bare-metal deployment](/operations/deployments/baremetal/)
- [Kubernetes deployment](/operations/deployments/kubernetes/)
- [Upgrade a bare-metal deployment](/operations/deployments/baremetal-upgrade-minio-deployment/)
- [Upgrade a Kubernetes deployment](/operations/deployments/k8s-upgrade-minio-tenant-on-kubernetes/)
- [Component versions and upgrade boundaries](/compatibility/versions/)

Inherited MinIO Operator instructions do not establish release acceptance for arbitrary upstream versions. The maintained stack is SILO, SILO Console, mcli, and silo-pkg; upstream compatibility is best effort.
