"""Generate the SVG assets for the GitHub profile README (light + dark)."""
import os
from xml.sax.saxutils import escape as esc

OUT = os.path.join(os.path.dirname(__file__), 'assets')
os.makedirs(OUT, exist_ok=True)

FONT = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, 'Cascadia Code', Consolas, 'Courier New', monospace"

THEMES = {
    'dark': dict(bg='#0d1117', card='#161b22', border='#30363d', text='#e6edf3', muted='#8b949e',
                 a1='#2dd4bf', a2='#818cf8', chip='#21262d', green='#3fb950', greenbg='#12261e'),
    'light': dict(bg='#ffffff', card='#f6f8fa', border='#d0d7de', text='#1f2328', muted='#57606a',
                  a1='#0d9488', a2='#4f46e5', chip='#eaeef2', green='#1a7f37', greenbg='#dafbe1'),
}


def tw(s, size, mono=False):
    """Rough text width estimate."""
    return len(s) * size * (0.6 if mono else 0.5)


def grad(t, gid='g'):
    return (f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="0">'
            f'<stop offset="0" stop-color="{t["a1"]}"/><stop offset="1" stop-color="{t["a2"]}"/>'
            f'</linearGradient></defs>')


def chip(x, y, label, t, size=14, fill=None, color=None, dot=None):
    w = tw(label, size) + 24 + (14 if dot else 0)
    h = size + 14
    s = f'<rect x="{x}" y="{y}" width="{w:.0f}" height="{h}" rx="{h/2}" fill="{fill or t["chip"]}"/>'
    tx = x + 12
    if dot:
        s += f'<circle cx="{x + 15}" cy="{y + h/2}" r="4" fill="{dot}"/>'
        tx += 12
    s += (f'<text x="{tx:.0f}" y="{y + h/2 + size*0.35:.1f}" font-family="{FONT}" font-size="{size}" '
          f'fill="{color or t["text"]}">{esc(label)}</text>')
    return s, w


def svg(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{esc(title)}"><title>{esc(title)}</title>{body}</svg>')


def write(name, theme, content):
    with open(os.path.join(OUT, f'{name}-{theme}.svg'), 'w', encoding='utf-8') as f:
        f.write(content)


# ---------- hero ----------
def hero(t):
    W, H = 1200, 320
    b = grad(t)
    b += f'<rect width="{W}" height="{H}" rx="18" fill="{t["card"]}" stroke="{t["border"]}"/>'
    b += f'<rect x="0" y="0" width="{W}" height="6" rx="3" fill="url(#g)"/>'
    # service-graph motif on the right
    nodes = [(880, 90), (990, 70), (1100, 110), (930, 180), (1050, 190), (1130, 250), (980, 260), (860, 250)]
    edges = [(0, 1), (1, 2), (0, 3), (1, 4), (2, 4), (3, 4), (4, 5), (3, 6), (6, 4), (3, 7), (6, 5)]
    for a, c in edges:
        (x1, y1), (x2, y2) = nodes[a], nodes[c]
        b += f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{t["border"]}" stroke-width="2"/>'
    for i, (x, y) in enumerate(nodes):
        r = 13 if i in (1, 4) else 9
        b += f'<circle cx="{x}" cy="{y}" r="{r + 6}" fill="{t["card"]}"/>'
        b += f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#g)" opacity="{1 if i in (1, 4) else 0.75}"/>'
    # text
    b += (f'<text x="60" y="78" font-family="{MONO}" font-size="16" fill="{t["muted"]}">'
          f'<tspan fill="{t["a1"]}">~/graz</tspan> $ whoami</text>')
    b += f'<text x="58" y="140" font-family="{FONT}" font-size="54" font-weight="700" fill="{t["text"]}">Sumon Kumar Das</text>'
    b += (f'<text x="60" y="182" font-family="{FONT}" font-size="22" fill="{t["muted"]}">'
          f'Lead Software Engineer <tspan fill="{t["border"]}">/</tspan> .NET · Azure · React/Next.js · AI-assisted development</text>')
    x = 60
    for label, kw in [('Graz, Austria', dict(dot=t['a2'])),
                      ('Available now', dict(dot=t['green'], fill=t['greenbg'], color=t['green'])),
                      ('Open to relocate', {}),
                      ('12+ years', {})]:
        s, w = chip(x, 222, label, t, size=15, **kw)
        b += s
        x += w + 12
    return svg(W, H, b, 'Sumon Kumar Das, Lead Software Engineer: .NET, Azure, React/Next.js, AI-assisted development. '
                        'Graz, Austria. Available now, open to relocate. 12+ years of experience.')


# ---------- section label ----------
def label(text, sub, t):
    W, H = 1200, 64
    b = grad(t)
    b += f'<rect x="0" y="22" width="6" height="28" rx="3" fill="url(#g)"/>'
    b += f'<text x="22" y="44" font-family="{FONT}" font-size="24" font-weight="700" fill="{t["text"]}">{esc(text)}</text>'
    b += (f'<text x="{22 + tw(text, 24) * 1.25 + 18:.0f}" y="44" font-family="{FONT}" font-size="16" '
          f'fill="{t["muted"]}">{esc(sub)}</text>')
    b += f'<line x1="0" y1="62" x2="{W}" y2="62" stroke="{t["border"]}"/>'
    return svg(W, H, b, f'{text}: {sub}')


# ---------- project card ----------
def card(title, lines, tags, status, public, t):
    W, H = 590, 220
    b = grad(t)
    b += f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="{t["card"]}" stroke="{t["border"]}"/>'
    b += f'<clipPath id="c"><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14"/></clipPath>'
    b += f'<rect x="0" y="0" width="7" height="{H}" fill="url(#g)" clip-path="url(#c)"/>'
    b += f'<text x="32" y="54" font-family="{FONT}" font-size="26" font-weight="700" fill="{t["text"]}">{esc(title)}</text>'
    st = status + (' ↗' if public else '')
    sw = tw(st, 13) + 24
    s, _ = chip(W - 24 - sw, 30, st, t, size=13,
                fill=t['greenbg'] if public else t['chip'], color=t['green'] if public else t['muted'])
    b += s
    for i, line in enumerate(lines):
        b += (f'<text x="32" y="{96 + i*26}" font-family="{FONT}" font-size="17" '
              f'fill="{t["muted"]}">{esc(line)}</text>')
    x = 32
    for tag in tags:
        s, w = chip(x, 166, tag, t, size=13, color=t['text'])
        b += s
        x += w + 8
    return svg(W, H, b, f'{title} ({status}): {" ".join(lines)} Built with {", ".join(tags)}.')


# ---------- career timeline ----------
def timeline(t):
    W, H = 1200, 250
    b = grad(t)
    b += f'<rect width="{W}" height="{H}" rx="14" fill="{t["card"]}" stroke="{t["border"]}"/>'
    y = 125
    x0, x1 = 70, 1130
    b += (f'<defs><linearGradient id="tl" gradientUnits="userSpaceOnUse" x1="{x0}" y1="0" x2="{x1}" y2="0">'
          f'<stop offset="0" stop-color="{t["a1"]}"/><stop offset="1" stop-color="{t["a2"]}"/></linearGradient></defs>')
    b += f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="url(#tl)" stroke-width="4" stroke-linecap="round"/>'
    stops = [
        (2012, 'Data Grid', 'Software Engineer'),
        (2016, 'AplombTech', 'IoT · SCADA'),
        (2017, 'Data Grid', 'Senior Engineer'),
        (2019, 'Infolytx', 'Microservices · K8s'),
        (2022, 'Cefalo', 'KPMG Norway · SPENN'),
        (2026, 'ChefsRHere', 'Lead Engineer'),
    ]
    span = 2026 - 2012
    for i, (yr, org, role) in enumerate(stops):
        x = x0 + (yr - 2012) / span * (x1 - x0)
        up = i % 2 == 0
        last = i == len(stops) - 1
        b += f'<circle cx="{x:.0f}" cy="{y}" r="{11 if last else 8}" fill="{t["card"]}" stroke="url(#g)" stroke-width="4"/>'
        if last:
            b += f'<circle cx="{x:.0f}" cy="{y}" r="4" fill="{t["a2"]}"/>'
        anchor = 'end' if last else ('start' if i == 0 else 'middle')
        ty = y - 58 if up else y + 40
        b += (f'<text x="{x:.0f}" y="{ty}" text-anchor="{anchor}" font-family="{MONO}" font-size="14" '
              f'fill="{t["a1"]}">{yr}{" – now" if last else ""}</text>')
        b += (f'<text x="{x:.0f}" y="{ty + 22}" text-anchor="{anchor}" font-family="{FONT}" font-size="17" '
              f'font-weight="700" fill="{t["text"]}">{esc(org)}</text>')
        b += (f'<text x="{x:.0f}" y="{ty + 42}" text-anchor="{anchor}" font-family="{FONT}" font-size="14" '
              f'fill="{t["muted"]}">{esc(role)}</text>')
    alt = '; '.join(f'{yr} {org} ({role})' for yr, org, role in stops)
    return svg(W, H, b, 'Career timeline: ' + alt)


# ---------- footer ----------
def footer(t):
    W, H = 1200, 90
    b = grad(t)
    b += f'<line x1="0" y1="1" x2="{W}" y2="1" stroke="{t["border"]}"/>'
    b += (f'<text x="{W/2}" y="52" text-anchor="middle" font-family="{FONT}" font-size="20" fill="{t["muted"]}">'
          f'<tspan fill="url(#g)" font-weight="700">Servus aus Graz</tspan>  —  reliable systems, shipped with care.</text>')
    return svg(W, H, b, 'Servus aus Graz: reliable systems, shipped with care.')


CARDS = {
    'shiplabel': ('ShipLabel', ['Order to shipping label in one screen,', 'with automatic fulfilment.'],
                  ['Next.js', '.NET', 'Azure Functions', 'UPS API'], 'production', False),
    'dishcontrol': ('Dish Control', ['Restaurant owners update their own', 'dishes on the storefront.'],
                    ['.NET 10', 'Shopify webhooks', 'Web Push'], 'production', False),
    'inventory': ('AI Inventory Assistant', ['Plain-English questions become', 'read-only SQL, tables and charts.'],
                  ['LLM', 'PostgreSQL', 'Next.js'], 'production', False),
    'pipeline': ('Release Pipeline', ['Test and prod environments with', 'versioned releases and E2E tests.'],
                 ['GitHub Actions', 'Bicep', 'Playwright'], 'production', False),
    'cachestampede': ('CacheStampede', ['How we fixed a cache stampede:', '50 database calls down to 1.'],
                      ['.NET', 'HybridCache', 'write-up'], 'open source', True),
    'blitzdeutsch': ('BlitzDeutsch', ['Practise German vocabulary from', 'your own .docx word lists.'],
                     ['ASP.NET Core', 'SQLite'], 'open source', True),
}

for theme, t in THEMES.items():
    write('hero', theme, hero(t))
    write('label-work', theme, label('Selected work', 'what I built and what it changed', t))
    write('label-oss', theme, label('Open source', 'write-ups and side projects', t))
    write('label-stack', theme, label('Stack', 'tools I use every day', t))
    write('label-journey', theme, label('Journey', '12+ years, from monoliths to AI-assisted delivery', t))
    write('timeline', theme, timeline(t))
    write('footer', theme, footer(t))
    for key, args in CARDS.items():
        write(f'card-{key}', theme, card(*args, t))
print('written to', OUT)
