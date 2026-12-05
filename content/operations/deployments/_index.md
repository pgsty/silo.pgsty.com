---
title: "Deployment and Upgrades"
description: "Choose a deployment model, install SILO, and plan upgrades using the exact component versions."
url: "/operations/deployments/"
weight: 20
---

Choose a deployment model, install SILO, and plan upgrades using the exact component versions. The current published baseline is [SILO Server 20261112](/release/silo-20261112/) (`RELEASE.2026-11-12T00-00-00Z`, package `20261112000000.0.0`, standalone `helm/silo` chart `7.0.5`), paired with [Console 2.7.2](/release/console-2.7.2/), [mcli 20261112](/release/mcli-20261112/), and [silo-pkg `v3.16.1`](/release/pkg-3.16.1/). **[silo-pkg `v3.17.0`](/release/pkg-3.17.0/)** is published and **[SILO 20261206](/release/silo-20261206/)** (`helm/silo` chart `7.2.0` on `main`, [mcli 20261206](/release/mcli-20261206/) and [Console 2.8.0](/release/console-2.8.0/) in Draft Release) is in release preparation.

- [Installation and package management](/operations/deployments/installation/)
- [Bare-metal deployment](/operations/deployments/baremetal/)
- [Kubernetes deployment](/operations/deployments/kubernetes/)
- [Upgrade a bare-metal deployment](/operations/deployments/baremetal-upgrade-minio-deployment/)
- [Upgrade a Kubernetes deployment](/operations/deployments/k8s-upgrade-minio-tenant-on-kubernetes/)
- [Component versions and upgrade boundaries](/compatibility/versions/)

Inherited MinIO Operator instructions do not establish release acceptance for arbitrary upstream versions. The maintained stack is SILO, SILO Console, mcli, and silo-pkg; upstream compatibility is best effort.
