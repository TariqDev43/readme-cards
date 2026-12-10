#!/usr/bin/env python3
"""readme-cards: animated, self-hosted GitHub profile cards.

Writes 4 SVGs you commit next to your profile README:
  stats.svg      6 numbers that slide in
  languages.svg  top languages with a growing bar
  contrib.svg    your last 12 months as a 3D city that rises in a wave
  typing.svg     a terminal line that types your own lines (optional)

No server, no API key service, Python standard library only.
Auth: GITHUB_TOKEN env var, or a logged-in `gh` CLI.
"""
import argparse, html, datetime, json, math, os, subprocess, urllib.request

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument('--user', required=True, help='GitHub login')
p.add_argument('--out', default='assets', help='folder for the SVGs (default: assets)')
p.add_argument('--accent', default='#F40D13', help='main colour (default: #F40D13)')
p.add_argument('--hot', default='#ff7a3d', help='colour of your busiest days (default: #ff7a3d)')
p.add_argument('--bg', default='#050505', help='card background (default: #050505)')
p.add_argument('--fg', default='#f4f1ec', help='text colour (default: #f4f1ec)')
p.add_argument('--muted', default='#8a8580', help='label colour (default: #8a8580)')
p.add_argument('--line', action='append', default=[], help='a line for typing.svg (repeat; skip to not make it)')
p.add_argument('--note', default='', help='small footer text on the 3D card')
a = p.parse_args()
OUT, U = a.out, a.user
RED, HOT, BG, FG, MUTE = a.accent, a.hot, a.bg, a.fg, a.muted
os.makedirs(OUT, exist_ok=True)

def gql(q):
    tok = os.environ.get('GITHUB_TOKEN') or os.environ.get('GH_TOKEN')
    if tok:
        req = urllib.request.Request('https://api.github.com/graphql', json.dumps({'query': q}).encode(),
                                     {'Authorization': f'bearer {tok}', 'User-Agent': 'readme-cards'})
        res = json.load(urllib.request.urlopen(req, timeout=30))
    else:
        res = json.loads(subprocess.run(['gh', 'api', 'graphql', '-f', f'query={q}'], capture_output=True, text=True, check=True).stdout)
    if res.get('errors'): raise SystemExit(f"GitHub API error: {res['errors'][0].get('message')}")
    return res['data']

d = gql('{user(login:"%s"){createdAt contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount date weekday}}}} repositories(ownerAffiliations:OWNER,first:100,isFork:false){totalCount nodes{languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name color}}}}}}}' % U)['user']
cal = d['contributionsCollection']['contributionCalendar']
days = [x for w in cal['weeks'] for x in w['contributionDays']]
total = cal['totalContributions']
active = sum(1 for x in days if x['contributionCount'])
top_day = max(days, key=lambda x: x['contributionCount'])
years = max(1, datetime.date.today().year - int(d['createdAt'][:4]))
langs = {}
for n in d['repositories']['nodes']:
    for e in n['languages']['edges']:
        k = e['node']['name']; langs.setdefault(k, [0, e['node']['color'] or '#888'])[0] += e['size']
top = sorted(langs.items(), key=lambda t: -t[1][0])[:6]
tsum = sum(v[0] for _, v in top) or 1
FONT = "font-family=\"'Segoe UI',Ubuntu,'Helvetica Neue',Arial,sans-serif\""
CSS = ('<style>.up{animation:up 12s ease-out infinite both}@keyframes up{0%{opacity:0;transform:translateY(12px)}6%,88%{opacity:1;transform:none}96%,100%{opacity:0;transform:translateY(12px)}}'
       '.rise{animation:rise 12s cubic-bezier(.2,.8,.2,1) infinite both}@keyframes rise{0%{opacity:0;transform:translateY(46px)}6%,84%{opacity:1;transform:none}94%,100%{opacity:0;transform:translateY(46px)}}'
       '.glow{animation:glow 2.4s ease-in-out 2s infinite}@keyframes glow{50%{opacity:.35}}'
       '@media (prefers-reduced-motion:reduce){.up,.rise,.glow{animation:none;opacity:1;transform:none}}</style>')
def card(w, h, body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" {FONT}>{CSS}<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="14" fill="{BG}" stroke="#2a2a2a" stroke-width="2"/>{body}</svg>'
# 1 stats card
items = [(f'{total:,}', 'contributions this year'), (f'{active}', 'active days'), (f'{round(total/max(active,1))}', 'per active day'),
         (f'{d["repositories"]["totalCount"]}', 'repositories'), (f'{years}+', 'years on GitHub'), (f'{top_day["contributionCount"]}', 'best day')]
b = f'<text x="28" y="44" fill="{RED}" font-size="15" font-weight="700" letter-spacing="2">GITHUB STATS</text>'
for i, (v, l) in enumerate(items):
    x, y = 28 + (i % 3) * 156, 100 + (i // 3) * 74
    b += f'<g class="up" style="animation-delay:{0.15+i*0.12:.2f}s"><text x="{x}" y="{y}" fill="{FG}" font-size="30" font-weight="800">{v}</text><text x="{x}" y="{y+22}" fill="{MUTE}" font-size="13">{l}</text></g>'
open(os.path.join(OUT, 'stats.svg'), 'w').write(card(495, 210, b))
# 2 languages card
b = f'<text x="28" y="44" fill="{RED}" font-size="15" font-weight="700" letter-spacing="2">MOST USED LANGUAGES</text>'
x = 28
for k, (s, c) in top:
    wpx = max(3, 439 * s / tsum); b += f'<rect x="{x:.1f}" y="62" width="{wpx:.1f}" height="10" fill="{c}"/>'; x += wpx
b = b.replace('<rect x="28', '<rect rx="0" x="28', 1)
i0 = b.index('<rect rx="0"'); b = b[:i0] + '<clipPath id="bar"><rect x="28" y="60" width="0" height="14"><animate attributeName="width" values="0;439;439;0;0" keyTimes="0;0.1;0.86;0.95;1" begin="0.2s" dur="12s" repeatCount="indefinite" calcMode="spline" keySplines=".2 .8 .2 1;0 0 1 1;.4 0 .6 1;0 0 1 1"/></rect></clipPath><g clip-path="url(#bar)">' + b[i0:] + '</g>'
for i, (k, (s, c)) in enumerate(top):
    x, y = 28 + (i % 2) * 230, 104 + (i // 2) * 30
    b += f'<g class="up" style="animation-delay:{0.6+i*0.1:.2f}s"><circle cx="{x+6}" cy="{y-5}" r="6" fill="{c}"/><text x="{x+20}" y="{y}" fill="{FG}" font-size="15" font-weight="600">{k}</text><text x="{x+200}" y="{y}" fill="{MUTE}" font-size="14" text-anchor="end">{100*s/tsum:.1f}%</text></g>'
open(os.path.join(OUT, 'languages.svg'), 'w').write(card(495, 210, b))
def shade(hexc, f):
    r, g, bb = (int(hexc[i:i+2], 16) for i in (1, 3, 5)); return '#%02x%02x%02x' % tuple(int(v * f) for v in (r, g, bb))
# 3 isometric contribution city
cnts = sorted(x['contributionCount'] for x in days if x['contributionCount'])
mx = cnts[int(len(cnts) * 0.95) - 1] if cnts else 1
sx, sy, ox, oy = 11, 6.2, 60, 60
pal = ['#1b1b1b', shade(RED, .37), shade(RED, .59), shade(RED, .8), RED, HOT]
cubes = []
for wi, w in enumerate(cal['weeks']):
    for x in w['contributionDays']:
        c = x['contributionCount']; dd = x['weekday']
        h = 2 if c == 0 else 4 + 46 * math.sqrt(min(c, mx) / mx)
        lvl = 0 if c == 0 else min(5, 1 + int(4 * min(c, mx) / mx))
        cubes.append((wi + dd, wi, dd, h, lvl))
W, H = 860, 470
b = f'<text x="28" y="44" fill="{RED}" font-size="15" font-weight="700" letter-spacing="2">CONTRIBUTIONS · LAST 12 MONTHS</text><text x="28" y="70" fill="{FG}" font-size="26" font-weight="800">{total:,} contributions</text>'
for _, wi, dd, h, lvl in sorted(cubes):
    cx = ox + 140 + (wi - dd) * sx; cy = oy + 90 + (wi + dd) * sy * 0.62
    c = pal[lvl]; top = f'{cx},{cy-h} {cx+sx},{cy-h+sy*0.62} {cx},{cy-h+2*sy*0.62} {cx-sx},{cy-h+sy*0.62}'
    left = f'{cx-sx},{cy-h+sy*0.62} {cx},{cy-h+2*sy*0.62} {cx},{cy+2*sy*0.62} {cx-sx},{cy+sy*0.62}'
    right = f'{cx+sx},{cy-h+sy*0.62} {cx},{cy-h+2*sy*0.62} {cx},{cy+2*sy*0.62} {cx+sx},{cy+sy*0.62}'
    tp = f'<polygon points="{top}" fill="{c}"/>'
    if lvl == 5: tp = f'<g class="glow">{tp}</g>'
    b += f'<g class="rise" style="animation-delay:{0.2+(wi+dd)*0.022:.3f}s"><polygon points="{left}" fill="{shade(c,0.62)}"/><polygon points="{right}" fill="{shade(c,0.8)}"/>{tp}</g>'
b += f'<text x="{W-28}" y="{H-22}" fill="{MUTE}" font-size="13" text-anchor="end">updated {datetime.date.today():%d %b %Y}{(' · ' + a.note) if a.note else ''}</text>'
open(os.path.join(OUT, 'contrib.svg'), 'w').write(card(W, H, b))

# 4 typing line
if a.line:
    LINES = a.line
    FS, CW, X0, W, H = 26, 15.6, 64, 880, 64
    TYPE, DEL, HOLD, GAP = 0.065, 0.025, 1.8, 0.35
    ev = []  # (line, t, chars)
    t = 0.0
    for i, ln in enumerate(LINES):
        for k in range(len(ln) + 1): ev.append((i, t, k)); t += TYPE
        t += HOLD
        for k in range(len(ln), -1, -1): ev.append((i, t, k)); t += DEL
        t += GAP
    T = t
    def anim(attr, pts, base):
        pts = [(0.0, base)] + pts + [(1.0, base)] if pts[0][0] > 0 else pts + [(1.0, base)]
        kt = ';'.join(f'{a:.4f}' for a, _ in pts); vs = ';'.join(f'{v:.1f}' for _, v in pts)
        return f'<animate attributeName="{attr}" dur="{T:.2f}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{kt}" values="{vs}"/>'
    body = ''
    for i, ln in enumerate(LINES):
        pts = [(tt / T, k * CW) for (j, tt, k) in ev if j == i]
        body += (f'<clipPath id="c{i}"><rect x="{X0}" y="0" width="0" height="{H}">{anim("width", pts, 0)}</rect></clipPath>'
                 f'<text x="{X0}" y="42" textLength="{len(ln)*CW:.1f}" lengthAdjust="spacingAndGlyphs" clip-path="url(#c{i})" fill="{FG}" font-size="{FS}" font-weight="700">{html.escape(ln)}</text>')
    cur = anim('x', [(tt / T, X0 + k * CW + 2) for (_, tt, k) in ev], X0 + 2)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
           f'font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,\'DejaVu Sans Mono\',monospace">'
           f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="12" fill="{BG}" stroke="#2a2a2a" stroke-width="2"/>'
       f'<text x="20" y="42" fill="{RED}" font-size="{FS}" font-weight="800">&gt;_</text>{body}'
           f'<rect x="{X0+2}" y="18" width="13" height="30" fill="{RED}">{cur}'
           f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="0.9s" repeatCount="indefinite"/></rect></svg>')
    open(os.path.join(OUT, 'typing.svg'), 'w').write(svg)
print(f'wrote cards for {U} to {OUT}/: {total:,} contributions')
