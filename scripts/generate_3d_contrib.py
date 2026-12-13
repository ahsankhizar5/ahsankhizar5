"""
Standalone zero-dependency generator for Ahsan Khizar's 3D Isometric
GitHub Contribution Cityscape SVG (assets/contrib-3d.svg).

Strict 60/30/10 Bonbon Palette:
  - 60% Sugar Violet  (#9470DB) — outer canvas & primary 3D towers
  - 30% Vanilla Cream (#FFF5D9) — luminous light editorial card stage
  - 10% Cherry Red    (#E72548) — Current Streak pill & peak 3D towers
"""
import json
import math
import os
import subprocess
import sys
import time
import urllib.request
from datetime import datetime

USERNAME = os.getenv("GITHUB_USERNAME", "ahsankhizar5")


def get_token():
    tok = os.getenv("GITHUB_TOKEN") or os.getenv("GH_TOKEN")
    if tok:
        return tok.strip()
    return subprocess.check_output(["gh", "auth", "token"], text=True).strip()


def fetch_calendar(username):
    token = get_token()
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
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
    payload = json.dumps({"query": query, "variables": {"login": username}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "ahsankhizar5-3d-contrib",
        },
    )
    for attempt in range(1, 4):
        try:
            with urllib.request.urlopen(req, timeout=25) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            break
        except Exception:
            if attempt == 3:
                raise
            time.sleep(2 * attempt)
    if "errors" in data:
        raise RuntimeError(f"GraphQL errors: {data['errors']}")
    return data["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def compute_streaks(days):
    longest = 0
    cur = 0
    active_days = 0
    for d in days:
        if d["contributionCount"] > 0:
            cur += 1
            active_days += 1
            if cur > longest:
                longest = cur
        else:
            cur = 0
    current_streak = 0
    for d in reversed(days):
        if d["contributionCount"] > 0:
            current_streak += 1
        else:
            if d == days[-1]:
                continue
            break
    return current_streak, longest, active_days


def level_colors(count, max_c):
    """High-contrast 3D towers on Vanilla Cream (#FFF5D9) stage: Cream-Lilac -> Sugar Violet -> Deep Violet -> Cherry Red peaks!"""
    if count <= 0:
        return ("#efe4c4", "#dfd2ae", "#cfc09a", None)
    ratio = count / max(1, max_c)
    if ratio <= 0.25:
        # Soft Sugar Violet
        return ("#b79cf0", "#9470db", "#7a54c7", None)
    if ratio <= 0.58:
        # Pure Sugar Violet (#9470DB)
        return ("#9470db", "#7a54c7", "#5e3ba8", None)
    if ratio <= 0.80:
        # Rich Deep Violet for strong 3D depth
        return ("#6d47bd", "#53319e", "#3d217d", None)
    # 10% Contrast Soul: Glossy Cherry Red (#E72548)
    return ("#ff4063", "#e72548", "#b31432", "#e72548")


def render_3d_svg(cal, out_path):
    weeks = cal["weeks"]
    all_days = [d for w in weeks for d in w["contributionDays"]]
    total = cal["totalContributions"]
    cur_streak, longest_streak, active_days = compute_streaks(all_days)

    display_weeks = weeks[-34:] if len(weeks) > 34 else weeks
    max_c = max((d["contributionCount"] for w in display_weeks for d in w["contributionDays"]), default=1)
    max_c = max(max_c, 4)

    W, H = 900, 418
    dx = 10.0
    dy = 5.1
    n_w = len(display_weeks)
    n_d = 7
    origin_x = 450 - (n_w - n_d) * dx * 0.50
    origin_y = 232 - (n_w + n_d) * dy * 0.42

    def iso(wx, wy, z=0.0):
        px = origin_x + (wx - wy) * dx
        py = origin_y + (wx + wy) * dy - z
        return (px, py)

    p0 = iso(-0.8, -0.8, -4)
    p1 = iso(n_w + 0.3, -0.8, -4)
    p2 = iso(n_w + 0.3, n_d + 0.3, -4)
    p3 = iso(-0.8, n_d + 0.3, -4)
    deck_pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in (p0, p1, p2, p3))

    bars_svg = []
    cells = []
    for wi, w in enumerate(display_weeks):
        for di, day in enumerate(w["contributionDays"]):
            cells.append((wi + di, wi, di, day["contributionCount"], day["date"]))
    cells.sort(key=lambda t: (t[0], t[1]))

    pad = 0.14
    for _, wi, di, count, dt in cells:
        if count <= 0:
            h = 3.0
        else:
            norm = math.log1p(count) / math.log1p(max_c)
            h = 9.0 + norm * 68.0

        top_c, left_c, right_c, glow_c = level_colors(count, max_c)

        a = iso(wi + pad, di + pad, 0)
        b = iso(wi + 1 - pad, di + pad, 0)
        c = iso(wi + 1 - pad, di + 1 - pad, 0)
        d = iso(wi + pad, di + 1 - pad, 0)

        at = (a[0], a[1] - h)
        bt = (b[0], b[1] - h)
        ct = (c[0], c[1] - h)
        dtp = (d[0], d[1] - h)

        top_poly = f"{at[0]:.1f},{at[1]:.1f} {bt[0]:.1f},{bt[1]:.1f} {ct[0]:.1f},{ct[1]:.1f} {dtp[0]:.1f},{dtp[1]:.1f}"
        left_poly = f"{dtp[0]:.1f},{dtp[1]:.1f} {ct[0]:.1f},{ct[1]:.1f} {c[0]:.1f},{c[1]:.1f} {d[0]:.1f},{d[1]:.1f}"
        right_poly = f"{bt[0]:.1f},{bt[1]:.1f} {ct[0]:.1f},{ct[1]:.1f} {c[0]:.1f},{c[1]:.1f} {b[0]:.1f},{b[1]:.1f}"

        cls = " class='peak-bar'" if glow_c else ""
        bars_svg.append(
            f"<g{cls}><title>{dt}: {count} contributions</title>"
            f"<polygon points='{left_poly}' fill='{left_c}'/>"
            f"<polygon points='{right_poly}' fill='{right_c}'/>"
            f"<polygon points='{top_poly}' fill='{top_c}'/>"
            f"</g>"
        )

    updated = datetime.utcnow().strftime("%b %d, %Y")
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Ahsan Khizar 3D GitHub Contribution Cityscape">
  <defs>
    <filter id="peakGlow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="2.2" result="blur"/>
      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <style>
      .title {{ font: 800 14px -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; fill: #23173d; letter-spacing: 0.04em; }}
      .sub {{ font: 600 11px ui-monospace, SFMono-Regular, Menlo, monospace; fill: #6b4bb5; }}
      .stat-val {{ font: 900 28px -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; fill: #23173d; }}
      .stat-val-violet {{ font: 900 28px -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; fill: #7a54c7; }}
      .stat-val-soul {{ font: 900 28px -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; fill: #fff5d9; }}
      .stat-lbl {{ font: 600 11.5px -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; fill: #5e4c85; }}
      .legend {{ font: 600 10.5px ui-monospace, SFMono-Regular, Menlo, monospace; fill: #5e4c85; }}
      .peak-bar {{ filter: url(#peakGlow); animation: peakPulse 3.2s ease-in-out infinite; }}
      .live-dot {{ animation: blink 2.2s ease-in-out infinite; }}
      @keyframes peakPulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.85; }} }}
      @keyframes blink {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
      @media (prefers-reduced-motion: reduce) {{ .peak-bar, .live-dot {{ animation: none; }} }}
    </style>
  </defs>

  <!-- Seamless full-bleed Sugar Violet (#9470DB) bottom band -->
  <path d="M 0,0 L {W},0 L {W},{H-20} Q {W},{H} {W-20},{H} L 20,{H} Q 0,{H} 0,{H-20} Z" fill="#9470db"/>

  <!-- 30% FOUNDATION: Crisp Vanilla Cream (#FFF5D9) stage matching About sheet! -->
  <rect x="28" y="12" width="{W-56}" height="{H-40}" rx="22" fill="#fff5d9"/>

  <circle class="live-dot" cx="56" cy="40" r="5" fill="#e72548"/>
  <text x="70" y="45" class="title">LIVE 3D CONTRIBUTION CITYSCAPE</text>
  <text x="844" y="45" text-anchor="end" class="sub">LIVE SYNC · {updated.upper()}</text>
  <line x1="50" y1="60" x2="850" y2="60" stroke="#9470db" stroke-opacity="0.22" stroke-width="1"/>

  <g transform="translate(54, 74)">
    <text x="0" y="25" class="stat-val-violet">{total:,}</text>
    <text x="0" y="43" class="stat-lbl">Total Contributions (12m)</text>
  </g>
  <line x1="254" y1="76" x2="254" y2="116" stroke="#9470db" stroke-opacity="0.22" stroke-width="1"/>

  <g transform="translate(278, 74)">
    <rect x="-8" y="-2" width="70" height="34" rx="9" fill="#e72548"/>
    <text x="27" y="24" text-anchor="middle" class="stat-val-soul">{cur_streak}d</text>
    <text x="0" y="47" class="stat-lbl">Current Streak</text>
  </g>
  <line x1="446" y1="76" x2="446" y2="116" stroke="#9470db" stroke-opacity="0.22" stroke-width="1"/>

  <g transform="translate(470, 74)">
    <text x="0" y="25" class="stat-val">{longest_streak}d</text>
    <text x="0" y="43" class="stat-lbl">Longest Streak</text>
  </g>
  <line x1="638" y1="76" x2="638" y2="116" stroke="#9470db" stroke-opacity="0.22" stroke-width="1"/>

  <g transform="translate(662, 74)">
    <text x="0" y="25" class="stat-val">{active_days}</text>
    <text x="0" y="43" class="stat-lbl">Active Shipping Days</text>
  </g>

  <!-- Subtle cream-tinted isometric deck with Sugar Violet border -->
  <polygon points="{deck_pts}" fill="#f5e9c8" stroke="#9470db" stroke-opacity="0.45" stroke-width="1.2"/>
  {"".join(bars_svg)}

  <g transform="translate(612, 370)">
    <text x="0" y="0" class="legend">Less</text>
    <rect x="34" y="-9" width="12" height="10" rx="2" fill="#efe4c4" stroke="#9470db" stroke-opacity="0.35" stroke-width="0.6"/>
    <rect x="52" y="-9" width="12" height="10" rx="2" fill="#b79cf0"/>
    <rect x="70" y="-9" width="12" height="10" rx="2" fill="#9470db"/>
    <rect x="88" y="-9" width="12" height="10" rx="2" fill="#6d47bd"/>
    <rect x="106" y="-9" width="12" height="10" rx="2" fill="#e72548"/>
    <text x="126" y="0" class="legend">Peak</text>
  </g>
  <text x="54" y="370" class="legend">github.com/{USERNAME} · last {n_w} weeks</text>
</svg>
"""
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"Generated 60/30/10 Vanilla Cream + Sugar Violet + Cherry Red 3D Contrib SVG: {out_path}")


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "assets/contrib-3d.svg"
    cal = fetch_calendar(USERNAME)
    render_3d_svg(cal, out)
