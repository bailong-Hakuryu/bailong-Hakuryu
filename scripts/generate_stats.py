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

FONT_CACHE_PATH = Path(__file__).resolve().parent / "font_subsets.json"
FONT_CACHE: dict[str, dict[str, str]] = (
    json.loads(FONT_CACHE_PATH.read_text(encoding="utf-8"))
    if FONT_CACHE_PATH.exists()
    else {}
)


def font_face_css(*keys: str) -> str:
    """Emit inline base64 WOFF2 @font-face rules from the pre-subsetted offline font cache."""
    rules = []
    for k in keys:
        entry = FONT_CACHE.get(k)
        if not entry:
            continue
        rules.append(
            f'    @font-face {{ font-family: "{entry["css_name"]}"; font-style: normal; '
            f'font-weight: {entry["weight"]}; '
            f'src: url("data:font/woff2;base64,{entry["woff2_b64"]}") format("woff2"); }}'
        )
    return "\n".join(rules)

THEMES: dict[str, dict[str, Any]] = {
    "light": {
        "surface": "#FFFFFF",
        "shadow": "#DDF0FA",
        "cloud": "#ECF8FE",
        "border": "#CFE9F6",
        "divider": "#E5F3FA",
        "cyan": "#1DB7E8",
        "mint": "#1BB8A5",
        "peri": "#5588EE",
        "blush": "#E67EA5",
        "title": "#223244",
        "numeral": "#1498C6",
        "body": "#3B5268",
        "muted": "#72899E",
        "bar_bg": "#EBF6FC",
        "lang_colors": {
            "TypeScript": "#1DB7E8",
            "Python": "#5588EE",
            "C++": "#1BB8A5",
            "JavaScript": "#6AC4EC",
            "PowerShell": "#94A8E6",
            "CSS": "#8BCBE5",
            "CMake": "#A8CCE2",
            "Other": "#E69BB8",
        },
    },
    "dark": {
        "surface": "#0F1824",
        "shadow": "#060E17",
        "cloud": "#14273A",
        "border": "#20384F",
        "divider": "#1B2E42",
        "cyan": "#38C6F0",
        "mint": "#3CDCC6",
        "peri": "#7BA8FF",
        "blush": "#F49EC0",
        "title": "#EFF7FB",
        "numeral": "#5CD4F6",
        "body": "#BDD0DF",
        "muted": "#7C97AE",
        "bar_bg": "#172A3D",
        "lang_colors": {
            "TypeScript": "#38C6F0",
            "Python": "#7BA8FF",
            "C++": "#3CDCC6",
            "JavaScript": "#68C4E8",
            "PowerShell": "#8CA3DE",
            "CSS": "#6FA7C9",
            "CMake": "#547A9C",
            "Other": "#E899B9",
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
        "updated_date": dt.datetime.now(cst_tz).strftime("%m-%d %H:%M CST"),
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
        (24, 74, str(m["original_count"]), "原创仓库", f"共 {m['public_count']} 个公开", t["cyan"]),
        (196, 74, str(m["total_stars"]), "Stars 收藏", f"{m['total_forks']} Fork · {m['followers']} 关注", t["blush"]),
        (24, 142, k3_val, k3_lbl, k3_sub, t["mint"]),
        (196, 142, k4_val, k4_lbl, k4_sub, t["peri"]),
    ]
    cells_xml = []
    for x, y, val, lbl, sub, dot in cells:
        cells_xml.append(
            f'  <text x="{x}" y="{y}" class="num">{escape(val)}</text>\n'
            f'  <circle cx="{x + 3.2}" cy="{y + 13.5}" r="2.6" fill="{dot}"/>\n'
            f'  <text x="{x + 10}" y="{y + 17.5}" class="lbl">{escape(lbl)}</text>\n'
            f'  <text x="{x}" y="{y + 32}" class="sub">{escape(sub)}</text>'
        )

    ff = font_face_css("stats_ov_hd", "stats_num", "stats_mono", "stats_ov_cn")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="360" height="194" viewBox="0 0 360 194" role="img" aria-label="工程概览">
  <defs>
    <clipPath id="ov-clip"><rect x="1" y="1" width="353" height="186" rx="16"/></clipPath>
  </defs>
  <style>
{ff}
    .hd {{ font-family: "AtQuick", "Quicksand", -apple-system, BlinkMacSystemFont, sans-serif; font-size: 11px; font-weight: 700; letter-spacing: 1.8px; fill: {t["cyan"]}; }}
    .meta {{ font-family: "AtMono", "JetBrains Mono", Consolas, monospace; font-size: 10px; font-weight: 500; fill: {t["muted"]}; }}
    .num {{ font-family: "AtOutfit", "Outfit", -apple-system, BlinkMacSystemFont, sans-serif; font-size: 22px; font-weight: 700; letter-spacing: -0.3px; fill: {t["numeral"]}; }}
    .lbl {{ font-family: "AtMarker", "AtQuick", "PingFang SC", sans-serif; font-size: 11.6px; font-weight: 400; fill: {t["title"]}; }}
    .sub {{ font-family: "AtMarker", "AtQuick", "PingFang SC", sans-serif; font-size: 10.4px; font-weight: 400; fill: {t["muted"]}; }}
  </style>

  <rect x="5" y="6" width="353" height="186" rx="16" fill="{t["shadow"]}"/>
  <rect x="1" y="1" width="353" height="186" rx="16" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1.2"/>
  <path d="M1,1 L156,1 Q120,40 66,48 Q26,54 1,84 Z" fill="{t["cloud"]}" clip-path="url(#ov-clip)"/>
  <rect x="20" y="1" width="34" height="2.6" rx="1.3" fill="{t["cyan"]}" opacity="0.85"/>
  <text x="26" y="29" class="hd">OVERVIEW</text>
  <text x="334" y="29" class="meta" text-anchor="end">{escape(m["updated_date"])}</text>
  <line x1="20" y1="36" x2="336" y2="36" stroke="{t["cyan"]}" stroke-width="1.1" opacity="0.72"/>
  <g transform="translate(20, 36)" fill="{t["cyan"]}">
    <path d="M0,-3.6 C0.4,-1.2 1.2,-0.4 3.6,0 C1.2,0.4 0.4,1.2 0,3.6 C-0.4,1.2 -1.2,0.4 -3.6,0 C-1.2,-0.4 -0.4,-1.2 0,-3.6 Z"/>
  </g>

  <!-- Subtle precision crosshair grid separating the 4 telemetry cells -->
  <line x1="178" y1="50" x2="178" y2="176" stroke="{t["divider"]}" stroke-width="1"/>
  <line x1="22" y1="115" x2="334" y2="115" stroke="{t["divider"]}" stroke-width="1"/>
  <g transform="translate(178, 115)" fill="{t["cyan"]}" opacity="0.72">
    <path d="M0,-3.4 C0.35,-1.1 1.1,-0.35 3.4,0 C1.1,0.35 0.35,1.1 0,3.4 C-0.35,1.1 -1.1,0.35 -3.4,0 C-1.1,-0.35 -0.35,-1.1 0,-3.4 Z"/>
  </g>
{chr(10).join(cells_xml)}
</svg>
'''


def render_stack_svg(m: dict[str, Any], theme_key: str) -> str:
    t = THEMES[theme_key]
    langs = m["languages"]
    bar_x, bar_y, bar_w, bar_h = 22.0, 52.0, 312.0, 7.0
    gap = 2.0
    n_segs = len(langs)
    usable_w = bar_w - gap * max(0, n_segs - 1)

    segs = []
    cx = bar_x
    for idx, item in enumerate(langs):
        sw = max(4.0, usable_w * (item["pct"] / 100.0))
        if idx == n_segs - 1:
            sw = max(4.0, (bar_x + bar_w) - cx)
        col = t["lang_colors"].get(item["name"], t["lang_colors"]["Other"])
        segs.append(
            f'  <rect x="{cx:.2f}" y="{bar_y:.1f}" width="{sw:.2f}" height="{bar_h:.1f}" rx="3.2" fill="{col}"/>'
        )
        cx += sw + gap

    rows = []
    for idx, item in enumerate(langs[:MAX_DISPLAY_LANGS]):
        y = 81 + idx * 17.5
        col = t["lang_colors"].get(item["name"], t["lang_colors"]["Other"])
        meta = (
            item.get("label") or "Misc"
            if item["name"] == "Other"
            else (f"{item['repos']} repo" if item["repos"] == 1 else f"{item['repos']} repos")
        )
        rows.append(
            f'  <circle cx="26" cy="{y - 3.6:.1f}" r="3.4" fill="{col}"/>\n'
            f'  <text x="37" y="{y:.1f}" class="lname">{escape(item["name"])}</text>\n'
            f'  <text x="272" y="{y:.1f}" class="lmeta" text-anchor="end">{escape(meta)}</text>\n'
            f'  <text x="334" y="{y:.1f}" class="lpct" text-anchor="end">{item["pct"]:.1f}%</text>'
        )

    ff = font_face_css("stats_st_en", "stats_mono", "stats_st_cn")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="360" height="194" viewBox="0 0 360 194" role="img" aria-label="原创代码构成">
  <defs>
    <clipPath id="st-clip"><rect x="1" y="1" width="353" height="186" rx="16"/></clipPath>
  </defs>
  <style>
{ff}
    .hd {{ font-family: "AtQuick", "Quicksand", -apple-system, BlinkMacSystemFont, sans-serif; font-size: 11px; font-weight: 700; letter-spacing: 1.8px; fill: {t["cyan"]}; }}
    .meta {{ font-family: "AtMarker", "PingFang SC", sans-serif; font-size: 10.6px; font-weight: 400; fill: {t["muted"]}; }}
    .lname {{ font-family: "AtQuick", "Quicksand", sans-serif; font-size: 11.8px; font-weight: 700; fill: {t["body"]}; }}
    .lmeta {{ font-family: "AtQuick", "Quicksand", sans-serif; font-size: 10.4px; font-weight: 700; fill: {t["muted"]}; }}
    .lpct {{ font-family: "AtMono", "JetBrains Mono", Consolas, monospace; font-size: 11px; font-weight: 500; fill: {t["title"]}; }}
  </style>

  <rect x="5" y="6" width="353" height="186" rx="16" fill="{t["shadow"]}"/>
  <rect x="1" y="1" width="353" height="186" rx="16" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1.2"/>
  <path d="M235,1 L354,1 L354,66 Q305,56 270,30 Q248,14 235,1 Z" fill="{t["cloud"]}" clip-path="url(#st-clip)"/>
  <rect x="20" y="1" width="34" height="2.6" rx="1.3" fill="{t["mint"]}" opacity="0.85"/>
  <text x="26" y="29" class="hd">CODE STACK</text>
  <text x="334" y="29" class="meta" text-anchor="end">{m["original_count"]} 个原创项目加权</text>
  <line x1="20" y1="36" x2="336" y2="36" stroke="{t["cyan"]}" stroke-width="1.1" opacity="0.72"/>
  <g transform="translate(20, 36)" fill="{t["cyan"]}">
    <path d="M0,-3.6 C0.4,-1.2 1.2,-0.4 3.6,0 C1.2,0.4 0.4,1.2 0,3.6 C-0.4,1.2 -1.2,0.4 -3.6,0 C-1.2,-0.4 -0.4,-1.2 0,-3.6 Z"/>
  </g>

  <!-- Segmented tactile pill language distribution bar -->
{chr(10).join(segs)}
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
