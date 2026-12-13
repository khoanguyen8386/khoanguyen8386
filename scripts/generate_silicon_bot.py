#!/usr/bin/env python3
"""
SILICON-BOT — Animated IC Circuit & Mecha-Robot GitHub Contribution Graph Generator
Generates a pure SVG (CSS + SMIL, zero JavaScript — 100% GitHub README compatible)
depicting a live FPGA/IC Silicon Die where a patrolling Mecha-Robot scans active
GitHub contribution cells along PCB traces.

Usage:
  # In GitHub Actions (uses official GitHub GraphQL API):
  GITHUB_TOKEN=... GITHUB_USERNAME=khoanguyen8386 python scripts/generate_silicon_bot.py

  # Local preview with sample contribution pattern:
  python scripts/generate_silicon_bot.py --preview
"""

import argparse
import datetime
import json
import math
import os
import random
import urllib.error
import urllib.request
from xml.sax.saxutils import escape

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
            contributionLevel
          }
        }
      }
    }
  }
}
"""

LEVEL_MAP = {
    "NONE": 0,
    "FIRST_QUARTILE": 1,
    "SECOND_QUARTILE": 2,
    "THIRD_QUARTILE": 3,
    "FOURTH_QUARTILE": 4,
}

# Silicon IC intensity palette (Dark PCB + Electric Cyan / Gold accents)
CELL_COLORS = {
    0: ("#0f192d", "#182844"),  # Dormant silicon pad (fill, stroke)
    1: ("#0d4a66", "#13688f"),  # Low logic pulse
    2: ("#0887a8", "#0ea5c9"),  # Active gate
    3: ("#06b6d4", "#22d3ee"),  # High logic
    4: ("#38e8ff", "#a5f3fc"),  # Overdrive peak
}

MONTH_NAMES = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN",
               "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]


def fetch_github_contributions(username: str, token: str):
    """Fetch real 52-week contribution calendar from GitHub GraphQL API."""
    payload = json.dumps({
        "query": GRAPHQL_QUERY,
        "variables": {"login": username},
    }).encode("utf-8")

    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "silicon-bot-contrib-generator",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=25) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    if "errors" in data:
        raise RuntimeError(f"GitHub GraphQL error: {data['errors']}")

    cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = []
    for w in cal["weeks"]:
        days = []
        for d in w["contributionDays"]:
            days.append({
                "date": d["date"],
                "count": int(d["contributionCount"]),
                "level": LEVEL_MAP.get(d["contributionLevel"], 0),
            })
        weeks.append(days)
    return int(cal["totalContributions"]), weeks


def build_preview_calendar():
    """Generate a realistic deterministic sample calendar for local SVG preview."""
    rng = random.Random(2026)
    today = datetime.date.today()
    start = today - datetime.timedelta(days=52 * 7 + today.weekday())
    weeks = []
    total = 0
    for wi in range(53):
        days = []
        for di in range(7):
            dt = start + datetime.timedelta(days=wi * 7 + di)
            if dt > today:
                continue
            # Create lively clusters reminiscent of active FPGA lab weeks
            wave = math.sin(wi * 0.45) + math.cos(di * 0.8)
            p = rng.random()
            if wi >= 45:
                cnt = rng.choice([2, 3, 5, 7, 9, 12]) if p > 0.2 else 0
            elif wave > 0.4 and p > 0.35:
                cnt = rng.choice([1, 2, 4, 6, 8])
            elif p > 0.72:
                cnt = rng.choice([1, 2, 3])
            else:
                cnt = 0
            lvl = 0 if cnt == 0 else (1 if cnt <= 2 else (2 if cnt <= 4 else (3 if cnt <= 7 else 4)))
            total += cnt
            days.append({"date": dt.isoformat(), "count": cnt, "level": lvl})
        if days:
            weeks.append(days)
    return total, weeks


def compute_stats(weeks):
    flat = [d for w in weeks for d in w]
    active_days = sum(1 for d in flat if d["count"] > 0)
    peak_day = max((d["count"] for d in flat), default=0)

    # Current streak (allow today == 0 if yesterday > 0)
    streak = 0
    idx = len(flat) - 1
    if idx >= 0 and flat[idx]["count"] == 0:
        idx -= 1
    while idx >= 0 and flat[idx]["count"] > 0:
        streak += 1
        idx -= 1

    # Longest streak
    best = 0
    cur = 0
    for d in flat:
        if d["count"] > 0:
            cur += 1
            if cur > best:
                best = cur
        else:
            cur = 0
    return active_days, peak_day, streak, best


def build_robot_patrol_path(weeks, grid_x, grid_y, step):
    """
    Build a smooth orthogonal PCB Manhattan patrol route for the Silicon-Bot.
    The robot enters from the left IC bus, visits the highest-activity cells across
    every ~4-week zone in Manhattan (horizontal/vertical PCB) hops, and returns
    cleanly along the lower silicon data bus.
    """
    waypoints = []
    # Pick representative active targets across columns so patrol covers the full die
    num_w = len(weeks)
    zone_size = max(3, num_w // 10)
    for start_w in range(0, num_w, zone_size):
        best_pt = None
        best_score = -1
        for wi in range(start_w, min(start_w + zone_size, num_w)):
            for di, d in enumerate(weeks[wi]):
                score = d["level"] * 10 + (1 if d["count"] > 0 else 0)
                if score > best_score:
                    best_score = score
                    cx = grid_x + wi * step + 5.5
                    cy = grid_y + di * step + 5.5
                    best_pt = (cx, cy)
        if best_pt:
            waypoints.append(best_pt)

    if not waypoints:
        waypoints = [(grid_x + 40, grid_y + 40), (grid_x + 680, grid_y + 40)]

    # Start on left bus -> orthogonal hops through targets -> right bus -> lower return rail -> close
    left_x = grid_x - 22
    right_x = grid_x + (num_w - 1) * step + 28
    bottom_bus_y = grid_y + 7 * step + 14

    pts = [(left_x, waypoints[0][1])]
    prev_x, prev_y = pts[0]
    for wx, wy in waypoints:
        # Orthogonal L-bend like real PCB routing
        mid_x = round((prev_x + wx) / 2.0, 1)
        pts.append((mid_x, prev_y))
        pts.append((mid_x, wy))
        pts.append((wx, wy))
        prev_x, prev_y = wx, wy

    pts.append((right_x, prev_y))
    pts.append((right_x, bottom_bus_y))
    pts.append((left_x, bottom_bus_y))
    pts.append((left_x, waypoints[0][1]))

    # Construct SVG path string + approximate length for dasharray
    cmds = [f"M {pts[0][0]:.1f} {pts[0][1]:.1f}"]
    total_len = 0.0
    for i in range(1, len(pts)):
        x0, y0 = pts[i - 1]
        x1, y1 = pts[i]
        total_len += math.hypot(x1 - x0, y1 - y0)
        cmds.append(f"L {x1:.1f} {y1:.1f}")
    return " ".join(cmds), total_len


def render_svg(username: str, total: int, weeks: list) -> str:
    W, H = 900, 268
    grid_x, grid_y = 78, 76
    cell_sz, gap = 11, 3
    step = cell_sz + gap  # 14 px -> 53 * 14 = 742 px (ends at x = 820)

    active_days, peak_day, streak, best_streak = compute_stats(weeks)
    robot_path, path_len = build_robot_patrol_path(weeks, grid_x, grid_y, step)

    uname_up = escape(username.upper())

    # Build top & bottom QFP IC metallic package pins
    pins_svg = []
    for i in range(28):
        px = 54 + i * 29
        # Top pin
        pins_svg.append(
            f'<rect x="{px}" y="3" width="10" height="12" rx="1.5" fill="url(#pinGrad)" opacity="0.9"/>'
        )
        # Bottom pin
        pins_svg.append(
            f'<rect x="{px}" y="{H - 15}" width="10" height="12" rx="1.5" fill="url(#pinGrad)" opacity="0.9"/>'
        )

    # Side bond pads (left & right IC edge pins)
    for j in range(6):
        py = 52 + j * 30
        pins_svg.append(f'<rect x="4" y="{py}" width="11" height="8" rx="1.5" fill="url(#pinGrad)" opacity="0.85"/>')
        pins_svg.append(f'<rect x="{W - 15}" y="{py}" width="11" height="8" rx="1.5" fill="url(#pinGrad)" opacity="0.85"/>')

    # Decorative PCB traces & vias around die frame
    pcb_traces = [
        # Top-left trace
        "M 28 36 L 48 36 L 56 44 L 56 68",
        # Bottom-left trace
        "M 28 214 L 52 214 L 62 204 L 62 184",
        # Top-right trace
        "M 872 36 L 852 36 L 844 44 L 844 74",
        # Bottom-right trace
        "M 872 214 L 848 214 L 838 204 L 838 184",
        # Top horizontal clock bus
        "M 60 52 L 840 52",
        # Bottom horizontal data bus
        "M 60 218 L 840 218",
    ]
    traces_svg = []
    for tp in pcb_traces:
        traces_svg.append(f'<path d="{tp}" fill="none" stroke="#163253" stroke-width="1.4" stroke-linecap="round"/>')

    # Gold PCB Vias
    vias = [(28, 36), (28, 214), (872, 36), (872, 214), (60, 52), (840, 52), (60, 218), (840, 218)]
    for vx, vy in vias:
        traces_svg.append(
            f'<circle cx="{vx}" cy="{vy}" r="3.2" fill="#0b1324" stroke="#f59e0b" stroke-width="1.3"/>'
        )

    # Month labels along top of silicon grid
    month_svg = []
    last_month = None
    for wi, w in enumerate(weeks):
        if not w:
            continue
        dt = datetime.date.fromisoformat(w[0]["date"])
        if dt.month != last_month and (wi == 0 or wi > 1):
            mx = grid_x + wi * step
            if mx < 815:
                month_svg.append(
                    f'<text x="{mx}" y="{grid_y - 8}" class="mono-xs" fill="#64748b">{MONTH_NAMES[dt.month - 1]}</text>'
                )
            last_month = dt.month

    # Day pin labels on left of silicon grid
    day_labels = [(1, "MON"), (3, "WED"), (5, "FRI")]
    for di, lbl in day_labels:
        dy = grid_y + di * step + 8.5
        month_svg.append(
            f'<text x="{grid_x - 32}" y="{dy}" class="mono-xs" fill="#475569">{lbl}</text>'
        )

    # Render 53x7 Contribution Silicon Cells
    cells_svg = []
    for wi, w in enumerate(weeks):
        for di, d in enumerate(w):
            cx = grid_x + wi * step
            cy = grid_y + di * step
            lvl = d["level"]
            fill, stroke = CELL_COLORS[lvl]
            cls = ""
            extra = ""
            if lvl == 4:
                delay = ((wi * 7 + di) % 12) * 0.25
                cls = ' class="peak-cell"'
                extra = f' style="animation-delay:{delay:.2f}s"'
            elif lvl == 3:
                delay = ((wi * 5 + di) % 10) * 0.35
                cls = ' class="hi-cell"'
                extra = f' style="animation-delay:{delay:.2f}s"'

            title_txt = f'{d["date"]}: {d["count"]} contribution{"s" if d["count"] != 1 else ""}'
            cells_svg.append(
                f'<rect x="{cx}" y="{cy}" width="{cell_sz}" height="{cell_sz}" rx="2.2" '
                f'fill="{fill}" stroke="{stroke}" stroke-width="0.75"{cls}{extra}>'
                f'<title>{title_txt}</title></rect>'
            )

    # Legend cells
    legend_svg = []
    lx0 = 708
    legend_svg.append(f'<text x="{lx0 - 34}" y="239" class="mono-xs" fill="#64748b">IDLE</text>')
    for lvl in range(5):
        fcol, scol = CELL_COLORS[lvl]
        lx = lx0 + lvl * 14
        legend_svg.append(
            f'<rect x="{lx}" y="230" width="10" height="10" rx="2" fill="{fcol}" stroke="{scol}" stroke-width="0.75"/>'
        )
    legend_svg.append(f'<text x="{lx0 + 76}" y="239" class="mono-xs" fill="#22d3ee">OVERDRIVE</text>')

    # Assemble full SVG document (pure SVG + CSS + SMIL, zero JS)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Silicon-Bot Animated GitHub Contribution IC for {uname_up}">
  <defs>
    <linearGradient id="pcbBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#070d19"/>
      <stop offset="50%" stop-color="#0c1528"/>
      <stop offset="100%" stop-color="#081020"/>
    </linearGradient>
    <linearGradient id="pinGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#fcd34d"/>
      <stop offset="50%" stop-color="#d97706"/>
      <stop offset="100%" stop-color="#92400e"/>
    </linearGradient>
    <linearGradient id="botBody" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#e2e8f0"/>
      <stop offset="100%" stop-color="#64748b"/>
    </linearGradient>
    <linearGradient id="scanCone" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#22d3ee" stop-opacity="0.65"/>
      <stop offset="100%" stop-color="#22d3ee" stop-opacity="0.0"/>
    </linearGradient>
    <filter id="cyanGlow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="2.4" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    <filter id="amberGlow" x="-50%" y="-50%" width="200%" height="200%">
      <feGaussianBlur stdDeviation="2.0" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    <style>
      .mono-title {{ font-family: 'JetBrains Mono', 'Fira Code', Consolas, 'Courier New', monospace; font-size: 12px; font-weight: 700; letter-spacing: 0.8px; }}
      .mono-sm {{ font-family: 'JetBrains Mono', 'Fira Code', Consolas, 'Courier New', monospace; font-size: 10px; font-weight: 600; letter-spacing: 0.4px; }}
      .mono-xs {{ font-family: 'JetBrains Mono', 'Fira Code', Consolas, 'Courier New', monospace; font-size: 8.5px; font-weight: 600; letter-spacing: 0.5px; }}
      @keyframes pulseLed {{
        0%, 100% {{ opacity: 1; }}
        50% {{ opacity: 0.25; }}
      }}
      @keyframes peakGlow {{
        0%, 100% {{ opacity: 1; }}
        50% {{ opacity: 0.62; }}
      }}
      @keyframes hiGlow {{
        0%, 100% {{ opacity: 0.96; }}
        50% {{ opacity: 0.78; }}
      }}
      @keyframes botHover {{
        0%, 100% {{ transform: translateY(0px); }}
        50% {{ transform: translateY(-2.2px); }}
      }}
      @keyframes visorBlink {{
        0%, 92%, 100% {{ opacity: 1; }}
        96% {{ opacity: 0.2; }}
      }}
      .led-blink {{ animation: pulseLed 1.6s ease-in-out infinite; }}
      .peak-cell {{ animation: peakGlow 2.8s ease-in-out infinite; }}
      .hi-cell {{ animation: hiGlow 3.6s ease-in-out infinite; }}
      .bot-float {{ animation: botHover 1.2s ease-in-out infinite; }}
      .visor-eye {{ animation: visorBlink 3.5s ease-in-out infinite; }}
    </style>
  </defs>

  <!-- Metallic QFP IC Package Pins -->
  <g id="ic-pins">
    {"".join(pins_svg)}
  </g>

  <!-- Main Silicon IC Chassis -->
  <rect x="14" y="14" width="{W - 28}" height="{H - 28}" rx="12" fill="url(#pcbBg)" stroke="#1e3a5f" stroke-width="1.8"/>
  <rect x="20" y="20" width="{W - 40}" height="{H - 40}" rx="8" fill="none" stroke="#0ea5e9" stroke-opacity="0.22" stroke-width="1"/>

  <!-- IC Pin-1 Orientation Notch -->
  <circle cx="34" cy="30" r="3" fill="#0ea5e9" opacity="0.45"/>

  <!-- Background PCB Traces & Gold Vias -->
  <g id="pcb-traces">
    {"".join(traces_svg)}
  </g>

  <!-- Live Signal Packets Zipping Along Top & Bottom Clock/Data Buses -->
  <g id="bus-signals">
    <circle r="2.6" fill="#38bdf8" filter="url(#cyanGlow)">
      <animateMotion dur="4.2s" repeatCount="indefinite" path="M 60 52 L 840 52"/>
    </circle>
    <circle r="2.2" fill="#fbbf24" filter="url(#amberGlow)">
      <animateMotion dur="5.8s" begin="1.1s" repeatCount="indefinite" path="M 840 218 L 60 218"/>
    </circle>
    <circle r="2.0" fill="#22d3ee" filter="url(#cyanGlow)">
      <animateMotion dur="3.4s" begin="2.0s" repeatCount="indefinite" path="M 60 52 L 840 52"/>
    </circle>
  </g>

  <!-- Header HUD (Chip Designation & Real-Time Contribution Telemetry) -->
  <g id="hud-header">
    <circle cx="48" cy="37" r="4" fill="#10b981" class="led-blink" filter="url(#cyanGlow)"/>
    <text x="60" y="41" class="mono-title" fill="#e2e8f0">SILICON-BOT</text>
    <text x="158" y="41" class="mono-sm" fill="#38bdf8">// IC DIE: {uname_up}</text>

    <!-- Telemetry Badges -->
    <rect x="470" y="26" width="114" height="19" rx="4" fill="#0f1d36" stroke="#1e3a5f" stroke-width="1"/>
    <text x="479" y="39" class="mono-xs" fill="#94a3b8">COMMITS: <tspan fill="#22d3ee">{total}</tspan></text>

    <rect x="592" y="26" width="96" height="19" rx="4" fill="#0f1d36" stroke="#1e3a5f" stroke-width="1"/>
    <text x="601" y="39" class="mono-xs" fill="#94a3b8">STREAK: <tspan fill="#fbbf24">{streak}d</tspan></text>

    <rect x="696" y="26" width="82" height="19" rx="4" fill="#0f1d36" stroke="#1e3a5f" stroke-width="1"/>
    <text x="705" y="39" class="mono-xs" fill="#94a3b8">PEAK: <tspan fill="#34d399">{peak_day}/d</tspan></text>

    <rect x="786" y="26" width="76" height="19" rx="4" fill="#0f1d36" stroke="#1e3a5f" stroke-width="1"/>
    <text x="795" y="39" class="mono-xs" fill="#38bdf8">50 MHz</text>
  </g>

  <!-- Month & Day Silkscreen Labels -->
  <g id="silkscreen-labels">
    {"".join(month_svg)}
  </g>

  <!-- 53x7 Contribution Silicon Logic Array -->
  <g id="silicon-array">
    {"".join(cells_svg)}
  </g>

  <!-- Illuminated PCB Trace Showing Robot Patrol Route -->
  <path id="robot-trace-bg" d="{robot_path}" fill="none" stroke="#0ea5e9" stroke-opacity="0.16" stroke-width="1.5" stroke-dasharray="3 4"/>
  <path id="robot-trace-glow" d="{robot_path}" fill="none" stroke="#22d3ee" stroke-opacity="0.72" stroke-width="2"
        stroke-linecap="round" stroke-linejoin="round" filter="url(#cyanGlow)"
        stroke-dasharray="70 {path_len:.1f}">
    <animate attributeName="stroke-dashoffset" from="70" to="{-path_len:.1f}" dur="22s" repeatCount="indefinite"/>
  </path>

  <!-- Patrolling Vector Mecha-Robot (SILICON-BOT) -->
  <g id="silicon-bot">
    <animateMotion dur="22s" repeatCount="indefinite" path="{robot_path}"/>
    <g class="bot-float" transform="translate(-12, -16)">
      <!-- Downward Cyan Laser Scan Cone -->
      <polygon points="8,22 16,22 22,33 2,33" fill="url(#scanCone)"/>
      <!-- Antenna & Amber Beacon -->
      <line x1="12" y1="2" x2="12" y2="7" stroke="#94a3b8" stroke-width="1.5"/>
      <circle cx="12" cy="1.8" r="2.1" fill="#fbbf24" class="led-blink" filter="url(#amberGlow)"/>
      <!-- Robot Head / Chassis -->
      <rect x="4" y="6" width="16" height="12" rx="3.2" fill="url(#botBody)" stroke="#0f172a" stroke-width="1"/>
      <!-- Dark Visor Glass -->
      <rect x="6.2" y="8.5" width="11.6" height="5.2" rx="1.6" fill="#081224"/>
      <!-- Glowing Dual Cyan Eyes -->
      <rect x="7.8" y="10" width="3.2" height="2.3" rx="0.8" fill="#22d3ee" class="visor-eye" filter="url(#cyanGlow)"/>
      <rect x="13.0" y="10" width="3.2" height="2.3" rx="0.8" fill="#22d3ee" class="visor-eye" filter="url(#cyanGlow)"/>
      <!-- Mini Side Ears / Thrusters -->
      <rect x="1.8" y="9.5" width="2.2" height="5" rx="1" fill="#38bdf8"/>
      <rect x="20.0" y="9.5" width="2.2" height="5" rx="1" fill="#38bdf8"/>
      <!-- Lower Core Body & Arc Reactor -->
      <rect x="6.5" y="18" width="11" height="4.8" rx="1.5" fill="#334155" stroke="#0f172a" stroke-width="0.8"/>
      <circle cx="12" cy="20.4" r="1.5" fill="#38bdf8" filter="url(#cyanGlow)"/>
    </g>
  </g>

  <!-- Bottom Silkscreen & Legend -->
  <g id="hud-footer">
    <text x="44" y="239" class="mono-xs" fill="#64748b">
      FPGA-PKG: EP4CE115-BOT  |  ACTIVE: <tspan fill="#cbd5e1">{active_days}d</tspan>  |  MAX STREAK: <tspan fill="#cbd5e1">{best_streak}d</tspan>  |  AUTO-SYNC
    </text>
    {"".join(legend_svg)}
  </g>
</svg>
'''
    return svg


def main():
    parser = argparse.ArgumentParser(description="Generate Silicon-Bot animated GitHub contribution SVG.")
    parser.add_argument("--username", default=os.environ.get("GITHUB_USERNAME", "khoanguyen8386"))
    parser.add_argument("--output", default="assets/silicon-bot-contrib.svg")
    parser.add_argument("--preview", action="store_true", help="Generate preview using deterministic sample data")
    args = parser.parse_args()

    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if args.preview or not token:
        print(f"[INFO] Generating local preview SVG for {args.username}...")
        total, weeks = build_preview_calendar()
    else:
        print(f"[INFO] Fetching live GitHub contributions for {args.username} via GraphQL API...")
        total, weeks = fetch_github_contributions(args.username, token)

    svg_text = render_svg(args.username, total, weeks)
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg_text)
    print(f"[OK] Wrote {args.output} ({len(svg_text):,} bytes, {total} total contributions across {len(weeks)} weeks)")


if __name__ == "__main__":
    main()
