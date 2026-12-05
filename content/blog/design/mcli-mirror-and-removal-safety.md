---
title: "mcli Safe Removals, Mirror Reconciliation, and Staged Local Replacements"
linkTitle: "mcli removal & mirror safety"
date: 2026-12-05
author: "PGSTY SILO Maintainers"
description: "Engineering contract behind mcli 20261206's non-recursive plain rb, recursive rm WORM failure preservation, full-plan mirror --remove reconciliation, and atomic local replacement boundaries."
tags: [Design, mcli, Mirror, Safety, Storage]
weight: 10
url: "/blog/design/mcli-mirror-and-removal-safety/"
---

**Merged on `pgsty/mc` `main` in [PR #83](https://github.com/pgsty/mc/pull/83), [PR #87](https://github.com/pgsty/mc/pull/87), [PR #88](https://github.com/pgsty/mc/pull/88), and [PR #91](https://github.com/pgsty/mc/pull/91); tagged in [mcli 20261206](/release/mcli-20261206/) (`RELEASE.2026-12-06T00-00-00Z`, [`81296ef3fe79`](https://github.com/pgsty/mc/commit/81296ef3fe79c95bd906641429ed2fdb1278a020)).**

Four data-safety gaps across `mcli rb`, `mcli rm`, and `mcli mirror --remove` shared one theme: destructive operations either relied on stale pre-checks, aborted prematurely before draining confirmed results, or mutated backup destinations before knowing the complete source state. The December `mcli` maintenance wave establishes strict, testable safety contracts across all three commands.

## 1. Non-recursive plain `rb` (`PR #87`) {#plain-rb}

Historically, running `mcli rb ALIAS/BUCKET` without `--force` checked whether the bucket appeared empty and then called a removal path that could still race with concurrent writers or silently traverse non-empty state.

- **Single non-recursive deletion (`51db0395`, `c9686dc0`):** Plain `rb` (without `--force`) now issues a direct non-recursive bucket deletion on S3 or non-recursive directory removal (`os.Remove`) on a local filesystem. If another writer adds an object, or if the bucket still holds historical versions or delete markers, the server or OS rejects the call, `mcli` exits nonzero, and data remains intact.
- **Explicit escalation preserved:** Scripts that intentionally purge bucket or directory contents must pass `--force`; removing all buckets at an S3 alias root continues to require `--force --dangerous`.

## 2. Per-object WORM failures and request boundaries in recursive `rm` (`PR #91`) {#recursive-rm}

Recursive `rm` against buckets containing Object Lock–protected objects had regressed so an individual protected object could terminate removal of independent sibling keys, lose confirmed deletion receipts, or misformat keys containing repeated or trailing slashes.

- **Continue on per-object rejections, stop on request failures (`e72b1834`, `3479a041`):** `mcli` keeps one SDK delete request in flight per removal stream and submits XML-incompatible keys individually so refused items preserve their exact key and version ID. Per-object S3 `DeleteResult` errors (such as WORM protection or per-object `AccessDenied`) are reported with key and version ID, set a nonzero exit status, and allow independent keys to continue. Transport, credential, or batch-level HTTP failures stop further batches and prevent entering subsequent buckets.
- **Drain confirmed deletions and listing streams (`e25b8d36`):** On cancellation or fatal error, `rm` cancels the listing before closing unfinished input, drains already-acknowledged SDK deletion results without flushing a pending partial batch, and drains buffered version pages so background producers do not hang.
- **Verbatim S3 key receipts (`afc07947`):** Single and recursive `rm` share one receipt formatter that appends the acknowledged S3 key verbatim, preserving directory markers, repeated slashes, and dot segments.

## 3. Full-plan `mirror --remove` and local replacement boundaries (`PR #83`, `PR #88`) {#mirror-reconciliation}

When mirroring between S3 and local filesystems with `--remove` (or `--watch`), streaming deletions while still listing could remove valid backups after a truncated listing, collide across Unicode normalizations or case-insensitive filesystems, or clobber a concurrent local save while replacing a file with a directory.

| Failure risk                             | Contract in `mcli 20261206`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| ---------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Truncated source or destination listing  | `mirror --remove` finishes its object comparison (spilling large plans to temporary disk in `cmd/mirror-plan.go`) before applying queued copies and deletions. A truncated listing discards the comparison instead of pruning live backups.                                                                                                                                                                                                                                                                                           |
| Alias-root mirroring & excluded buckets  | Reconciles buckets before object transfers. A bucket retained by `--exclude` keeps its historical versions and delete markers (including `null` versions). Purging a whole orphan bucket can still remove unlocked versions before returning an Object Lock error.                                                                                                                                                                                                                                                                    |
| Empty local directories (`#83`)          | Maps empty local directories to zero-byte S3 keys ending in `/` and recreates them when mirroring back to a filesystem, keeping regular zero-byte files distinct.                                                                                                                                                                                                                                                                                                                                                                     |
| Name collisions & Unicode normalization  | When an excluded name and a selected name resolve to the same local backup, `mcli` preserves the backup and exits `1` on a conflicting overwrite or file-to-directory replacement. Repeated uploads from normalization-insensitive filesystems reuse an equivalent Unicode spelling already present in S3; distinct S3 keys collapsing onto one local source entry fail as a conflict.                                                                                                                                                |
| Non-empty slash-terminated S3 keys       | Downloading a non-empty S3 key ending in `/` cannot be represented as a local directory; `mirror` reports the conflict and keeps the existing local backup.                                                                                                                                                                                                                                                                                                                                                                           |
| Concurrent local saves & recovery stages | Local file-to-directory replacements stage content behind an ownership-marked directory (`cmd/mirror-local.go`), verify no concurrent save replaced the target, and release replacement stages only after their last planned copy. On Linux and Darwin, atomic non-clobbering rename support (`RENAME_NOREPLACE` / `renameatx_np` `RENAME_EXCL`) protects concurrent saves; on FreeBSD, NetBSD, OpenBSD, Solaris, and filesystems lacking non-clobbering rename, `mirror` fails conservatively and leaves the original file in place. |
| Watch preflight & exclusion rechecks     | Mirror starts workers and status accounting only after bucket and watch preflight succeed, stops unread watch notifications cleanly, and rechecks watched sources before removing backups.                                                                                                                                                                                                                                                                                                                                            |
{.wide .expand}

## Verification and limits {#verification}

- **Test coverage:** `cmd/rb-main_test.go` (`TestRbWithoutForceOnlyDeletesEmptyBucket`, `TestRbLocalDirectoryChangesAfterStat`), `cmd/rm-regression_test.go`, `cmd/client-s3-sdk-regression_test.go`, `cmd/mirror-plan_test.go`, `cmd/mirror-local_test.go`, and `cmd/mirror_test.go`.
- **Platform limits:** Conservative replacement refusal on BSD/Solaris and filesystems without non-clobbering rename is deliberate to prevent silent overwrite of concurrent local edits; operators on those filesystems must resolve file-to-directory type conflicts manually before re-running `mirror`. Large `--remove` reconciliation plans require writable temporary disk space (or spill cleanup on process exit).

[mcli 20261206 Release Notes](/release/mcli-20261206/) · [mc PR #87](https://github.com/pgsty/mc/pull/87) · [mc PR #88](https://github.com/pgsty/mc/pull/88) · [mc PR #91](https://github.com/pgsty/mc/pull/91) · [mcli Compatibility](/compatibility/mcli/)
