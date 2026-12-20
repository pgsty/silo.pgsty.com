#!/usr/bin/env python3
"""Render reviewed contributor data into repository records, READMEs, and site pages.

Requires PyYAML. Run from a workspace containing sibling SILO checkouts, or pass
--workspace. This command is offline: review all paginated GitHub issue/PR records
and update data/home/contributors.yaml before rendering. --check writes nothing.
"""

from __future__ import annotations

import argparse
from datetime import date, datetime, timedelta
import html
from pathlib import Path
import re
import sys
from urllib.parse import urlencode

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from format_tables import format_markdown


SITE = Path(__file__).resolve().parent.parent
GROUPS = (
    ("code", "Code contributions", "代码贡献"),
    ("proposed", "Other pull-request authors", "其他 PR 贡献"),
    ("reports", "Reports and discussions", "问题报告与社区讨论"),
)
STATES = (
    ("merged", "Merged PRs", "已合并 PR", "pull"),
    ("open", "Open PRs", "待合并 PR", "pull"),
    ("draft", "Draft PRs", "草稿 PR", "pull"),
    ("closed", "PRs closed without merging", "未直接合并的已关闭 PR", "pull"),
    ("issuesClosed", "Closed issues", "已关闭 issue", "issues"),
    ("issuesOpen", "Open issues", "未关闭 issue", "issues"),
)
SOURCE = "https://github.com/pgsty/silo.pgsty.com/blob/main/data/home/contributors.yaml"
ROLL = "https://github.com/pgsty/silo/blob/main/CONTRIBUTORS.md"
CARDS = "https://silo.pgsty.com/about/contributors/"


def people(data, repo=None):
    return [c for group, _, _ in GROUPS for c in data[group]
            if repo is None or any(a["repo"] == repo for a in c["activity"])]


def validate_cards(entries):
    numbers = set()
    handles = set()
    for person in entries:
        handle = person["handle"].lower()
        number = person.get("cardNumber", "")
        if not isinstance(number, str) or not re.fullmatch(r"[0-9]{4}", number) or number == "0000":
            raise ValueError(f"Invalid four-digit card number for @{handle}")
        if handle in handles or number in numbers:
            raise ValueError(f"Duplicate contributor or card number: @{handle} #{number}")
        first = person["firstContribution"]
        if len(first) == 10:
            date.fromisoformat(first)
        elif datetime.fromisoformat(first.replace("Z", "+00:00")).utcoffset() != timedelta(0):
            raise ValueError(f"Expected a UTC contribution timestamp for @{handle}")
        handles.add(handle)
        numbers.add(number)


def reviewed_date(data, repo=None):
    if repo is not None:
        for entry in data["repositories"]:
            if entry["repo"] == repo:
                return entry.get("updated", data["updated"])[:10]
    return data["updated"][:10]


def localized(entry, key, zh):
    return entry[key + "Zh"] if zh else entry[key]


def description(c, zh=False, repo=None):
    for a in c['activity']:
        if a['repo'] == repo and 'what' in a:
            return localized(a, 'what', zh)
    return localized(c, 'what', zh)


def wall(entries, zh=False, repo=None, website=False):
    lines = ['<div class="community-avatars">' if website else '<p align="center">']
    origin = '' if website else 'https://silo.pgsty.com'
    for c in entries:
        handle = c["handle"]
        size = 60 if c.get("featured") else 48
        title = html.escape(f'@{handle} — {description(c, zh, repo)}', quote=True)
        lines.append(f'<a href="https://github.com/{handle}"><img src="{origin}/images/contributors/{handle}.svg" width="{size}" height="{size}" alt="@{handle}" title="{title}"></a>')
    return "\n".join(lines + ['</div>' if website else '</p>'])


def activity(c, zh=False, repo=None, compact=True, grouped=False):
    lines = []
    for a in c["activity"]:
        if repo is not None and a["repo"] != repo:
            continue
        if grouped:
            lines.append(f'**{a["repo"]}**')
            if "what" in a:
                lines.append(localized(a, "what", zh))
        for state, en, cn, kind in STATES:
            numbers = a.get(state, [])
            if not numbers:
                continue
            label = cn if zh else en
            if compact and len(numbers) > 12:
                query = f'author:{c["handle"]} ' + ("is:issue" if kind == "issues" else "is:pr")
                query += " " + {"merged": "is:merged", "open": "is:open draft:false", "draft": "is:open draft:true", "closed": "is:closed is:unmerged", "issuesClosed": "is:closed", "issuesOpen": "is:open"}[state]
                url = f'https://github.com/{a["repo"]}/issues?{urlencode({"q": query})}'
                lines.append(f'[{a["repo"]}: {label} ({len(numbers)})]({url})')
            else:
                prefix = "" if grouped else a["repo"]
                links = ", ".join(f'[{prefix}#{n}](https://github.com/{a["repo"]}/{kind}/{n})' for n in numbers)
                lines.append(f"{label}: {links}")
        base = f'https://github.com/{a["repo"]}'
        if sha := a.get("commit"):
            label = "提交" if zh else "Commit"
            lines.append(f'[{label} {sha[:9]}]({base}/commit/{sha})')
        if n := a.get("review"):
            label = "评审" if zh else "Review"
            lines.append(f'[{label} {a["repo"]}#{n}]({base}/pull/{n})')
        if comment := a.get("comment"):
            n, identifier = comment
            label = "讨论" if zh else "Discussion"
            lines.append(f'[{label} {a["repo"]}#{n}]({base}/issues/{n}#issuecomment-{identifier})')
        for n in a.get("discussions", []):
            label = "社区讨论" if zh else "GitHub Discussion"
            lines.append(f'[{label} {a["repo"]}#{n}]({base}/discussions/{n})')
        if reply := a.get("discussionComment"):
            n, identifier = reply
            label = "讨论回复" if zh else "Discussion reply"
            lines.append(f'[{label} {a["repo"]}#{n}]({base}/discussions/{n}#discussioncomment-{identifier})')
        if count := a.get("privatePRs"):
            lines.append(f'私有 PR × {count}' if zh else f'Private pull requests · {count}')
    if "note" in c:
        lines.append(localized(c, "note", zh))
    return ("\n\n" if grouped else "<br>").join(lines)


def website_table(entries, zh):
    headers = ("卡号", "贡献者", "摘要") if zh else ("Card", "Contributor", "Summary")
    record_label = "贡献记录" if zh else "Contribution record"
    close_label = "关闭记录" if zh else "Close record"
    lines = ['<table class="contributor-roster">',
             '<colgroup><col class="roster-number"><col class="roster-handle"><col></colgroup>', '<thead><tr>' +
             ''.join(f'<th scope="col">{label}</th>' for label in headers) + '</tr></thead>', '<tbody>']
    for c in entries:
        number, handle = c["cardNumber"], html.escape(c["handle"], quote=True)
        summary = html.escape(description(c, zh))
        title = f'@{handle} · {record_label}'
        url = f'/cards/{"zh" if zh else "en"}/{number}.svg'
        lines.extend([
            '<tr>', f'<td><a href="{url}">{number}</a></td>',
            f'<td><a href="https://github.com/{handle}">@{handle}</a></td>',
            '<td><details class="roster-entry">',
            f'<summary class="roster-summary"><span>{summary}</span></summary>',
            f'<div class="roster-panel" id="record-{number}" role="region" aria-labelledby="record-title-{number}">',
            '<div class="roster-panel-head">',
            f'<strong id="record-title-{number}">{title}</strong>',
            f'<button type="button" class="roster-close" aria-label="{close_label}" hidden>×</button>',
            '</div>', '<div class="roster-panel-body">',
            f'<p class="roster-full-summary">{summary}</p>', '',
            activity(c, zh, compact=False, grouped=True), '',
            '</div></div></details></td>', '</tr>',
        ])
    return '\n'.join([*lines, '</tbody></table>'])


def tables(data, zh=False, repo=None, website=False):
    selected = {c["handle"] for c in people(data, repo)}
    anchors = {"code": "merged-prs", "proposed": "other-prs", "reports": "issue-reports"}
    sections = []
    for group, en, cn in GROUPS:
        entries = [c for c in data[group] if c["handle"] in selected]
        if not entries:
            continue
        heading = f'## {cn if zh else en} {{#{anchors[group]}}}' if website else f'## {cn if zh else en}'
        if website:
            sections.append(heading + '\n\n' + website_table(entries, zh))
            continue
        lines = [heading, '',
                 '| 卡号 | 贡献者 | 贡献 | 记录 |' if zh else '| Card | Contributor | Contribution | Record |',
                 '| :-- | :-- | :-- | :-- |']
        for c in entries:
            what = description(c, zh, repo).replace("|", "&#124;")
            record = activity(c, zh, repo).replace("|", "&#124;")
            number = c["cardNumber"]
            url = f'{CARDS}?card={number}'
            lines.append(f'| [{number}]({url}) | [@{c["handle"]}](https://github.com/{c["handle"]}) | {what} | {record} |')
        sections.append("\n".join(lines))
    return "\n\n".join(sections)


def scope_table(data, zh=False, repo=None, website=False):
    rows = ['| 仓库 | Issue | PR | 核对日期 |' if zh else '| Repository | Issues | Pull requests | Reviewed |', '| :-- | --: | --: | :-- |']
    selected = [r for r in data["repositories"] if repo is None or r["repo"] == repo]
    for r in selected:
        rows.append(f'| [{r["repo"]}](https://github.com/{r["repo"]}) | {r["issues"]} | {r["pullRequests"]} | {reviewed_date(data, r["repo"])} |')
    rows.append(f'| **{"合计" if zh else "Total"}** | **{sum(r["issues"] for r in selected)}** | **{sum(r["pullRequests"] for r in selected)}** | |')
    if website:
        rows.append("{.wide .expand}")
    return "\n".join(rows)


def record(data, zh=False, repo=None, website=False):
    entries = people(data, repo)
    date = reviewed_date(data, repo)
    count = len(entries)
    if zh:
        intro = f'截至 **{date}**，SILO 及相关项目的公开名册共收录 **{count} 位贡献者**。代码与共同署名提交、各种状态的 PR（含私有 PR）、issue、评审、讨论和已获准署名的安全报告均计入名册。每人一个卡号。'
        policy = '首批卡号按首次可核实的项目参与时间（UTC）分配，同一时刻按 GitHub 用户名排序。缺少报告日期时，卡片注明首次致谢日期。已发卡号永久保留。'
        caveat = '下表保留原 PR 状态和后续采纳记录。金色头像环表示经过核对的重要贡献。'
    else:
        subject = 'SILO and related projects' if repo is None else f'`{repo}`'
        noun = 'contributor' if count == 1 else 'contributors'
        verb = 'is' if count == 1 else 'are'
        intro = f'As of **{date}**, **{count} community {noun}** {verb} publicly credited in {subject}. The roll recognizes commits and co-authorship, pull requests in every state (including private PRs), issues, reviews, discussions, and security reports acknowledged with permission. Each person has one card number.'
        policy = 'The first cards were numbered by earliest documented participation in the project (UTC), with GitHub handles breaking ties. Cards show the first acknowledgement date when the report date is unknown. Issued numbers are permanent.'
        caveat = 'The tables retain original PR states and credit work adopted later. Gold avatar rings mark significant contributions.'
    if website:
        caveat = ('悬停或点按表格中的摘要，可查看完整贡献记录和原始链接。金色头像环表示经过核对的重要贡献。'
                  if zh else 'Hover over or select a summary to see the full contribution record and its sources. Gold avatar rings mark significant contributions.')
    sections = (['{{< contributor-cards >}}'] if website else []) + [intro, policy, caveat, wall(entries, zh, repo, website), tables(data, zh, repo, website)]
    audit_title = '统计范围' if zh else 'Audit scope'
    audit_heading = f'## {audit_title} {{#audit-scope}}' if website else f'## {audit_title}'
    note = ('下表统计公开仓库各状态的全部 issue 和 PR，含自动化账号。' if zh else 'The table counts all public issues and pull requests across every state, including those opened by automated accounts.')
    if repo is None:
        authors = sum(any(a.get(k) for a in c['activity'] for k, *_ in STATES) for c in entries)
        private = sum(a.get('privatePRs', 0) for c in entries for a in c['activity'])
        private_label = 'private pull request' if private == 1 else 'private pull requests'
        note += (f' 其中有 {authors} 位公开 issue 或 PR 作者。名册另计私有 PR {private} 个，并保留官网、历史文档和安全报告的既有致谢。'
                 if zh else f' There are {authors} distinct human public issue or PR authors. The roll also credits {private} {private_label} and retains acknowledgements from the website, historical documentation, and security reports.')
    sections.extend([audit_heading, note, scope_table(data, zh, repo, website)])
    maintainers = [c for c in entries if any(sum(len(a.get(k, [])) for k, *_ in STATES) > 12 for a in c['activity'] if repo is None or a['repo'] == repo)]
    if maintainers:
        sections.append('## 维护者记录 {#maintainer-record}' if zh else ('## Maintainer record {#maintainer-record}' if website else '## Maintainer record'))
        for c in maintainers:
            summary = f'@{c["handle"]} — {"完整 issue / PR 记录" if zh else "complete issue / PR record"}'
            if website:
                body = activity(c, zh, repo, compact=False).replace('<br>', '\n>\n> ')
                sections.append(f'> [!DETAILS] {summary}\n>\n> {body}')
            else:
                sections.append(f'<details>\n<summary>{summary}</summary>\n\n' + activity(c, zh, repo, compact=False).replace('<br>', '\n\n') + '\n\n</details>')
    if repo is not None:
        sections.append(f'The [full SILO community roll]({ROLL}) recognizes contributions across the maintained server, Console, mcli, shared packages, and related repositories. Code contributions follow [CONTRIBUTING.md](CONTRIBUTING.md).')
    elif website:
        sections.append(('名单来源：' if zh else 'Record source: ') + f'[SILO CONTRIBUTORS.md]({ROLL}) · [GitHub data]({SOURCE}). ' + ('如有遗漏或描述不准确，欢迎提交 issue 或 PR。' if zh else 'Please open an issue or PR to correct missing or inaccurate credit.'))
    else:
        sections.extend(['## Keeping this record current', f'The reviewed [website contributor data]({SOURCE}) is shared by this record, the component records, README avatar walls, and both website languages. After auditing all issue / PR pages and reviewing adoption evidence, update that data and run `python3 bin/contributors.py` and `python3 bin/contributor_avatars.py` in the site checkout. Validate the generated records with `python3 bin/contributors.py --check`.', 'Code contributions follow the no-CLA, DCO policy in [CONTRIBUTING.md](CONTRIBUTING.md).'])
    text = '\n\n'.join(sections) + '\n'
    return text.replace('https://silo.pgsty.com/', '/') if website else text


def silo_readme_section(data, zh=False):
    """Keep the daily cards when regenerating the server README."""
    count, date = len(people(data)), reviewed_date(data)
    if zh:
        return f"""## 贡献者

<!-- Generated by silo.pgsty.com/bin/contributors.py. -->

截至 **{date}**，SILO 及相关项目的公开名册收录了 **{count} 位贡献者**。感谢大家提交代码和 PR、报告问题、参与评审与讨论。名册也记录私有 PR 和获准署名的安全报告。每位贡献者都有一张带永久编号的卡片。

<a href="CONTRIBUTORS.md">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/pgsty/silo/codex/repository-cards/contributors-dark.svg">
  <img src="https://raw.githubusercontent.com/pgsty/silo/codex/repository-cards/contributors-light.svg" alt="SILO 社区贡献者">
</picture>
</a>

[认领贡献者卡片](https://silo.pgsty.com/zh/about/contributors/) · [查看贡献记录](CONTRIBUTORS.md)

"""
    return f"""## Contributors

<!-- Generated by silo.pgsty.com/bin/contributors.py. -->

As of **{date}**, the SILO community roll credits **{count} contributors** across SILO and related projects. Thank you for contributing code, opening pull requests, reporting issues, reviewing changes, and helping others in discussions. The roll includes private PRs and security reports credited with permission. Each contributor has a permanently numbered card.

<a href="CONTRIBUTORS.md">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/pgsty/silo/codex/repository-cards/contributors-dark.svg">
  <img src="https://raw.githubusercontent.com/pgsty/silo/codex/repository-cards/contributors-light.svg" alt="SILO community contributors">
</picture>
</a>

[Claim a contributor card](https://silo.pgsty.com/about/contributors/) · [View the contribution record](CONTRIBUTORS.md)

"""


def readme_section(data, repo=None, zh=False):
    if repo is None:
        return silo_readme_section(data, zh)
    entries = people(data, repo)
    count, date = len(entries), reviewed_date(data, repo)
    # Preserve the absolute link in both KES guides.
    record_url = 'https://github.com/pgsty/kes/blob/main/CONTRIBUTORS.md' if repo == 'pgsty/kes' else 'CONTRIBUTORS.md'
    if zh:
        intro = f'截至 **{date}**，本仓库记录了 **{count} 位贡献者**。'
        intro += '代码、PR、问题报告、评审和讨论均计入名册。金色头像环表示重要贡献。'
        tail = f'[认领贡献者卡片](https://silo.pgsty.com/zh/about/contributors/) · [查看完整贡献记录]({record_url})'
    else:
        local_credit = f'**{count} contributor** is credited' if count == 1 else f'**{count} contributors** are credited'
        intro = f'As of **{date}**, {local_credit} in this repository.'
        intro += ' The roll recognizes code, pull requests, reports, reviews, and discussions. Gold avatar rings mark significant contributions.'
        tail = f'[Claim a contributor card](https://silo.pgsty.com/about/contributors/) · [View the contribution record]({record_url})'
    return ('## 贡献者' if zh else '## Contributors') + '\n\n<!-- Generated by silo.pgsty.com/bin/contributors.py. -->\n\n' + intro + '\n\n' + wall(entries, zh, repo) + '\n\n' + tail + '\n\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workspace', type=Path, default=SITE.parent)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--repo', action='append', choices=('silo', 'silo-console', 'mc', 'silo-pkg', 'kes'),
                        help='Render only this repository and the bilingual site pages; repeat to select more.')
    args = parser.parse_args()
    data = yaml.safe_load((SITE / 'data/home/contributors.yaml').read_text())
    entries = people(data)
    validate_cards(entries)
    outputs = {}
    for repo, files, before in (
        ('silo', ('README.md', 'README_ZH.md'), '## Background'),
        ('silo-console', ('README.md', 'README_ZH.md'), '## License, Attribution, and Trademarks'),
        ('mc', ('README.md', 'README_ZH.md'), '## Background'),
        ('silo-pkg', ('README.md', 'README_ZH.md'), '## License'),
        ('kes', ('README.md', 'README_ZH.md'), '## Background'),
    ):
        if args.repo and repo not in args.repo:
            continue
        directory = args.workspace / repo
        scope = None if repo == 'silo' else f'pgsty/{repo}'
        outputs[directory / 'CONTRIBUTORS.md'] = '# Contributors\n\n<!-- Generated by silo.pgsty.com/bin/contributors.py. -->\n\n' + record(data, repo=scope)
        for filename in files:
            path = directory / filename
            if not path.exists():
                continue
            old = path.read_text()
            zh = filename == 'README_ZH.md'
            section = readme_section(data, scope, zh)
            pattern = r'^## ' + ('贡献者' if zh else 'Contributors') + r'\n.*?(?=^## |\Z)'
            if re.search(pattern, old, flags=re.M | re.S):
                new = re.sub(pattern, lambda _: section, old, count=1, flags=re.M | re.S)
            else:
                anchor = ('## 贡献、署名与许可' if repo == 'silo-pkg' else '## 项目与贡献' if repo == 'silo-console' else '## 背景') if zh else before
                if anchor not in old:
                    raise SystemExit(f'Missing insertion point in {path}')
                new = old.replace(anchor, section + anchor, 1)
            outputs[path] = new
    for zh in (False, True):
        title = '贡献者' if zh else 'Contributors'
        url = '/zh/about/contributors/' if zh else '/about/contributors/'
        description = 'SILO 社区贡献者、贡献记录与认可口径。' if zh else 'SILO community contributors, contribution records, and recognition policy.'
        frontmatter = f'---\ntitle: "{title}"\nlinkTitle: "{title}"\ndescription: "{description}"\nurl: "{url}"\nweight: 35\ntype: docs\ncontributor_page: true\nicon: fa-solid fa-users\n---\n\n'
        path = SITE / 'content/about' / ('contributors.zh.md' if zh else 'contributors.md')
        outputs[path] = format_markdown(
            frontmatter + '<!-- Generated by bin/contributors.py. -->\n\n' + record(data, zh, website=True),
            is_oink_content=True,
        )
    changed = [p for p, text in outputs.items() if not p.exists() or p.read_text() != text]
    for p in changed:
        print(('out of date: ' if args.check else 'updated: ') + str(p))
        if not args.check:
            p.write_text(outputs[p])
    if args.check and changed:
        return 1
    print(f'{len(entries)} contributors; {len(outputs)} generated files {"verified" if args.check else "synchronized"}.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
