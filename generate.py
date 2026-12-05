#!/usr/bin/env python3
"""Generates the profile art for github.com/xyzArchie.

Outputs hero.svg, terminal.svg, strata.svg.
Contribution data: GitHub GraphQL (GITHUB_TOKEN in Actions) or contributions.json fallback.
"""
import json, math, os, random, datetime, urllib.request

USER = "xyzArchie"
OUT = "."
os.makedirs(OUT, exist_ok=True)

SANS = "Archivo, Manrope, 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "'IBM Plex Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
GROUND = "#010409"
INK = "#fafaf8"
MUTED = "#8b949e"
RAMP = ["#22382e", "#4a7360", "#6a967c", "#84b29d", "#9fc4b0"]
ACCENT = "#e8e8e4"  # bone highlight strands; the full stop uses sage
SAGE = "#84b29d"

# ---------------------------------------------------------------- data
def load_contributions():
    """Return {date: count}. Reads the public contributions calendar, which includes
    anonymised private contributions (profile setting on), so it beats GITHUB_TOKEN GraphQL."""
    import re
    days = {}
    try:
        for y in range(2020, datetime.date.today().year + 1):
            req = urllib.request.Request(
                f"https://github.com/users/{USER}/contributions?from={y}-01-01&to={y}-12-31",
                headers={"User-Agent": "Mozilla/5.0"})
            h = urllib.request.urlopen(req, timeout=30).read().decode()
            idmap = dict((i, d) for d, i in re.findall(
                r'data-date="(\d{4}-\d\d-\d\d)" id="(contribution-day-component-\d+-\d+)"', h))
            for i, n in re.findall(r'for="(contribution-day-component-\d+-\d+)"[^>]*>(\d+|No) contribution', h):
                if i in idmap:
                    days[idmap[i]] = 0 if n == "No" else int(n)
        if sum(days.values()) > 0:
            pass
            json.dump(days, open("contributions.json", "w"))
            return days
    except Exception as e:
        print("calendar scrape failed:", e)
    try:
        return json.load(open("contributions.json"))
    except FileNotFoundError:
        return {}

def gql(token, query, variables):
    req = urllib.request.Request("https://api.github.com/graphql",
                                 data=json.dumps({"query": query, "variables": variables}).encode(),
                                 headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"})
    r = json.load(urllib.request.urlopen(req))
    if "errors" in r:
        raise RuntimeError(r["errors"])
    return r["data"]

days = load_contributions()
today = datetime.date.today()
year_tot = {}
for d, c in days.items():
    year_tot[int(d[:4])] = year_tot.get(int(d[:4]), 0) + c
first_year = 2020
years = list(range(today.year, first_year - 1, -1))
for y in years:
    year_tot.setdefault(y, 0)
total = sum(year_tot[y] for y in years)

# last 52 weeks of activity, for flow density
week_tot = [0] * 52
for d, c in days.items():
    dd = datetime.date.fromisoformat(d)
    k = (today - dd).days // 7
    if 0 <= k < 52:
        week_tot[51 - k] += c
wmax = max(week_tot) or 1

def f1(v):
    return str(int(round(v)))

def rel(pts):
    ip = [(int(round(x)), int(round(y))) for x, y in pts]
    out = [f"M{ip[0][0]} {ip[0][1]}l"]
    for (ax, ay), (bx, by) in zip(ip, ip[1:]):
        out.append(f"{bx-ax} {by-ay}")
    return " ".join(out).replace(" -", "-")

# ---------------------------------------------------------------- hero
def hero():
    W, H = 1200, 460
    rnd = random.Random(1218)  # seeded: the field is the same every night; only density moves with data
    def angle(x, y):
        return (1.9 * math.sin(x / 210 + y / 280) +
                1.25 * math.sin(x / 95 - y / 140 + 1.7) +
                0.7 * math.sin(y / 58 + 2.9) +
                0.35 * math.sin((x + y) / 33))
    paths = []
    N = 560
    for i in range(N):
        x, y = rnd.uniform(-40, W + 40), rnd.uniform(-20, H + 20)
        col = int(x / W * 52)
        col = min(max(col, 0), 51)
        act = week_tot[col] / wmax  # 0..1
        # quiet weeks still draw, busier weeks draw brighter and longer
        steps = rnd.randint(14, 30) + int(act * 18)
        pts = [(x, y)]
        for _ in range(steps):
            a = angle(x, y)
            x += math.cos(a) * 7
            y += math.sin(a) * 7
            pts.append((x, y))
        t = rnd.random() * 0.55 + act * 0.45
        ci = min(int(t * len(RAMP)), len(RAMP) - 1)
        op = 0.3 + 0.6 * t
        sw = 0.6 + 0.5 * t
        d = rel(pts)
        dc = min(int((pts[0][0] / W) * 6 + rnd.random()), 6)
        paths.append(f'<path d="{d}" class="d{dc}" stroke="{RAMP[ci]}" stroke-opacity="{op:.2f}" stroke-width="{sw:.1f}"/>')
    # a handful of accent strands
    for i in range(7):
        x, y = rnd.uniform(200, W - 100), rnd.uniform(60, H - 60)
        pts = [(x, y)]
        for _ in range(55):
            a = angle(x, y); x += math.cos(a) * 7; y += math.sin(a) * 7; pts.append((x, y))
        d = rel(pts)
        paths.append(f'<path d="{d}" stroke="{ACCENT}" stroke-opacity="0.7" stroke-width="1" '
                     f'style="animation-delay:{1.6 + i * 0.25:.2f}s"/>')
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="archies">
<defs>
<radialGradient id="v" cx="50%" cy="52%" r="72%"><stop offset="55%" stop-color="{GROUND}" stop-opacity="0"/><stop offset="100%" stop-color="{GROUND}" stop-opacity="0.96"/></radialGradient>
<linearGradient id="fade" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{GROUND}" stop-opacity="0.92"/><stop offset="0.42" stop-color="{GROUND}" stop-opacity="0.55"/><stop offset="0.7" stop-color="{GROUND}" stop-opacity="0"/></linearGradient>
<clipPath id="c"><rect width="{W}" height="{H}" rx="18"/></clipPath>
<style>
.f path{{fill:none;stroke-linecap:round;stroke-dasharray:420;stroke-dashoffset:420;animation:draw 3.2s cubic-bezier(.3,.6,.2,1) forwards}}
@keyframes draw{{to{{stroke-dashoffset:0}}}}
.d1{{animation-delay:.35s!important}}.d2{{animation-delay:.7s!important}}.d3{{animation-delay:1.05s!important}}.d4{{animation-delay:1.4s!important}}.d5{{animation-delay:1.75s!important}}.d6{{animation-delay:2.1s!important}}
.t{{opacity:0;animation:up 1.4s cubic-bezier(.2,.7,.2,1) forwards}}
@keyframes up{{from{{opacity:0;transform:translateY(14px)}}to{{opacity:1;transform:none}}}}
.blink{{animation:b 1.1s steps(1) infinite}}@keyframes b{{50%{{opacity:0}}}}
</style>
</defs>
<g clip-path="url(#c)">
<rect width="{W}" height="{H}" fill="{GROUND}"/>
<g class="f">{"".join(paths)}</g>
<rect width="{W}" height="{H}" fill="url(#v)"/>
<rect width="{W}" height="{H}" fill="url(#fade)"/>
<g font-family="{SANS}" fill="{INK}">
<text class="t" x="48" y="300" font-size="150" font-weight="700" letter-spacing="-7" style="animation-delay:.5s">archies<tspan fill="{SAGE}">.</tspan></text>
</g>
<g font-family="{MONO}" font-size="12" letter-spacing="2.4" fill="{INK}">
<text class="t" x="58" y="392" style="animation-delay:1.1s">COMMUNICATION DESIGNER <tspan fill="{MUTED}">/</tspan> AI <tspan fill="{MUTED}">/</tspan> MARKETS</text>
</g>
<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="18" fill="none" stroke="#30363d"/>
</g>
</svg>'''
    open(f"{OUT}/hero.svg", "w").write(svg)

# ---------------------------------------------------------------- terminal
def terminal():
    W, H = 1200, 300
    host = "archies@studio"
    lines = [
        # (y, [(text, colour)])
        (96,  [(host, SAGE), (" ~ ", MUTED), ("$ ", "#6a967c"), ("whoami", INK)]),
        (124, [("archies", INK), (" — communication designer · ai · markets", MUTED)]),
        (168, [(host, SAGE), (" ~ ", MUTED), ("$ ", "#6a967c"), ("cat ", INK), ("now.md", "#9fc4b0")]),
        (196, [("## currently", SAGE)]),
        (220, [("→ ", "#4a7360"), ("brand systems where design and AI do the work together", INK)]),
        (244, [("→ ", "#4a7360"), ("reading futures, one quarter at a time", INK)]),
    ]
    rows = []
    for i, (y, parts) in enumerate(lines):
        spans = "".join(f'<tspan fill="{c}">{t.replace("&", "&amp;")}</tspan>' for t, c in parts)
        rows.append(f'<text x="44" y="{y}" class="l" style="animation-delay:{0.25 + i * 0.32:.2f}s">{spans}</text>')
    cur_delay = 0.25 + len(lines) * 0.32
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="whoami — archies">
<defs><style>
.l{{opacity:0;animation:in .01s linear forwards}}@keyframes in{{to{{opacity:1}}}}
.cur{{opacity:0;animation:in .01s linear {cur_delay:.2f}s forwards, b 1.1s steps(1) {cur_delay:.2f}s infinite}}@keyframes b{{50%{{fill-opacity:0}}}}
</style></defs>
<rect width="{W}" height="{H}" rx="18" fill="{GROUND}"/>
<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="18" fill="none" stroke="#30363d"/>
<path d="M0 18 a18 18 0 0 1 18 -18 h{W-36} a18 18 0 0 1 18 18 v28 h-{W} z" fill="#161b22"/>
<circle cx="28" cy="23" r="6" fill="#4a7360"/><circle cx="48" cy="23" r="6" fill="#6a967c"/><circle cx="68" cy="23" r="6" fill="#84b29d"/>
<text x="{W/2}" y="27" text-anchor="middle" font-family="{MONO}" font-size="11" fill="{MUTED}" letter-spacing="1">~/archies — zsh — 124×34</text>
<g font-family="{MONO}" font-size="15" xml:space="preserve">{"".join(rows)}</g>
<rect class="cur" x="44" y="258" width="9" height="16" fill="{INK}"/>
</svg>'''
    open(f"{OUT}/terminal.svg", "w").write(svg)

# ---------------------------------------------------------------- strata
def strata():
    W, H = 1200, 520
    X0, X1, TOP, BOT = 56, 836, 48, 472
    rnd = random.Random(2004)
    tones = ["#9fc4b0", "#84b29d", "#6a967c", "#5a8470", "#4a7360", "#3a5c4d", "#2c463b", "#1f322a"]
    # sqrt scale with a floor, so quiet years still deposit a thin bed
    weights = [max(math.sqrt(year_tot[y]), 1.6) for y in years]
    sw = sum(weights)
    beds, y0 = [], TOP
    for i, (yr, w) in enumerate(zip(years, weights)):
        h = (BOT - TOP) * w / sw
        beds.append((yr, y0, y0 + h, tones[min(i, len(tones) - 1)]))
        y0 += h
    def contact(yy):
        d = f"M{X0} {yy:.1f}"
        for x in range(X0 + 60, X1 + 1, 60):
            d += f" Q{x-30} {yy + (rnd.random()-.5)*11:.1f} {x} {yy + (rnd.random()-.5)*7:.1f}"
        return d
    edges = [TOP] + [b[2] for b in beds]
    cpaths = [contact(e) if 0 < i < len(edges) - 1 else None for i, e in enumerate(edges)]
    out = []
    for i, (yr, a, b, tone) in enumerate(beds):
        top = cpaths[i] or f"M{X0} {a:.1f} L{X1} {a:.1f}"
        bot = cpaths[i+1] or f"M{X0} {b:.1f} L{X1} {b:.1f}"
        # build closed shape: top path forward, then bottom path reversed (approx with straight close)
        shape = top + f" L{X1} {b+6:.1f} L{X0} {b+6:.1f} Z"
        freq = 0.9 - i * 0.09
        out.append(f'<filter id="g{i}" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="{max(freq,.18):.2f} {max(freq*.35,.05):.2f}" numOctaves="3" seed="{i+3}"/><feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -1.4 1.1"/><feComposite in2="SourceGraphic" operator="in"/></filter>')
        out.append(f'<g class="bed" style="animation-delay:{0.15 + i*0.18:.2f}s"><path d="{shape}" fill="{tone}"/><path d="{shape}" fill="#000" filter="url(#g{i})" opacity="0.35"/></g>')
    contacts = "".join(f'<path d="{p}" fill="none" stroke="#000" stroke-opacity=".55" stroke-width="1.2"/>' for p in cpaths if p)
    # labels with leader lines
    labels, cursor = [], TOP - 4
    for i, (yr, a, b, tone) in enumerate(beds):
        mid = (a + b) / 2
        ly = max(mid + 4, cursor + 30)
        cursor = ly
        n = year_tot[yr]
        quiet = n == 0
        labels.append(f'<path d="M{X1+8} {mid:.1f} L{X1+40} {mid:.1f} L{X1+64} {ly-4:.1f} L{X1+86} {ly-4:.1f}" fill="none" stroke="{MUTED}" stroke-opacity=".5"/>')
        labels.append(f'<text x="{X1+96}" y="{ly:.1f}" font-family="{SANS}" font-size="20" font-weight="700" fill="{INK if not quiet else MUTED}" letter-spacing="-.5">{yr}</text>')
        labels.append(f'<text x="{X1+160}" y="{ly:.1f}" font-family="{MONO}" font-size="11" fill="{MUTED}" letter-spacing="1.5">{"QUIET YEAR" if quiet else f"{n:,} CONTRIB."}</text>')
    # depth scale
    ticks = []
    for k in range(0, 11):
        yy = TOP + (BOT - TOP) * k / 10
        ticks.append(f'<line x1="{X0-26}" x2="{X0-(14 if k%5 else 6)}" y1="{yy:.1f}" y2="{yy:.1f}" stroke="{MUTED}" stroke-opacity=".7"/>')
        if k % 5 == 0:
            ticks.append(f'<text x="{X0-34}" y="{yy+4:.1f}" text-anchor="end" font-family="{MONO}" font-size="10" fill="{MUTED}">{k*10}m</text>')
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Contributions by year, drawn as a core sample">
<defs>{"".join(o for o in out if o.startswith("<filter"))}
<clipPath id="core"><rect x="{X0}" y="{TOP}" width="{X1-X0}" height="{BOT-TOP}" rx="10"/></clipPath>
<clipPath id="c"><rect width="{W}" height="{H}" rx="18"/></clipPath>
<style>.bed{{opacity:0;animation:dep 1s cubic-bezier(.2,.7,.2,1) forwards}}@keyframes dep{{from{{opacity:0;transform:translateY(-10px)}}to{{opacity:1;transform:none}}}}</style>
</defs>
<g clip-path="url(#c)">
<rect width="{W}" height="{H}" fill="{GROUND}"/>
<g clip-path="url(#core)">{"".join(o for o in out if o.startswith("<g"))}{contacts}</g>
<rect x="{X0}" y="{TOP}" width="{X1-X0}" height="{BOT-TOP}" rx="10" fill="none" stroke="#30363d"/>
{"".join(labels)}
<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="18" fill="none" stroke="#30363d"/>
</g>
</svg>'''
    open(f"{OUT}/strata.svg", "w").write(svg)

hero(); terminal(); strata()
print("years:", {y: year_tot[y] for y in years}, "52wk:", sum(week_tot))
