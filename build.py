"""Builds the animated SVG cards. Standard library only."""
import json, os, random, urllib.request
from xml.sax.saxutils import escape

C = json.load(open("config.json", encoding="utf-8"))
ICONS = json.load(open("icons.json"))
STATIC = os.getenv("STATIC") == "1"
THEMES = {
    "dark":  dict(bg="#0d1117", fg="#f0f6fc", mute="#8b949e", red="#ff2d2d", box="#161b22",
                  lv=["#1c1f26", "#4a0d0d", "#8b1414", "#c81e1e", "#ff2d2d"]),
    "light": dict(bg="#ffffff", fg="#1f2328", mute="#656d76", red="#d11a1a", box="#f6f8fa",
                  lv=["#ebedf0", "#ffc9c9", "#ff8787", "#f03e3e", "#b11212"]),
}
FONT = {
 "A":"01110 10001 10001 11111 10001 10001 10001","B":"11110 10001 11110 10001 10001 10001 11110",
 "C":"01111 10000 10000 10000 10000 10000 01111","D":"11110 10001 10001 10001 10001 10001 11110",
 "E":"11111 10000 10000 11110 10000 10000 11111","F":"11111 10000 10000 11110 10000 10000 10000",
 "G":"01111 10000 10000 10111 10001 10001 01111","H":"10001 10001 10001 11111 10001 10001 10001",
 "I":"11111 00100 00100 00100 00100 00100 11111","J":"00111 00010 00010 00010 00010 10010 01100",
 "K":"10001 10010 10100 11000 10100 10010 10001","L":"10000 10000 10000 10000 10000 10000 11111",
 "M":"10001 11011 10101 10101 10001 10001 10001","N":"10001 11001 10101 10011 10001 10001 10001",
 "O":"01110 10001 10001 10001 10001 10001 01110","P":"11110 10001 10001 11110 10000 10000 10000",
 "Q":"01110 10001 10001 10001 10101 10010 01101","R":"11110 10001 10001 11110 10100 10010 10001",
 "S":"01111 10000 10000 01110 00001 00001 11110","T":"11111 00100 00100 00100 00100 00100 00100",
 "U":"10001 10001 10001 10001 10001 10001 01110","V":"10001 10001 10001 10001 10001 01010 00100",
 "W":"10001 10001 10001 10101 10101 11011 10001","X":"10001 10001 01010 00100 01010 10001 10001",
 "Y":"10001 10001 01010 00100 00100 00100 00100","Z":"11111 00001 00010 00100 01000 10000 11111",
 " ":"00000 00000 00000 00000 00000 00000 00000"}

def text(x, y, s, fill, size=14, bold=False, anchor="start"):
    return (f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" text-anchor="{anchor}" '
            f'font-weight="{700 if bold else 400}">{escape(str(s))}</text>')

def sq(x, y, s, fill, delay=None):
    a = "" if delay is None else f' class="s" style="animation-delay:{delay:.2f}s"'
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{s}" height="{s}" rx="2" fill="{fill}"{a}/>'

def card(name, mode, w, h, body):
    css = "" if STATIC else (".s{animation:b 12s ease-out infinite both}"
        "@keyframes b{0%{opacity:0}6%{opacity:1}92%{opacity:1}100%{opacity:0}}"
        "@media (prefers-reduced-motion:reduce){.s{animation:none}}")
    T = THEMES[mode]
    open(f"assets/{name}-{mode}.svg", "w", encoding="utf-8").write(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"><style>{css}</style>'
        f'<rect width="{w}" height="{h}" rx="10" fill="{T["bg"]}"/>{body}</svg>')

def title(T, y, name, cmd):
    return sq(24, y-12, 12, T["red"]) + text(46, y, name, T["fg"], 18, True) + text(56+len(name)*11, y, cmd, T["mute"], 13)

def header(T, m):
    name = "".join(ch for ch in C["name"].upper() if ch in FONT) or "DEV"
    cell = min(22, 820 // (len(name)*6-1))
    x0 = (900 - cell*(len(name)*6-1)) / 2
    out = ""
    for i, ch in enumerate(name):
        for r, row in enumerate(FONT[ch].split()):
            for c, bit in enumerate(row):
                if bit == "1":
                    out += sq(x0+(i*6+c)*cell, 34+r*cell, cell-3, T["lv"][random.choice([3, 4, 4])], random.random()*1.6)
    y = 34 + 7*cell
    out += text(450, y+36, C["tagline"], T["fg"], 17, True, "middle")
    out += text(450, y+62, C["location"], T["mute"], 13, False, "middle")
    card("header", m, 900, y+86, out)

def about(T, m):
    n = len(C["about"])
    out = title(T, 36, "about", "git log --graph") + f'<path d="M38 68V{68+(n-1)*30}" stroke="{T["red"]}" stroke-width="2"/>'
    for i, (ref, msg) in enumerate(C["about"]):
        y = 68 + i*30
        h = "%07x" % random.getrandbits(28)
        label = f"({ref}) " if ref else ""
        out += sq(32, y-6, 12, T["red"], i*.3)
        out += (f'<g class="s" style="animation-delay:{i*.3:.2f}s">' + text(60, y+5, h, T["mute"], 13)
                + f'<text x="130" y="{y+5}" font-size="14" fill="{T["fg"]}"><tspan fill="{T["red"]}">{escape(label)}</tspan>{escape(msg)}</text></g>')
    card("about", m, 900, 68+n*30, out)

def stack(T, m):
    out = title(T, 36, "stack", f'ls ~/stack | wc -l  {len(C["stack"])}')
    for i, (n, color) in enumerate(C["stack"]):
        x, y = 24 + (i % 5)*172, 58 + (i//5)*104
        out += f'<g class="s" style="animation-delay:{i*.15:.2f}s"><rect x="{x}" y="{y}" width="160" height="92" rx="8" fill="{T["box"]}"/>'
        if n in ICONS:
            out += f'<path transform="translate({x+62},{y+16}) scale(1.5)" d="{ICONS[n]}" fill="{color}"/>'
        out += text(x+80, y+76, n, T["fg"], 13, True, "middle") + "</g>"
    card("stack", m, 900, 58 + ((len(C["stack"])+4)//5)*104 + 14, out)

def fetch():
    token, user = os.getenv("GITHUB_TOKEN"), os.getenv("GITHUB_REPOSITORY_OWNER")
    if not (token and user):
        return None
    q = """query($u:String!){user(login:$u){
      contributionsCollection{totalCommitContributions contributionCalendar{totalContributions weeks{contributionDays{contributionCount weekday}}}}
      pullRequests{totalCount} issues{totalCount}
      repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){totalCount nodes{stargazerCount
        languages(first:10){edges{size node{name}}}}}}}"""
    req = urllib.request.Request("https://api.github.com/graphql",
        json.dumps({"query": q, "variables": {"u": user}}).encode(), {"Authorization": "bearer " + token})
    res = json.load(urllib.request.urlopen(req, timeout=30))
    if res.get("errors"):
        raise SystemExit(res["errors"])
    return res["data"]["user"]

def stats(T, m, u):
    out = title(T, 36, "stats", "" if u else "waiting for first run")
    labels = ["commits", "PRs", "issues", "stars", "repos"]
    vals, langs = [0]*5, {}
    if u:
        r = u["repositories"]
        vals = [u["contributionsCollection"]["totalCommitContributions"], u["pullRequests"]["totalCount"],
                u["issues"]["totalCount"], sum(n["stargazerCount"] for n in r["nodes"]), r["totalCount"]]
        for n in r["nodes"]:
            for e in n["languages"]["edges"]:
                langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    top = max(vals) or 1
    for i, (l, v) in enumerate(zip(labels, vals)):
        x = 36 + i*92
        blocks = max(1, round(v/top*10)) if v else 0
        for b in range(blocks):
            out += f'<rect class="s" style="animation-delay:{i*.2+b*.08:.2f}s" x="{x}" y="{190-b*11}" width="46" height="9" rx="2" fill="{T["red"]}"/>'
        out += text(x+23, 190-blocks*11, v if u else "-", T["fg"], 15, True, "middle") + text(x+23, 222, l, T["mute"], 12, False, "middle")
    out += text(530, 66, "Languages", T["fg"], 14, True)
    total = sum(langs.values()) or 1
    top5 = sorted(langs.items(), key=lambda k: -k[1])[:5]
    cells = []
    for i, (_, s) in enumerate(top5):
        cells += [T["lv"][4-i] if i < 4 else T["mute"]] * round(s/total*100)
    cells = (cells + [T["lv"][0]]*100)[:100]
    for i, col in enumerate(cells):
        out += sq(530 + (i % 10)*15, 80 + (i//10)*15, 12, col, (i % 10 + i//10)*.08)
    for i, (n, s) in enumerate(top5):
        y = 94 + i*26
        out += sq(704, y-10, 10, T["lv"][4-i] if i < 4 else T["mute"]) + text(722, y, n[:11], T["fg"], 12) + text(876, y, f"{s/total:.0%}", T["mute"], 12, False, "end")
    card("stats", m, 900, 250, out)

def streak(T, m, u):
    out = title(T, 36, "streak", "" if u else "waiting for first run")
    weeks, total, cur, best = [], "-", "-", "-"
    if u:
        cal = u["contributionsCollection"]["contributionCalendar"]
        weeks, total = cal["weeks"], cal["totalContributions"]
        counts = [d["contributionCount"] for w in weeks for d in w["contributionDays"]]
        run = best = 0
        for c in counts:
            run = run+1 if c else 0
            best = max(best, run)
        tail = counts if counts and counts[-1] else counts[:-1]  # today may still be empty
        cur = 0
        for c in reversed(tail):
            if not c: break
            cur += 1
    grid = {(i, d["weekday"]): d["contributionCount"] for i, w in enumerate(weeks) for d in w["contributionDays"]}
    for w in range(53):
        for d in range(7):
            if weeks and (w, d) not in grid: continue
            c = grid.get((w, d), 0)
            lv = 0 if not c else min(4, 1 + c//3)
            out += sq(24 + w*13, 62 + d*13, 11, T["lv"][lv], w*.04 + d*.03)
    for i, (v, l) in enumerate([(total, "contributions"), (cur, "day streak"), (best, "longest")]):
        out += text(740, 76 + i*36, v, T["red"] if i == 0 else T["fg"], 20, True) + text(796, 76 + i*36, l, T["mute"], 11)
    card("streak", m, 900, 176, out)

def projects(T, m):
    for p in C["projects"]:
        out = sq(20, 22, 12, T["red"]) + text(42, 34, p["repo"], T["red"], 16, True)
        for i, line in enumerate(p["desc"]):
            out += text(20, 66+i*20, line, T["fg"], 13)
        out += text(20, 122, p["tags"], T["mute"], 12)
        for i in range(8):
            out += sq(320 + i*13, 112, 10, T["lv"][1 + i % 4], i*.2)
        card(p["file"], m, 440, 140, out)

def footer(T, m):
    out = title(T, 34, "git push origin main", "")
    for i in range(64):
        out += sq(24 + i*13.4, 50, 11, T["red"], i*.06)
    out += text(24, 86, "Writing objects: 100%, done.", T["mute"], 12)
    card("footer", m, 900, 104, out)

def pic(n, w="100%"):
    return (f'<picture><source media="(prefers-color-scheme: light)" srcset="assets/{n}-light.svg">'
            f'<img src="assets/{n}-dark.svg" width="{w}" alt="{n}"></picture>')

def readme():
    user = os.getenv("GITHUB_REPOSITORY_OWNER")
    lines = [pic(n) for n in ["header", "about", "stack", "stats", "streak"]]
    items = []
    for p in C["projects"]:
        url = p.get("url") or (f'https://github.com/{user}/{p["repo"]}' if user else "")
        img = pic(p["file"], "49%")
        items.append(f'<a href="{url}">{img}</a>' if url else img)
    lines += ["\n".join(items), pic("footer")]
    open("README.md", "w", encoding="utf-8").write("\n\n".join(lines) + "\n")

os.makedirs("assets", exist_ok=True)
data = fetch()
for mode, T in THEMES.items():
    random.seed(7)
    header(T, mode); about(T, mode); stack(T, mode); stats(T, mode, data); streak(T, mode, data); projects(T, mode); footer(T, mode)
readme()
