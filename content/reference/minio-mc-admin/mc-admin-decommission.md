---
title: "mc admin decommission"
url: "/reference/minio-mc-admin/mc-admin-decommission/"
weight: 50
upstream_link: https://github.com/minio/docs/blob/35f2bb81280a3573c64947e8bd979e2c7026d2dd/source/reference/minio-mc-admin/mc-admin-decommission.rst
upstream_modified: true
---

<a id="mc-admin-decommission"></a>
<a id="minio-mc-admin-decommission"></a>

<a id="command-mc.admin.decommission"></a>

## Syntax {#syntax}

**[mcli 20261216](/release/mc/20261216/#deployment)** Pool discovery is read-only. An active pool is a normal state. An incomplete response is insufficient to confirm retirement. After an interruption, [keep source drives attached](/operations/deployments/baremetal-decommission-server-pool/#resume-20261216) until status and destination verification both pass.

The [`mc admin decommission`](#command-mc.admin.decommission) command starts the decommissioning process for a MinIO [server pools](/operations/concepts/#minio-intro-server-pool). Decommissioning is designed for removing an older server pool whose hardware is no longer sufficient or performant compared to the pools in the deployment. MinIO automatically migrates data from the decommissioned pool to the remaining pools in the deployment based on the ratio of free space available in each pool.

See [Decommission Server Pools](/operations/deployments/baremetal-decommission-server-pool/#minio-decommissioning) for a complete procedure on decommissioning a server pool.

> [!NOTE]
> **Decommissioning is Permanent**
>
> Once SILO begins decommissioning a pool, it marks that pool as *permanently* inactive ("draining"). Cancelling or interrupting the decommissioning procedure does **not** restore the pool to an active state.
>
> Decommissioning is a major administrative operation that requires careful planning and capacity verification before execution. The supported server for [`mcli admin`](/reference/minio-mc-admin/#command-mc.admin) is SILO; compatibility with unmodified upstream MinIO is best effort.

```shell
mc admin [GLOBALFLAGS] decommission start|status|cancel ALIAS TARGET
```

### Parameters {#parameters}

##### `start` {#mc.admin.decommission.start}

*Required* Starts the decommissioning process for the server pool specified to [`TARGET`](#mc.admin.decommission.TARGET).

Requires specifying [`TARGET`](#mc.admin.decommission.TARGET)

##### `status` {#mc.admin.decommission.status}

*Required* Returns the decommissioning status of all server pools on the specified [`ALIAS`](#mc.admin.decommission.ALIAS):

- **Active** - The pool is active and not scheduled for decommissioning.
- **Draining** - The pool is currently decommissioning.
- **Draining (Failed)** - The decommissioning process failed and requires manually restart.
- **Draining (Cancelled)** - The decommissioning process was manually cancelled.

If the command includes a [`TARGET`](#mc.admin.decommission.TARGET), the command output includes the rate of data migration *if* decommissioning is in progress.

##### `cancel` {#mc.admin.decommission.cancel}

*Required* Cancels an ongoing decommissioning process on the pool specified to [`TARGET`](#mc.admin.decommission.TARGET).

Requires specifying [`TARGET`](#mc.admin.decommission.TARGET).

Cancelling a decommissioning process does not return the pool to an active state. You must eventually complete the decommissioning process and remove the pool from the deployment. You can resume the process by running [`mc admin decommission start`](#mc.admin.decommission.start) again against the pool.

##### `ALIAS` {#mc.admin.decommission.ALIAS}

*Required* The [alias](/reference/minio-mc/mc-alias-set/#alias) of the MinIO deployment on which to start the decommissioning process.

##### `TARGET` {#mc.admin.decommission.TARGET}

The full description of the server pool on which the command operates. For example:

```shell
https://minio-{01...04}.example.net:9000/mnt/disk{1...4}
```

### Global Flags {#global-flags}

This command supports any of the [global flags](/reference/minio-mc/#minio-mc-global-options).

## Behavior {#behavior}

In [SILO 20261109](/release/silo/20261109/) (`RELEASE.2026-11-09T00-00-00Z`), pool decommissioning enforces the following migration guarantees:

- Moves objects whose copies use differing erasure layouts across pools ([#261](https://github.com/pgsty/silo/issues/261)), ILM-expired current versions ([#265](https://github.com/pgsty/silo/issues/265)), and versions whose multi-pool lifecycle expiry cannot safely complete ([#278](https://github.com/pgsty/silo/issues/278)).
- Retains remote-tier payloads while another pool still references them ([#306](https://github.com/pgsty/silo/issues/306), [#308](https://github.com/pgsty/silo/issues/308)). Keep all configured remote tiers available until decommissioning completes.
- Continues migrating remaining buckets when one bucket cannot finish, while preserving explicit cancellation ([#307](https://github.com/pgsty/silo/issues/307)).

## Examples {#examples}

See [Decommission Server Pools](/operations/deployments/baremetal-decommission-server-pool/#minio-decommissioning) for a complete procedure on decommissioning a server pool.
