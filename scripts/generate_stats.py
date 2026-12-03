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
        "surf_top": "#FFFFFF",
        "surf_mid": "#FBFDFF",
        "surf_bot": "#F0F8FD",
        "rim_top": "#CEE6F5",
        "rim_mid": "#D7EBF6",
        "rim_bot": "#DFEEF7",
        "lip_color": "#FFFFFF",
        "lip_op0": "0.96",
        "lip_op1": "0.28",
        "sh_contact": "#1E3A5F",
        "sh_contact_op": "0.06",
        "sh_amb": "#268AC0",
        "sh_amb_op": "0.095",
        "dot_color": "#1E4B6E",
        "dot_op": "0.055",
        "divider": "#E1F0F8",
        "cyan": "#1CB4E6",
        "mint": "#1AB6A0",
        "peri": "#4D88F0",
        "blush": "#E882A8",
        "title": "#1E2F40",
        "numeral": "#108FB8",
        "body": "#3A5267",
        "muted": "#6B849A",
        "tube_bg": "#E4F2FA",
        "tube_rim": "#CBE4F3",
        "lang_colors": {
            "TypeScript": "#1CB4E6",
            "Python": "#4D88F0",
            "C++": "#1AB6A0",
            "JavaScript": "#6AC4EC",
            "PowerShell": "#94A8E6",
            "CSS": "#8BCBE5",
            "CMake": "#A8CCE2",
            "Other": "#D48CE0",
        },
    },
    "dark": {
        "surf_top": "#192537",
        "surf_mid": "#121C2B",
        "surf_bot": "#0D1420",
        "rim_top": "#406187",
        "rim_mid": "#253850",
        "rim_bot": "#162334",
        "lip_color": "#9CE2FF",
        "lip_op0": "0.26",
        "lip_op1": "0.07",
        "sh_contact": "#010409",
        "sh_contact_op": "0.52",
        "sh_amb": "#02060C",
        "sh_amb_op": "0.64",
        "dot_color": "#8FD8FA",
        "dot_op": "0.05",
        "divider": "#1D3147",
        "cyan": "#38C8F2",
        "mint": "#38DFC6",
        "peri": "#73A5FF",
        "blush": "#F49EC0",
        "title": "#F0F8FC",
        "numeral": "#62D8F9",
        "body": "#C0D3E2",
        "muted": "#829DB5",
        "tube_bg": "#0B131F",
        "tube_rim": "#223952",
        "lang_colors": {
            "TypeScript": "#38C8F2",
            "Python": "#73A5FF",
            "C++": "#38DFC6",
            "JavaScript": "#68C4E8",
            "PowerShell": "#8CA3DE",
            "CSS": "#6FA7C9",
            "CMake": "#547A9C",
            "Other": "#D396F2",
        },
    },
}


def stats_card_defs(uid: str, t: dict[str, Any], accent: str, is_dark: bool) -> str:
    bloom_0 = "0.20" if is_dark else "0.14"
    bloom_1 = "0.065" if is_dark else "0.045"
    glint_op = "0.55" if is_dark else "0.65"
    return f'''    <filter id="{uid}-sh" x="-18%" y="-18%" width="136%" height="146%">
      <feGaussianBlur in="SourceAlpha" stdDeviation="1.6" result="b1"/>
      <feOffset dx="0" dy="1.8" in="b1" result="o1"/>
      <feFlood flood-color="{t["sh_contact"]}" flood-opacity="{t["sh_contact_op"]}" result="c1"/>
      <feComposite in="c1" in2="o1" operator="in" result="s1"/>
      <feGaussianBlur in="SourceAlpha" stdDeviation="9.5" result="b2"/>
      <feOffset dx="0" dy="8.5" in="b2" result="o2"/>
      <feFlood flood-color="{t["sh_amb"]}" flood-opacity="{t["sh_amb_op"]}" result="c2"/>
      <feComposite in="c2" in2="o2" operator="in" result="s2"/>
      <feMerge><feMergeNode in="s2"/><feMergeNode in="s1"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <linearGradient id="{uid}-surf" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t["surf_top"]}"/>
      <stop offset="52%" stop-color="{t["surf_mid"]}"/>
      <stop offset="100%" stop-color="{t["surf_bot"]}"/>
    </linearGradient>
    <radialGradient id="{uid}-bloom" cx="86%" cy="14%" r="64%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="{bloom_0}"/>
      <stop offset="46%" stop-color="{accent}" stop-opacity="{bloom_1}"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="{uid}-rim" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t["rim_top"]}"/>
      <stop offset="36%" stop-color="{t["rim_mid"]}"/>
      <stop offset="100%" stop-color="{t["rim_bot"]}"/>
    </linearGradient>
    <linearGradient id="{uid}-lip" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t["lip_color"]}" stop-opacity="{t["lip_op0"]}"/>
      <stop offset="26%" stop-color="{t["lip_color"]}" stop-opacity="{t["lip_op1"]}"/>
      <stop offset="60%" stop-color="{t["lip_color"]}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="{uid}-glint" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{accent}" stop-opacity="{glint_op}"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="{uid}-rule" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.82"/>
      <stop offset="72%" stop-color="{accent}" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </linearGradient>
    <pattern id="{uid}-dots" width="14" height="14" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="0.6" fill="{t["dot_color"]}" opacity="{t["dot_op"]}"/>
    </pattern>
    <radialGradient id="{uid}-dotgrad" cx="84%" cy="16%" r="62%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="1"/>
      <stop offset="70%" stop-color="#FFFFFF" stop-opacity="0.35"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
    </radialGradient>
    <mask id="{uid}-dotmask"><rect x="12" y="8" width="336" height="188" fill="url(#{uid}-dotgrad)"/></mask>
    <clipPath id="{uid}-clip"><rect x="12" y="8" width="336" height="188" rx="18"/></clipPath>'''


def stats_card_shell(uid: str) -> str:
    return f'''  <rect x="12" y="8" width="336" height="188" rx="18" fill="url(#{uid}-surf)" filter="url(#{uid}-sh)"/>
  <g clip-path="url(#{uid}-clip)">
    <rect x="12" y="8" width="336" height="188" fill="url(#{uid}-bloom)"/>
    <rect x="12" y="8" width="336" height="188" fill="url(#{uid}-dots)" mask="url(#{uid}-dotmask)"/>
  </g>
  <rect x="12" y="8" width="336" height="188" rx="18" fill="none" stroke="url(#{uid}-rim)" stroke-width="1.1"/>
  <rect x="13" y="9" width="334" height="186" rx="17" fill="none" stroke="url(#{uid}-lip)" stroke-width="1"/>
  <line x1="118" y1="8.7" x2="242" y2="8.7" stroke="url(#{uid}-glint)" stroke-width="1.2" stroke-linecap="round"/>'''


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

    is_dark = theme_key == "dark"
    cells = [
        (34, 80, str(m["original_count"]), "原创仓库", f"共 {m['public_count']} 个公开", t["cyan"]),
        (196, 80, str(m["total_stars"]), "Stars 收藏", f"{m['total_forks']} Fork · {m['followers']} 关注", t["blush"]),
        (34, 148, k3_val, k3_lbl, k3_sub, t["mint"]),
        (196, 148, k4_val, k4_lbl, k4_sub, t["peri"]),
    ]
    cells_xml = []
    for x, y, val, lbl, sub, dot in cells:
        cells_xml.append(
            f'  <text x="{x}" y="{y}" class="num">{escape(val)}</text>\n'
            f'  <circle cx="{x + 3.0}" cy="{y + 13.5}" r="2.5" fill="{dot}"/>\n'
            f'  <text x="{x + 9.5}" y="{y + 17.5}" class="lbl">{escape(lbl)}</text>\n'
            f'  <text x="{x}" y="{y + 32}" class="sub">{escape(sub)}</text>'
        )

    ff = font_face_css("stats_ov_hd", "stats_num", "stats_mono", "stats_ov_cn")
    defs_mat = stats_card_defs("ov", t, t["cyan"], is_dark)
    shell_mat = stats_card_shell("ov")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="360" height="214" viewBox="0 0 360 214" role="img" aria-label="工程概览">
  <defs>
{defs_mat}
  </defs>
  <style>
{ff}
    .hd {{ font-family: "AtQuick", "Quicksand", -apple-system, BlinkMacSystemFont, sans-serif; font-size: 10.8px; font-weight: 700; letter-spacing: 2px; fill: {t["cyan"]}; }}
    .meta {{ font-family: "AtMono", "JetBrains Mono", Consolas, monospace; font-size: 9.6px; font-weight: 500; fill: {t["muted"]}; }}
    .num {{ font-family: "AtOutfit", "Outfit", -apple-system, BlinkMacSystemFont, sans-serif; font-size: 21.5px; font-weight: 700; letter-spacing: -0.3px; fill: {t["numeral"]}; }}
    .lbl {{ font-family: "AtMarker", "AtQuick", "PingFang SC", sans-serif; font-size: 11.4px; font-weight: 400; fill: {t["title"]}; }}
    .sub {{ font-family: "AtMarker", "AtQuick", "PingFang SC", sans-serif; font-size: 10.2px; font-weight: 400; fill: {t["muted"]}; }}
  </style>

{shell_mat}
  <path d="M23,20 V25 M20.5,22.5 H25.5" stroke="{t["cyan"]}" stroke-width="0.85" opacity="0.34"/>
  <text x="36" y="36" class="hd">OVERVIEW</text>
  <text x="328" y="36" class="meta" text-anchor="end">{escape(m["updated_date"])}</text>
  <line x1="30" y1="44" x2="328" y2="44" stroke="url(#ov-rule)" stroke-width="1.1"/>
  <g transform="translate(30, 44)" fill="{t["cyan"]}">
    <path d="M0,-3.6 C0.4,-1.2 1.2,-0.4 3.6,0 C1.2,0.4 0.4,1.2 0,3.6 C-0.4,1.2 -1.2,0.4 -3.6,0 C-1.2,-0.4 -0.4,-1.2 0,-3.6 Z"/>
  </g>

  <!-- Precision crosshair telemetry grid -->
  <line x1="180" y1="56" x2="180" y2="184" stroke="{t["divider"]}" stroke-width="1"/>
  <line x1="32" y1="121" x2="328" y2="121" stroke="{t["divider"]}" stroke-width="1"/>
  <g transform="translate(180, 121)" fill="{t["cyan"]}" opacity="0.72">
    <path d="M0,-3.4 C0.35,-1.1 1.1,-0.35 3.4,0 C1.1,0.35 0.35,1.1 0,3.4 C-0.35,1.1 -1.1,0.35 -3.4,0 C-1.1,-0.35 -0.35,-1.1 0,-3.4 Z"/>
  </g>
{chr(10).join(cells_xml)}
</svg>
'''


def render_stack_svg(m: dict[str, Any], theme_key: str) -> str:
    t = THEMES[theme_key]
    is_dark = theme_key == "dark"
    langs = m["languages"]
    bar_x, bar_y, bar_w, bar_h = 32.0, 58.0, 296.0, 8.5
    gap = 1.8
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
            f'    <rect x="{cx:.2f}" y="{bar_y:.1f}" width="{sw:.2f}" height="{bar_h:.1f}" rx="3.4" fill="{col}"/>'
        )
        cx += sw + gap

    rows = []
    for idx, item in enumerate(langs[:MAX_DISPLAY_LANGS]):
        y = 88 + idx * 17.6
        col = t["lang_colors"].get(item["name"], t["lang_colors"]["Other"])
        meta = (
            item.get("label") or "Misc"
            if item["name"] == "Other"
            else (f"{item['repos']} repo" if item["repos"] == 1 else f"{item['repos']} repos")
        )
        rows.append(
            f'  <circle cx="36" cy="{y - 3.6:.1f}" r="3.2" fill="{col}"/>\n'
            f'  <text x="47" y="{y:.1f}" class="lname">{escape(item["name"])}</text>\n'
            f'  <text x="272" y="{y:.1f}" class="lmeta" text-anchor="end">{escape(meta)}</text>\n'
            f'  <text x="328" y="{y:.1f}" class="lpct" text-anchor="end">{item["pct"]:.1f}%</text>'
        )

    ff = font_face_css("stats_st_en", "stats_mono", "stats_st_cn")
    defs_mat = stats_card_defs("st", t, t["mint"], is_dark)
    shell_mat = stats_card_shell("st")
    gloss_op = "0.18" if is_dark else "0.34"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="360" height="214" viewBox="0 0 360 214" role="img" aria-label="原创代码构成">
  <defs>
{defs_mat}
    <clipPath id="st-tube"><rect x="{bar_x:.1f}" y="{bar_y:.1f}" width="{bar_w:.1f}" height="{bar_h:.1f}" rx="4.2"/></clipPath>
    <linearGradient id="st-gloss" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="{gloss_op}"/>
      <stop offset="55%" stop-color="#FFFFFF" stop-opacity="0.04"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <style>
{ff}
    .hd {{ font-family: "AtQuick", "Quicksand", -apple-system, BlinkMacSystemFont, sans-serif; font-size: 10.8px; font-weight: 700; letter-spacing: 2px; fill: {t["cyan"]}; }}
    .meta {{ font-family: "AtMarker", "PingFang SC", sans-serif; font-size: 10.4px; font-weight: 400; fill: {t["muted"]}; }}
    .lname {{ font-family: "AtQuick", "Quicksand", sans-serif; font-size: 11.5px; font-weight: 700; fill: {t["body"]}; }}
    .lmeta {{ font-family: "AtQuick", "Quicksand", sans-serif; font-size: 10.2px; font-weight: 700; fill: {t["muted"]}; }}
    .lpct {{ font-family: "AtMono", "JetBrains Mono", Consolas, monospace; font-size: 10.8px; font-weight: 500; fill: {t["title"]}; }}
  </style>

{shell_mat}
  <path d="M23,20 V25 M20.5,22.5 H25.5" stroke="{t["mint"]}" stroke-width="0.85" opacity="0.34"/>
  <text x="36" y="36" class="hd">CODE STACK</text>
  <text x="328" y="36" class="meta" text-anchor="end">{m["original_count"]} 个原创项目加权</text>
  <line x1="30" y1="44" x2="328" y2="44" stroke="url(#st-rule)" stroke-width="1.1"/>
  <g transform="translate(30, 44)" fill="{t["mint"]}">
    <path d="M0,-3.6 C0.4,-1.2 1.2,-0.4 3.6,0 C1.2,0.4 0.4,1.2 0,3.6 C-0.4,1.2 -1.2,0.4 -3.6,0 C-1.2,-0.4 -0.4,-1.2 0,-3.6 Z"/>
  </g>

  <!-- Recessed glass-tube stacked language gauge -->
  <rect x="{bar_x - 1.5:.1f}" y="{bar_y - 1.5:.1f}" width="{bar_w + 3.0:.1f}" height="{bar_h + 3.0:.1f}" rx="5.5" fill="{t["tube_bg"]}" stroke="{t["tube_rim"]}" stroke-width="0.85"/>
  <g clip-path="url(#st-tube)">
{chr(10).join(segs)}
    <rect x="{bar_x:.1f}" y="{bar_y:.1f}" width="{bar_w:.1f}" height="{bar_h * 0.55:.1f}" fill="url(#st-gloss)"/>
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
