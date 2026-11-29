#!/usr/bin/env python3
"""Generate Nachoneko ice-blue Light & Dark GitHub profile stats SVGs.

Uses only the Python 3 standard library so GitHub Actions needs zero pip installs.
Queries GitHub REST API across all original (non-fork, non-profile) repositories,
computing log-balanced code language shares (excluding generated HTML/report noise)
and optional past-year contribution counts via GraphQL when a token is available.
"""

from __future__ import annotations

import argparse
import datetime as dt
from html import escape
import json
import math
import os
from pathlib import Path
from typing import Any
import urllib.error
import urllib.request

EXCLUDED_LANGS = {"HTML", "Standard ML"}
MAX_DISPLAY_LANGS = 6

THEMES: dict[str, dict[str, Any]] = {
    "light": {
        "filename": "github-stats-light.svg",
        "bg": "#FBFDFF",
        "bg2": "#F1F8FB",
        "border": "#D4E5EF",
        "divider": "#E1EEF4",
        "title": "#1C2E3F",
        "value": "#1F3447",
        "label": "#5A738B",
        "muted": "#72899F",
        "pill_bg": "#E7F3F8",
        "pill_text": "#2F7F90",
        "icon": "#4A7C9B",
        "bar_bg": "#E4EEF3",
        "lang_colors": {
            "TypeScript": "#4C78A8",
            "Python": "#2F7F90",
            "C++": "#536F9D",
            "JavaScript": "#72B8C4",
            "PowerShell": "#3E5C76",
            "CSS": "#6A8CAF",
            "CMake": "#89A7C2",
            "Other": "#94A3B8",
        },
    },
    "dark": {
        "filename": "github-stats-dark.svg",
        "bg": "#121B27",
        "bg2": "#0F1722",
        "border": "#23364B",
        "divider": "#1D2E42",
        "title": "#EAF2F8",
        "value": "#DCE6F0",
        "label": "#8CA3BA",
        "muted": "#758CA3",
        "pill_bg": "#1A2B3D",
        "pill_text": "#85CAD7",
        "icon": "#72B8C4",
        "bar_bg": "#1C2938",
        "lang_colors": {
            "TypeScript": "#6BA3D6",
            "Python": "#4FB3C6",
            "C++": "#819CBF",
            "JavaScript": "#9BD4DF",
            "PowerShell": "#6C8EAD",
            "CSS": "#8EA9C9",
            "CMake": "#A4BCD4",
            "Other": "#52657A",
        },
    },
}


def github_get_json(url: str, token: str | None) -> Any:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "bailong-profile-stats",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"

    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if token and exc.code in (401, 403):
            # Retry unauthenticated on public endpoints if token lacks scope
            headers.pop("Authorization", None)
            retry_req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(retry_req, timeout=20) as resp:
                return json.loads(resp.read().decode("utf-8"))
        raise


def fetch_graphql_contributions(user: str, token: str | None) -> dict[str, int] | None:
    if not token:
        return None

    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          totalCommitContributions
          totalPullRequestContributions
          totalIssueContributions
          restrictedContributionsCount
          contributionCalendar {
            totalContributions
          }
        }
      }
    }
    """
    payload = json.dumps({"query": query, "variables": {"login": user}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        method="POST",
        headers={
            "Accept": "application/vnd.github+json",
            "Content-Type": "application/json",
            "Authorization": f"Bearer {token}",
            "User-Agent": "bailong-profile-stats",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        cc = data.get("data", {}).get("user", {}).get("contributionsCollection")
        if not cc:
            return None
        total = cc.get("contributionCalendar", {}).get("totalContributions", 0)
        commits = cc.get("totalCommitContributions", 0) + cc.get(
            "restrictedContributionsCount", 0
        )
        prs = cc.get("totalPullRequestContributions", 0)
        issues = cc.get("totalIssueContributions", 0)
        return {
            "total": int(total),
            "commits": int(commits),
            "prs": int(prs),
            "issues": int(issues),
        }
    except Exception:
        return None


def collect_profile_metrics(user: str, token: str | None) -> dict[str, Any]:
    user_info = github_get_json(f"https://api.github.com/users/{user}", token)
    repos = github_get_json(
        f"https://api.github.com/users/{user}/repos?per_page=100&type=owner", token
    )

    non_fork_repos = [r for r in repos if not r.get("fork")]
    original_repos = [
        r for r in non_fork_repos if r.get("name", "").lower() != user.lower()
    ]

    total_stars = sum(int(r.get("stargazers_count", 0)) for r in non_fork_repos)
    total_forks = sum(int(r.get("forks_count", 0)) for r in non_fork_repos)
    followers = int(user_info.get("followers", 0))
    public_repos = int(user_info.get("public_repos", len(repos)))
    created_year = str(user_info.get("created_at", "2023"))[:4]

    weighted_scores: dict[str, float] = {}
    repo_counts: dict[str, int] = {}
    total_code_bytes = 0

    for repo in original_repos:
        repo_name = repo["name"]
        langs = github_get_json(
            f"https://api.github.com/repos/{user}/{repo_name}/languages", token
        )
        filtered = {
            k: int(v)
            for k, v in langs.items()
            if k not in EXCLUDED_LANGS and int(v) > 0
        }
        repo_bytes = sum(filtered.values())
        if repo_bytes <= 0:
            continue
        total_code_bytes += repo_bytes
        repo_weight = math.log10(max(repo_bytes, 1000))
        for lang, num_bytes in filtered.items():
            share = num_bytes / repo_bytes
            weighted_scores[lang] = weighted_scores.get(lang, 0.0) + repo_weight * share
            repo_counts[lang] = repo_counts.get(lang, 0) + 1

    total_weight = sum(weighted_scores.values()) or 1.0
    sorted_langs = sorted(
        weighted_scores.items(), key=lambda kv: kv[1], reverse=True
    )

    display_langs: list[dict[str, Any]] = []
    other_weight = 0.0
    other_names: list[str] = []

    for idx, (lang, score) in enumerate(sorted_langs):
        if idx < MAX_DISPLAY_LANGS - 1 or len(sorted_langs) <= MAX_DISPLAY_LANGS:
            display_langs.append(
                {
                    "name": lang,
                    "pct": (score / total_weight) * 100.0,
                    "repos": repo_counts.get(lang, 1),
                }
            )
        else:
            other_weight += score
            other_names.append(lang)

    if other_weight > 0.0:
        other_pct = (other_weight / total_weight) * 100.0
        if other_pct >= 0.4:
            display_langs.append(
                {
                    "name": "Other",
                    "pct": other_pct,
                    "repos": 0,
                    "label": " / ".join(other_names[:2]),
                }
            )
        elif display_langs:
            display_langs[-1]["pct"] += other_pct

    # Normalize rounded percentages so the visual bar sums to 100.0%
    if display_langs:
        rounded = [round(item["pct"], 1) for item in display_langs]
        diff = round(100.0 - sum(rounded), 1)
        rounded[0] = round(rounded[0] + diff, 1)
        for item, pct in zip(display_langs, rounded):
            item["pct"] = pct

    contributions = fetch_graphql_contributions(user, token)
    cst_tz = dt.timezone(dt.timedelta(hours=8))
    updated_date = dt.datetime.now(cst_tz).strftime("%Y-%m-%d")

    return {
        "user": user,
        "display_name": user_info.get("name") or user,
        "original_count": len(original_repos),
        "public_count": public_repos,
        "total_stars": total_stars,
        "total_forks": total_forks,
        "followers": followers,
        "created_year": created_year,
        "total_code_mb": total_code_bytes / (1024 * 1024),
        "languages": display_langs,
        "contributions": contributions,
        "updated_date": updated_date,
    }


def render_svg(metrics: dict[str, Any], theme_key: str) -> str:
    t = THEMES[theme_key]
    langs = metrics["languages"]
    contribs = metrics["contributions"]

    if contribs:
        activity_val = f"{contribs['total']:,} Contributions"
        activity_sub = f"{contribs['commits']:,} Commits · {contribs['prs']} PRs (Past Year)"
    else:
        activity_val = f"{metrics['total_code_mb']:.1f} MB Original Code"
        activity_sub = f"Building on GitHub Since {metrics['created_year']}"

    # Build stacked horizontal progress bar segments (x=396..732, width=336)
    bar_x = 396.0
    bar_y = 95.0
    bar_w = 336.0
    bar_h = 10.0

    segments_xml = []
    cursor_x = bar_x
    for idx, item in enumerate(langs):
        seg_w = bar_w * (item["pct"] / 100.0)
        if idx == len(langs) - 1:
            seg_w = max(0.0, (bar_x + bar_w) - cursor_x)
        color = t["lang_colors"].get(item["name"], t["lang_colors"]["Other"])
        segments_xml.append(
            f'    <rect x="{cursor_x:.2f}" y="{bar_y:.1f}" width="{seg_w:.2f}" '
            f'height="{bar_h:.1f}" fill="{color}"/>'
        )
        cursor_x += seg_w

    # Build legend rows (up to 6 rows: y=124..214)
    legend_xml = []
    for idx, item in enumerate(langs[:MAX_DISPLAY_LANGS]):
        y = 124 + idx * 18
        color = t["lang_colors"].get(item["name"], t["lang_colors"]["Other"])
        if item["name"] == "Other":
            repo_label = item.get("label") or "Misc"
        else:
            repo_label = (
                f"{item['repos']} repo" if item["repos"] == 1 else f"{item['repos']} repos"
            )
        legend_xml.append(
            f'  <g>\n'
            f'    <circle cx="402" cy="{y - 4}" r="4" fill="{color}"/>\n'
            f'    <text x="415" y="{y}" class="lang-name">{escape(item["name"])}</text>\n'
            f'    <text x="670" y="{y}" class="lang-meta" text-anchor="end">{escape(repo_label)}</text>\n'
            f'    <text x="732" y="{y}" class="lang-pct" text-anchor="end">{item["pct"]:.1f}%</text>\n'
            f'  </g>'
        )

    overview_rows = [
        (
            "Original Repos · 原创项目",
            f"{metrics['original_count']} Original",
            f"· {metrics['public_count']} Public",
            "M2 2.5A2.5 2.5 0 0 1 4.5 0h8.75a.75.75 0 0 1 .75.75v12.5a.75.75 0 0 1-.75.75h-2.5a.75.75 0 0 1 0-1.5h1.75v-2h-8a1 1 0 0 0-.714 1.7.75.75 0 1 1-1.072 1.05A2.495 2.495 0 0 1 2 11.5Zm10.5-1h-8a1 1 0 0 0-1 1v6.708A2.486 2.486 0 0 1 4.5 9h8ZM5 12.25a.25.25 0 0 1 .25-.25h3.5a.25.25 0 0 1 .25.25v3.25a.25.25 0 0 1-.4.2l-1.45-1.087a.249.249 0 0 0-.3 0L5.4 15.7a.25.25 0 0 1-.4-.2Z",
        ),
        (
            "Community · 社区互动",
            f"{metrics['total_stars']} Stars · {metrics['total_forks']} Forks",
            f"· {metrics['followers']} Followers",
            "M8 .25a.75.75 0 0 1 .673.418l1.882 3.815 4.21.612a.75.75 0 0 1 .416 1.279l-3.046 2.97.719 4.192a.751.751 0 0 1-1.088.791L8 12.347l-3.766 1.98a.75.75 0 0 1-1.088-.79l.72-4.194L.818 6.374a.75.75 0 0 1 .416-1.28l4.21-.611L7.327.668A.75.75 0 0 1 8 .25Z",
        ),
        (
            "Activity · 研发活跃度",
            activity_val,
            activity_sub,
            "M8 0a8 8 0 1 1 0 16A8 8 0 0 1 8 0ZM1.5 8a6.5 6.5 0 1 0 13 0 6.5 6.5 0 0 0-13 0Zm7-3.25v2.992l2.028.812a.75.75 0 0 1-.557 1.392l-2.5-1A.751.751 0 0 1 7 8.25v-3.5a.75.75 0 0 1 1.5 0Z",
        ),
        (
            "Focus · 核心领域",
            "Agent Memory · Win32 · AI Harness",
            "",
            "M8 9.5a1.5 1.5 0 1 0 0-3 1.5 1.5 0 0 0 0 3ZM8 0a8 8 0 1 1 0 16A8 8 0 0 1 8 0ZM1.5 8a6.5 6.5 0 1 0 13 0 6.5 6.5 0 0 0-13 0Z",
        ),
    ]

    overview_xml = []
    for idx, (label, val, sub, icon_path) in enumerate(overview_rows):
        y = 95 + idx * 33
        if idx in (0, 1) and sub:
            value_line = f'{escape(val)} <tspan class="stat-sub">{escape(sub)}</tspan>'
        elif sub:
            value_line = f'{escape(val)} <tspan class="stat-sub">· {escape(sub)}</tspan>'
        else:
            value_line = escape(val)
        overview_xml.append(
            f'  <g transform="translate(28, {y})">\n'
            f'    <g transform="translate(0, -10) scale(0.88)">\n'
            f'      <path d="{icon_path}" fill="{t["icon"]}"/>\n'
            f'    </g>\n'
            f'    <text x="22" y="-1" class="stat-label">{escape(label)}</text>\n'
            f'    <text x="22" y="15" class="stat-value">{value_line}</text>\n'
            f'  </g>'
        )

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="760" height="234" viewBox="0 0 760 234" '
        f'role="img" aria-labelledby="stats-title stats-desc">\n'
        f'  <title id="stats-title">{escape(metrics["display_name"])} · Engineering Footprint</title>\n'
        f'  <desc id="stats-desc">Original repositories, community stats, and log-balanced code stack for {escape(metrics["user"])}.</desc>\n\n'
        f'  <defs>\n'
        f'    <linearGradient id="card-bg" x1="0" y1="0" x2="760" y2="234" gradientUnits="userSpaceOnUse">\n'
        f'      <stop offset="0%" stop-color="{t["bg"]}"/>\n'
        f'      <stop offset="100%" stop-color="{t["bg2"]}"/>\n'
        f'    </linearGradient>\n'
        f'    <radialGradient id="corner-glow" cx="92%" cy="10%" r="42%">\n'
        f'      <stop offset="0%" stop-color="#72B8C4" stop-opacity="0.16"/>\n'
        f'      <stop offset="100%" stop-color="#72B8C4" stop-opacity="0"/>\n'
        f'    </radialGradient>\n'
        f'    <linearGradient id="accent-line" x1="0%" y1="0%" x2="100%" y2="0%">\n'
        f'      <stop offset="0%" stop-color="#2F7F90"/>\n'
        f'      <stop offset="52%" stop-color="#536F9D"/>\n'
        f'      <stop offset="100%" stop-color="#72B8C4"/>\n'
        f'    </linearGradient>\n'
        f'    <clipPath id="card-clip">\n'
        f'      <rect x="0.6" y="0.6" width="758.8" height="232.8" rx="15"/>\n'
        f'    </clipPath>\n'
        f'    <clipPath id="bar-clip">\n'
        f'      <rect x="{bar_x:.1f}" y="{bar_y:.1f}" width="{bar_w:.1f}" height="{bar_h:.1f}" rx="5"/>\n'
        f'    </clipPath>\n'
        f'  </defs>\n\n'
        f'  <style>\n'
        f'    text {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif; }}\n'
        f'    .header-title {{ font-size: 14.5px; font-weight: 700; fill: {t["title"]}; }}\n'
        f'    .header-meta {{ font-size: 11px; fill: {t["muted"]}; font-family: "Cascadia Code", "SFMono-Regular", Consolas, monospace; }}\n'
        f'    .section-title {{ font-size: 11.5px; font-weight: 700; fill: {t["pill_text"]}; letter-spacing: 0.4px; }}\n'
        f'    .section-note {{ font-size: 10.5px; fill: {t["muted"]}; }}\n'
        f'    .stat-label {{ font-size: 10.5px; fill: {t["label"]}; }}\n'
        f'    .stat-value {{ font-size: 12.5px; font-weight: 600; fill: {t["value"]}; }}\n'
        f'    .stat-sub {{ font-size: 11px; font-weight: 400; fill: {t["muted"]}; }}\n'
        f'    .lang-name {{ font-size: 12px; font-weight: 600; fill: {t["value"]}; }}\n'
        f'    .lang-meta {{ font-size: 11px; fill: {t["muted"]}; }}\n'
        f'    .lang-pct {{ font-size: 12px; font-weight: 600; fill: {t["title"]}; font-family: "Cascadia Code", "SFMono-Regular", Consolas, monospace; }}\n'
        f'  </style>\n\n'
        f'  <rect x="0.6" y="0.6" width="758.8" height="232.8" rx="15" fill="url(#card-bg)" stroke="{t["border"]}" stroke-width="1.2"/>\n'
        f'  <rect x="0.6" y="0.6" width="758.8" height="232.8" rx="15" fill="url(#corner-glow)" clip-path="url(#card-clip)"/>\n'
        f'  <rect x="0" y="0" width="760" height="3.8" fill="url(#accent-line)" clip-path="url(#card-clip)"/>\n'
        f'  <g transform="translate(332, 186) rotate(-16) scale(1.75)" fill="#72B8C4" opacity="0.045">\n'
        f'    <ellipse cx="0" cy="7" rx="10" ry="7.5"/>\n'
        f'    <circle cx="-11" cy="-3" r="4.2"/>\n'
        f'    <circle cx="-3.8" cy="-8.5" r="4.4"/>\n'
        f'    <circle cx="4.5" cy="-8.2" r="4.4"/>\n'
        f'    <circle cx="11.2" cy="-2.5" r="4.1"/>\n'
        f'  </g>\n\n'
        f'  <!-- Header -->\n'
        f'  <circle cx="34" cy="30" r="4" fill="#72B8C4"/>\n'
        f'  <text x="46" y="34.5" class="header-title">{escape(metrics["display_name"])} · Engineering Footprint</text>\n'
        f'  <rect x="526" y="19" width="206" height="21" rx="10.5" fill="{t["pill_bg"]}"/>\n'
        f'  <text x="629" y="33" class="header-meta" text-anchor="middle">Updated {escape(metrics["updated_date"])} · CST</text>\n'
        f'  <line x1="24" y1="52" x2="736" y2="52" stroke="{t["divider"]}" stroke-width="1"/>\n\n'
        f'  <!-- Vertical divider -->\n'
        f'  <line x1="376" y1="66" x2="376" y2="216" stroke="{t["divider"]}" stroke-width="1"/>\n\n'
        f'  <!-- Left Column: Overview -->\n'
        f'  <text x="28" y="74" class="section-title">OVERVIEW · 工程概览</text>\n'
        + "\n".join(overview_xml)
        + "\n\n"
        f'  <!-- Right Column: Core Stack -->\n'
        f'  <text x="396" y="74" class="section-title">CORE STACK · 原创技术栈权重</text>\n'
        f'  <text x="732" y="74" class="section-note" text-anchor="end">Log-balanced · {metrics["original_count"]} repos</text>\n'
        f'  <rect x="{bar_x:.1f}" y="{bar_y:.1f}" width="{bar_w:.1f}" height="{bar_h:.1f}" rx="5" fill="{t["bar_bg"]}"/>\n'
        f'  <g clip-path="url(#bar-clip)">\n'
        + "\n".join(segments_xml)
        + "\n  </g>\n"
        + "\n".join(legend_xml)
        + "\n</svg>\n"
    )
    return svg


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate ice-blue GitHub profile stats SVGs.")
    parser.add_argument("--user", default="bailong-Hakuryu", help="GitHub username")
    parser.add_argument("--out-dir", default="dist", help="Output directory for SVG files")
    args = parser.parse_args()

    token = os.environ.get("METRICS_TOKEN") or os.environ.get("GITHUB_TOKEN") or None
    metrics = collect_profile_metrics(args.user, token)

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    for theme_key, cfg in THEMES.items():
        svg_text = render_svg(metrics, theme_key)
        out_path = out_dir / cfg["filename"]
        out_path.write_text(svg_text, encoding="utf-8")
        print(f"Wrote {out_path} ({len(svg_text)} bytes)")

    print(
        f"Summary: original_repos={metrics['original_count']}, "
        f"public_repos={metrics['public_count']}, "
        f"stars={metrics['total_stars']}, forks={metrics['total_forks']}, "
        f"languages={[(l['name'], l['pct'], l['repos']) for l in metrics['languages']]}"
    )


if __name__ == "__main__":
    main()
