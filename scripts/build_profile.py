"""Rebuilds the profile images from live GitHub data.

  assets/scan.svg      anomaly scan of the contribution calendar (with drift detection)
  assets/pipeline.svg  repositories flowing through a Kafka > Redis > FastAPI pipeline
  assets/model.svg     a model card with evaluation results

Run locally:  python scripts/build_profile.py          (uses `gh auth token` or GITHUB_TOKEN)
Runs daily in .github/workflows/refresh.yml.
Fonts are embedded per image as small subsets (OFL licences in scripts/fonts).
"""
import base64, datetime as dt, io, json, math, os, statistics, subprocess, urllib.error, urllib.request
from pathlib import Path
from xml.sax.saxutils import escape
from fontTools.ttLib import TTFont
from fontTools import subset
from fontTools.varLib import instancer

USER = "Ankush-Manhas840"
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"; OUT.mkdir(exist_ok=True)
FONT_DIR = Path(__file__).resolve().parent / "fonts"

RED, CYAN, BG, WHITE, TEXT, DIM = "#F75049", "#5EF6FF", "#0E0E17", "#F3EFEF", "#E8DCDB", "#9a8f93"
GOLD, PURPLE, BLUE, GREEN, GREY = "#F1B537", "#9D2BF5", "#2570D4", "#1DED83", "#D6D0D0"

# ============================================================ data
QUERY = """query($login:String!){ user(login:$login){
  contributionsCollection{ contributionCalendar{ totalContributions weeks{ contributionDays{ date contributionCount weekday } } } }
  repositories(first:50, ownerAffiliations:OWNER, privacy:PUBLIC, isFork:false, orderBy:{field:PUSHED_AT,direction:DESC}){ nodes{
    name pushedAt stargazerCount
    languages(first:6, orderBy:{field:SIZE,direction:DESC}){ edges{ size node{ name } } }
    defaultBranchRef{ target{ ... on Commit{ history{ totalCount } } } } } } } }"""

def token():
    t = os.environ.get("GITHUB_TOKEN")
    if t: return t
    return subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, check=True).stdout.strip()

def fetch():
    req = urllib.request.Request("https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"bearer {token()}", "Content-Type": "application/json", "User-Agent": "profile-builder"})
    try:
        d = json.load(urllib.request.urlopen(req, timeout=30))
    except urllib.error.URLError:
        # some local Python installs lack the right certificates; the gh tool has its own
        out = subprocess.run(["gh", "api", "graphql", "-f", f"query={QUERY}", "-F", f"login={USER}"],
                             capture_output=True, text=True, check=True).stdout
        d = json.loads(out)
    if "errors" in d: raise SystemExit(d["errors"])
    return d["data"]["user"]

def analyse(u):
    weeks = u["contributionsCollection"]["contributionCalendar"]["weeks"]
    days = [d for w in weeks for d in w["contributionDays"]]
    counts = [d["contributionCount"] for d in days]
    total = sum(counts)
    active = sum(1 for c in counts if c)
    mean = statistics.mean(counts); sd = statistics.pstdev(counts) or 1
    # anomalies: the biggest days, scored by distance above the yearly mean, squashed to 0..1
    top = sorted(range(len(days)), key=lambda i: -counts[i])[:3]
    anomalies = [(i, counts[i], 1 / (1 + math.exp(-((counts[i] - mean) / sd - 2)))) for i in top if counts[i] > 0]
    # drift: the split that best separates a quiet period from a busy one
    n = len(counts); best = (0, None)
    for k in range(21, n - 14):
        a, b = counts[:k], counts[k:]
        stat = abs(statistics.mean(b) - statistics.mean(a)) * math.sqrt(k * (n - k)) / n
        if stat > best[0]: best = (stat, k)
    k = best[1]
    drift = {"index": k, "date": days[k]["date"], "before": statistics.mean(counts[:k]), "after": statistics.mean(counts[k:])}
    # streaks
    longest = cur = 0
    for c in counts:
        cur = cur + 1 if c else 0; longest = max(longest, cur)
    current = 0
    for c in reversed(counts[:-1] if counts[-1] == 0 else counts):
        if not c: break
        current += 1
    wd = [0] * 7
    for d in days: wd[d["weekday"]] += d["contributionCount"]
    busiest = ["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"][wd.index(max(wd))]
    repos = []
    for r in u["repositories"]["nodes"]:
        if r["name"] == USER: continue
        sizes = {}
        for e in r["languages"]["edges"]:
            nm = "Python" if e["node"]["name"] == "Jupyter Notebook" else e["node"]["name"]
            sizes[nm] = sizes.get(nm, 0) + e["size"]
        code = {k: v for k, v in sizes.items() if k != "HTML"} or sizes
        lang = max(code, key=code.get) if code else "Notes"
        commits = r["defaultBranchRef"]["target"]["history"]["totalCount"] if r["defaultBranchRef"] else 0
        pushed = dt.datetime.fromisoformat(r["pushedAt"].replace("Z", "+00:00"))
        repos.append({"name": r["name"], "lang": lang, "commits": commits, "pushed": pushed, "stars": r["stargazerCount"]})
    return {"weeks": weeks, "days": days, "counts": counts, "total": total, "active": active, "anomalies": anomalies,
            "drift": drift, "longest": longest, "current": current, "busiest": busiest, "repos": repos}

# ============================================================ fonts + svg helpers
def _load(path, axes=None):
    f = TTFont(FONT_DIR / path)
    if axes: f = instancer.instantiateVariableFont(f, axes)
    buf = io.BytesIO(); f.save(buf); data = buf.getvalue(); f = TTFont(io.BytesIO(data))
    return {"data": data, "cmap": f.getBestCmap(), "hmtx": f["hmtx"], "upm": f["head"].unitsPerEm}

FONTS = {"orb9": _load("Orbitron-VF.ttf", {"wght": 900}), "orb7": _load("Orbitron-VF.ttf", {"wght": 700}),
         "raj7": _load("Rajdhani-Bold.ttf"), "raj5": _load("Rajdhani-Medium.ttf"), "mono": _load("ShareTechMono-Regular.ttf")}

def width(s, font, size, ls=0.0):
    F = FONTS[font]; w = 0
    for ch in s:
        g = F["cmap"].get(ord(ch))
        if g is None: raise ValueError(f"{font} has no glyph for {ch!r} in {s!r}")
        w += F["hmtx"][g][0]
    return w / F["upm"] * size + ls * len(s)

def wrap(s, font, size, maxw, ls=0.0):
    lines, cur = [], ""
    for word in s.split():
        t = (cur + " " + word).strip()
        if width(t, font, size, ls) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = word
    if cur: lines.append(cur)
    return lines

def font_face(name, chars, family):
    o = subset.Options(); o.flavor = "woff2"; o.layout_features = []; o.name_IDs = []; o.hinting = False
    o.notdef_outline = True; o.desubroutinize = True
    f = TTFont(io.BytesIO(FONTS[name]["data"])); s = subset.Subsetter(o); s.populate(text="".join(sorted(chars)) + " "); s.subset(f)
    f.flavor = "woff2"; buf = io.BytesIO(); f.save(buf)
    return f"@font-face{{font-family:'{family}';src:url(data:font/woff2;base64,{base64.b64encode(buf.getvalue()).decode()}) format('woff2')}}"

class SVG:
    def __init__(self, w, h, title):
        self.w, self.h, self.title = w, h, title
        self.parts, self.defs, self.css, self.used = [], [], [], {}
    def add(self, s): self.parts.append(s)
    def define(self, s): self.defs.append(s)
    def style(self, s): self.css.append(s)
    def text(self, x, y, s, font, size, fill=TEXT, ls=0.0, anchor="start", cls="", extra=""):
        self.used.setdefault(font, set()).update(s)
        w = width(s, font, size, ls)
        a = f' text-anchor="{anchor}"' if anchor != "start" else ""
        c = f' class="{cls}"' if cls else ""
        l = f' letter-spacing="{ls}"' if ls else ""
        self.parts.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="@{font}@" font-size="{size}" fill="{fill}"{l}{a}{c}{extra}>{escape(s)}</text>')
        return w
    def save(self, name):
        tag = name.replace(".svg", "")
        faces = "".join(font_face(f, c, f + tag) for f, c in self.used.items())
        body = "".join(self.parts)
        for f in FONTS: body = body.replace(f"@{f}@", f + tag)
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" role="img">'
               f'<title>{escape(self.title)}</title><style>{faces}text{{font-kerning:none;white-space:pre}}{"".join(self.css)}</style>'
               f'<defs>{"".join(self.defs)}</defs>{body}</svg>')
        (OUT / name).write_text(svg, encoding="utf-8")
        print(f"{name:14s} {len(svg)/1024:6.1f} KB")

def cut(x, y, w, h, c, corners="tr"):
    p = []
    p += [(x, y)] if "tl" not in corners else [(x, y + c), (x + c, y)]
    p += [(x + w, y)] if "tr" not in corners else [(x + w - c, y), (x + w, y + c)]
    p += [(x + w, y + h)] if "br" not in corners else [(x + w, y + h - c), (x + w - c, y + h)]
    p += [(x, y + h)] if "bl" not in corners else [(x + c, y + h), (x, y + h - c)]
    return " ".join(f"{a:.1f},{b:.1f}" for a, b in p)

SCAN = '<pattern id="scan" width="4" height="3" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#000" opacity=".35"/></pattern>'

def frame(s, W, H, c=22):
    s.define(SCAN)
    s.add(f'<polygon points="{cut(1,1,W-2,H-2,c,"tr")}" fill="{BG}" stroke="{RED}" stroke-opacity=".55" stroke-width="1.5"/>')

def finish(s, W, H, c=22):
    s.add(f'<polygon points="{cut(1,1,W-2,H-2,c,"tr")}" fill="url(#scan)" opacity=".45"/>')

def glitch(s, name, period=5.0):
    s.style(f".{name}a{{animation:{name}a {period}s steps(1) infinite}}.{name}b{{animation:{name}b {period}s steps(1) infinite}}"
            f"@keyframes {name}a{{0%,86%{{opacity:0}}87%{{opacity:.9;transform:translate(-4px,0);clip-path:inset(10% 0 60% 0)}}"
            f"90%{{opacity:.9;transform:translate(3px,0);clip-path:inset(55% 0 15% 0)}}93%,100%{{opacity:0}}}}"
            f"@keyframes {name}b{{0%,86%{{opacity:0}}87%{{opacity:.9;transform:translate(4px,0);clip-path:inset(60% 0 8% 0)}}"
            f"90%{{opacity:.9;transform:translate(-3px,0);clip-path:inset(12% 0 66% 0)}}93%,100%{{opacity:0}}}}")

def glitch_text(s, x, y, txt, font, size, ls=0, anchor="start", name="g"):
    glitch(s, name)
    s.text(x, y, txt, font, size, CYAN, ls=ls, anchor=anchor, cls=name + "a")
    s.text(x, y, txt, font, size, RED, ls=ls, anchor=anchor, cls=name + "b")
    return s.text(x, y, txt, font, size, WHITE, ls=ls, anchor=anchor)

def fmt_date(iso):
    d = dt.date.fromisoformat(iso); return f"{d.day} {d.strftime('%b').upper()}"

def per(v): return f"{v:.2f}" if v < .1 else f"{v:.1f}"

def kt(*xs): return ";".join(f"{min(1,max(0,x)):.4f}" for x in xs)

# ============================================================ 1. anomaly scan
def scan(D, today):
    W, H = 840, 414
    title = (f"Anomaly scan of my GitHub contribution calendar: {D['total']} contributions on {D['active']} active days in the last year. "
             f"Drift detected on {fmt_date(D['drift']['date'])}: {per(D['drift']['before'])} to {per(D['drift']['after'])} contributions per day. "
             + " ".join(f"Anomaly {sc:.2f}: {c} contributions on {fmt_date(D['days'][i]['date'])}." for i, c, sc in D["anomalies"]))
    s = SVG(W, H, title); frame(s, W, H)
    s.define('<radialGradient id="glow" cx="30%" cy="-20%" r="80%"><stop offset="0" stop-color="#253ca8" stop-opacity=".45"/><stop offset="1" stop-color="#253ca8" stop-opacity="0"/></radialGradient>')
    s.add(f'<polygon points="{cut(1,1,W-2,H-2,22,"tr")}" fill="url(#glow)"/>')
    glitch_text(s, 28, 56, "ANKUSH MANHAS", "orb9", 34, ls=1.2, name="nm")
    x = 30
    x += s.text(x, 82, "AI/ML ENGINEER ", "raj7", 15, RED, ls=2.6)
    x += s.text(x, 82, "// ", "raj7", 15, CYAN, ls=2.6)
    s.text(x, 82, "I BUILD FRAUD DETECTORS. THIS ONE WATCHES MY GITHUB.", "raj7", 15, RED, ls=2.6)
    lw_ = width("LIVE SCAN", "mono", 11, 1.2)
    s.add(f'<circle cx="{W-28-lw_-10:.1f}" cy="27" r="3.5" fill="{GREEN}"><animate attributeName="opacity" values="1;.2;1" dur="1.4s" repeatCount="indefinite"/></circle>')
    s.text(W - 28, 31, "LIVE SCAN", "mono", 11, GREEN, ls=1.2, anchor="end")
    s.text(W - 28, 48, "@" + USER.lower(), "mono", 10.5, DIM, ls=.4, anchor="end")
    s.text(W - 28, 63, f"UPDATED {today.day} {today.strftime('%b').upper()} {today.year}", "mono", 10.5, DIM, ls=.8, anchor="end")

    # grid geometry
    x0, y0, P, C = 58, 156, 14, 10
    weeks = D["weeks"]; ncol = len(weeks)
    gx = lambda col: x0 + col * P
    gy = lambda row: y0 + row * P
    for row, lab in ((1, "MON"), (3, "WED"), (5, "FRI")):
        s.text(x0 - 10, gy(row) + 9, lab, "mono", 9, DIM, anchor="end")
    seen = set()
    for col, w in enumerate(weeks):
        d0 = dt.date.fromisoformat(w["contributionDays"][0]["date"])
        m = d0.strftime("%b").upper()
        if d0.day <= 7 and m not in seen and col < ncol - 1:
            seen.add(m); s.text(gx(col), y0 - 10, m, "mono", 9, DIM)
    CYC, SWEEP = 11.0, 5.0         # seconds per loop, seconds for the beam to cross
    t_of = lambda col: (col + .5) / ncol * SWEEP / CYC      # fraction of the loop when the beam reaches a column
    def level(c):
        return 0 if c == 0 else 1 if c <= 2 else 2 if c <= 4 else 3 if c <= 7 else 4
    lit, dim = [], []
    idx = {}
    k = 0
    for col, w in enumerate(weeks):
        for d in w["contributionDays"]:
            idx[k] = (col, d["weekday"]); k += 1
            x, y, c = gx(col), gy(d["weekday"]), d["contributionCount"]
            lv = level(c)
            if lv == 0:
                dim.append(f'<rect x="{x+4}" y="{y+4}" width="2" height="2" fill="{DIM}" opacity=".35"/>')
            else:
                op = [0, .35, .55, .8, 1][lv]
                dim.append(f'<rect x="{x}" y="{y}" width="{C}" height="{C}" fill="{CYAN}" opacity=".12"/>')
                glow = ' style="filter:drop-shadow(0 0 4px #5EF6FF)"' if lv >= 3 else ""
                lit.append(f'<rect x="{x}" y="{y}" width="{C}" height="{C}" fill="{CYAN}" opacity="{op}"{glow}/>')
    s.add("".join(dim))
    gw = ncol * P
    # reveal the lit grid with the beam
    reveal = f'values="0;{gw:.0f};{gw:.0f};0" keyTimes="0;{SWEEP/CYC:.4f};{(CYC-.5)/CYC:.4f};1"'
    s.define(f'<clipPath id="rv"><rect x="{x0-2}" y="{y0-20}" height="{H}" width="0"><animate attributeName="width" {reveal} dur="{CYC}s" repeatCount="indefinite"/></rect></clipPath>')
    s.add(f'<g clip-path="url(#rv)">{"".join(lit)}</g>')

    # weekly signal line, revealed with the beam
    wt = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in weeks]
    mx = max(wt) or 1
    sy0, sh = y0 + 7 * P + 46, 40
    pts = " ".join(f"{gx(i)+C/2:.1f},{sy0 - v/mx*sh:.1f}" for i, v in enumerate(wt))
    s.add(f'<line x1="{x0}" y1="{sy0}" x2="{x0+gw}" y2="{sy0}" stroke="{DIM}" stroke-opacity=".3"/>')
    s.text(x0 - 10, sy0 - sh + 8, "WEEK", "mono", 8.5, DIM, anchor="end")
    s.add(f'<g clip-path="url(#rv)"><polyline points="{pts}" fill="none" stroke="{CYAN}" stroke-width="1.6" stroke-linejoin="round" style="filter:drop-shadow(0 0 3px #5EF6FF)"/></g>')

    # drift marker
    dcol = idx[D["drift"]["index"]][0]
    dx = gx(dcol) - 2; td = t_of(dcol)
    show = lambda t: f'<animate attributeName="opacity" values="0;0;1;1;0" keyTimes="{kt(0,t,t+.01,(CYC-.5)/CYC,1)}" dur="{CYC}s" repeatCount="indefinite"/>'
    s.add(f'<g opacity="0">{show(td)}')
    s.add(f'<line x1="{dx}" y1="{y0-26}" x2="{dx}" y2="{sy0+6}" stroke="{RED}" stroke-width="1.5" stroke-dasharray="4 3"/>')
    lab = f"DRIFT DETECTED · {fmt_date(D['drift']['date'])}"
    sub = f"{per(D['drift']['before'])} > {per(D['drift']['after'])} PER DAY"
    lw = max(width(lab, "mono", 10, .8), width(sub, "mono", 10, .8)) + 16
    lx = dx - lw - 6 if dx + lw + 6 > x0 + gw else dx + 6
    s.add(f'<rect x="{lx:.1f}" y="{y0-44}" width="{lw:.1f}" height="33" fill="{BG}" stroke="{RED}"/>')
    s.text(lx + 8, y0 - 30, lab, "mono", 10, RED, ls=.8)
    s.text(lx + 8, y0 - 16, sub, "mono", 10, TEXT, ls=.8)
    s.add("</g>")

    # anomalies: box on the cell, leader line down to a label row
    an = sorted(D["anomalies"], key=lambda a: idx[a[0]][0])
    ly = sy0 + 30
    slots = []
    lab_w = 188
    for j, (i, c, sc) in enumerate(an):
        col, row = idx[i]
        want = gx(col) + C / 2 - lab_w / 2
        x = max(x0 - 30, min(want, x0 + gw - lab_w))
        if slots and x < slots[-1] + lab_w + 8: x = slots[-1] + lab_w + 8
        slots.append(x)
    # push back left if the last label ran off the right edge
    over = slots[-1] + lab_w - (W - 24) if slots else 0
    if over > 0: slots = [x - over for x in slots]
    for (i, c, sc), lx in zip(an, slots):
        col, row = idx[i]; cx, cy = gx(col), gy(row); t = t_of(col)
        s.add(f'<g opacity="0">{show(t)}')
        s.add(f'<rect x="{cx-3}" y="{cy-3}" width="{C+6}" height="{C+6}" fill="none" stroke="{RED}" stroke-width="1.8" style="filter:drop-shadow(0 0 4px #F75049)"/>')
        s.add(f'<path d="M{cx+C/2} {cy+C+3} V{ly-14} H{lx+lab_w/2} V{ly-4}" stroke="{RED}" stroke-opacity=".7" fill="none" stroke-dasharray="3 2"/>')
        s.add(f'<polygon points="{cut(lx,ly-4,lab_w,34,8,"tr")}" fill="{RED}" fill-opacity=".14" stroke="{RED}"/>')
        s.text(lx + 9, ly + 10, f"ANOMALY {sc:.2f}", "mono", 10.5, RED, ls=1)
        s.text(lx + 9, ly + 24, f"{c} contributions · {fmt_date(D['days'][i]['date'])}", "raj5", 13, TEXT)
        s.add("</g>")

    # the beam
    s.add(f'<g><rect x="{x0}" y="{y0-18}" width="2" height="{sy0-y0+24}" fill="{CYAN}" style="filter:drop-shadow(0 0 6px #5EF6FF)">'
          f'<animate attributeName="x" values="{x0};{x0+gw};{x0+gw}" keyTimes="0;{SWEEP/CYC:.4f};1" dur="{CYC}s" repeatCount="indefinite"/>'
          f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;{SWEEP/CYC:.4f};{SWEEP/CYC+.01:.4f};1" dur="{CYC}s" repeatCount="indefinite"/></rect>'
          f'<rect x="{x0-40}" y="{y0-18}" width="40" height="{sy0-y0+24}" fill="{CYAN}" opacity=".08">'
          f'<animate attributeName="x" values="{x0-40};{x0+gw-40};{x0+gw-40}" keyTimes="0;{SWEEP/CYC:.4f};1" dur="{CYC}s" repeatCount="indefinite"/>'
          f'<animate attributeName="opacity" values=".1;.1;0;0" keyTimes="0;{SWEEP/CYC:.4f};{SWEEP/CYC+.01:.4f};1" dur="{CYC}s" repeatCount="indefinite"/></rect></g>')
    foot = (f"{D['total']} CONTRIBUTIONS · {D['active']} ACTIVE DAYS · LONGEST STREAK {D['longest']} · "
            f"BUSIEST DAY {D['busiest']}")
    s.text(28, H - 18, foot, "mono", 10, DIM, ls=.6)
    s.text(W - 28, H - 18, "SCORE = HEIGHT ABOVE YEARLY MEAN, 0 TO 1", "mono", 9, "#6a6066", ls=.4, anchor="end")
    finish(s, W, H)
    s.save("scan.svg")

# ============================================================ 2. pipeline
def ago(pushed, now):
    d = (now - pushed).days
    if d < 1: return "TODAY"
    if d < 14: return f"{d}D AGO"
    if d < 60: return f"{d//7}W AGO"
    return f"{d//30}MO AGO"

def pipeline(D, now):
    repos = D["repos"]
    W = 840; rows_y = 196; rh = 30
    H = rows_y + 30 + rh * len(repos) + 34
    s = SVG(W, H, "My public repositories as a live stream: " + "; ".join(
        f"{r['name']}, {r['lang']}, {r['commits']} commits, pushed {ago(r['pushed'], now).lower()}" for r in repos))
    frame(s, W, H)
    s.text(28, 40, "REPO STREAM", "orb7", 17, WHITE, ls=3)
    s.text(212, 40, "// MY REPOSITORIES, RUN THROUGH THE SAME PIPELINE AS MY FRAUD SYSTEM", "mono", 10.5, DIM, ls=.4)
    stages = [("GIT PUSH", "producer"), ("KAFKA", "topic: repos"), ("REDIS", "repo memory"), ("FASTAPI", "/score"), ("README", "this page")]
    n = len(stages); sw, sh_ = 116, 46
    gap = (W - 56 - n * sw) / (n - 1)
    py = 76
    xs = [28 + i * (sw + gap) for i in range(n)]
    cy = py + sh_ / 2
    bus = py + sh_ + 16
    s.add(f'<line x1="{xs[0]+sw}" y1="{cy}" x2="{xs[-1]}" y2="{cy}" stroke="{RED}" stroke-opacity=".45" stroke-width="2"/>')
    s.add(f'<line x1="{xs[0]+sw/2}" y1="{bus}" x2="{xs[-1]+sw/2}" y2="{bus}" stroke="{CYAN}" stroke-opacity=".25" stroke-width="2"/>')
    for x in xs: s.add(f'<line x1="{x+sw/2}" y1="{py+sh_}" x2="{x+sw/2}" y2="{bus}" stroke="{CYAN}" stroke-opacity=".35"/>')
    for i, (name, sub) in enumerate(stages):
        x = xs[i]
        s.add(f'<polygon points="{cut(x,py,sw,sh_,10,"tr")}" fill="{BG}" stroke="{CYAN if i in (1,2,3) else RED}" stroke-width="1.5"/>')
        s.text(x + sw / 2, py + 21, name, "raj7", 16, WHITE, ls=2, anchor="middle")
        s.text(x + sw / 2, py + 36, sub, "mono", 9.5, DIM, anchor="middle")
    # packets: one per repo, staggered
    CYC = 9.0
    path = f"M{xs[0]+sw/2},{bus} L{xs[-1]+sw/2},{bus}"
    for j, r in enumerate(repos):
        a = j / len(repos) * .82; b = a + .3
        lab = r["name"][:16]
        w = width(lab, "mono", 9, .3) + 10
        s.add(f'<g opacity="0"><animateMotion path="{path}" keyPoints="0;0;1;1" keyTimes="{kt(0,a,b,1)}" calcMode="linear" dur="{CYC}s" repeatCount="indefinite"/>'
              f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="{kt(0,a,a+.01,b-.01,b,1)}" dur="{CYC}s" repeatCount="indefinite"/>'
              f'<rect x="{-w/2:.1f}" y="7" width="{w:.1f}" height="14" fill="{BG}" stroke="{CYAN}" stroke-opacity=".6"/>')
        s.text(0, 17, lab, "mono", 9, CYAN, ls=.3, anchor="middle")
        s.add(f'<rect x="-4" y="-4" width="8" height="8" fill="{CYAN}" style="filter:drop-shadow(0 0 5px #5EF6FF)"/></g>')
    # dashboard table
    cols = [(40, "REPOSITORY"), (300, "LANGUAGE"), (420, "COMMITS"), (636, "LAST PUSH"), (812, "STATE")]
    s.add(f'<rect x="24" y="{rows_y-6}" width="{W-48}" height="26" fill="{RED}" fill-opacity=".12"/>')
    for x, lab in cols:
        s.text(x, rows_y + 11, lab, "mono", 10, RED, ls=1.2, anchor="end" if lab == "STATE" else "start")
    mx = max((r["commits"] for r in repos), default=1) or 1
    for j, r in enumerate(repos):
        y = rows_y + 30 + j * rh
        age = (now - r["pushed"]).days
        state, col = ("ACTIVE", GREEN) if age <= 7 else ("WARM", GOLD) if age <= 30 else ("COLD", GREY)
        t = .08 + j * .05
        s.add(f'<g opacity="0"><animate attributeName="opacity" values="0;0;1;1" keyTimes="0;{t:.3f};{t+.03:.3f};1" dur="12s" fill="freeze" repeatCount="1"/>'
              f'<set attributeName="opacity" to="1" begin="12s"/>')
        if j % 2 == 0: s.add(f'<rect x="24" y="{y-6}" width="{W-48}" height="{rh}" fill="#ffffff" fill-opacity=".025"/>')
        s.text(40, y + 13, r["name"], "raj7", 15.5, WHITE, ls=.3)
        s.text(300, y + 13, r["lang"].upper(), "mono", 10.5, CYAN, ls=.6)
        bw = 150 * r["commits"] / mx
        s.add(f'<rect x="420" y="{y+3}" width="150" height="9" fill="{RED}" fill-opacity=".12"/>'
              f'<rect x="420" y="{y+3}" width="0" height="9" fill="{RED}"><animate attributeName="width" from="0" to="{bw:.1f}" begin="{t*12+.2:.2f}s" dur=".8s" fill="freeze"/></rect>')
        s.text(578, y + 13, str(r["commits"]), "mono", 10.5, TEXT)
        s.text(636, y + 13, ago(r["pushed"], now), "mono", 10.5, TEXT, ls=.6)
        tw = width(state, "mono", 10, 1.2) + 12
        s.add(f'<rect x="{812-tw:.1f}" y="{y}" width="{tw:.1f}" height="16" fill="{col}" fill-opacity=".9"/>')
        s.text(812 - 6, y + 12, state, "mono", 10, BG, ls=1.2, anchor="end")
        s.add("</g>")
    s.text(28, H - 16, f"{len(repos)} PUBLIC REPOSITORIES · {sum(r['commits'] for r in repos)} COMMITS ON MAIN BRANCHES · ACTIVE = PUSHED IN THE LAST 7 DAYS",
           "mono", 9.5, DIM, ls=.5)
    finish(s, W, H)
    s.save("pipeline.svg")

# ============================================================ 3. model card
def model(D, today):
    W, H = 840, 470
    s = SVG(W, H, "Model card for Ankush Manhas, AI/ML engineer. Evaluation: fraud detection finds 199 frauds in the top 1,000 alerts against about 1 for random; "
                  "3 of 3 expert AI evaluation tasks accepted at Handshake AI; crop yield error 2.04 against a 107.63 baseline; used car price R squared 0.94 against 0.79.")
    frame(s, W, H)
    tw_ = glitch_text(s, 28, 46, "MODEL CARD", "orb9", 24, ls=2, name="mc")
    s.text(28 + tw_ + 18, 45, f"ankush-manhas · v{today.year}.{today.month:02d} · AI/ML engineer", "mono", 11, DIM, ls=.4)
    s.add(f'<rect x="28" y="60" width="{W-56}" height="1" fill="{RED}" opacity=".4"/>')
    # left column
    lx, lw = 28, 360
    sections = [
        ("INTENDED USE", "AI/ML engineer, AI trainer and data roles. Based in Punjab, India; open to Bengaluru, Gurugram and remote."),
        ("TRAINING DATA", f"B.Tech Computer Science, Chandigarh University (2026). Daily DSA in Python. {D['total']} GitHub contributions in the last year."),
        ("METHOD", "Build a weak baseline first, measure the error for each group, fix what the breakdown shows. Remove features that hurt, even strong ones."),
        ("LIMITATIONS", "Early career and still fine-tuning on production-scale systems. Feedback welcome."),
    ]
    y = 92
    for head, body in sections:
        s.text(lx, y, head, "mono", 10.5, RED, ls=1.4)
        y += 18
        for ln in wrap(body, "raj5", 15, lw):
            s.text(lx, y, ln, "raj5", 15, "#d6cacc"); y += 19
        y += 14
    s.add(f'<rect x="{lx+lw+22}" y="80" width="1" height="{H-120}" fill="{RED}" opacity=".3"/>')
    # right column: evaluation bars
    rx = lx + lw + 46; rw = W - 28 - rx
    s.text(rx, 92, "EVALUATION RESULTS", "mono", 10.5, RED, ls=1.4)
    evals = [
        ("Fraud detection", "frauds found in the top 1,000 alerts", [("model", 199, 199, "199"), ("random", 1, 199, "about 1")]),
        ("AI evaluation tasks · Handshake AI", "expert tasks accepted after multi-stage review", [("accepted", 3, 3, "3 / 3")]),
        ("Crop yield", "mean absolute error, tonnes per hectare (lower is better)", [("baseline", 107.63, 107.63, "107.63"), ("model", 2.04, 107.63, "2.04")]),
        ("Used car price", "R squared on test data (higher is better)", [("baseline", .79, 1, "0.79"), ("model", .94, 1, "0.94")]),
    ]
    y = 118; k = 0
    for name, sub, bars in evals:
        s.text(rx, y, name, "raj7", 16, WHITE, ls=.3)
        s.text(rx, y + 15, sub, "raj5", 12.5, DIM)
        y += 28
        for lab, v, mx, txt in bars:
            good = lab in ("model", "accepted")
            col = CYAN if good else GREY
            s.text(rx, y + 9, lab.upper(), "mono", 9, col if good else DIM, ls=.6)
            bx = rx + 76; full = rw - 76 - 64
            w = max(2, full * v / mx)
            glow = ' style="filter:drop-shadow(0 0 4px #5EF6FF)"' if good else ""
            s.add(f'<rect x="{bx}" y="{y}" width="{full:.1f}" height="11" fill="{col}" fill-opacity=".1"/>'
                  f'<rect x="{bx}" y="{y}" width="0" height="11" fill="{col}" fill-opacity="{.95 if good else .45}"{glow}>'
                  f'<animate attributeName="width" values="0;0;{w:.1f};{w:.1f};0" keyTimes="0;{.04+k*.04:.3f};{.14+k*.04:.3f};.94;1" dur="10s" repeatCount="indefinite"/></rect>')
            s.text(rx + rw, y + 10, txt, "orb7", 11.5, col if good else DIM, anchor="end")
            y += 19; k += 1
        y += 14
    s.text(28, H - 18, "THE NUMBERS ON THE RIGHT COME FROM MY PROJECTS; THE GITHUB COUNTS REFRESH DAILY.", "mono", 9.5, "#6a6066", ls=.4)
    finish(s, W, H)
    s.save("model.svg")

if __name__ == "__main__":
    now = dt.datetime.now(dt.timezone.utc)
    D = analyse(fetch())
    scan(D, now.date()); pipeline(D, now); model(D, now.date())
