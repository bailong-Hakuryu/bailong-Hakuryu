#!/usr/bin/env python3
"""Fetch minimal SIL-OFL subsetted WOFF2 fonts from Google Fonts into scripts/font_subsets.json.

Each entry is subsetted to the exact characters used by its target SVG(s), keeping embedded
data URIs compact (~1-16 KB per SVG) and allowing build_visuals.py & generate_stats.py to run
100% offline (including inside GitHub Actions) with identical bespoke typography across all OSes.
"""

from __future__ import annotations

import base64
import json
from pathlib import Path
import re
import urllib.parse
import urllib.request

UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
)

OUT_PATH = Path("scripts/font_subsets.json")

# Exact character sets per logical SVG group (deduped & sorted when fetching)
FONT_SPECS: dict[str, dict[str, str]] = {
    # Masthead: PROFILE watermark + Bailong · Hakuryu + 白龙 + hero tagline
    "masthead_wm": {
        "family": "Outfit:wght@800",
        "css_name": "AtWm",
        "weight": "800",
        "text": "PROFILE",
    },
    "masthead_en": {
        "family": "Quicksand:wght@700",
        "css_name": "AtQuick",
        "weight": "700",
        "text": "BailongHakuryuAgent ",
    },
    "masthead_cn_display": {
        "family": "ZCOOL KuaiLe",
        "css_name": "AtKuaiLe",
        "weight": "400",
        "text": "白龙",
    },
    "masthead_cn_tag": {
        "family": "ZCOOL XiaoWei",
        "css_name": "AtXiaoWei",
        "weight": "400",
        "text": "让记得走过的路，也让工具安静地解决问题。",
    },
    # Whisper typewriter: JetBrains Mono ASCII + ZCOOL XiaoWei CJK
    "whisper_mono": {
        "family": "JetBrains Mono:wght@500",
        "css_name": "AtMono",
        "weight": "500",
        "text": (
            "Building memory for agents"
            "Quiet tools for Windows"
            "Coding until Nachoneko says I'm doing well."
            "Powered by code, curiosity, and cat energy."
            "Context first · Evidence driven · Reversible"
            "sudo make me a better developer"
            "Writing code while waiting for headpats."
            "Compiling experience into lasting memory..."
            "Probably polishing a tool at 3 AM."
            "It works on my machine. Probably."
            "One more clean commit won't hurt."
        ),
    },
    "whisper_cn": {
        "family": "ZCOOL XiaoWei",
        "css_name": "AtXiaoWei",
        "weight": "400",
        "text": "代码、记忆，还有一点猫",
    },
    # SNS buttons
    "sns_en": {
        "family": "Quicksand:wght@700",
        "css_name": "AtQuick",
        "weight": "700",
        "text": "BlogXMail",
    },
    # Section rules
    "sec_en": {
        "family": "Quicksand:wght@700",
        "css_name": "AtQuick",
        "weight": "700",
        "text": "WORKSFOOTPRINT",
    },
    "sec_cn": {
        "family": "ZCOOL XiaoWei",
        "css_name": "AtXiaoWei",
        "weight": "400",
        "text": "正在做的事足迹与统计",
    },
    # Profile dossier (STATUS & LIKES + monograph micro-header & motto)
    "dossier_en": {
        "family": "Quicksand:wght@700",
        "css_name": "AtQuick",
        "weight": "700",
        "text": "STATUSLIKESROLEFOCUSSTACKAgent&WindowsMemoryRAGEvalPythonTSC++PowerShellWin32ToolsNachonekoNO.01DOSSIER· ",
    },
    "dossier_cn": {
        "family": "LXGW Marker Gothic",
        "css_name": "AtMarker",
        "weight": "400",
        "text": "开发者",
    },
    # Profile Nacho card (ABOUT ME · DAY / 03:00 + frosted bio + autograph)
    "nacho_en": {
        "family": "Quicksand:wght@700",
        "css_name": "AtQuick",
        "weight": "700",
        "text": "ABOUTMEDAY03:0· ",
    },
    "nacho_cn": {
        "family": "ZCOOL XiaoWei",
        "css_name": "AtXiaoWei",
        "weight": "400",
        "text": (
            "你好，我是白龙"
            "比起堆叠功能，更在意系统能否真正复用过去的经验，"
            "也偏爱原生、克制、随时可撤销的工具与清亮猫系世界。"
        ),
    },
    "nacho_mono": {
        "family": "JetBrains Mono:wght@500",
        "css_name": "AtMono",
        "weight": "500",
        "text": "NO. 01 · DOSSIER Context first · Evidence driven · Reversible",
    },
    "nacho_sign": {
        "family": "Caveat:wght@600",
        "css_name": "AtCaveat",
        "weight": "600",
        "text": "Insp. Nachoneko",
    },
    # Work cards — per-card lean subsets (shared Latin titles/pills/mono + per-card CJK)
    "works_title": {
        "family": "Outfit:wght@700",
        "css_name": "AtOutfit",
        "weight": "700",
        "text": "E.R.I.IUpdateLockDeepSeekHarnessKipfelWardrobe ",
    },
    "works_pill": {
        "family": "Quicksand:wght@700",
        "css_name": "AtQuick",
        "weight": "700",
        "text": "PythonC++TypeScriptAgentMemoryWindowsNativeACLL4D2Kipfel3D·& ",
    },
    "works_mono": {
        "family": "JetBrains Mono:wght@500",
        "css_name": "AtMono",
        "weight": "500",
        "text": (
            "01 / MEMORY 02 / WIN32 03 / HARNESS 04 / DESKTOP "
            "Agent Memory · RAG · Zero-Dependency Win32 API · NTFS ACL · PowerShell"
        ),
    },
    "work_erii_cn": {
        "family": "LXGW Marker Gothic",
        "css_name": "AtMarker",
        "weight": "400",
        "text": "双轨长期记忆引擎·AgentMemory覆盖经验回想与印象整合，让LLM在后续任务中直接复用过去经验。 ",
    },
    "work_updatelock_cn": {
        "family": "LXGW Marker Gothic",
        "css_name": "AtMarker",
        "weight": "400",
        "text": "Windows更新守卫·NativeACL基于原生Win32API与NTFS的更新守卫，安静暂停或恢复微信等软件自动更新，清晰可逆。",
    },
    "work_dsh_cn": {
        "family": "LXGW Marker Gothic",
        "css_name": "AtMarker",
        "weight": "400",
        "text": "工程编排&安全门禁双插件面向AI研发流程的控制面双插件：支持/mission任务编排发布门禁，以及/security策略评估裁决。",
    },
    "work_kipfel_cn": {
        "family": "LXGW Marker Gothic",
        "css_name": "AtMarker",
        "weight": "400",
        "text": "L4D2创意工坊装扮管理工具Kipfel模组桌面端装扮管理工具，支持实时3D预览、配饰开关、染色、夜光与一键恢复。",
    },
    # Signoff balloon
    "signoff_sub": {
        "family": "ZCOOL XiaoWei",
        "css_name": "AtXiaoWei",
        "weight": "400",
        "text": "谢谢你路过这间小小的代码房间♡ ",
    },
    "signoff_main": {
        "family": "ZCOOL KuaiLe",
        "css_name": "AtKuaiLe",
        "weight": "400",
        "text": "またね，下一段记忆见",
    },
    # ZCOOL KuaiLe ships no kana, so またね falls through to this marker-style Japanese face
    "signoff_kana": {
        "family": "Yusei Magic",
        "css_name": "AtYusei",
        "weight": "400",
        "text": "またね",
    },
    # Stats cards (generate_stats.py — runs offline in GitHub Actions!)
    "stats_ov_hd": {
        "family": "Quicksand:wght@700",
        "css_name": "AtQuick",
        "weight": "700",
        "text": "OVERVIEWStarsForkGitHubPR ",
    },
    "stats_num": {
        "family": "Outfit:wght@700",
        "css_name": "AtOutfit",
        "weight": "700",
        "text": "0123456789.,KMGB+ ",
    },
    "stats_mono": {
        "family": "JetBrains Mono:wght@500",
        "css_name": "AtMono",
        "weight": "500",
        "text": "0123456789-:.%CST/ ",
    },
    "stats_ov_cn": {
        "family": "LXGW Marker Gothic",
        "css_name": "AtMarker",
        "weight": "400",
        "text": (
            "原创仓库共个公开收藏·关注近一年贡献次提交代码量不含报告与"
            "始于持续记录迭代0123456789, "
        ),
    },
    "stats_st_en": {
        "family": "Quicksand:wght@700",
        "css_name": "AtQuick",
        "weight": "700",
        "text": "CODESTACKABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+#.-/ ",
    },
    "stats_st_cn": {
        "family": "LXGW Marker Gothic",
        "css_name": "AtMarker",
        "weight": "400",
        "text": "个原创项目加权0123456789 ",
    },
}


def fetch_subset(family: str, text: str) -> bytes:
    uniq = "".join(sorted(set(text)))
    q = urllib.parse.urlencode({"family": family, "text": uniq})
    url = f"https://fonts.googleapis.com/css2?{q}"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=25) as resp:
        css = resp.read().decode("utf-8")
    urls = re.findall(r"url\((https://[^)]+)\)", css)
    if not urls:
        raise RuntimeError(f"No WOFF2 URL found for {family}")
    req2 = urllib.request.Request(urls[0], headers={"User-Agent": UA})
    with urllib.request.urlopen(req2, timeout=25) as resp2:
        return resp2.read()


def main() -> None:
    import sys

    force = "--force" in sys.argv
    only_keys = {a for a in sys.argv[1:] if not a.startswith("-")}
    out: dict[str, dict[str, str]] = (
        json.loads(OUT_PATH.read_text(encoding="utf-8"))
        if OUT_PATH.exists() and not force
        else {}
    )
    total_raw = 0
    for key, spec in FONT_SPECS.items():
        should_fetch = force or (key not in out) or (key in only_keys)
        if not should_fetch:
            raw_len = len(base64.b64decode(out[key]["woff2_b64"]))
            total_raw += raw_len
            continue
        raw = fetch_subset(spec["family"], spec["text"])
        total_raw += len(raw)
        out[key] = {
            "family": spec["family"],
            "css_name": spec["css_name"],
            "weight": spec["weight"],
            "woff2_b64": base64.b64encode(raw).decode("ascii"),
        }
        print(f"OK  {key:20s} ({spec['family']:24s}) -> {len(raw):6d} bytes")

    OUT_PATH.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Saved {OUT_PATH} ({len(out)} subsets, {total_raw} raw bytes, {OUT_PATH.stat().st_size} file bytes)")


if __name__ == "__main__":
    main()
