---
title: "MCLI Client Compatibility Notes"
linkTitle: "MC Client"
description: "Compatibility, behavior changes, installation, and the current pgsty/mc release"
url: "/compatibility/mcli/"
weight: 20
type: docs
icon: fa-solid fa-terminal
---

`mcli` is Silo's build of the MinIO Client (`mc`). This page records where the two are interchangeable and where they differ.

[`pgsty/mc`](https://github.com/pgsty/mc) forked from the upstream [`minio/mc`](https://github.com/minio/mc) at its final commit, [`77f82e18`](https://github.com/minio/mc/commit/77f82e18b5401a65958f1619df6ebb994634bd88) (2025-11-06). The upstream repository was archived in July 2026 without ever cutting a release that contains that commit — so every `mcli` release is strictly newer than any official `mc` binary ever published. Documented fork releases: [20260313], [20260321], [20260417], [20260804](/release/mc/20260804/), [20260806](/release/mc/20260806/), [20260903](/release/mc/20260903/), [20260913](/release/mc/20260913/), [20260916](/release/mc/20260916/), [20261018](/release/mc/20261018/), [20261026](/release/silo/20261026/#mcli), [20261109](/release/mc/20261109/), [20261112](/release/mc/20261112/), [20261207](/release/mc/20261207/), and [20261216](/release/mc/20261216/), [20261226](/release/mc/20261226/). Historical notes retain their own comparison baselines.

> [!TIP]
> The published [downloads](/download/#client) and the versioned Docker image correspond to [mcli 20261226](/release/mc/20261226/) (`RELEASE.2026-12-26T00-00-00Z`, package `20261226000000.0.0`).

<span id="next-release"></span>

<span id="current-release"></span>

## mcli 20261226 {#release-20261226}

Copies retain standard headers and identically named user fields. Across aliases use `cp -a` and check tags before removing the original. Ordinary copies or moves can omit tags. Review [copy and mirror checks](/release/mc/20261226/#metadata). The standard Server image and Helm 7.3.6 bucket jobs keep mcli 20261216.

## Changes in mcli 20261216 {#release-20261216}

[mcli 20261216](/release/mc/20261216/) rechecks source-only and destination-only listings. Before upgrading either endpoint, pause ordinary mirrors as well as jobs with `--remove`. Upgrade both endpoints and the binaries used by jobs. Use the [mirror inventory checks](/reference/minio-mc/mc-mirror/#inventory-checks) and include the actual filters and overwrite policy in the preview.

- A whole-site removal preview can include historical versions, delete markers and the bucket itself. Review every action, including zero-byte entries. A preview cannot reserve a key against later writes.
- Check both output and exit status. An ordinary `diff` difference can return 0. An incomplete comparison can fail after partial output. Review the [script changes](/release/mc/20261216/#scripting) for `event rm`, `ilm`, `du` and `find`.
- A watch can rescan automatically after a peer interruption only for the [negotiated one-way mode](/release/mc/20261216/#watch). Reconcile other modes independently.

## Changes in 20261207 {#release-20261207}

[mcli 20261207](/release/mc/20261207/) (`RELEASE.2026-12-07T07-00-00Z`, Go `1.27.4`, [silo-pkg v3.17.3](/release/pkg/3.17.3/), upstream `minio-go` `e5ff8843d678`) is published standalone and bundled in [SILO Server 20261207](/release/silo/20261207/) alongside [Console 2.8.2](/release/console/2.8.2/). Major script and behavioral changes over `20261112`:

- **JSON scripting and errors:** Global `--json` applies to nested commands when stdout is redirected. For record-oriented commands such as `support perf` and `ls`, read one record per line and check the process exit status. Policy exports keep multiline JSON documents, `batch generate` emits YAML, structured JSON errors preserve numeric values, and fatal errors include the failed target when available ([PR #87](https://github.com/pgsty/mc/pull/87)). Scripts can omit `--api-key` and `_MC_SUBNET_API_KEY`; both remain accepted for compatibility while local diagnostics use deployment credentials.
- **Listings and batch monitoring:** `ls --sort=size` sorts objects largest-first per target (`#85`, `#86`, buffering one target at a time; failed pages can print sorted partial rows and exit `1`). `batch status` keeps watching when a saved running state is newer than an older terminal update, rechecks active job definitions during live streaming so canceled jobs exit cleanly, and verifies lock-skip terminal metrics against persisted status (`f76e0834`, `3713ca1e`).
- **Safe removals, mirror reconciliation, and TLS/proxy verification:** Plain `rb` (without `--force`) performs non-recursive empty-bucket/directory removal (`#87`) and preflight-resolves every target client before any removal so invalid aliases, S3 object/prefix paths (`alias/bucket/prefix`), or namespace root guards fail upfront while relative local directories such as `./<alias>` stay local (`#89`, [PR #93](https://github.com/pgsty/mc/pull/93), `3713ca1e`); recursive `rm` continues removing independent keys after per-object WORM/permission errors, stops further batches on request failure, drains confirmed deletions, and keeps verbatim S3 key receipts (`#91`); `mirror` preserves empty directories (`#83`), preserves raw relative S3 keys across `mirror` and `cp -r`, protects unreadable source symlinks, completes `--remove` comparisons before mutating backups, enforces `--watch` exclusion barriers and serialized local overwrites even without `--remove`, stages ordinary local downloads under signed `restore-target` locks (with NFS RW `flock`, `v2-nolock` reclamation, and `Lstat`-verified atomic rename fallback on exFAT, `#90`, `3713ca1e`), and honors target custom CAs, `TLS 1.2`, connection deadlines, and per-alias TOFU across direct and HTTP/HTTPS `CONNECT` proxies. See [removal and mirror safety design](/blog/design/mcli-mirror-and-removal-safety/) and [support perf results](/reference/minio-mc/mc-support-perf/#results).

<a id="candidate-policy-edit" data-td-print-local></a>

## Changes inherited from 20261112 {#release-20261112}

[mcli 20261112](/release/mc/20261112/) (`a37a9f054fba`, Go `1.27.4`, [silo-pkg v3.16.1](/release/pkg/3.16.1/)) accepts an explicit empty policy document, such as `{}` or `{"Statement":[]}`, with `admin user svcacct edit --policy`, `admin accesskey edit --policy`, `idp ldap accesskey edit --policy`, and `idp openid accesskey edit --policy` ([#78](https://github.com/pgsty/mc/issues/78); `admin user svcacct set` already accepted empty policy documents), and enforces strict JSON policy decoding across IAM and bucket policy commands (rejecting unknown fields, trailing payloads, empty `Principal: {}`, and unsupported `NotPrincipal`). With [SILO Server 20261112](/compatibility/server/#maintenance-20261112), an explicit empty policy removes the inline policy and returns the key to inheritance, while omitting `--policy` preserves the existing policy; account creation and named-policy writes continue to reject empty policies.

[SILO Server 20261112](/release/silo/20261112/), [Console 2.7.2](/release/console/2.7.2/), and [Console 2.7.1](/release/console/2.7.1/) adopt this release (`v0.0.0-20261111180825-a37a9f054fba`), and the classic `pgsty/silo:RELEASE.2026-11-12T00-00-00Z` image bundles `mcli 20261112`. Changing a client binary alone does not add the reset behavior to an older Server (`20261109` or earlier).

## Changes inherited from 20261109 {#release-20261109}

The [20261109 release notes](/release/mc/20261109/) cover the fixes in [pgsty/mc#74](https://github.com/pgsty/mc/pull/74), [#76](https://github.com/pgsty/mc/pull/76) and [#77](https://github.com/pgsty/mc/pull/77). The source [changelog](https://github.com/pgsty/mc/blob/RELEASE.2026-11-09T00-00-00Z/CHANGELOG.md) records the complete changes. [SILO Server 20261109](/release/silo/20261109/) and [Console 2.7.0](/release/console/2.7.0/) link this release (`v0.0.0-20261109021353-e1d4cc5abfe0`), and the classic `pgsty/silo:RELEASE.2026-11-09T00-00-00Z` image bundles `mcli 20261109` with client legal notices at `/licenses/mcli` (while both classic and `-distroless` server images ship server legal notices under `/licenses/`).

- `cp` and `mv` continue processing independent sources after a preparation error and return nonzero overall. Later arguments can still be copied or moved; successful moves delete their sources. There is no rollback.
- Per-object JSON start records contain cumulative prepared object counts and bytes in `totalCount` and `totalSize`. These values grow while sources are listed; they are not the final workload or a denominator for completion percentage. Check the final exit status, error records and final byte summary.
- `share upload` generates POSIX-shell commands with single-quoted arguments and `--form-string` for literal fields. After substituting correctly quoted placeholder values, execute the command in a POSIX shell. If it is stored in `upload`, use `sh -c "$upload"`; executing `$upload` directly does not interpret its embedded quotes. On Windows, use Git Bash or WSL instead of `cmd.exe`.
- Invalid `--attr` fails `cp` and `mv` before any transfer. Separate pairs with semicolons: `--attr 'key=value;other=value'`. Empty entries, including trailing or repeated semicolons, are ignored by `cp`, `mv`, `mirror` and `pipe`; an input with no key/value entry still fails.
- Removal permission and WORM protection errors, and per-item IAM or bucket metadata import failures, return nonzero while preserving reports. Legacy IAM fallback is restricted to `NotImplemented` and `XMinioAdminVersionMismatch`.
- `mv` rejects resolved self-moves and ambiguous same-bucket/key moves between endpoints that share a scheme, port and IP address, including `--resolve` mappings. Shared-IP virtual hosts may be rejected. Establish that their stores are independent before copying, verifying and removing explicitly; matching bytes through two aliases alone do not establish independence. Different addresses, ports, proxy routing, virtual-host addressing or changing DNS can still hide a shared backend. Configure aliases to one store with a consistent endpoint URL; DNS is not a general storage-identity service. A local DNS failure does not reject an endpoint that the transport reaches through an HTTP proxy; unresolved direct endpoints still fail. Proxy selection honors `NO_PROXY`.
- Container images pre-create `/.mc` with mode `1777` for non-root UIDs without a passwd entry (`HOME=/`) and install legal files under `/licenses/` ([#77](https://github.com/pgsty/mc/pull/77)); `--config-dir` and `MC_CONFIG_DIR` still take precedence.

## Changes inherited from 20261026 {#release-20261026}

<span id="release-20261018"></span>

Built with Go 1.27.3, silo-pkg 3.15.2, and pinned upstream SDK `320af050c445`. Since 20261018, this release fixes identity and connection-cache isolation, `admin replicate resync` JSON output and terminal states, throughput and batch IOPs counter overflow, job status polling when live metrics are absent, partial-failure exit codes, alias region configuration, and SDK multipart, read, and bulk-delete handling. Automation scripts should handle the added `pending` state and non-zero exit codes when resync mutations partially fail (querying an already failed job still exits `0`). Alias region support adds no new CLI flags, and existing configurations continue to work unchanged.

The 20261026 module version is `github.com/pgsty/mc v0.0.0-20261026120214-0ceb298cdcd0`. Client upgrades require no Server protocol changes, with SILO as the maintained target. See the [complete changes](/release/silo/20261026/#mcli) and [component matrix](/compatibility/versions/).

## Changes inherited from 20260916 {#release-20260916}

20260916 uses pkg v3.14.1, upstream SDK `32e1f32cb176`, JWX v3.3.0 and Go 1.27.1.
The SDK retries and reports S3 errors embedded in single-request `CopyObject`
HTTP 200 responses (objects smaller than 64 MiB or explicit `--disable-multipart`;
larger copies use `ComposeObject`), so a failed copy cannot authorize `mv` to
remove its source. JWX fixes JSON field-name escaping; pkg v3.14.0
password-policy semantics are unchanged.

- Per-object `mirror` permission errors are reported and accumulated while later objects continue; finite jobs exit 1. Failed local destination removals are no longer swallowed. These permission failures do not require `--skip-errors` to continue; watch listing/watcher errors retain their existing cancellation/retry behavior.
- Failed mirrors suppress normal final success statistics. Explicit `--summary` still reports statistics, with JSON `status: failure`; text errors go to stderr and statistics to stdout.
- Failed legalhold set/clear, partial recursive retention failures, and `mv` source-deletion failures now return nonzero. Successful objects are not rolled back. Retention reports each failed object once.
- Empty retention durations and invalid find regexes produce normal errors instead of panics. Very short transfers no longer produce infinite speeds in JSON statistics.

**Automation migration:** affected failure paths that returned 0 now return 1;
check the final exit code and error records. Configuration, aliases and `MC_*`
variables are unchanged. See the [release notes](/release/mc/20260916/).

## Changes inherited from 20260913 {#release-20260913}

20260913 uses pkg v3.14.0, upstream SDK `60bd07042d49` and Go 1.27.1, with
refreshed Go x/* modules. It preserves mirror destination history and fixes
restart dry runs, noninteractive behavior, transfer/SQL failure exits, explicit
checksums for empty uploads and quiet JSON output. Boolean environment values
accept on/off. Deny/NotResource and bounded wildcard fixes preserve clauses that
could previously be lost; recover already-lost clauses from the original policy.
The [password-permission split](/compatibility/password-permissions/) requires
Console v2.4.1 and a matching Server. Review the existing policy denies as
part of the coordinated upgrade.

## Changes inherited from 20260903 {#previous-release}

The 20260903 client keeps the upstream command, configuration, protocol, and JSON contracts, with these deliberate additions and tightenings since 20260806:

- **Read-only checksum audit:** [`mc checksum verify`](/reference/minio-mc/mc-checksum-verify/#command-mc.checksum.verify) streams object data and compares stored `FULL_OBJECT` CRC32, CRC32C, CRC64NVME, SHA1, or SHA256 values. It supports one object, recursive prefixes, exact or all versions, JSON Lines manifests, dry runs, bounded workers, size/time filters, SSE-C, machine-readable output, private report files, and explicit failure policies. It never repairs or mutates an object.
- **Credential output is fail-closed:** `--debug`, `admin trace`, errors, redirects, trailers, JSON documents, SSE-C paths, custom headers, and registered runtime secrets are scrubbed before display. Support and cluster-export artifacts, including rotated copies, are created with mode `0600` on POSIX systems.
- **Correctness repairs:** JSON Prometheus metrics no longer panic; empty `pipe` input uses a regular zero-byte PUT; S3 Select responses are no longer closed twice after valid rows are printed; malformed app-level global flags fail instead of being ignored; and service-account policy clearing works again.
- **Strict writes, permissive reads:** named policy and service-account write paths reject empty or malformed policies, bare ARN namespaces, and mixed S3/admin action statements. Existing stored policies remain readable; an empty service-account policy still means “clear the inline policy.”
- **Dependency and toolchain floor:** builds require Go 1.27.1 and directly consume `github.com/pgsty/silo-pkg/v3` v3.13.2. `minio-go` is pinned to upstream master commit `0e78d3f18efe`; gRPC is 1.83.2 and `x/crypto` is 0.56.0. Darwin binaries require macOS 13 or newer.
- **Verifiable delivery:** the public release is immutable, contains 19 checksum-checked assets, and binds archives plus DEB/APK packages to the signed tag and exact source with Sigstore attestations. RPMs carry the PGSTY GPG signature. The release and `latest` container tags publish matching linux/amd64 and linux/arm64 manifests.

Two low-level compatibility changes are worth testing in specialized deployments: JWX 3.2 rejects non-compliant JWT `crit` processing more strictly, and updated Unicode width handling can slightly change table/progress alignment for Indic or ZWJ-heavy strings.

## Principles {#principles}

The fork follows one rule: **the shipped artifact and its channels are renamed; the tool you use is not.**

- **Renamed / replaced** — the artifact name on disk (`mcli`), the product identity in `--version` and `--help`, the distribution channels (GitHub `pgsty/mc`, the Pigsty repository, `docker.io/pgsty/mc`), and the signing keys. Not the command syntax, and — depending on how you install it — not even the name you type.
- **Preserved interfaces** — familiar command syntax, S3/admin protocols and `x-minio-*` identifiers; versioned output, authorization and error-handling changes are documented above; the configuration file format and alias semantics; `MC_*` environment variables (including `MC_HOST_<alias>`); the `.part.minio` resume suffix; and the Go module path `github.com/minio/mc`.
- **Severed** — every connection to MinIO-operated services: the release/update feed, the SUBNET support and licensing portal, telemetry, and the pre-seeded `play` demo alias. Affected commands remain in the CLI for script compatibility and fail with a stable error rather than disappearing.
- **Preserved** — upstream copyright and the AGPL-3.0 license. Runtime output credits both MinIO, Inc. and PGSTY.

A configuration written by upstream `mc` is readable by `mcli` unchanged, and vice versa. SILO releases test mcli against Silo; operation against upstream MinIO and other S3-compatible endpoints is retained on a best-effort basis and should be verified with the exact versions in use.

## What changed {#changed}

Ordered by how likely each change is to affect you, most likely first.

### 1. The name — what you type, and where the config lives {#naming}

For many users nothing changes here: the container image keeps `mc` as its entrypoint, and a binary installed under the name `mc` behaves identically to upstream. What changed is what we ship — archives and Linux packages install the binary as **`/usr/local/bin/mcli`** (package name `mcli`).

Neither name is hardcoded anywhere. Since 2016 the upstream client has derived its runtime identity from the name it is invoked as, and `mcli` is the exact rename upstream's own `CONFLICT.md` recommended ([issue #873](https://github.com/minio/mc/issues/873#issuecomment-267583013)) for the Midnight Commander clash — this fork merely promoted that suggestion to the official shipping name, with zero code changes. What that mechanism means in practice:

| Follows the invoked name                                                                  | Fixed, regardless of the name                                           |
| :---------------------------------------------------------------------------------------- | :---------------------------------------------------------------------- |
| Configuration directory: `~/.mc` vs `~/.mcli` (Windows: `%USERPROFILE%\mc\` vs `…\mcli\`) | Environment variables: always `MC_*` — there is no `MCLI_CONFIG_DIR`    |
| Program name shown in help and usage text                                                 | `config.json` format — identical and interchangeable in both directions |
| Shell-completion registration                                                             | All commands, flags, JSON output, exit codes                            |
| User-Agent application suffix (`mc/…` vs `mcli/…`)                                        | `--config-dir` and `MC_CONFIG_DIR` overrides                            |
{.wide .expand}

The one real trap: **run `mcli` for the first time and your existing `mc` aliases are not there** — it starts from an empty `~/.mcli`. Either keep invoking it as `mc` (a symlink suffices — argv[0] is what counts), or copy the state once with `cp -a ~/.mc ~/.mcli`. For automation and configuration templates, set `MC_CONFIG_DIR` explicitly: the environment prefix does not follow the name, so one template serves both. Details in [Migration](#migration).

Get it from [GitHub Releases](https://github.com/pgsty/mc/releases) (SHA-256 `mcli_<version>_checksums.txt`), the [Pigsty repository](https://pigsty.io/docs/repo/infra/list/#object-storage) (RPMs GPG-signed, key fingerprint `9592A7BC7A682E7333376E09E7935D8DB9BD8B20`), or `docker.io/pgsty/mc`. Upstream's minisign key does not sign these artifacts, and `dl.min.io` is never contacted. Release tags (`RELEASE.YYYY-MM-DDTHH-MM-SSZ`) and package versions (`YYYYMMDDHHMMSS.0.0`) keep their upstream schemes.

<span id="docker-nonroot"></span>

The container image keeps aliases in `/root/.mc` when it runs as root. Starting in `20261109`, `pgsty/mc` pre-creates `/.mc` with mode `1777` ([#77](https://github.com/pgsty/mc/pull/77)), so arbitrary non-root UIDs (`--user`, Kubernetes `runAsNonRoot`) work out of the box on writable container filesystems. For a `--read-only` root filesystem (`-e MC_CONFIG_DIR=/tmp/.mc` with a writable `/tmp`) or aliases that must persist beyond the container, point `MC_CONFIG_DIR` at an `emptyDir` or mounted volume:

```bash
docker run --rm --user "$(id -u):$(id -g)" -e MC_CONFIG_DIR=/config -v "$HOME/.mcli:/config" pgsty/mc:RELEASE.2026-12-26T00-00-00Z alias list
```

### 2. `mcli update` always fails — on purpose {#self-update}

Self-update is removed. `mcli update` never contacts the network and never replaces its binary; it prints an explicit notice and **always exits `1`**. Upstream `mc update` exited `0` when already current, so **any cron job or script that calls it and treats a non-zero exit as failure will start failing** — drop the call and upgrade through your package manager or GitHub Releases instead. The per-invocation version probe against upstream release feeds is also gone, and `MC_UPDATE` / `MINIO_UPDATE` are no longer consulted.

(`mcli admin update ALIAS` — updating the *server* — still exists, but Silo servers reject in-place updates server-side.)

### 3. SUBNET, licensing, and telemetry commands {#subnet}

Everything that reached MinIO SUBNET is disabled at build time. Affected commands keep their names and flags, print a stable notice — *"MinIO SUBNET services (registration, licensing, uploads) are disabled in this Silo build of mc; diagnostics remain available locally."* — and exit `1`:

| Command                                      | Behavior now     | Use instead                                                    |
| :------------------------------------------- | :--------------- | :------------------------------------------------------------- |
| `mcli license register`                      | notice, exit `1` | —                                                              |
| `mcli license update ALIAS` (online renewal) | notice, exit `1` | `mcli license update ALIAS license.key` (offline, still works) |
| `mcli support upload`                        | notice, exit `1` | share files through your own channels                          |
| `mcli support proxy set`                     | notice, exit `1` | `proxy remove` still clears a legacy setting                   |
| `mcli support callhome enable`               | notice, exit `1` | `disable` / `status` still work                                |
{.wide .expand}

`mcli support diag`, `perf`, `profile` and `inspect` run against the target deployment without a SUBNET account. The `perf client` upload sends benchmark data to that deployment. `support perf` saves a local ZIP in text mode and writes results to stdout with `--json`. Starting in `mcli 20261207`, `support perf` retains partial measurements and exits `1` when a benchmark fails (whereas `mcli 20261112` and earlier could exit `0` after a failed benchmark). [Performance results and exit status](/reference/minio-mc/mc-support-perf/#results)

`inspect` no longer falls back to encrypting output with an embedded MinIO public key (your archives stay decryptable by you), and since 20260804 `--debug` output redacts SUBNET credentials — if you ever shared debug logs from older builds, rotate the keys in them. `mcli license info` and `unregister` work locally.

### 4. The `play` demo alias is no longer pre-seeded {#aliases}

Fresh configurations seed `local`, `s3`, and `gcs` — not `play`. Tutorials and smoke scripts that assume the demo alias need it added explicitly: `mcli alias set play https://play.min.io <access-key> <secret-key>` restores the old behavior, since nothing blocks deliberate access to any S3 endpoint. Existing configuration files are never modified.

### 5. Output text carries the Silo identity {#identity}

`mcli --version` keeps its machine-readable first line and adds an identity line plus dual copyright; `--help` says "Silo client" and examples use `mysilo`. Command syntax is untouched — only scripts that grep for upstream identity strings (e.g. "MinIO Client") need adjusting.

### 6. For developers {#source}

The module path stays `github.com/minio/mc`, so imports compile unchanged — but `go install github.com/minio/mc@latest` installs the **archived upstream**, not this fork. Build from source (`git clone https://github.com/pgsty/mc && cd mc && make`) or consume it via a `replace` directive. Contributions need no CLA but require a DCO sign-off (`git commit -s`). Upstream being archived also means inherited defects are only ever fixed here — most notably [minio/mc#5139](https://github.com/minio/mc/issues/5139) (`mirror --remove --watch` on versioned buckets).

## Migration {#migration}

Moving from an official `mc` binary to `mcli`:

1. **Install `mcli`** from one of the fork's channels (see [§1](#naming) for verification): GitHub Releases archive, `yum install mcli` / `apt install mcli` from the Pigsty repository, or `docker pull pgsty/mc`.
2. **Decide what to call it** — this determines which configuration it reads:
   - *Keep the `mc` name (least friction)*: after confirming no upstream binary remains (`command -v mc`), install it as `mc` — e.g. `ln -s /usr/local/bin/mcli /usr/local/bin/mc`. Invoked as `mc`, it reads your existing `~/.mc` untouched; nothing else to migrate.
   - *Adopt the `mcli` name*: carry your state over once with `cp -a ~/.mc ~/.mcli`, or set `MC_CONFIG_DIR=~/.mc`. Both clients can also coexist side by side, each with its own directory.
3. **Clean up automation**:
   - remove `mc update` calls — they now always exit `1`;
   - remove `license register`, `support upload`, `support callhome enable`, and `support proxy set` — same stable failure;
   - Remove steps that expect a SUBNET upload from `support diag`, `perf`, `profile` or `inspect`. On `mcli 20261207` and later, unattended `support perf` jobs can either use `--json` (one JSON document per test, exiting `1` on failure) or save a local `0600` ZIP in text mode with redirected output or `--quiet` (whereas `mcli 20261112` text-mode drive tests required a controlling terminal).
   - review anything that greps `--version` output beyond the first line.
4. **Re-check `play` usage** in tutorials and smoke scripts ([§4](#aliases)).
5. **Verify**: `mcli --version`, `mcli alias ls`, then `mcli ls <alias>` and `mcli ping <alias>` against your servers.
6. **Rollback** stays trivial: the configuration format is identical in both directions, so keeping the old `mc` binary around lets you switch back at any time.
{.steps}

## See also {#see-also}

- [Silo vs. MinIO](/compatibility/server/) — how the `silo` server compares to `minio`

[20260313]: https://github.com/pgsty/mc/releases/tag/RELEASE.2026-03-13T08-57-32Z
[20260321]: https://github.com/pgsty/mc/releases/tag/RELEASE.2026-03-21T00-00-00Z
[20260417]: https://github.com/pgsty/mc/releases/tag/RELEASE.2026-04-17T00-00-00Z
