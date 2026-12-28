# Silo Documentation

[English](README.md) · [简体中文](README_ZH.md)

This repository contains the bilingual documentation for **Silo**, a community fork of MinIO. It uses [Hugo](https://gohugo.io/) and [OINK 1.9.2](https://github.com/pgsty/oink/tree/v1.9.2), pinned to the exact release in `go.mod`, with English at `/` and Simplified Chinese at `/zh/`.

## Release state and publication

**SILO 20261216 is available.** The [component matrix](content/compatibility/versions.md) lists source commits, Helm defaults and public image digests. Review expiration rules and quotas and pause mirrors at both ends before the coordinated restart.

The latest public release stack is **[SILO Server 20261216](https://silo.pgsty.com/release/silo/20261216/)** (`RELEASE.2026-12-16T00-00-00Z`, package `20261216000000.0.0`), paired with **[Console 2.8.5](https://silo.pgsty.com/release/console/2.8.5/)**, **[mcli 20261216](https://silo.pgsty.com/release/mc/20261216/)** (`20261216000000.0.0`), **[silo-pkg 3.17.5](https://silo.pgsty.com/release/pkg/3.17.5/)**, Helm chart **`7.3.5`**, and optional **[KES 20261216](https://silo.pgsty.com/release/kes/20261216/)** (`20261216000000.0.0`).

| Release notes                        | English                                           | 简体中文                                        |
| ------------------------------------ | ------------------------------------------------- | ----------------------------------------------- |
| Server 20261216                      | [Release notes](content/release/silo/20261216.md) | [发布说明](content/release/silo/20261216.zh.md) |
| Console 2.8.5                        | [Release notes](content/release/console/2.8.5.md) | [发布说明](content/release/console/2.8.5.zh.md) |
| mcli 20261216                        | [Release notes](content/release/mc/20261216.md)   | [发布说明](content/release/mc/20261216.zh.md)   |
| KES 20261216                         | [Release notes](content/release/kes/20261216.md)  | [发布说明](content/release/kes/20261216.zh.md)  |
| silo-pkg 3.17.5                      | [Release notes](content/release/pkg/3.17.5.md)    | [发布说明](content/release/pkg/3.17.5.zh.md)    |
| silo-pkg 3.17.4                      | [Release notes](content/release/pkg/3.17.4.md)    | [发布说明](content/release/pkg/3.17.4.zh.md)    |
| Server 20261207                      | [Release notes](content/release/silo/20261207.md) | [发布说明](content/release/silo/20261207.zh.md) |
| Console 2.8.2                        | [Release notes](content/release/console/2.8.2.md) | [发布说明](content/release/console/2.8.2.zh.md) |
| mcli 20261207                        | [Release notes](content/release/mc/20261207.md)   | [发布说明](content/release/mc/20261207.zh.md)   |
| KES 20261207                         | [Release notes](content/release/kes/20261207.md)  | [发布说明](content/release/kes/20261207.zh.md)  |
| silo-pkg 3.17.3                      | [Release notes](content/release/pkg/3.17.3.md)    | [发布说明](content/release/pkg/3.17.3.zh.md)    |
| Server 20261112                      | [Release notes](content/release/silo/20261112.md) | [发布说明](content/release/silo/20261112.zh.md) |
| Console 2.7.2                        | [Release notes](content/release/console/2.7.2.md) | [发布说明](content/release/console/2.7.2.zh.md) |
| Console 2.7.1                        | [Release notes](content/release/console/2.7.1.md) | [发布说明](content/release/console/2.7.1.zh.md) |
| mcli 20261112                        | [Release notes](content/release/mc/20261112.md)   | [发布说明](content/release/mc/20261112.zh.md)   |
| silo-pkg 3.16.1                      | [Release notes](content/release/pkg/3.16.1.md)    | [发布说明](content/release/pkg/3.16.1.zh.md)    |
| Server 20261109                      | [Release notes](content/release/silo/20261109.md) | [发布说明](content/release/silo/20261109.zh.md) |
| Console 2.7.0                        | [Release notes](content/release/console/2.7.0.md) | [发布说明](content/release/console/2.7.0.zh.md) |
| Console 2.6.0                        | [Release notes](content/release/console/2.6.0.md) | [发布说明](content/release/console/2.6.0.zh.md) |
| mcli 20261109                        | [Release notes](content/release/mc/20261109.md)   | [发布说明](content/release/mc/20261109.zh.md)   |
| silo-pkg 3.16.0                      | [Release notes](content/release/pkg/3.16.0.md)    | [发布说明](content/release/pkg/3.16.0.zh.md)    |
| Server / mcli / KES 20261026         | [Release notes](content/release/silo/20261026.md) | [发布说明](content/release/silo/20261026.zh.md) |
| Console 2.5 series, through 2.5.1    | [Release notes](content/release/console/2.5.1.md) | [发布说明](content/release/console/2.5.1.zh.md) |
| silo-pkg 3.15 series, through 3.15.2 | [Release notes](content/release/pkg/3.15.2.md)    | [发布说明](content/release/pkg/3.15.2.zh.md)    |

See the [component matrix](content/compatibility/versions.md) for exact sources,
upgrade order and compatibility boundaries.

Server 20261216 fixes missing listings under keys that also serve as prefixes, changes readiness checks and clarifies multipart retries. Upgrade standalone Console and KES processes separately. Use `helm pull oci://ghcr.io/pgsty/charts/silo --version 7.3.5` for Kubernetes. The [installation guide](content/operations/deployments/k8s-deploy-minio-tenant-helm-on-kubernetes.md#silo-chart) also covers the GitHub archive.

`data/releases.yaml` drives the homepage and downloads. Set `published`
separately for `server`, `client`, `console` and `kes`. Each component uses its
`published_*` entry until you verify the public archives, checksums and
applicable image tags and set its flag to `true`. Refresh the fallback entry
before preparing the next release. Use `windows_archive_format` to match the
actual assets. Current Windows archives use ZIP and Linux and macOS use
tar.gz. Keep historical URLs intact. Track production deployment separately.

The homepage Docker Pulls card links to [`pgsty/silo`](https://hub.docker.com/r/pgsty/silo).
Its counter combines the historical `pgsty/minio` and current `pgsty/silo` repositories.

The homepage, case index and documentation count public project references from
`data/home/projects.yaml`. The homepage logo wall selects projects by name in
`data/home/wall.yaml`. Keep names unique across its six rows. The featured
cases in `data/home/cases.yaml` are a separate selection from the full index.

Before publishing, run `python3 bin/metrics.py`, review its generated metrics
diff, then run `make check`. Cloudflare Pages deploys the `main` branch; verify
its commit check and the live English/Chinese pages after publication.

## Local development

Use Hugo Extended, Go 1.27.4 or a compatible patch release, Git, and Python 3.10 or newer with `venv` support. Hugo's built-in LibSass compiles the styles, and OINK vendors the browser and styling assets. No separate Sass compiler or Node.js toolchain is needed.

CI uses Go 1.27.4 and Hugo 0.172.1. OINK 1.9.2 removes the Hugo 0.173.0-incompatible `FileInfo.Meta.Module` template access and remains compatible with Hugo 0.172.1. Record both tool versions when reproducing a build. The 20261216 documentation was checked locally with Hugo 0.172.1 and Go 1.27.5. Keep build diagnostics visible and review them. The upstream LibSass deprecation warning is expected.

The Make targets use the published OINK version in `go.mod`, with local module replacements and workspaces disabled.

```bash
make dev
```

Build the static site with:

```bash
make build
```

Run the module verification and production build with:

```bash
make check
```

The first check creates `.venv-check` and installs the pinned test dependencies
from `bin/requirements-test.txt`. Subsequent checks reuse that environment.
`make test` runs the link-checker and replica-audit regression tests without
rebuilding the site.

OINK is pinned as a Hugo Module in `go.mod`. Its wordmark, featured-image cascade, and Markdown-first steps are configured or used directly by this site. The project keeps only Silo-specific layouts and styles: the product homepage, download matrix, shared product footer, provenance notice, and imported-document ordering. Documentation chrome, search, content components, blog feeds, and blocks come from the theme. The theme's footer entry point renders the same SILO footer on every page, with language-specific links in `data/footer/en.yaml` and `data/footer/zh.yaml`.

The appearance menu offers Paper (default), Slate, GitHub, Ink, News, and Terminal in both languages, independently of light/dark mode. Configure the default and available styles through `params.ui.preset` and `params.ui.preset_menu` in `hugo.yaml`.

## Content convention

### Contributor records

The reviewed roster in `data/home/contributors.yaml` drives the homepage and
generates both contributor pages, the five software repositories' `CONTRIBUTORS.md`
files (Server, Console, mcli, silo-pkg and KES), and their README sections.
Credit commits and co-authorship, issues, PRs in every state, reviews, discussions,
and security reports acknowledged with permission. Check the SILO branch history
for integrated work and retain the original status of each PR.

Refresh the complete paginated GitHub records for every repository listed in
the data file (`gh api --paginate --slurp 'repos/pgsty/REPO/issues?state=all&per_page=100'`).
Check PR reviews, issue comments, commit co-authors and GitHub Discussions separately.
Use the GraphQL API to page through discussions, comments and replies. Store topic
numbers in `discussions` and a representative reply as `discussionComment: [number, id]`.
Discussion threads do not count toward issue or PR totals.
Use the pulls endpoint for private collaboration forks, including forks with issues
disabled. Record only the aggregate `privatePRs` on the public parent project.
Keep private evidence outside Git. For a contributor with several accounts, use
their credited handle and confirm identity against the original work.

Each `cardNumber` is a permanent four-digit string. Keep reservations for
pending attribution in the private maintainer register. When credit is accepted,
publish the reserved number. Assign new numbers after the highest issued or
reserved number, sorting new contributors by their earliest verified
activity (UTC), then case-insensitive handle. Use the first documented SILO
acknowledgement and `dateBasis: acknowledgement` when a report date is unknown.
Hugo generates downloadable cards for both languages from the local avatars.
Review descriptions, bot exclusions, status lists, repository totals and dates. Then,
with sibling software checkouts present and Python's PyYAML package available:

```bash
python3 bin/contributors.py
python3 bin/contributor_avatars.py
python3 bin/contributors.py --check
make check
```

To regenerate the README contributor images in a checkout of the server’s
`codex/repository-cards` branch, run the server tool from the site directory:

```bash
python3 ../silo/buildscripts/repository-cards/update.py --reviewed-site . --output /path/to/repository-cards
```

Use `--workspace /path/to/checkouts` for a different sibling-checkout location.
Publish new site pages and avatar assets before publishing source-repository
updates that reference their public URLs.

### Bilingual content

English is the default language. Keep translations next to each other:

```text
content/operations/concepts/_index.md
content/operations/concepts/_index.zh.md
```

The product homepage lives at `/`; the documentation overview lives at `/docs/`. The migrated content tree preserves the established MinIO documentation URL families:

```text
/
├── operations/
├── administration/
├── developers/
├── reference/
├── integrations/
└── glossary/
```

Silo-specific migration and compatibility guidance lives in `content/compatibility/`,
the advisory ledger in `content/about/security-advisories.*`, and design,
security investigations written for readers, and release articles in `content/blog/`.
Raw investigation plans, prompts, session transcripts, execution logs, and private
security evidence stay outside both this checkout and the server checkout.
When retiring server-side documents, preserve useful knowledge here, repair
incoming links, and publish new routes before publishing the source cleanup.
Repository maintenance rules are in [AGENTS.md](AGENTS.md); `CLAUDE.md` imports
that same guide.

The English and Chinese corpus was converted deterministically from frozen Sphinx RST/MyST source. The upstream revisions it was frozen from are recorded in [NOTICE.md](NOTICE.md).

## URL policy

Use `https://silo.pgsty.com/` as the canonical public origin for Silo pages. English pages live at the site root and Chinese pages use the `/zh/` prefix. Within this repository, prefer root-relative links for site content so local previews and both language trees remain portable; use absolute `https://silo.pgsty.com/...` URLs in downloadable examples, repository READMEs, service metadata, and other content consumed outside the rendered site.

Do not rewrite primary external sources as Silo URLs. AWS specifications, SDK API references, source repositories, releases, and third-party products should continue to link to their authoritative upstream locations.

## Page provenance

Pages carried over from the MinIO documentation declare their source in front matter, which drives the attribution notice rendered at the bottom of the page:

```yaml
upstream_link: https://github.com/minio/docs # material this page is derived from
upstream_modified: true # set true when Silo changes substance beyond the format conversion
```

`upstream_link` identifies the source and `upstream_modified` records whether its substance has changed. Shared attribution metadata — the work's name, the copyright notice, the license, and the attribution page — is declared once in `hugo.yaml` (`upstream_name`, `upstream_copyright`, `upstream_license`, `upstream_notice`); the theme fails the build if a page names a source without that metadata.

Set `upstream_modified: true` when you change the substance of a MinIO-derived page. The notice then links to that file's change history. Pages written from scratch by Silo — the blog, download and release pages, Silo-specific content — carry neither field. A page under a section that cascades the upstream keys opts out with `upstream_link: ""`.

## Attribution and license

All documentation content is licensed under the [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/) license (CC BY 4.0), the same license as upstream. Portions of it are derived from the [MinIO Object Storage Documentation](https://github.com/minio/docs), © 2020–Present MinIO, Inc., and have been modified.

See [LICENSE](LICENSE) for the full license text and [NOTICE.md](NOTICE.md) for the copyright stack, frozen upstream revisions, material changes, translation notice, and trademark notice.

The same notices are published for readers under `content/about/`, rendered at [/about/](https://silo.pgsty.com/about/):

| Page                                                             | Covers                                                        |
| :--------------------------------------------------------------- | :------------------------------------------------------------ |
| [/about/license/](https://silo.pgsty.com/about/license/)         | AGPLv3 for the software, CC BY 4.0 for the documentation      |
| [/about/trademark/](https://silo.pgsty.com/about/trademark/)     | How the MinIO name is used, and the non-affiliation statement |
| [/about/attribution/](https://silo.pgsty.com/about/attribution/) | Copyright stack, derivation, translation notice, credit line  |
| [/about/security/](https://silo.pgsty.com/about/security/)       | How to report a vulnerability, and where fixes are published  |
