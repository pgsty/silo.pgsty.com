---
title: "Component Versions"
linkTitle: "Component Versions"
description: "SILO 20270101 builds, embedded and standalone components, verified image digests, Helm 7.3.7 and upgrade guidance."
url: "/compatibility/versions/"
weight: 5
type: docs
page_width: wide
icon: fa-solid fa-code-branch
---

**[SILO 20270101](/release/silo/20270101/)** is the current release. [Downloads](/download/) include Linux packages and archives for Linux, macOS and Windows. SILO Server, Console, mcli and silo-pkg form the supported stack. KES runs separately. Upstream MinIO and MC compatibility is best effort.

## Server 20270101 {#server-20270101}

<span id="published"></span>

Server uses package version `20270101000000.0.0`. Standalone mcli and KES remain at `20261226000000.0.0`. All five components use Go 1.27.5.

| Component                                     | GitHub Release                                                                                            | Signed commit target                                                                                                                |
| --------------------------------------------- | --------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------- |
| [SILO Server](/release/silo/20270101/)        | [`RELEASE.2027-01-01T00-00-00Z`](https://github.com/pgsty/silo/releases/tag/RELEASE.2027-01-01T00-00-00Z) | [`7bb08e92798f5791f46b73438bec43c2e942e445`](https://github.com/pgsty/silo/commit/7bb08e92798f5791f46b73438bec43c2e942e445)         |
| [mcli](/release/mc/20261226/)                 | [`RELEASE.2026-12-26T00-00-00Z`](https://github.com/pgsty/mc/releases/tag/RELEASE.2026-12-26T00-00-00Z)   | [`d0f8ffa4ded599b5fd24fd71214b788909e64df6`](https://github.com/pgsty/mc/commit/d0f8ffa4ded599b5fd24fd71214b788909e64df6)           |
| [Standalone Console](/release/console/2.8.8/) | [`v2.8.8`](https://github.com/pgsty/silo-console/releases/tag/v2.8.8)                                     | [`f8b2b297e2cb193062a037c371ff9f21d9d602a8`](https://github.com/pgsty/silo-console/commit/f8b2b297e2cb193062a037c371ff9f21d9d602a8) |
| [KES](/release/kes/20261226/)                 | [`RELEASE.2026-12-26T00-00-00Z`](https://github.com/pgsty/kes/releases/tag/RELEASE.2026-12-26T00-00-00Z)  | [`cd8a37a3d54bfb0033c76a1cf7c7af7789ff2d3d`](https://github.com/pgsty/kes/commit/cd8a37a3d54bfb0033c76a1cf7c7af7789ff2d3d)          |
| [silo-pkg](/release/pkg/3.17.6/)              | [`v3.17.6`](https://github.com/pgsty/silo-pkg/releases/tag/v3.17.6)                                       | [`ee7ff87f1f34d4d9d07b2735caf4907c19711900`](https://github.com/pgsty/silo-pkg/commit/ee7ff87f1f34d4d9d07b2735caf4907c19711900)     |
{.wide .expand}

**Embedded and standalone versions differ.** Server embeds [Console 2.8.7](https://github.com/pgsty/silo-console/tree/v2.8.7), mc 20261216 and silo-pkg v3.17.6. Its standard image includes the mcli 20261216 executable. The distroless image runs the Server directly. Standalone Console 2.8.8 uses mc `d0f8ffa4ded5`, the mcli 20261226 source.

Check the Server module versions with `go version -m`.

```text
github.com/pgsty/silo-console v0.0.0-20261225165934-2ed884b48846
github.com/pgsty/mc v0.0.0-20261215195441-7b509c194670
github.com/pgsty/silo-pkg/v3 v3.17.6
github.com/minio/minio-go/v7 v7.4.2-0.20261224194505-a625da073cc5
```

**Before upgrading**, read the [Server checklist](/release/silo/20270101/#upgrade). Defer deployments that purge delete markers by exact version across sites. [Verify every replica](/release/silo/20270101/#replication), size persistent Webhook queues and keep the KES backend and previous packages. Pause affected batch expiration and key rotation jobs. Compare saved filters with the original YAML and [recreate jobs with missing conditions](/release/silo/20270101/#batch) before resuming.

### Container images {#images-20270101}

Each image supports Linux amd64 and arm64. The two Server tags were verified against their floating tags on January 2, 2027. Other rows retain their component release digests. Pin the index digest for reproducible deployments.

| Docker Hub                                                               | Version tag                               | Floating tag | Index digest                                                              |
| ------------------------------------------------------------------------ | ----------------------------------------- | ------------ | ------------------------------------------------------------------------- |
| [`pgsty/kes`](https://hub.docker.com/r/pgsty/kes/tags)                   | `RELEASE.2026-12-26T00-00-00Z`            | `latest`     | `sha256:070324a15e00b454061f9e3c845614ba88e94d8e1e6a9b267f9bf57a01608797` |
| [`pgsty/mc`](https://hub.docker.com/r/pgsty/mc/tags)                     | `RELEASE.2026-12-26T00-00-00Z`            | `latest`     | `sha256:20164e69395ae07edfb81e9a5160cda33e36e86cdfabba6f11b7c3b8e5b5c8af` |
| [`pgsty/silo-console`](https://hub.docker.com/r/pgsty/silo-console/tags) | `v2.8.8`                                  | `latest`     | `sha256:5c54b5074489138d01d9d28e425caf0f7253ea04dfecaf9dce1fff4a9fb9a128` |
| [`pgsty/silo`](https://hub.docker.com/r/pgsty/silo/tags)                 | `RELEASE.2027-01-01T00-00-00Z`            | `latest`     | `sha256:8e9482e9d4f6164cfeff8c6a7d4cc220445ffd22c33befdd5f9f7688d356b0dd` |
| [`pgsty/silo`](https://hub.docker.com/r/pgsty/silo/tags)                 | `RELEASE.2027-01-01T00-00-00Z-distroless` | `distroless` | `sha256:e480a3b7bdbf3dff4a105016bb584dfe654c425cef6d431f323cb1b3f872e75c` |
{.wide .expand}

### Helm Chart 7.3.7 {#helm-737}

Pull `oci://ghcr.io/pgsty/charts/silo` with `--version 7.3.7`. The chart pins Server to 20270101 and `mcImage` to 20261216. Use the [coordinated OnDelete procedure](/operations/deployments/k8s-upgrade-minio-tenant-on-kubernetes/#cutover-20270101) for distributed upgrades and rollback.

[`chart-7.3.7`](https://github.com/pgsty/silo/tree/chart-7.3.7/helm/silo) · OCI `sha256:f5142a66fae82f58281630a0c388c16c84dc8b9d49a5eaeb2c6f1eb5174f0c2c`

`silo-7.3.7.tgz` SHA-256 `230a73e97b09bef30e3e157f942d4672e7b4c8c0e9557a5a4669ff6e597be3ed`

## Server 20261226 {#server-20261226}

Server, mcli and KES use package version `20261226000000.0.0`. Each component uses Go 1.27.5.

| Component                                     | GitHub Release                                                                                            | Signed commit target                                                                                                                |
| --------------------------------------------- | --------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------- |
| [SILO Server](/release/silo/20261226/)        | [`RELEASE.2026-12-26T00-00-00Z`](https://github.com/pgsty/silo/releases/tag/RELEASE.2026-12-26T00-00-00Z) | [`a5b4d63c3efe730caec33d0293b0bcc2d9197385`](https://github.com/pgsty/silo/commit/a5b4d63c3efe730caec33d0293b0bcc2d9197385)         |
| [mcli](/release/mc/20261226/)                 | [`RELEASE.2026-12-26T00-00-00Z`](https://github.com/pgsty/mc/releases/tag/RELEASE.2026-12-26T00-00-00Z)   | [`d0f8ffa4ded599b5fd24fd71214b788909e64df6`](https://github.com/pgsty/mc/commit/d0f8ffa4ded599b5fd24fd71214b788909e64df6)           |
| [Standalone Console](/release/console/2.8.8/) | [`v2.8.8`](https://github.com/pgsty/silo-console/releases/tag/v2.8.8)                                     | [`f8b2b297e2cb193062a037c371ff9f21d9d602a8`](https://github.com/pgsty/silo-console/commit/f8b2b297e2cb193062a037c371ff9f21d9d602a8) |
| [KES](/release/kes/20261226/)                 | [`RELEASE.2026-12-26T00-00-00Z`](https://github.com/pgsty/kes/releases/tag/RELEASE.2026-12-26T00-00-00Z)  | [`cd8a37a3d54bfb0033c76a1cf7c7af7789ff2d3d`](https://github.com/pgsty/kes/commit/cd8a37a3d54bfb0033c76a1cf7c7af7789ff2d3d)          |
| [silo-pkg](/release/pkg/3.17.6/)              | [`v3.17.6`](https://github.com/pgsty/silo-pkg/releases/tag/v3.17.6)                                       | [`ee7ff87f1f34d4d9d07b2735caf4907c19711900`](https://github.com/pgsty/silo-pkg/commit/ee7ff87f1f34d4d9d07b2735caf4907c19711900)     |
{.wide .expand}

**Embedded and standalone versions differ.** Server embeds [Console 2.8.7](https://github.com/pgsty/silo-console/tree/v2.8.7), mc 20261216 and silo-pkg v3.17.6. Its standard image includes the mcli 20261216 executable. The distroless image runs the Server directly. Standalone Console 2.8.8 uses mc `d0f8ffa4ded5`, the mcli 20261226 source.

Check the Server module versions with `go version -m`.

```text
github.com/pgsty/silo-console v0.0.0-20261225165934-2ed884b48846
github.com/pgsty/mc v0.0.0-20261215195441-7b509c194670
github.com/pgsty/silo-pkg/v3 v3.17.6
github.com/minio/minio-go/v7 v7.4.2-0.20261224194505-a625da073cc5
```

**Before upgrading**, read the [Server checklist](/release/silo/20261226/#upgrade). Defer deployments that purge delete markers by exact version across sites. [Verify every replica](/release/silo/20261226/#replication), size persistent Webhook queues and keep the KES backend and previous packages.

### Container images {#images-20261226}

All images support Linux amd64 and arm64. The floating tags below were checked at publication. Use the index digest to pin a deployment.

| Docker Hub                                                               | Version tag                               | Floating tag | Index digest                                                              |
| ------------------------------------------------------------------------ | ----------------------------------------- | ------------ | ------------------------------------------------------------------------- |
| [`pgsty/kes`](https://hub.docker.com/r/pgsty/kes/tags)                   | `RELEASE.2026-12-26T00-00-00Z`            | `latest`     | `sha256:070324a15e00b454061f9e3c845614ba88e94d8e1e6a9b267f9bf57a01608797` |
| [`pgsty/mc`](https://hub.docker.com/r/pgsty/mc/tags)                     | `RELEASE.2026-12-26T00-00-00Z`            | `latest`     | `sha256:20164e69395ae07edfb81e9a5160cda33e36e86cdfabba6f11b7c3b8e5b5c8af` |
| [`pgsty/silo-console`](https://hub.docker.com/r/pgsty/silo-console/tags) | `v2.8.8`                                  | `latest`     | `sha256:5c54b5074489138d01d9d28e425caf0f7253ea04dfecaf9dce1fff4a9fb9a128` |
| [`pgsty/silo`](https://hub.docker.com/r/pgsty/silo/tags)                 | `RELEASE.2026-12-26T00-00-00Z`            | `latest`     | `sha256:4689ceceda2aa0fd266c3c25036442a5c3af47abff78598a29c6df567c0942b8` |
| [`pgsty/silo`](https://hub.docker.com/r/pgsty/silo/tags)                 | `RELEASE.2026-12-26T00-00-00Z-distroless` | `distroless` | `sha256:f776d5f69aa1aac18668845bbf4c507f4b421c0cfcd9ccbe614d182a5e33ac4a` |
{.wide .expand}

### Helm Chart 7.3.6 {#helm-736}

Pull `oci://ghcr.io/pgsty/charts/silo` with `--version 7.3.6`. The chart pins Server to 20261226 and `mcImage` to 20261216. Use the [coordinated OnDelete procedure](/operations/deployments/k8s-upgrade-minio-tenant-on-kubernetes/#cutover-20261226) for distributed upgrades and rollback.

The README in the signed `chart-7.3.6` source and OCI package still shows 7.3.5 commands. For 7.3.6 use [the installation guide](/operations/deployments/k8s-deploy-minio-tenant-helm-on-kubernetes/#silo-chart) and the [coordinated upgrade procedure](/operations/deployments/k8s-upgrade-minio-tenant-on-kubernetes/#cutover-20261226). Verify Server 20261226 and the 20261216 bucket job image in your rendered manifests.

[`chart-7.3.6`](https://github.com/pgsty/silo/tree/chart-7.3.6/helm/silo) · OCI `sha256:5cac56bbd8d6e518dec21e88d0bee76241147103f381b41d46f48eeda86b33f6`

`silo-7.3.6.tgz` SHA-256 `6a31c051db67bb61f644d7c9c851ac7881dc2fd9ebe5c96aac079a6d98172cb2`

## Server 20261216 {#server-20261216}

The package version for Server, mcli and KES is `20261216000000.0.0`. Each component links to its upgrade notes and each version links to the corresponding GitHub release.

| Component                              | Release                                                                                                   | Source commit                                                                                                                       |
| -------------------------------------- | --------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------- |
| [SILO Server](/release/silo/20261216/) | [`RELEASE.2026-12-16T00-00-00Z`](https://github.com/pgsty/silo/releases/tag/RELEASE.2026-12-16T00-00-00Z) | [`863e1f307ed264f79dbb4a54f49e31d99c9c9e2e`](https://github.com/pgsty/silo/commit/863e1f307ed264f79dbb4a54f49e31d99c9c9e2e)         |
| [Console](/release/console/2.8.5/)     | [`v2.8.5`](https://github.com/pgsty/silo-console/releases/tag/v2.8.5)                                     | [`3d4dd70b50a6d21316ca5df0c6a3026c05826071`](https://github.com/pgsty/silo-console/commit/3d4dd70b50a6d21316ca5df0c6a3026c05826071) |
| [mcli](/release/mc/20261216/)          | [`RELEASE.2026-12-16T00-00-00Z`](https://github.com/pgsty/mc/releases/tag/RELEASE.2026-12-16T00-00-00Z)   | [`7b509c194670952f3635c6a5985f3d2368388a0b`](https://github.com/pgsty/mc/commit/7b509c194670952f3635c6a5985f3d2368388a0b)           |
| [silo-pkg](/release/pkg/3.17.5/)       | [`v3.17.5`](https://github.com/pgsty/silo-pkg/releases/tag/v3.17.5)                                       | [`9f986555c937113bfa7a7f08af8b09a6ae064dab`](https://github.com/pgsty/silo-pkg/commit/9f986555c937113bfa7a7f08af8b09a6ae064dab)     |
| [KES](/release/kes/20261216/)          | [`RELEASE.2026-12-16T00-00-00Z`](https://github.com/pgsty/kes/releases/tag/RELEASE.2026-12-16T00-00-00Z)  | [`06faf065b5a9a718d1f19a73a9b77d8adc32bfdc`](https://github.com/pgsty/kes/commit/06faf065b5a9a718d1f19a73a9b77d8adc32bfdc)          |
{.wide .expand}

The standard server image includes Console `v2.8.5` and the matching mcli. Upgrade standalone consoles, scheduled jobs and KES separately.

**Before switching.** Review [expiration, unfinished uploads and quotas](/release/silo/20261216/#before-upgrade). Pause mirror jobs, switch each cluster in a single maintenance window, then [rebuild both inventories](/release/mc/20261216/#upgrade). Check [usage scan freshness](/release/console/2.8.5/#usage) and, when applicable, [new encrypted writes](/release/kes/20261216/#upgrade).

**Go modules.** All five projects select Go `1.27.5`. Compare the server’s `go.mod` or `go version -m` output with these module versions.

```text
github.com/pgsty/silo-console v0.0.0-20261215200819-3d4dd70b50a6
github.com/pgsty/mc v0.0.0-20261215195441-7b509c194670
github.com/pgsty/silo-pkg/v3 v3.17.5
github.com/minio/minio-go/v7 v7.4.2-0.20261201125331-e5ff8843d678
```

### Container images {#images-20261216}

Each image supports `linux/amd64` and `linux/arm64`. The rolling tags below reflect the release date and can move. Pin production deployments to the version tag or multi-platform digest.

| Docker Hub image                                                         | Version tag                               | Rolling tag  | Multi-platform index digest                                               |
| ------------------------------------------------------------------------ | ----------------------------------------- | ------------ | ------------------------------------------------------------------------- |
| [`pgsty/silo`](https://hub.docker.com/r/pgsty/silo/tags)                 | `RELEASE.2026-12-16T00-00-00Z`            | `latest`     | `sha256:e4c99e238f95c277084ff4ea3d1767cda5cd53739d1405d86f5bb6cfa5022d8f` |
| [`pgsty/silo`](https://hub.docker.com/r/pgsty/silo/tags)                 | `RELEASE.2026-12-16T00-00-00Z-distroless` | `distroless` | `sha256:48f08ae4e9e666cd609b71261c87d339b7f7b05ca9678296f5e19f954cc03cbb` |
| [`pgsty/mc`](https://hub.docker.com/r/pgsty/mc/tags)                     | `RELEASE.2026-12-16T00-00-00Z`            | `latest`     | `sha256:6dbd022bd3c11bad8242646240b8fcd28f6facc1121b3616f6d0a49771f05080` |
| [`pgsty/silo-console`](https://hub.docker.com/r/pgsty/silo-console/tags) | `v2.8.5`                                  | `latest`     | `sha256:577dbd70ea0c42a52870e0f7477a9dedd14d626b5e38e6b4f03047e3e97bd9ca` |
| [`pgsty/kes`](https://hub.docker.com/r/pgsty/kes/tags)                   | `RELEASE.2026-12-16T00-00-00Z`            | `latest`     | `sha256:bfa16885a0555fe480854eef9432fb9c2e10cb7ade902ed326015d6d01e1baea` |
{.wide .expand}

### Helm Chart 7.3.5 {#helm-735}

Install [chart 7.3.5](https://github.com/pgsty/silo/tree/chart-7.3.5/helm/silo) from `oci://ghcr.io/pgsty/charts/silo`. It sets `appVersion`, `image.tag` and `mcImage.tag` to `RELEASE.2026-12-16T00-00-00Z`. Set both image tags explicitly when reusing old values. See [installation and upgrades](/release/silo/20261216/#helm).

The OCI manifest digest for this chart is `sha256:c05baae872cc9796ae2a6c812261f214aeb0172b97cff1fd304e1d8719d34012`.

The downloaded Helm archive `silo-7.3.5.tgz` has SHA-256 `3af766b27087d852e58a48a7829a2222a75a91602dfbe856eab7e8029afa5bef`. Use this checksum for the file on disk and the manifest digest for `helm pull`. The [GitHub source archive](/operations/deployments/k8s-deploy-minio-tenant-helm-on-kubernetes/#silo-chart) has a different layout and checksum.

## Server 20261207 {#server-20261207}

The December 7, 2026 stack included **[SILO Server 20261207](/release/silo/20261207/)** (`RELEASE.2026-12-07T07-00-00Z`, package `20261207070000.0.0`), paired with **[Console 2.8.2](/release/console/2.8.2/)**, **[mcli 20261207](/release/mc/20261207/)** (`20261207070000.0.0`), **[silo-pkg 3.17.3](/release/pkg/3.17.3/)**, Helm chart **`7.3.0`**, and optional **[KES 20261207](/release/kes/20261207/)** (`20261207070000.0.0`). The maintained PGSTY stack is supported. Upstream MinIO/MC compatibility is best effort.

| Component                       | Released version / Go module                                                                                               | Notes / source                                                                   |
| ------------------------------- | -------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------- |
| Server                          | [`RELEASE.2026-12-07T07-00-00Z`](/release/silo/20261207/) (package `20261207070000.0.0`, published `2026-12-07T03:15:28Z`) | `ce33110a0f5b7a16a162846ade0e1b07117266c8`                                       |
| Embedded and standalone Console | [`v2.8.2`](/release/console/2.8.2/) (`v0.0.0-20261207000234-2e9e7c17f5ef`)                                                 | `2e9e7c17f5efe584b9119f51d498b7284eaa2f5e`                                       |
| mcli / MC module                | [`RELEASE.2026-12-07T07-00-00Z`](/release/mc/20261207/) (package `20261207070000.0.0`)                                     | `3713ca1e713edd143c588bc6d97167fe07b00e99`                                       |
| Shared package                  | [`github.com/pgsty/silo-pkg/v3 v3.17.3`](/release/pkg/3.17.3/)                                                             | `69d06355f82ba891824278f25721edfa9e29d69f`                                       |
| Upstream S3 SDK                 | `github.com/minio/minio-go/v7 v7.4.2-0.20261201125331-e5ff8843d678`                                                        | `e5ff8843d678` (verified upstream commit)                                        |
| Optional KES                    | [`RELEASE.2026-12-07T07-00-00Z`](/release/kes/20261207/) (package `20261207070000.0.0`)                                    | `227f3239e0d13592ab7cced8f31c8e455e38aaf9`                                       |
| Helm chart                      | `helm/silo 7.3.0`                                                                                                          | Optional Kubernetes probes (`#372`), `appVersion` `RELEASE.2026-12-07T07-00-00Z` |
| Go / platform archives          | **Go 1.27.4**                                                                                                              | Windows ZIP; Linux/macOS tar.gz (Console Windows is amd64 only)                  |
{.wide .expand}

| Docker Hub image                    | Published tags                            | Multi-platform manifest digest                                            |
| ----------------------------------- | ----------------------------------------- | ------------------------------------------------------------------------- |
| `docker.io/pgsty/silo`              | `RELEASE.2026-12-07T07-00-00Z`            | `sha256:03a0c8c46c8d171499b7a7765aaea4e868b1efa6c2706b792f863ceffcf3a293` |
| `docker.io/pgsty/silo` (distroless) | `RELEASE.2026-12-07T07-00-00Z-distroless` | `sha256:f9785ef1b41589d4fb2363e4d2a1923c4349006b1cdcc842365374d64fdbfb3a` |
| `docker.io/pgsty/silo-console`      | `v2.8.2`                                  | `sha256:5b7bd823e4997e6a4f030f80937b98ee73564858b502ffc45cdbf7271e2df411` |
| `docker.io/pgsty/mc`                | `RELEASE.2026-12-07T07-00-00Z`            | `sha256:a06865b0188e26e91e710f38ade6025c71de209a90035607822f1518f949e6b9` |
| `docker.io/pgsty/kes`               | `RELEASE.2026-12-07T07-00-00Z`            | `sha256:5aed8e915f13888637f3a558f6c218cc2cddbbe700f08520df2f3c5d0833c44e` |
{.wide .expand}

## Server 20261112 {#server-20261112}

| Component                       | Released version / Go module                                                                        | Fixed source                                                    |
| ------------------------------- | --------------------------------------------------------------------------------------------------- | --------------------------------------------------------------- |
| Server                          | `RELEASE.2026-11-12T00-00-00Z` (package `20261112000000.0.0`, published `2026-11-12T05:17:26Z`)     | `44e848fedf8cec3d8c0da4b1aa8422390a2b7a8b`                      |
| Embedded and standalone Console | `v2.7.2` (`v0.0.0-20261112031746-0e7953ff59c4`)                                                     | `0e7953ff59c4a1eb77c7d203b265e6783ff18d01`                      |
| mcli / MC module                | `RELEASE.2026-11-12T00-00-00Z` (`v0.0.0-20261111180825-a37a9f054fba`, package `20261112000000.0.0`) | `a37a9f054fba828a0bbbceb4e9ff247ccf09c28d`                      |
| Shared package                  | `github.com/pgsty/silo-pkg/v3 v3.16.1`                                                              | `433f7eefa714a30b72ca70c4dffcd5faca25804f`                      |
| Upstream S3 SDK                 | `github.com/minio/minio-go/v7 v7.4.2-0.20261025165926-320af050c445`                                 | `320af050c445` (verified upstream commit)                       |
| Optional KES                    | `RELEASE.2026-10-26T00-00-00Z` (package `20261026000000.0.0`)                                       | `e9b4f1acebc11d61b42f876da8df48f548750cc9`                      |
| Helm chart                      | `helm/silo 7.0.5`                                                                                   | `44e848fedf8cec3d8c0da4b1aa8422390a2b7a8b`                      |
| Go / platform archives          | **Go 1.27.4**                                                                                       | Windows ZIP; Linux/macOS tar.gz (Console Windows is amd64 only) |
{.wide .expand}

| Docker Hub image                    | Historical 20261112 tags                                                                       | Multi-platform manifest digest                                            |
| ----------------------------------- | ---------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------- |
| `docker.io/pgsty/silo`              | `RELEASE.2026-11-12T00-00-00Z`                                                                 | `sha256:c20d112390b9a9ce8c11b8af95ad35bcaa62f4759663c09c936cd8d2b511f329` |
| `docker.io/pgsty/silo` (distroless) | `RELEASE.2026-11-12T00-00-00Z-distroless`                                                      | `sha256:a72e17773bdeb151999f9bf9d3bd842fb03850a577b730ab8c63343bb1f468fd` |
| `docker.io/pgsty/silo-console`      | `v2.7.2` (`v2.7.1`: `sha256:2afef06f8505eadb24d657acd0f68c78bce8b148b1d9b74981454560fa3b055f`) | `sha256:41ea21e782475e230fc19f59da6c96373387da2974c3cffea0bd4eebf604cb47` |
| `docker.io/pgsty/mc`                | `RELEASE.2026-11-12T00-00-00Z`                                                                 | `sha256:b532278b7a3747dbab6fe45eebb40a653efa704e6758e24e9d9ec54fc96c1800` |
| `docker.io/pgsty/kes`               | `RELEASE.2026-10-26T00-00-00Z`                                                                 | `sha256:ea36fcdd260c606eb89e693b0949aea73b149359605273a98fcf13c8433049cd` |
{.wide .expand}

KES is not embedded in Server and maintains an independent release cycle. [20261112 release and upgrade notes](/release/silo/20261112/) and [Server 20261112 upgrade checks](/compatibility/server/#maintenance-20261112) cover `.minio.sys` quorum verification, multi-pool cutover write draining, multi-site service-account edit freezes, strict policy JSON decoding, and per-node S3 readiness checks; the [20261109 upgrade boundaries](/release/silo/20261109/#upgrade) continue to apply when upgrading from `20261026` or earlier.

## Server 20261109 {#server-20261109}

| Component                       | Released version / Go module                                                                        | Fixed source                                                    |
| ------------------------------- | --------------------------------------------------------------------------------------------------- | --------------------------------------------------------------- |
| Server                          | `RELEASE.2026-11-09T00-00-00Z` (package `20261109000000.0.0`, published `2026-11-09T17:01:27Z`)     | `d998292387ccf1d2907749e0fb1575ef5fb93fda`                      |
| Embedded and standalone Console | `v2.7.0` (`v0.0.0-20261109114619-4e91ae506e70`)                                                     | `4e91ae506e706ccdecb512b1d8b5ab4d9871d505`                      |
| mcli / MC module                | `RELEASE.2026-11-09T00-00-00Z` (`v0.0.0-20261109021353-e1d4cc5abfe0`, package `20261109000000.0.0`) | `e1d4cc5abfe00b674eb36347399e7398990be467`                      |
| Shared package                  | `github.com/pgsty/silo-pkg/v3 v3.16.0`                                                              | `b7aeea85e84e8888d6ab424c7123a1297711bc3f`                      |
| Upstream S3 SDK                 | `github.com/minio/minio-go/v7 v7.4.2-0.20261025165926-320af050c445`                                 | `320af050c445` (verified upstream commit)                       |
| Optional KES                    | `RELEASE.2026-10-26T00-00-00Z` (package `20261026000000.0.0`)                                       | `e9b4f1acebc11d61b42f876da8df48f548750cc9`                      |
| Helm chart                      | `helm/silo 7.0.4`                                                                                   | `d998292387ccf1d2907749e0fb1575ef5fb93fda`                      |
| Go / platform archives          | **Go 1.27.3**                                                                                       | Windows ZIP; Linux/macOS tar.gz (Console Windows is amd64 only) |
{.wide .expand}

Historical 20261109 Docker Hub digests: `pgsty/silo:RELEASE.2026-11-09T00-00-00Z` (`sha256:08ce1505b5eacefbad1ca07159b242b9ce045a11c2817e3bc257b25f77bbc02d`), `pgsty/silo:RELEASE.2026-11-09T00-00-00Z-distroless` (`sha256:fdf726815e38c2d1cb06c640e237daa83b3914e58099aecd073fef9d8e42cb00`), `pgsty/silo-console:v2.7.0` (`sha256:85aeb3ce802eb4aaae33503bcb665dc72c7544db037b5cda5ffae73b26719892`), and `pgsty/mc:RELEASE.2026-11-09T00-00-00Z` (`sha256:82b1c51de77aa7687d4d2c1a2b388dc7752528a64377c48a3e1271dcac39dbcf`). See [20261109 release notes](/release/silo/20261109/) and [Server 20261109 upgrade checks](/compatibility/server/#maintenance-20261109).

## Standalone Console {#console}

[Console v2.8.5](/release/console/2.8.5/) (`3d4dd70b50a6`) is available separately and embedded in [Server 20261216](/release/silo/20261216/). Upgrade standalone services and usage workers separately. Check the [scan completion time](/release/console/2.8.5/#usage) and [LDAP login path](/release/console/2.8.5/#ldap) after the switch.

<span id="console-2-7-2"></span><span id="console-2-6-0"></span>

[SILO Server 20261207](/release/silo/20261207/) embeds and ships alongside standalone [Console 2.8.2](/release/console/2.8.2/) (`2e9e7c17f5ef`).
It enforces strict custom bucket-policy validation (`BucketPolicy.ValidateStrict`),
honors Go default TLS key exchange groups on the inbound HTTPS listener (`#104`),
sizes **Buckets** table columns to the container width with stable scrollbar gutters (`#98`),
retains opening modals across immediate `Escape` dismissal, saves only modified supported
API settings (`#92`, `#94`), fixes Windows deep-path downloads and custom download filenames
(`#91`, `#94`), constrains long filenames in Object details (`#96`, `SILO #367`), aligns
LDAP/OpenID environment tooltips (`#93`, `#94`), and updates DOMPurify (`3.5.1`), React
Router (`7.18.7`), [silo-pkg v3.17.3](/release/pkg/3.17.3/), [mcli 20261207](/release/mc/20261207/) (`3713ca1e713e`),
and upstream `minio-go` (`e5ff8843d678`) on Go 1.27.4.

Previous [2.7.2](/release/console/2.7.2/) (`0e7953ff59c4a1eb77c7d203b265e6783ff18d01`, embedded in
[SILO Server 20261112](/release/silo/20261112/)) and [2.7.1](/release/console/2.7.1/) (`3825ebc44451fdc8eefda3d4ec523a79dfecb236`)
preserved service-account policy inheritance on metadata edits, blocked empty
inline-policy variants, preserved request hosts on `--host 0.0.0.0` HTTP-to-HTTPS
redirects, and enforced strict policy JSON decoding; [2.7.0](/release/console/2.7.0/)
(`4e91ae506e706ccdecb512b1d8b5ab4d9871d505`, embedded in Server 20261109) added ten UI languages
and usage-worker TLS fixes; [2.6.0](/release/console/2.6.0/) (`f8ab146695fd1df74e4b84128a286d552921bf00`)
added usage scans; and Server 20261026 retains Console 2.5.1.

## mcli 20261207 {#mcli-20261207}

<span id="mcli-20261112"></span><span id="mcli-20261109"></span>

[mcli 20261207](/release/mc/20261207/) uses tag
`RELEASE.2026-12-07T07-00-00Z` and package `20261207070000.0.0` (`3713ca1e713e`), built with Go 1.27.4,
[silo-pkg v3.17.3](/release/pkg/3.17.3/), and upstream `minio-go`
`v7.4.2-0.20261201125331-e5ff8843d678`. It delivers `ls --sort=size`, non-recursive
plain `rb` with all-target preflight and `./<alias>` local path resolution, recursive
`rm` WORM failure preservation, full-plan `mirror --remove` reconciliation, raw S3 key
preservation, watch exclusion barriers, portable staged local downloads, TLS/proxy hardening,
reliable `support perf` outcomes, and scriptable `--json` output.
Server 20261207 and Console 2.8.2 adopt mcli 20261207; historical Server 20261112 retains
[mcli 20261112](/release/mc/20261112/) (`a37a9f054fba828a0bbbceb4e9ff247ccf09c28d`),
Server 20261109 retains [mcli 20261109](/release/mc/20261109/) (`e1d4cc5abfe00b674eb36347399e7398990be467`),
and older binaries retain their original embedded client builds.

## Shared package v3.17.3 {#pkg-3-17-3}

<span id="pkg-3-17-2"></span><span id="pkg-3-17-1"></span><span id="pkg-3-17-0"></span><span id="pkg-3-16-1"></span><span id="pkg-3-16-0"></span>

[silo-pkg v3.17.3](/release/pkg/3.17.3/) (`69d06355f82ba891824278f25721edfa9e29d69f`) enforces literal KMS key-scoped authorization (`44aa961`), rejects ambiguous star-prefixed unqualified resources (`*-prod`, `***`) on policy writes while failing closed on stored policies, isolates S3, S3 Tables, and KMS resource namespaces across `admin:*` and `NotAction` statements, adds `BucketPolicy.ValidateStrict`, refines IAM bucket-level resource matching (`#17`), and normalizes SSE-KMS condition key comparison (`#16`).

Historical Server 20261112, Console 2.7.2, and mcli 20261112 retain [silo-pkg v3.16.1](/release/pkg/3.16.1/) (`433f7eefa714a30b72ca70c4dffcd5faca25804f`); historical Server 20261109 retains [silo-pkg v3.16.0](/release/pkg/3.16.0/) (`b7aeea85e84e8888d6ab424c7123a1297711bc3f`). External Go consumers must select `v3.17.3` and rebuild.

## Released 20261026 components {#server-20261026}

<span id="server-20261025"></span>

| Component                       | Released version                       | Fixed source / module                      |
| ------------------------------- | -------------------------------------- | ------------------------------------------ |
| Server                          | `RELEASE.2026-10-26T00-00-00Z`         | `c3ad836aed0d8a7d23c2e44a5eaa3009d08525e3` |
| Embedded and standalone Console | `v2.5.1`                               | `v0.0.0-20261026153924-fff1618d9abb`       |
| mcli / MC module                | `RELEASE.2026-10-26T00-00-00Z`         | `v0.0.0-20261026120214-0ceb298cdcd0`       |
| Shared package                  | `github.com/pgsty/silo-pkg/v3 v3.15.2` | `0416eb1f450536ca2cc3592c2c2a06a3df88d4e0` |
| Upstream S3 SDK                 | `github.com/minio/minio-go/v7`         | `v7.4.2-0.20261025165926-320af050c445`     |
| Optional KES                    | `RELEASE.2026-10-26T00-00-00Z`         | `e9b4f1acebc11d61b42f876da8df48f548750cc9` |
| Go / platform archives          | **Go 1.27.3**                          | Windows ZIP; Linux/macOS tar.gz            |
{.wide .expand}

The 20261026 Server, mcli and KES artifacts use package version `20261026000000.0.0`. Upgrading a standalone Console deployment does not replace an older Server's embedded UI or server-side behavior; built-in policy Reset, live bucket inventory reads, and the lifecycle and replication fixes require Server 20261026.

[Combined release notes](/release/silo/20261026/) · [Console 2.5](/release/console/2.5.1/) · [pkg 3.15](/release/pkg/3.15.2/) · [Upgrade checks](/compatibility/server/#maintenance-20261026) · [Downloads](/download/)

Official container images are published on Docker Hub under `pgsty/silo`, `pgsty/mc`, `pgsty/silo-console`, and `pgsty/kes` (package-repository mirrors may update slightly after GitHub Releases). The historical dependency graphs below are retained for upgrade and rollback checks.

## Server 20261018 release {#october-release}

The target is `RELEASE.2026-10-18T00-00-00Z`, package version `20261018000000.0.0`, selected source [`0cd388c66`](https://github.com/pgsty/silo/commit/0cd388c666f8211f552604ae73448a066e9c25ce). The GitHub release is **public**, with anonymous downloads and Docker Hub images verified on 2026-10-19. See the [20261018 release notes](/release/silo/20261018/) for features, security changes, compatibility and remaining limits.

[20261015](/release/silo/20261015/) remains a historical Draft superseded by the [20261018 release](/release/silo/20261018/#delivery), which delivers the October Object Lock, IAM, and LIST repairs (absent from Server 20260916).

## October component graph {#october-components}

| Component                      | Selected by Server 20261018                       |
| ------------------------------ | ------------------------------------------------- |
| Embedded Console               | v2.4.2, `v0.0.0-20261017112417-ef2dd2c41d21`      |
| MC module / image-bundled mcli | 20261018, `v0.0.0-20261017101407-fa3b8bf72458`    |
| Server shared package          | `github.com/pgsty/silo-pkg/v3 v3.14.3`            |
| Upstream S3 SDK                | `github.com/minio/minio-go/v7 v7.4.1`             |
| Build toolchain                | Go 1.27.2; Console frontend uses Node 24.22.0 LTS |
{.wide .expand}

The historical Console v2.4.2 and mcli 20261018 releases declare pkg v3.14.2; Server's module graph selects v3.14.3. The [v3.14.2 dependency baseline](/release/pkg/3.14.2/) and v3.14.3 [admin-action classification optimization](/release/pkg/3.14.3/) preserve APIs, policy formats and authorization behavior. Server must select Console and MC replacements explicitly; Go does not inherit dependency replacements. The supported integration target is the PGSTY stack, with best-effort upstream MinIO/MC compatibility.

## September 16 dependency graph {#source}

[Console v2.4.1](/release/console/2.4.1/) selects the released pkg and MC
sources below. These identities are verified through the public Go proxy and
checksum database.

- **Console:** `v0.0.0-20260916075814-1360e26d976d` →
  [`1360e26d976d`](https://github.com/pgsty/silo-console/commit/1360e26d976d82eda395b0b2e449df8c9d49f39c), tag `v2.4.1`.
- **pkg:** `v3.14.1` → `fa657ef431ae22e720df37e5144cf00f67102945`.
- **MC:** `v0.0.0-20260916070421-e952aa78f10a` →
  [`e952aa78f10a`](https://github.com/pgsty/mc/commit/e952aa78f10a2b77dd525a2b7e3143bcda0cd377), tag `RELEASE.2026-09-16T00-00-00Z`.
- **Upstream minio-go:** `v7.3.1-0.20260915093545-32e1f32cb176`.
- **JWX / strfmt / React Router:** v3.3.0 / v0.27.2 / v7.18.4.

Console's embedded frontend is rebuilt from this graph. Its Go dependency uses
the canonical pseudo-version because the historical module path has no `/v2`
suffix. Server embedders must copy both Console and MC replacements; see the
[Console integration notes](/compatibility/console/#source).

Review the [password-permission migration](/compatibility/password-permissions/)
before upgrading: `admin:ChangeMyPassword` and `admin:CreateUser` now express
separate operations. The [Server changelog](https://github.com/pgsty/silo/blob/main/CHANGELOG.md)
and source links below describe the storage, IAM and HTTP changes needed for
coordinated Server upgrades.

### Storage, IAM and HTTP repairs {#september-reliability}

The following changes shipped in Server 20260916 and are absent from Server
20260903. Use the linked PRs and source records to check each repair's scope.

| <span style="display:inline-block;min-width:10rem">Area</span> | <span style="white-space:nowrap">Merged PRs</span>                                                                                                                                              | Operator-visible behavior                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| -------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Multi-pool storage                                             | [#188](https://github.com/pgsty/silo/pull/188)<br>[#189](https://github.com/pgsty/silo/pull/189)                                                                                                | Ordinary single-object version DELETE reconciles copies across pools; reconciliation preserves tag state. The opt-in GET-frequency pool-tiering feature was removed.                                                                                                                                                                                                                                                                                                                                                                        |
| Conditional multipart completion                               | [#190](https://github.com/pgsty/silo/pull/190)                                                                                                                                                  | Preconditions use the logical current object across all pools, preventing an older pool copy from accepting a stale ETag or rejecting the current one.                                                                                                                                                                                                                                                                                                                                                                                      |
| Multipart discovery and cancellation                           | [#198](https://github.com/pgsty/silo/pull/198)<br>[#213](https://github.com/pgsty/silo/pull/213)                                                                                                | Server 20260916 defaults to legacy listing and cancellation. Explicit strict mode discovers persistent uploads across pools and sets, continues after native marker uploads disappear, and requires majority cancellation confirmations. Strict mode requires a coordinated writer upgrade and legacy drain; see the [upgrade contract](/blog/design/list-multipart-uploads/#implementation-20260916).                                                                                                                                      |
| Ordinary conditional PUT                                       | [#207](https://github.com/pgsty/silo/pull/207)                                                                                                                                                  | Public write conditions use the logical current object across all pools, including draining pools. Readability and destination-version changes are detailed [below](#conditional-put).                                                                                                                                                                                                                                                                                                                                                      |
| IAM revocations                                                | [#191](https://github.com/pgsty/silo/pull/191)<br>[#192](https://github.com/pgsty/silo/pull/192)                                                                                                | Peer deletion notifications reload committed state. Durable deletion versions and retained revocation boundaries prevent stale site replay from restoring revoked identities or their older grants.                                                                                                                                                                                                                                                                                                                                         |
| Replicated tags and delete markers                             | [#193](https://github.com/pgsty/silo/pull/193)<br>[#196](https://github.com/pgsty/silo/pull/196)                                                                                                | SSE-KMS copies preserve tag revision times; tag deletion advances its revision and resists delayed events. Delete-marker purges retain their identity and retry state through MRF recovery.                                                                                                                                                                                                                                                                                                                                                 |
| Delete-marker purges                                           | [`eb4f5e5b3`](https://github.com/pgsty/silo/commit/eb4f5e5b3)<br>[`254b19ac0`](https://github.com/pgsty/silo/commit/254b19ac0)<br>[`358ab38fb`](https://github.com/pgsty/silo/commit/358ab38fb) | An exact-version purge never creates the marker on drives that lack it, a retried purge of a missing version needs a write-quorum majority of absent drives, healed markers keep their replication and purge metadata, and a queued marker creation is re-checked against the source under the replication lock before it is sent. Remaining gaps are listed [below](#pending) and in [#217](https://github.com/pgsty/silo/issues/217); see the [third round of the replication record](/blog/design/replication-reliability/#third-round). |
| Listing under drive disagreement                               | [`8d06424b1`](https://github.com/pgsty/silo/commit/8d06424b1)                                                                                                                                   | A null object version that has listing quorum is kept when a newer minority of drives would otherwise hide it. Rolling restarts with concurrent overwrites can still omit readable keys from a successful LIST; see [below](#pending), [#218](https://github.com/pgsty/silo/issues/218) and the [design record](/blog/design/list-null-version-quorum/).                                                                                                                                                                                    |
| Pool migration tags                                            | [`fced86303`](https://github.com/pgsty/silo/commit/fced86303)                                                                                                                                   | Rebalance and decommission carry object tags and their revision fields to the destination pool for ordinary and multipart writes. Tags lost by earlier migrations are not recovered; see [multi-pool object consistency](/blog/design/multi-pool-object-consistency/#migration-tags).                                                                                                                                                                                                                                                       |
| Replica metadata                                               | [#194](https://github.com/pgsty/silo/pull/194)                                                                                                                                                  | Restoring replication metadata no longer reintroduces the transport-only `aws-chunked` encoding into stored object metadata.                                                                                                                                                                                                                                                                                                                                                                                                                |
| Request-header timeout                                         | [#196](https://github.com/pgsty/silo/pull/196)                                                                                                                                                  | `--read-header-timeout` / `MINIO_READ_HEADER_TIMEOUT` reaches the HTTP server and imposes an absolute HTTP/1 header-reading deadline, even while bytes keep arriving. HTTP/1 bodies retain the existing rolling idle timeout.                                                                                                                                                                                                                                                                                                               |
{.wide .expand}

**Upgrade and compatibility requirements:**

- **IAM requires a coordinated upgrade of all participating servers.** Mixed
  old/new nodes sharing an IAM backend and rolling downgrade are unsupported.
  Back up complete IAM storage and required encryption material; a live admin
  export omits deletion history. Older credentials for a recreated parent may
  need reissuance. Pre-upgrade deletions whose history is already lost cannot be
  reconstructed automatically. Follow the [IAM upgrade and rollback guide](/operations/replication/iam-upgrade/).
- **Unavailable pools can now fail writes and deletes more consistently.**
  Conditional multipart completion fails if any pool's metadata is unreadable,
  even when GET/HEAD can use another pool. Ordinary version DELETE also fails
  on unreadable pools or cleanup errors; insufficient read quorum returns
  `503 SlowDownRead`. Retry after recovery. Successful deletion does not promise
  immediate removal from every drive while outbound delete replication is pending.
- **Access-frequency pool tiering was never in Server 20260903.** Only builds
  containing the experimental feature need its
  [configuration/XML migration](/compatibility/access-tiering-removal/).
  Ordinary lifecycle expiration, remote-tier transitions, rebalance and
  decommission remain available.
- Purge audit status is normalized from `COMPLETE` to `COMPLETED`. Malformed
  historical tag revisions can fail and retry; this repair does not reconstruct
  their history. A shorter header timeout also constrains TLS handshake reads;
  this is not a new total-duration limit for HTTP/1 uploads or downloads.
- Objects with recorded tag revisions take **one extra metadata COPY per
  object** during explicit resync or heal; when the destination is KMS-encrypted
  by bucket default, that copy rewrites the object data. Replication rules with
  tag filters still evaluate target eligibility against the post-deletion
  (empty) tagging state, and arbitrary site clock skew remains outside the
  repaired ordering guarantees. Both endpoints of a replication pair must run
  the repaired build for tombstones to be honored; an old peer still drops
  empty-value revisions. See [Replicated Tag Ordering](/blog/design/replicated-tag-ordering/).

The [R4–R8 integration record](https://github.com/pgsty/silo/blob/40220bd836cbd066ca424fa4dc5dbb90057fb55a/docs/investigations/r4-r8-integration/README.md)
contains source hashes, local tests and remaining acceptance limits. PR #196's
11 checks passed before merge.

### Console shared downloads {#console-sharing}

[Console #56](https://github.com/pgsty/silo-console/pull/56) and
[Server #209](https://github.com/pgsty/silo/pull/209) resolve the anonymous proxy
boundary reported in [Console #52](https://github.com/pgsty/silo-console/issues/52).
The proxy only accepts object-content GETs at the configured S3 origin and
rejects redirects, system paths and query-selected non-download operations.
No sharing-disable environment variable was added. Normal public, presigned and
versioned downloads remain supported; see the [behavior and design tradeoffs](/reference/minio-server/settings/console/#object-sharing).

The fix is released in [Console v2.4.1](/release/console/2.4.1/).
The exact release source passed the complete CI matrix, vulnerability checks
and release workflow. Real API and browser sharing tests passed in standalone
and embedded deployments; the downloaded standalone binary also passed the
sharing regression against a SILO fixture.

### Ordinary conditional PUT {#conditional-put}

The separate cross-pool conditional PUT defect in
[#199](https://github.com/pgsty/silo/issues/199) was reproduced on published
Server 20260903. [PR #207](https://github.com/pgsty/silo/pull/207) was merged as
[`9b4ae82a29cc`](https://github.com/pgsty/silo/commit/9b4ae82a29cc2290fb5be7b551ec3d8cf7acdd99)
after its head `4620be394b52` passed all eight CI checks on 2026-09-16.
**The repair shipped in Server 20260916.** Its behavior is:

- Ordinary multi-pool `If-Match` / `If-None-Match` conditions use the logical
  current object across all pools. Unreadable metadata can prevent acceptance
  even when GET still works from another pool; read-quorum failures return 503.
  Restore readability or heal before retrying.
- When a destination `versionId` is supplied, the public condition still
  compares the current object. The requested destination version is preserved;
  internal replication keeps its addressed-version checks. Unconditional PUT
  and single-pool conditions retain their existing behavior.
- A successful conditional overwrite does not retire stale copies in other
  pools, and upgrading cannot recover historical accepted overwrites. Existing
  modification-time/pool ordering remains in use; this adds no global clock
  ordering guarantee.

The multipart-completion fix in #190 neither introduced nor repaired this PUT
defect. Final packaged-candidate and rollout acceptance remain tracked in
[#203](https://github.com/pgsty/silo/issues/203).

### Work still pending {#pending}

- **Upgrade and historical-state readiness:** [#200](https://github.com/pgsty/silo/issues/200)
  tracks the [IAM upgrade/restore rehearsal](/operations/replication/iam-upgrade/);
  [#201](https://github.com/pgsty/silo/issues/201) tracks [historical replica inventory and repair validation](/operations/replication/replica-metadata-audit/).
- **Release delivery:** [#202](https://github.com/pgsty/silo/issues/202)
  collects release notes and component identities; [#203](https://github.com/pgsty/silo/issues/203)
  tracks final artifact and multi-process validation.
- **Multi-site delete-marker convergence:** the source-side re-check in
  `254b19ac0` does not cover creations already in flight or replayed from
  another site, and minority marker copies left by a crash after a
  majority-acknowledged purge have no proven persistent cleanup owner.
  [#217](https://github.com/pgsty/silo/issues/217) tracks the receiver-side
  design; see the
  [design record](/blog/design/replication-reliability/#third-round-limits).
- **Listing during rolling restarts:** [#239](https://github.com/pgsty/silo/pull/239)
  (shipped in [Server 20261018](/release/silo/20261018/)) carries the follow-up to [#218](https://github.com/pgsty/silo/issues/218): confirm
  eligible unresolved latest-object entries, distinguish deletion from read
  failure and preserve terminal errors through pagination. It adds no disk
  format, client parameter or migration switch. See the [current design and
  acceptance limits](/blog/design/listing-recovery-lock-cost/).
- **Pool migration and historical tags:** the final 20261018 artifacts passed
  four local 2/3-pool rebalance/decommission cases, including tags, versions,
  markers and interruption/recovery. See the [October migration repair](/blog/design/multi-pool-object-consistency/#migration-20261018).
  Tags lost before the repair need a separate audit.
- **Multipart listing:** [#79](https://github.com/pgsty/silo/issues/79) remains
  open. Server 20261018 withdraws the default persistent scan and retires the
  optional strict mode. Public listing again uses a node-local cache or an
  exact-key lookup; complete discovery, prefix/pagination semantics and delayed
  creation writes remain unresolved. See the [current contract and capacity evidence](/blog/design/list-multipart-uploads/#implementation).

## Dependency and release order {#order}

1. Verify the upstream SDK commit and required fixes. Keep the upstream
   `github.com/minio/minio-go/v7` path; the retired `silo-go` fork is not part of
   the maintained graph.
2. Validate and publish pkg under `github.com/pgsty/silo-pkg/v3`, including its
   migration notes. Resolve the tag through the Go proxy and checksum database.
3. Update MC to that pkg and SDK, validate it, then publish the calendar-tagged
   mcli release. Go consumers select its canonical pseudo-version.
4. Update Console's direct pkg requirement and explicit MC replacement, validate
   its embedded frontend and integration, and publish Console when a release is
   intended. An accepted immutable source commit can also be selected explicitly.
5. Update Server's direct pkg/SDK requirements and both PGSTY replacements,
   client archive hashes, image and Helm client pins. Validate the complete graph
   before a separate Server release, image publication and cluster rollout.
{.steps}

Go does not inherit a dependency module's `replace` directives. Server must
explicitly select both maintained Console and MC even when Console already
selects MC. Console and MC retain their historical MinIO module paths; pkg uses
its own path directly. Legacy transitive `minio/pkg/v3` from `colorjson`/`dperf`
is separate from the maintained policy implementation.

Console v2.4.2, mcli 20261018 and the Server 20261018 release use Go **1.27.2**; the September stack used Go **1.27.1**.
The pkg v3.14.x line retains a Go **1.26** library floor and was race-tested with Go **1.26.8**.
Server 20261026 and 20261109, standalone Console v2.5.1 through v2.7.0, mcli 20261026 and 20261109, and pkg v3.15.2 and v3.16.0 require Go **1.27.3**. The Go x/* dependencies were refreshed.
The effective go-systemd version stays **v22.6.0** because v22.7.0 fails to compile
on NetBSD; Console's tablewriter **v0.0.5** replacement preserves its MC API.

Other dependencies are updated for concrete CVE and bug fixes. The September 13 Go scans found no reachable or imported vulnerable
package, while retaining module-only **GO-2026-5932** in unused OpenPGP code.

The supported integration target is the coordinated PGSTY stack. Compatibility
with unmodified upstream MinIO/MC and other S3 implementations is best effort.

## September 16 Server source review {#source-review}

Server 20260916 source [`2a4d51406b7e`](https://github.com/pgsty/silo/commit/2a4d51406b7ed87af5fe6fe0f801f3290f96eb3c) selects pkg v3.14.1, upstream minio-go `32e1f32cb176`, Console v2.4.1 source `1360e26d976d`, and MC `e952aa78f10a` (mcli 20260916). The published Server tag is `RELEASE.2026-09-16T00-00-00Z`, package version `20260916000000.0.0`.

- #213 retains **legacy as the multipart default**. Strict requires `MINIO_API_MULTIPART_LISTING` in the process environment and restart, with no shared dynamic key. Majority cancellation confirmation is strict-only. See [settings](/reference/minio-server/settings/core/#multipart-listing) and the [upgrade contract](/blog/design/list-multipart-uploads/#implementation-20260916).
- [Multi-pool consistency](/blog/design/multi-pool-object-consistency/), [conditional DELETE](/blog/design/conditional-delete/) and [Object Lock replication ordering](/blog/design/object-lock-replication-ordering/) distinguish logical current objects, addressed versions and persistence locks.
- [Federated CopyObject](/blog/design/federated-copy-object/) and [SSE-C replica integrity](/blog/design/ssec-replica-integrity/) describe logical-byte checksums, encryption and historical-object limits.
- [Durable IAM revocation](/blog/design/iam-revocations/) and [bucket configuration convergence](/blog/design/bucket-metadata-convergence/) document coordinated upgrades, deletion history and the default-off `MINIO_SITE_REPLICATION_METADATA_TOMBSTONES` switch.
- [Request-header timeouts](/blog/design/request-header-timeouts/) and [Go 1.27 TLS/OIDC](/blog/design/go127-tls-oidc-discovery/) explain their separate scopes.
- The [September security chronicle](/blog/security/20260916-release-hardening/) records SN-2026-012/013/014 and their distinct component delivery boundaries.

These later Server repairs are not in 20260903; original Object Lock fixes and other released prerequisites retain their explicitly identified earlier release boundaries.

Final storage repairs also include migration tag preservation in [`fced86303`](https://github.com/pgsty/silo/commit/fced8630365fd57d6116c595b65252bcd12e13be), null-version quorum in [`8d06424b1`](https://github.com/pgsty/silo/commit/8d06424b126b4ac640cd076a4585b66f2ec753a6), and exact-version purge, marker metadata and queued-creation fixes in `eb4f5e5b3` / `254b19ac0` / `358ab38fb`. Late creation/crash residue in [#217](https://github.com/pgsty/silo/issues/217) and restart-time listing omissions in [#218](https://github.com/pgsty/silo/issues/218) remain known limitations.

## October 15 source acceptance {#october-source}

**Included in the Server 20261015 draft; not shipped in the public Server 20260916.**
[PR #233](https://github.com/pgsty/silo/pull/233), merged as
[`d94b3b3c9251`](https://github.com/pgsty/silo/commit/d94b3b3c9251af5a9dbdb2d178e892c4de75204a),
clears absent fields when reusing legacy `xl.meta` headers and keeps scanner
updates separate from final caches. Storage formats, RPC fields and dependency
versions are unchanged. The [problem and repair record](/blog/design/stale-metadata-reuse/)
documents deterministic regression coverage, a two-process scanner check,
post-merge CI, and operator verification. The source repair entered the
[Server 20261015](/release/silo/20261015/) draft and shipped publicly in [Server 20261018](/release/silo/20261018/).

## Repairs after 20261015 included in 20261018 {#post-20261015}

20261018 adds commit-metadata error classification (#232), upload-time parsing (#236), checksum and Console errors (#229/#238), IAM Admin authorization and bulk self-listing (#242, `995439260`), LIST recovery and directory preservation (#239, `3dd53eb81`, `2080b3d03`), empty upload-parent cleanup (`0f9199e0c`) and withdrawal of public persistent scanning (`4733e1423`). The shared package is now v3.14.3. The final candidate also includes migration overwrite/delete-marker repairs (`60c7179dd`, `1748f62c7`) and durable STS enumeration, revocation propagation and missed-notification recovery (`0cd388c66`).

The [20261018 release notes](/release/silo/20261018/) cover behavior, upgrade steps and remaining work. Former strict users lose durable listing and strict cancellation; #79 and #217 remain unresolved.
