#!/usr/bin/env python3
"""Generate modular 360x182 Quiet Ice-Blue GitHub profile stat cards (Light & Dark).

Splits Overview and Code Stack into two companion 360px cards so they align side-by-side
(728px total) on Desktop and automatically stack vertically at ~97% native 1:1 legibility
on Mobile screens (~360-390px), with zero third-party pip dependencies.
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
        "surface": "#FAFDFE",
        "border": "#DCE8EE",
        "divider": "#E8F1F5",
        "title": "#1C2E3D",
        "numeral": "#215B6E",
        "body": "#3D556A",
        "muted": "#6E8599",
        "bar_bg": "#E9F1F5",
        "lang_colors": {
            "TypeScript": "#26657A",
            "Python": "#4F6D8E",
            "C++": "#67B7C9",
            "JavaScript": "#8AA8C0",
            "PowerShell": "#A7BECF",
            "CSS": "#9AB6C7",
            "CMake": "#B5C8D6",
            "Other": "#C8D6E0",
        },
    },
    "dark": {
        "surface": "#111822",
        "border": "#212F40",
        "divider": "#1B2838",
        "title": "#E8F1F7",
        "numeral": "#9AD4E2",
        "body": "#B4C6D6",
        "muted": "#7C93A8",
        "bar_bg": "#1B2838",
        "lang_colors": {
            "TypeScript": "#76C2D3",
            "Python": "#5594B0",
            "C++": "#89A6C4",
            "JavaScript": "#A9C4D9",
            "PowerShell": "#64829E",
            "CSS": "#7F9DB5",
            "CMake": "#5D778F",
            "Other": "#475E73",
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
        return {
            "total": int(cc.get("contributionCalendar", {}).get("totalContributions", 0)),
            "commits": int(
                cc.get("totalCommitContributions", 0)
                + cc.get("restrictedContributionsCount", 0)
            ),
            "prs": int(cc.get("totalPullRequestContributions", 0)),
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
        langs = github_get_json(
            f"https://api.github.com/repos/{user}/{repo['name']}/languages", token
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
    sorted_langs = sorted(weighted_scores.items(), key=lambda kv: kv[1], reverse=True)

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

    if display_langs:
        rounded = [round(item["pct"], 1) for item in display_langs]
        diff = round(100.0 - sum(rounded), 1)
        rounded[0] = round(rounded[0] + diff, 1)
        for item, pct in zip(display_langs, rounded):
            item["pct"] = pct

    cst_tz = dt.timezone(dt.timedelta(hours=8))
    return {
        "user": user,
        "original_count": len(original_repos),
        "public_count": public_repos,
        "total_stars": total_stars,
        "total_forks": total_forks,
        "followers": followers,
        "created_year": created_year,
        "total_code_mb": total_code_bytes / (1024 * 1024),
        "languages": display_langs,
        "contributions": fetch_graphql_contributions(user, token),
        "updated_date": dt.datetime.now(cst_tz).strftime("%Y-%m-%d"),
    }


def render_overview_svg(m: dict[str, Any], theme_key: str) -> str:
    t = THEMES[theme_key]
    c = m["contributions"]
    if c:
        k3_val = f"{c['total']:,}"
        k3_lbl = "近一年贡献"
        k3_sub = f"{c['commits']:,} 次提交"
        k4_val = str(m["created_year"])
        k4_lbl = "始于 GitHub"
        k4_sub = f"近一年 {c['prs']} PR"
    else:
        k3_val = f"{m['total_code_mb']:.1f} MB"
        k3_lbl = "原创代码量"
        k3_sub = "不含报告与 Fork"
        k4_val = str(m["created_year"])
        k4_lbl = "始于 GitHub"
        k4_sub = "持续记录与迭代"

    cells = [
        (22, 78, str(m["original_count"]), "原创仓库", f"共 {m['public_count']} 个公开"),
        (196, 78, str(m["total_stars"]), "Stars 收藏", f"{m['total_forks']} Fork · {m['followers']} 关注"),
        (22, 138, k3_val, k3_lbl, k3_sub),
        (196, 138, k4_val, k4_lbl, k4_sub),
    ]
    cells_xml = []
    for x, y, val, lbl, sub in cells:
        cells_xml.append(
            f'  <text x="{x}" y="{y}" class="num">{escape(val)}</text>\n'
            f'  <text x="{x}" y="{y + 17}" class="lbl">{escape(lbl)}</text>\n'
            f'  <text x="{x}" y="{y + 31}" class="sub">{escape(sub)}</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="360" height="182" viewBox="0 0 360 182" role="img" aria-label="工程概览">
  <style>
    text {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif; }}
    .hd {{ font-size: 13px; font-weight: 700; fill: {t["title"]}; }}
    .meta {{ font-family: "Cascadia Code", "SFMono-Regular", Consolas, monospace; font-size: 10.5px; fill: {t["muted"]}; }}
    .num {{ font-size: 20px; font-weight: 700; fill: {t["numeral"]}; }}
    .lbl {{ font-size: 11.5px; font-weight: 600; fill: {t["body"]}; }}
    .sub {{ font-size: 10.5px; fill: {t["muted"]}; }}
  </style>

  <rect x="0.6" y="0.6" width="358.8" height="180.8" rx="12" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1.1"/>
  <text x="22" y="29" class="hd">工程概览</text>
  <text x="338" y="29" class="meta" text-anchor="end">{escape(m["updated_date"])}</text>
  <line x1="22" y1="43" x2="338" y2="43" stroke="{t["divider"]}" stroke-width="1"/>
{chr(10).join(cells_xml)}
</svg>
'''


def render_stack_svg(m: dict[str, Any], theme_key: str) -> str:
    t = THEMES[theme_key]
    langs = m["languages"]
    bar_x, bar_y, bar_w, bar_h = 22.0, 56.0, 316.0, 6.0

    segs = []
    cx = bar_x
    for idx, item in enumerate(langs):
        sw = bar_w * (item["pct"] / 100.0)
        if idx == len(langs) - 1:
            sw = max(0.0, (bar_x + bar_w) - cx)
        col = t["lang_colors"].get(item["name"], t["lang_colors"]["Other"])
        segs.append(
            f'    <rect x="{cx:.2f}" y="{bar_y:.1f}" width="{sw:.2f}" height="{bar_h:.1f}" fill="{col}"/>'
        )
        cx += sw

    rows = []
    for idx, item in enumerate(langs[:MAX_DISPLAY_LANGS]):
        y = 82 + idx * 16.5
        col = t["lang_colors"].get(item["name"], t["lang_colors"]["Other"])
        meta = (
            item.get("label") or "Misc"
            if item["name"] == "Other"
            else (f"{item['repos']} repo" if item["repos"] == 1 else f"{item['repos']} repos")
        )
        rows.append(
            f'  <circle cx="26" cy="{y - 3.6:.1f}" r="3.4" fill="{col}"/>\n'
            f'  <text x="37" y="{y:.1f}" class="lname">{escape(item["name"])}</text>\n'
            f'  <text x="278" y="{y:.1f}" class="lmeta" text-anchor="end">{escape(meta)}</text>\n'
            f'  <text x="338" y="{y:.1f}" class="lpct" text-anchor="end">{item["pct"]:.1f}%</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="360" height="182" viewBox="0 0 360 182" role="img" aria-label="原创代码构成">
  <defs>
    <clipPath id="st-bar"><rect x="{bar_x:.1f}" y="{bar_y:.1f}" width="{bar_w:.1f}" height="{bar_h:.1f}" rx="3"/></clipPath>
  </defs>
  <style>
    text {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif; }}
    .hd {{ font-size: 13px; font-weight: 700; fill: {t["title"]}; }}
    .meta {{ font-size: 10.5px; fill: {t["muted"]}; }}
    .lname {{ font-size: 11.5px; font-weight: 600; fill: {t["body"]}; }}
    .lmeta {{ font-size: 10.5px; fill: {t["muted"]}; }}
    .lpct {{ font-family: "Cascadia Code", "SFMono-Regular", Consolas, monospace; font-size: 11.2px; font-weight: 600; fill: {t["title"]}; }}
  </style>

  <rect x="0.6" y="0.6" width="358.8" height="180.8" rx="12" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1.1"/>
  <text x="22" y="29" class="hd">原创代码构成</text>
  <text x="338" y="29" class="meta" text-anchor="end">{m["original_count"]} 个原创项目加权</text>
  <line x1="22" y1="43" x2="338" y2="43" stroke="{t["divider"]}" stroke-width="1"/>

  <rect x="{bar_x:.1f}" y="{bar_y:.1f}" width="{bar_w:.1f}" height="{bar_h:.1f}" rx="3" fill="{t["bar_bg"]}"/>
  <g clip-path="url(#st-bar)">
{chr(10).join(segs)}
  </g>
{chr(10).join(rows)}
</svg>
'''


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate modular 360x182 GitHub profile stat SVGs.")
    parser.add_argument("--user", default="bailong-Hakuryu")
    parser.add_argument("--out-dir", default="dist")
    args = parser.parse_args()

    token = os.environ.get("METRICS_TOKEN") or os.environ.get("GITHUB_TOKEN") or None
    metrics = collect_profile_metrics(args.user, token)

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    for theme_key in ("light", "dark"):
        ov = render_overview_svg(metrics, theme_key)
        st = render_stack_svg(metrics, theme_key)
        (out_dir / f"github-overview-{theme_key}.svg").write_text(ov, encoding="utf-8")
        (out_dir / f"github-stack-{theme_key}.svg").write_text(st, encoding="utf-8")
        print(f"Wrote overview & stack ({theme_key}): {len(ov)} + {len(st)} bytes")

    print(
        f"Summary: original={metrics['original_count']}, public={metrics['public_count']}, "
        f"stars={metrics['total_stars']}, forks={metrics['total_forks']}, "
        f"langs={[(l['name'], l['pct']) for l in metrics['languages']]}"
    )


if __name__ == "__main__":
    main()
