#!/usr/bin/env python3
"""Generate theme-aware (dark/light) SVG cards for xxh11432's GitHub profile.

Uses only the Python standard library so GitHub Actions requires zero pip installs.
Reads GITHUB_TOKEN from the environment (provided automatically in Actions).
"""

from __future__ import annotations

import datetime as dt
import html
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

USERNAME = os.environ.get("PROFILE_USERNAME", "xxh11432")
OUT_DIR = Path(os.environ.get("PROFILE_ASSETS_DIR", "assets"))
TOKEN = os.environ.get("GITHUB_TOKEN", "").strip()

THEMES = {
    "dark": {
        "bg": "#0b0f17",
        "bg_alt": "#111827",
        "bg_soft": "#151d2e",
        "border": "#222c3f",
        "grid": "#172033",
        "text": "#e6edf3",
        "muted": "#8b949e",
        "dim": "#6e7681",
        "accent": "#60a5fa",
        "accent_soft": "#172554",
        "emerald": "#34d399",
        "emerald_soft": "#064e3b",
        "amber": "#f59e0b",
        "pill_bg": "#131b2b",
        "bar_bg": "#1c2536",
        "heat": ["#161f2e", "#0c4a6e", "#0284c7", "#38bdf8", "#7dd3fc"],
    },
    "light": {
        "bg": "#f8fafc",
        "bg_alt": "#ffffff",
        "bg_soft": "#f1f5f9",
        "border": "#d8e0eb",
        "grid": "#e8eef5",
        "text": "#0f172a",
        "muted": "#475569",
        "dim": "#64748b",
        "accent": "#2563eb",
        "accent_soft": "#dbeafe",
        "emerald": "#059669",
        "emerald_soft": "#d1fae5",
        "amber": "#d97706",
        "pill_bg": "#eef2f7",
        "bar_bg": "#e2e8f0",
        "heat": ["#e8eef5", "#bae6fd", "#38bdf8", "#0284c7", "#0369a1"],
    },
}

LANG_COLORS = {
    "Java": "#f59e0b",
    "Python": "#3b82f6",
    "TypeScript": "#38bdf8",
    "HTML": "#f97316",
    "JavaScript": "#eab308",
    "CSS": "#a855f7",
    "Shell": "#10b981",
    "PowerShell": "#6366f1",
    "Dockerfile": "#0ea5e9",
}

FONT_SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Microsoft YaHei', Helvetica, Arial, sans-serif"
FONT_MONO = "'JetBrains Mono', 'Cascadia Code', 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def gh_graphql(query: str, variables: dict) -> dict:
    payload = json.dumps({"query": query, "variables": variables}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        method="POST",
        headers={
            "Authorization": f"Bearer {TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": f"{USERNAME}-profile-stats",
            "Accept": "application/vnd.github+json",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if data.get("errors"):
        raise RuntimeError(f"GraphQL errors: {data['errors']}")
    return data["data"]


def fetch_profile_data() -> dict:
    query = """
    query($login: String!) {
      user(login: $login) {
        login
        name
        location
        company
        followers { totalCount }
        following { totalCount }
        repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
          totalCount
          nodes {
            name
            stargazerCount
            forkCount
            languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
              edges {
                size
                node { name color }
              }
            }
          }
        }
        contributionsCollection {
          totalCommitContributions
          totalPullRequestContributions
          totalIssueContributions
          totalRepositoryContributions
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
              }
            }
          }
        }
      }
    }
    """
    data = gh_graphql(query, {"login": USERNAME})
    user = data["user"]
    repos = user["repositories"]["nodes"]

    total_stars = sum(r["stargazerCount"] for r in repos)
    total_forks = sum(r["forkCount"] for r in repos)
    public_repos = user["repositories"]["totalCount"]

    # Exclude the profile README repo itself from language bytes so stats stay authentic.
    lang_bytes: dict[str, int] = {}
    for repo in repos:
        if repo["name"].lower() == USERNAME.lower():
            continue
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            size = int(edge["size"])
            lang_bytes[name] = lang_bytes.get(name, 0) + size

    cc = user["contributionsCollection"]
    cal = cc["contributionCalendar"]
    all_days = []
    for w in cal["weeks"]:
        for d in w["contributionDays"]:
            all_days.append((d["date"], int(d["contributionCount"])))
    all_days.sort(key=lambda x: x[0])

    active_days = sum(1 for _, c in all_days if c > 0)
    longest = 0
    run = 0
    for _, c in all_days:
        if c > 0:
            run += 1
            longest = max(longest, run)
        else:
            run = 0

    current = 0
    idx = len(all_days) - 1
    if idx >= 0 and all_days[idx][1] == 0:
        idx -= 1
    while idx >= 0 and all_days[idx][1] > 0:
        current += 1
        idx -= 1

    updated = dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).strftime("%Y-%m-%d")

    return {
        "login": user["login"],
        "name": user.get("name") or user["login"],
        "location": user.get("location") or "重庆",
        "company": user.get("company") or "Chongqing University",
        "followers": user["followers"]["totalCount"],
        "following": user["following"]["totalCount"],
        "public_repos": public_repos,
        "total_stars": total_stars,
        "total_forks": total_forks,
        "total_contributions": cal["totalContributions"],
        "commits": cc["totalCommitContributions"],
        "prs": cc["totalPullRequestContributions"],
        "issues": cc["totalIssueContributions"],
        "active_days": active_days,
        "longest_streak": longest,
        "current_streak": current,
        "lang_bytes": lang_bytes,
        "recent_days": all_days[-112:],  # 16 weeks for compact spark heatmap
        "updated": updated,
    }


def render_hero(theme_name: str, data: dict) -> str:
    t = THEMES[theme_name]
    w, h = 920, 210
    pattern_id = f"grid-{theme_name}"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="xxh11432 profile banner">
  <defs>
    <pattern id="{pattern_id}" width="32" height="32" patternUnits="userSpaceOnUse">
      <path d="M 32 0 L 0 0 0 32" fill="none" stroke="{t['grid']}" stroke-width="1"/>
    </pattern>
  </defs>
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="14" fill="{t['bg']}" stroke="{t['border']}"/>
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="13" fill="url(#{pattern_id})" opacity="0.9"/>

  <!-- Subtle corner registration marks -->
  <path d="M22 34 V22 H34 M{w-34} 22 H{w-22} V34 M22 {h-34} V{h-22} H34 M{w-34} {h-22} H{w-22} V{h-34}" fill="none" stroke="{t['accent']}" stroke-width="1.5" opacity="0.55"/>

  <!-- Top bar -->
  <circle cx="48" cy="44" r="4" fill="{t['emerald']}"/>
  <text x="60" y="48" font-family="{FONT_MONO}" font-size="11.5" fill="{t['muted']}" letter-spacing="1.2">00 / PROFILE LEDGER · {esc(data['company']).upper()}</text>
  <rect x="{w-214}" y="31" width="174" height="24" rx="12" fill="{t['emerald_soft']}" stroke="{t['emerald']}" stroke-opacity="0.35"/>
  <circle cx="{w-198}" cy="43" r="3.5" fill="{t['emerald']}"/>
  <text x="{w-187}" y="47" font-family="{FONT_MONO}" font-size="10.5" font-weight="600" fill="{t['emerald']}">LIVE · gitstars.cn</text>

  <!-- Main identity -->
  <text x="44" y="102" font-family="{FONT_SANS}" font-size="34" font-weight="800" fill="{t['text']}" letter-spacing="-0.6">{esc(data['name'])} <tspan font-family="{FONT_MONO}" font-size="22" font-weight="500" fill="{t['accent']}">@{esc(data['login'])}</tspan></text>
  <text x="44" y="134" font-family="{FONT_SANS}" font-size="14.5" fill="{t['muted']}">Java 后端 · AI Agent / RAG · 全栈工程 · Android 原生客户端</text>

  <!-- Terminal command line -->
  <rect x="44" y="152" width="520" height="32" rx="8" fill="{t['bg_alt']}" stroke="{t['border']}"/>
  <text x="58" y="172" font-family="{FONT_MONO}" font-size="12" fill="{t['accent']}">$</text>
  <text x="72" y="172" font-family="{FONT_MONO}" font-size="12" fill="{t['text']}">focus --core "Spring Boot · FastAPI/LangGraph · Qdrant · Next.js"</text>

  <!-- Right side quick metrics -->
  <rect x="614" y="76" width="266" height="108" rx="10" fill="{t['bg_alt']}" stroke="{t['border']}"/>
  <text x="632" y="99" font-family="{FONT_MONO}" font-size="10.5" fill="{t['dim']}" letter-spacing="1">SYSTEM SNAPSHOT · {esc(data['updated'])}</text>
  <line x1="632" y1="108" x2="862" y2="108" stroke="{t['border']}"/>
  <text x="632" y="132" font-family="{FONT_MONO}" font-size="11.5" fill="{t['muted']}">location</text>
  <text x="862" y="132" text-anchor="end" font-family="{FONT_SANS}" font-size="12" font-weight="600" fill="{t['text']}">{esc(data['location'])}, CN</text>
  <text x="632" y="153" font-family="{FONT_MONO}" font-size="11.5" fill="{t['muted']}">repos / ★</text>
  <text x="862" y="153" text-anchor="end" font-family="{FONT_MONO}" font-size="12" font-weight="600" fill="{t['amber']}">{data['public_repos']} / {data['total_stars']}</text>
  <text x="632" y="174" font-family="{FONT_MONO}" font-size="11.5" fill="{t['muted']}">site</text>
  <text x="862" y="174" text-anchor="end" font-family="{FONT_MONO}" font-size="11.5" font-weight="600" fill="{t['accent']}">xxh11432.github.io</text>
</svg>
"""


def render_stats(theme_name: str, data: dict) -> str:
    t = THEMES[theme_name]
    w, h = 452, 232

    kpis = [
        ("CONTRIBUTIONS", str(data["total_contributions"]), t["accent"], 14),
        ("COMMITS", str(data["commits"]), t["text"], 14),
        ("STARS", str(data["total_stars"]), t["amber"], 14),
        ("PUBLIC REPOS", str(data["public_repos"]), t["emerald"], 14),
        ("ACTIVE DAYS", f"{data['active_days']}d", t["text"], 14),
        ("STREAK", f"{data['current_streak']}d / max {data['longest_streak']}d", t["accent"], 12.5),
    ]

    cells = []
    for i, (label, value, color, fsize) in enumerate(kpis):
        col = i % 3
        row = i // 3
        x = 22 + col * 138
        y = 54 + row * 52
        cells.append(
            f'<rect x="{x}" y="{y}" width="130" height="44" rx="8" fill="{t["bg_alt"]}" stroke="{t["border"]}"/>'
            f'<text x="{x+11}" y="{y+16}" font-family="{FONT_MONO}" font-size="9" fill="{t["dim"]}" letter-spacing="0.6">{esc(label)}</text>'
            f'<text x="{x+11}" y="{y+34}" font-family="{FONT_MONO}" font-size="{fsize}" font-weight="700" fill="{color}">{esc(value)}</text>'
        )

    # Compact 16-week activity pulse (evenly covers ALL days up to the latest date)
    days = data["recent_days"]
    heat_rects = []
    if days:
        start_x = 22
        slice_days = days[-112:]
        n_days = len(slice_days)
        buckets = 32
        grouped = []
        for b in range(buckets):
            lo = round(b * n_days / buckets)
            hi = max(lo + 1, round((b + 1) * n_days / buckets))
            grouped.append(sum(c for _, c in slice_days[lo:hi]))
        gmax = max(grouped) or 1
        bar_w = 9.5
        bar_gap = 3.25
        base_y = 212
        max_bh = 28
        for i, val in enumerate(grouped):
            bx = start_x + i * (bar_w + bar_gap)
            bh = 3 if val == 0 else max(5, round((val / gmax) * max_bh))
            if val == 0:
                fill = t["heat"][0]
            elif val / gmax < 0.25:
                fill = t["heat"][1]
            elif val / gmax < 0.5:
                fill = t["heat"][2]
            elif val / gmax < 0.8:
                fill = t["heat"][3]
            else:
                fill = t["heat"][4]
            heat_rects.append(
                f'<rect x="{bx:.1f}" y="{base_y-bh}" width="{bar_w}" height="{bh}" rx="2" fill="{fill}"/>'
            )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="GitHub statistics for xxh11432">
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="12" fill="{t['bg']}" stroke="{t['border']}"/>
  <text x="22" y="30" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="{t['text']}" letter-spacing="0.8">GITHUB TELEMETRY</text>
  <text x="{w-22}" y="30" text-anchor="end" font-family="{FONT_MONO}" font-size="10" fill="{t['dim']}">PRs: {data['prs']} · Followers: {data['followers']}</text>
  <line x1="22" y1="42" x2="{w-22}" y2="42" stroke="{t['border']}"/>
  {''.join(cells)}
  <text x="22" y="175" font-family="{FONT_MONO}" font-size="9.5" fill="{t['dim']}" letter-spacing="0.6">ACTIVITY PULSE · UPDATED {esc(data['updated'])}</text>
  <text x="{w-22}" y="175" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" fill="{t['dim']}">RECENT 16W</text>
  {''.join(heat_rects)}
</svg>
"""


def render_langs(theme_name: str, data: dict) -> str:
    t = THEMES[theme_name]
    w, h = 452, 232
    items = sorted(data["lang_bytes"].items(), key=lambda x: x[1], reverse=True)
    total = sum(v for _, v in items) or 1

    top = items[:5]
    rest = sum(v for _, v in items[5:])
    if rest > 0:
        top.append(("Other", rest))

    bar_x, bar_y, bar_w, bar_h = 22, 62, w - 44, 14
    clip_id = f"lang-bar-{theme_name}"
    bar_segs = []
    cur_x = float(bar_x)
    for name, size in top:
        seg_w = (size / total) * bar_w
        color = LANG_COLORS.get(name, t["dim"])
        bar_segs.append(
            f'<rect x="{cur_x:.2f}" y="{bar_y}" width="{max(seg_w, 1.5):.2f}" height="{bar_h}" fill="{color}"/>'
        )
        cur_x += seg_w

    rows = []
    for idx, (name, size) in enumerate(top):
        pct = size * 100.0 / total
        kb = size / 1024.0
        size_label = f"{kb/1024.0:.2f} MB" if kb >= 1024 else f"{kb:.0f} KB"
        color = LANG_COLORS.get(name, t["dim"])
        ry = 104 + idx * 21
        rows.append(
            f'<circle cx="28" cy="{ry-4}" r="4.5" fill="{color}"/>'
            f'<text x="41" y="{ry}" font-family="{FONT_SANS}" font-size="12" font-weight="600" fill="{t["text"]}">{esc(name)}</text>'
            f'<text x="330" y="{ry}" text-anchor="end" font-family="{FONT_MONO}" font-size="10.5" fill="{t["dim"]}">{esc(size_label)}</text>'
            f'<text x="{w-22}" y="{ry}" text-anchor="end" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="{t["text"]}">{pct:.1f}%</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Top languages for xxh11432">
  <defs>
    <clipPath id="{clip_id}">
      <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="7"/>
    </clipPath>
  </defs>
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="12" fill="{t['bg']}" stroke="{t['border']}"/>
  <text x="22" y="30" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="{t['text']}" letter-spacing="0.8">LANGUAGE DISTRIBUTION</text>
  <text x="{w-22}" y="30" text-anchor="end" font-family="{FONT_MONO}" font-size="10" fill="{t['dim']}">EXCL. PROFILE REPO</text>
  <line x1="22" y1="42" x2="{w-22}" y2="42" stroke="{t['border']}"/>
  <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="7" fill="{t['bar_bg']}"/>
  <g clip-path="url(#{clip_id})">{''.join(bar_segs)}</g>
  {''.join(rows)}
</svg>
"""


def render_stack(theme_name: str) -> str:
    t = THEMES[theme_name]
    w, h = 920, 178
    groups = [
        ("01 / BACKEND", t["amber"], ["Java 17", "Spring Boot 3.5", "MyBatis-Plus", "Spring Security", "MySQL 8", "Redis 7"]),
        ("02 / AI & RAG", t["accent"], ["Python 3.12", "FastAPI", "LangGraph", "Qdrant", "bge-m3 / Rerank", "LLM-as-Judge"]),
        ("03 / CLIENT", t["emerald"], ["Next.js 16", "React 19", "TypeScript", "Tailwind CSS", "shadcn/ui", "Android / M3"]),
        ("04 / INFRA", t["muted"], ["Docker Compose", "Nginx", "Linux", "Git", "GitHub Actions", "X-Request-Id"]),
    ]

    blocks = []
    for gi, (title, color, pills) in enumerate(groups):
        gx = 20 + gi * 222
        gy = 48
        gw, gh = 214, 112
        blocks.append(
            f'<rect x="{gx}" y="{gy}" width="{gw}" height="{gh}" rx="10" fill="{t["bg_alt"]}" stroke="{t["border"]}"/>'
            f'<circle cx="{gx+15}" cy="{gy+19}" r="3.5" fill="{color}"/>'
            f'<text x="{gx+25}" y="{gy+23}" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{t["text"]}" letter-spacing="0.6">{esc(title)}</text>'
            f'<line x1="{gx+12}" y1="{gy+33}" x2="{gx+gw-12}" y2="{gy+33}" stroke="{t["border"]}"/>'
        )
        # 2 columns x 3 rows of clean monochrome pills
        for pi, label in enumerate(pills):
            pc = pi % 2
            pr = pi // 2
            px = gx + 9 + pc * 100
            py = gy + 43 + pr * 21
            blocks.append(
                f'<rect x="{px}" y="{py}" width="96" height="17" rx="4" fill="{t["pill_bg"]}" stroke="{t["border"]}" stroke-opacity="0.7"/>'
                f'<text x="{px+48}" y="{py+11.5}" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.4" fill="{t["muted"]}">{esc(label)}</text>'
            )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Tech stack matrix">
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="12" fill="{t['bg']}" stroke="{t['border']}"/>
  <text x="22" y="29" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="{t['text']}" letter-spacing="0.8">TECH STACK ARCHITECTURE</text>
  <text x="{w-22}" y="29" text-anchor="end" font-family="{FONT_MONO}" font-size="10" fill="{t['dim']}">SELF-HOSTED SVG · ZERO EXTERNAL DEPENDENCY</text>
  {''.join(blocks)}
</svg>
"""


def main() -> int:
    if not TOKEN:
        print("ERROR: GITHUB_TOKEN is required", file=sys.stderr)
        return 1
    try:
        data = fetch_profile_data()
    except (urllib.error.URLError, RuntimeError, KeyError) as exc:
        print(f"ERROR: failed to fetch GitHub profile data: {exc}", file=sys.stderr)
        return 1

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for theme_name in ("dark", "light"):
        (OUT_DIR / f"hero-{theme_name}.svg").write_text(render_hero(theme_name, data), encoding="utf-8")
        (OUT_DIR / f"stats-{theme_name}.svg").write_text(render_stats(theme_name, data), encoding="utf-8")
        (OUT_DIR / f"langs-{theme_name}.svg").write_text(render_langs(theme_name, data), encoding="utf-8")
        (OUT_DIR / f"stack-{theme_name}.svg").write_text(render_stack(theme_name), encoding="utf-8")

    # Save JSON snapshot for reuse / inspection
    (OUT_DIR / "profile-snapshot.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Generated 8 SVG cards + profile-snapshot.json in {OUT_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
