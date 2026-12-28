"""Build the README artwork in assets/readme/ in the style of hilaytrivedi.github.io.

GitHub strips CSS and web fonts from READMEs, so each piece is an SVG with its text
drawn as outlines of the portfolio's own fonts. Edit the content below, then run:

    pip install fonttools brotli uharfbuzz
    python scripts/build_readme_art.py

If you change an image's text, change its alt text in README.md too.
"""
import io
import math
import random
import urllib.request
from html import escape
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

SITE = "https://hilaytrivedi.github.io/"
OUT = Path(__file__).resolve().parent.parent / "assets" / "readme"

# Colours from the portfolio's site.css
CORAL, PETROL, PORCELAIN, LEMON, SKY = "#ff5b3a", "#0b5a57", "#f4f6ee", "#f7df3e", "#8fd8ff"
INK, DEEP, PANEL, MUTED, RULE, SOFT = "#05282a", "#032b2d", "#07403f", "#a9d3cc", "#2b7a75", "#c9e6e0"
DARK = "#0d2f31"

# ---------- content ----------
# name, kicker, title, number, number label, summary, stack, two layer colours. Leave the number empty for a shorter card.
CARDS = [
    ("abilityhub", "rtCamp, in development", "AbilityHub: control panel for AI agents", "4", "permission tiers, with every ability off by default",
     "A WordPress plugin where site owners decide what agents may do, approve risky actions and see every run in one log.",
     "WordPress, PHP, React, MCP, OAuth 2.1", CORAL, SKY),
    ("tower", "Project", "Tower of Agents: governed multi-agent platform", "3", "layers: graph, governance, execution",
     "GraphRAG on Neo4j, LangGraph governance with human approval gates and an audit trail, and an MCP execution layer.",
     "Neo4j, GraphRAG, LangGraph, MCP, Next.js", LEMON, CORAL),
    ("harness", "Code, Oct 2026", "Agent harness from scratch", "6", "steps, one branch each, no agent framework",
     "A coding agent in Python: agent loop, tools, streaming, permissions, memory and context compaction.",
     "Python, Claude", SKY, LEMON),
    ("amc", "rtCamp, 2025 to 2026", "AMC Copilot: automated maintenance contracts", "~100", "PRs, top contributor",
     "Led a WordPress plugin that runs scheduled checks, matches CVEs, sends Slack alerts and writes reports.",
     "WordPress, PHP, CVE feeds, Slack", CORAL, LEMON),
    ("advoksha", "Project, archived", "Advoksha: multi-agent legal research", "22", "practicing lawyers in the free pilot",
     "Supervisor, Researcher, Linguistic and Drafter agents, with research grounded in Indian case law.",
     "Next.js, FastAPI, LangGraph, Gemini, Redis", LEMON, SKY),
    ("lessonbuild", "Project", "LessonBuild: human-in-the-loop learning agent", "PDF→", "approved lesson plan, MCQs and report",
     "Turns a PDF into an approved lesson plan, objective-scoped MCQs and a personalized report.",
     "TypeScript, LangGraph.js, CopilotKit", SKY, CORAL),
    ("studio", "Behind the scenes", "Studio harness", "", "",
     "My own Claude Code pipeline for my AI channel, from research and script to motion graphics and final render.",
     "Claude Code", CORAL, SKY),
    ("thirty-days", "Game, Nov 2026", "Thirty Days", "", "",
     "An unofficial 3D browser game about NVIDIA’s history. Plays on desktop and phone.",
     "Claude, three.js", LEMON, CORAL),
    ("creatornexus", "Project", "CreatorNexus AI", "", "",
     "A research workspace for creators and analysts that maps information as a knowledge graph.",
     "TypeScript, Python", SKY, LEMON),
    ("blog-to-shots", "Project", "Blog-to-Shots", "", "",
     "Turns a blog post into a short vertical video, with an AI script and matching stock footage.",
     "Next.js, Remotion, Gemini, Pexels", CORAL, LEMON),
    ("llm-indexing", "WordPress plugins", "LLM indexing plugins", "", "",
     "WordPress plugins that expose site content to LLM retrieval, including an llms.txt manager.",
     "WordPress, PHP", LEMON, SKY),
    ("face", "Early project", "Face recognition", "", "",
     "A smart attendance system that recognizes faces on camera, built before the LLM era.",
     "Python, OpenCV", SKY, CORAL),
]
FACTS = [
    ("facts-1", [("8", "WordPress releases credited, 5.9 to 7.1"), ("18+", "credited Core, Meta and Gutenberg contributions")], CORAL, SKY),
    ("facts-2", [("3", "PRs merged in the official WordPress AI plugin"), ("7", "WordPress.org badges, including AI")], LEMON, CORAL),
]
HEADINGS = {"projects": "Projects", "opensource": "Open source", "writing": "Writing",
            "skills": "Skills", "activity": "Activity", "about": "About"}
BUTTONS = [("portfolio", "See my portfolio", CORAL, INK), ("resume", "Résumé", PORCELAIN, INK), ("linkedin", "LinkedIn", PETROL, PORCELAIN),
           ("wordpress", "WordPress.org", PETROL, PORCELAIN), ("youtube", "YouTube", PETROL, PORCELAIN), ("x", "X", PETROL, PORCELAIN), ("blog", "Blog", PETROL, PORCELAIN)]


# ---------- text as outlines ----------
class Face:
    def __init__(self, data, weight):
        font = instantiateVariableFont(TTFont(io.BytesIO(data)), {"wght": weight})
        font.flavor = None
        buf = io.BytesIO()
        font.save(buf)
        self.upem, self.glyphs, self.order = font["head"].unitsPerEm, font.getGlyphSet(), font.getGlyphOrder()
        self.hb, self.cache = hb.Font(hb.Face(buf.getvalue())), {}

    def shape(self, text):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hb, buf)
        if any(i.codepoint == 0 for i in buf.glyph_infos):
            raise ValueError(f"Font has no glyph for part of {text!r}")
        return [(i.codepoint, p.x_advance, p.x_offset, p.y_offset) for i, p in zip(buf.glyph_infos, buf.glyph_positions)]

    def outline(self, gid):
        if gid not in self.cache:
            pen = SVGPathPen(self.glyphs, ntos=lambda v: str(round(v)))
            self.glyphs[self.order[gid]].draw(pen)
            self.cache[gid] = pen.getCommands()
        return self.cache[gid]


def fetch(path):
    with urllib.request.urlopen(SITE + path, timeout=30) as r:
        return r.read()


display, mono = fetch("assets/fonts/funnel-display.woff2"), fetch("assets/fonts/jetbrains-mono.woff2")
FACES = {"body": Face(display, 450), "semi": Face(display, 600), "bold": Face(display, 800), "mono": Face(mono, 700)}
TRACK = {"body": 0, "semi": 0, "bold": -.015, "mono": -.05}


def width(text, face, size):
    f = FACES[face]
    run = f.shape(text)
    return sum(g[1] for g in run) * size / f.upem + TRACK[face] * size * (len(run) - 1)


class Svg:
    def __init__(self, w, h, title, style=""):
        self.w, self.h, self.title, self.style, self.defs, self.body, self.used = w, h, title, style, [], [], {}

    def add(self, *parts):
        self.body.extend(parts)

    def text(self, x, y, text, face, size, fill):
        f, s, pen, out = FACES[face], size / FACES[face].upem, 0, []
        for gid, adv, dx, dy in f.shape(text):
            d = f.outline(gid)
            if d:
                ref = self.used.setdefault((face, gid), f"g{len(self.used)}")
                out.append(f'<use href="#{ref}" x="{round(pen + dx)}" y="{round(dy)}"/>')
            pen += adv + TRACK[face] * f.upem
        self.add(f'<g fill="{fill}" transform="translate({x:.1f} {y:.1f}) scale({s:.5f} {-s:.5f})">{"".join(out)}</g>')

    def para(self, x, y, text, face, size, fill, max_w, lead):
        for line in wrap(text, face, size, max_w):
            self.text(x, y, line, face, size, fill)
            y += lead
        return y

    def save(self, name):
        glyphs = "".join(f'<path id="{i}" d="{FACES[f].outline(g)}"/>' for (f, g), i in self.used.items())
        style = f"<style>{self.style}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>" if self.style else ""
        (OUT / f"{name}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" role="img">'
            f'<title>{escape(self.title)}</title>{style}<defs>{"".join(self.defs)}{glyphs}</defs>{"".join(self.body)}</svg>\n', encoding="utf-8")


def wrap(text, face, size, max_w):
    lines = [""]
    for word in text.split():
        trial = f"{lines[-1]} {word}".strip()
        if width(trial, face, size) <= max_w:
            lines[-1] = trial
        else:
            lines.append(word)
    return lines


# ---------- shapes ----------
def shade(c, k):
    """k < 0 darkens, k > 0 lightens."""
    rgb = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(v * (1 + k) if k < 0 else v + (255 - v) * k):02x}" for v in rgb)


def cube(x, y, r, c, spin=0):
    pts = [(x + r * math.cos(math.radians(a + spin)), y + r * math.sin(math.radians(a + spin))) for a in range(-90, 270, 60)]
    face = lambda ids, k: f'<path fill="{shade(c, k)}" d="M{x:.1f} {y:.1f}' + "".join(f"L{pts[i % 6][0]:.1f} {pts[i % 6][1]:.1f}" for i in ids) + 'Z"/>'
    return face((5, 6, 7), .22) + face((1, 2, 3), -.28) + face((3, 4, 5), 0)


def slab(svg, w, h, a, b):
    """The site's card: a petrol panel with two coloured layers behind it."""
    for off, fill in ((14, b), (7, a), (0, PETROL)):
        svg.add(f'<rect x="{off}" y="{off}" width="{w}" height="{h}" rx="14" fill="{shade(fill, -.2)}"/>'
                f'<rect x="{off}" y="{off}" width="{w}" height="{h - 3}" rx="14" fill="{fill}"/>')


def glyph(svg, x, y, s):
    """The small open stack beside each heading."""
    for i, c in enumerate((LEMON, SKY, DARK, CORAL, PORCELAIN)):
        ox, oy = x + (4 - i) * s * .16, y + i * s * .045
        q = f"M0 0L{s * .62:.1f} {s * .1:.1f}V{s * .82:.1f}L0 {s * .72:.1f}Z"
        svg.add(f'<g transform="translate({ox:.1f} {oy:.1f})" stroke-linejoin="round" stroke-width="{s * .1:.1f}">'
                f'<path d="{q}" transform="translate(2 -.5)" fill="{shade(c, -.35)}" stroke="{shade(c, -.35)}"/><path d="{q}" fill="{c}" stroke="{c}"/></g>')


def ground(svg, w, h, cx, cy, r):
    svg.defs.append(f'<radialGradient id="glow" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" r="{r}"><stop stop-color="#0f7a72"/>'
                    f'<stop offset=".55" stop-color="#075250"/><stop offset="1" stop-color="{DEEP}"/></radialGradient>'
                    f'<clipPath id="frame"><rect width="{w}" height="{h}" rx="18"/></clipPath>')
    svg.add('<g clip-path="url(#frame)">', f'<rect width="{w}" height="{h}" fill="url(#glow)"/>')


def floor(svg, w, h, horizon, colour, fade):
    """Tiles running to the horizon, like the floor of the site's intro."""
    svg.defs.append(f'<linearGradient id="fl" gradientUnits="userSpaceOnUse" x1="0" y1="{horizon + 14}" x2="0" y2="{h}">'
                    f'<stop stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff" stop-opacity="{fade}"/></linearGradient>'
                    f'<mask id="flm"><rect width="{w}" height="{h}" fill="url(#fl)"/></mask>')
    d, depth = [], h - horizon
    px = lambda col, z: w / 2 + col * 74 / z
    for row in range(12):
        z0, z1 = 1 + row * .42, 1 + row * .42 + .37
        y0, y1 = horizon + depth / z0, horizon + depth / z1
        for col in range(-34, 34):
            q = [(px(col, z0), y0), (px(col + .88, z0), y0), (px(col + .88, z1), y1), (px(col, z1), y1)]
            if max(p[0] for p in q) > 0 and min(p[0] for p in q) < w:
                d.append("M" + "L".join(f"{a:.0f} {b:.0f}" for a, b in q) + "Z")
    svg.add(f'<path mask="url(#flm)" fill="{colour}" d="{"".join(d)}"/>')


# ---------- pieces ----------
def hero():
    w, h = 1200, 560
    gap = (62, -13)
    style = ("@keyframes open{from{transform:translate(var(--x),var(--y))}}@keyframes float{50%{transform:translateY(-9px)}}"
             ".l{animation:open 1.5s cubic-bezier(.22,1,.36,1) .3s backwards}.c{animation:float 6s ease-in-out infinite}")
    s = Svg(w, h, "Hilay Trivedi, Technical AI Lead. How AI really works, and whether it holds up.", style)
    ground(s, w, h, 850, 240, 720)
    floor(s, w, h, 300, "#1b7f79", .5)
    s.text(56, 74, "Hilay Trivedi", "bold", 27, PORCELAIN)
    y = 178
    for line in ("How AI really", "works, and", "whether it", "holds up."):
        s.text(54, y, line, "bold", 74, PORCELAIN)
        y += 74
    s.text(56, y - 14, "Technical AI Lead at rtCamp.", "body", 27, PORCELAIN)
    s.text(56, y + 22, "WordPress Core contributor.", "body", 27, PORCELAIN)

    # One H, in the face plane, then sheared so it recedes to the right.
    H = "M0 16Q0 0 16 0H66Q82 0 82 16V98Q82 116 100 116H140Q158 116 158 98V16Q158 0 174 0H224Q240 0 240 16V304Q240 320 224 320H174Q158 320 158 304V214Q158 196 140 196H100Q82 196 82 214V304Q82 320 66 320H16Q0 320 0 304Z"
    s.defs.append(f'<path id="H" d="{H}"/>')
    rnd = random.Random(8)
    x0, y0 = 600, 146
    s.add(f'<ellipse cx="860" cy="500" rx="270" ry="26" fill="{DEEP}" opacity=".45"/>')
    for i, c in reversed(list(enumerate((PORCELAIN, CORAL, DARK, SKY, LEMON, "#d5d9d0")))):
        ox, oy = x0 + i * gap[0], y0 + i * gap[1]
        side = "".join(f'<use href="#H" x="{k * 1.5:.1f}" y="{-k * .5:.1f}"/>' for k in range(10, 0, -1))
        dots = ""
        if c == DARK:
            for col in list(range(10, 72, 15)) + list(range(168, 230, 15)):
                for row in range(14, 306, 17):
                    if rnd.random() < .62:
                        dots += f'<rect x="{col}" y="{row}" width="11" height="10" rx="2" fill="{rnd.choice((CORAL, LEMON, SKY, PORCELAIN))}"/>'
        s.add(f'<g class="l" style="--x:{-i * (gap[0] - 16)}px;--y:{-i * (gap[1] + 4)}px"><g transform="matrix(.92 .13 0 1 {ox} {oy})">'
              f'<g fill="{shade(c, -.3)}">{side}</g><use href="#H" fill="{c}"/>{dots}</g></g>')

    # Loose blocks: thick above the stack, thin at both sides.
    blocks = []
    for _ in range(34):
        blocks.append((rnd.gauss(890, 90), rnd.uniform(48, 150), rnd.uniform(6, 19)))
    for _ in range(12):
        blocks.append((rnd.uniform(530, 590), rnd.uniform(240, 360), rnd.uniform(4, 11)))
    for _ in range(16):
        blocks.append((rnd.uniform(1130, 1190), rnd.uniform(180, 420), rnd.uniform(4, 13)))
    for bx, by, r in sorted(blocks, key=lambda b: b[2]):
        s.add(f'<g class="c" style="animation-delay:{-rnd.uniform(0, 6):.1f}s">{cube(bx, by, r, rnd.choice((CORAL, LEMON, SKY, PORCELAIN)), rnd.uniform(-28, 28))}</g>')
    s.add("</g>")
    s.save("hero")


def notchbee():
    w, h = 1200, 460
    s = Svg(w, h, "Notchbee: coding agents in the MacBook notch")
    ground(s, w, h, 900, 90, 760)
    s.text(56, 142, "Notchbee", "bold", 92, PORCELAIN)
    s.para(58, 206, "Coding agents in the MacBook notch. Run Claude, Codex and Cursor without switching apps.", "body", 34, PORCELAIN, 535, 44)
    s.text(58, 402, "Free and open source, zero telemetry", "semi", 25, LEMON)
    # A screen with its layers behind, drawn flat and then sheared.
    for i, c in ((4, LEMON), (3, SKY), (2, DARK), (1, CORAL), (0, PORCELAIN)):
        s.add(f'<g transform="matrix(.94 .1 0 1 {620 + i * 32} {86 - i * 12})"><rect x="7" y="-2" width="440" height="290" rx="20" fill="{shade(c, -.3)}"/>'
              f'<rect width="440" height="290" rx="20" fill="{c}"/>')
        if i == 0:
            s.add('<path d="M50 0H390V146Q390 168 368 168H72Q50 168 50 146Z" fill="#0a0f10"/>')
            s.text(70, 34, "Claude in my-app", "semi", 18, PORCELAIN)
            s.text(370 - width("needs approval", "semi", 18), 34, "needs approval", "semi", 18, LEMON)
            s.add('<rect x="68" y="50" width="304" height="42" rx="7" fill="#1b2526"/>')
            s.text(80, 77, "$ npm test && git push", "mono", 18, PORCELAIN)
            s.add(f'<rect x="68" y="106" width="100" height="42" rx="7" fill="{CORAL}"/><rect x="179" y="107" width="76" height="40" rx="7" fill="none" stroke="#5d7171" stroke-width="2"/>')
            s.text(83, 133, "Approve", "bold", 18, INK)
            s.text(197, 133, "Deny", "bold", 18, PORCELAIN)
            for k, lw in enumerate((340, 245, 292)):
                s.add(f'<rect x="50" y="{196 + k * 27}" width="{lw}" height="13" rx="4" fill="#b9cbc6"/>')
        s.add("</g>")
    s.add("</g>")
    s.save("notchbee")


def cards():
    # Cards with a number share one layout, and cards without share another, so rows line up.
    for group in ([c for c in CARDS if c[3]], [c for c in CARDS if not c[3]]):
        card_group(group)


def card_group(group):
    w, pad = 398, 24
    inner = w - pad * 2
    t_lines = max(len(wrap(c[2], "bold", 25, inner)) for c in group)
    s_lines = max(len(wrap(c[5], "body", 16.5, inner)) for c in group)
    y_num = 62 + t_lines * 28 + 46
    y_sum = y_num + 42 if group[0][3] else 72 + t_lines * 28 + 8
    h = y_sum + s_lines * 24 + 34
    for name, kick, title, num, label, summary, stack, a, b in group:
        s = Svg(w + 14, h + 14, title)
        slab(s, w, h, a, b)
        s.text(pad, 38, kick, "semi", 15, SOFT)
        s.para(pad, 72, title, "bold", 25, PORCELAIN, inner, 28)
        if num:
            s.text(pad, y_num, num, "mono", 48, LEMON)
            lx = pad + width(num, "mono", 48) + 16
            lines = wrap(label, "body", 16.5, w - pad - lx)
            s.para(lx, y_num - (12 if len(lines) > 1 else 2) - 20 * max(0, len(lines) - 2), label, "body", 16.5, PORCELAIN, w - pad - lx, 20)
        s.para(pad, y_sum, summary, "body", 16.5, PORCELAIN, inner, 24)
        assert width(stack, "semi", 14.5) <= inner, stack
        s.text(pad, h - 22, stack, "semi", 14.5, SOFT)
        s.save(f"card-{name}")


def facts():
    w, h, pad = 398, 176, 24
    for name, pair, a, b in FACTS:
        s = Svg(w + 14, h + 14, ". ".join(f"{n} {t}" for n, t in pair))
        slab(s, w, h, a, b)
        for i, (num, label) in enumerate(pair):
            x = pad + i * 184
            s.text(x, 72, num, "mono", 56, LEMON)
            s.para(x, 106, label, "body", 16.5, PORCELAIN, 164, 21)
        s.save(name)


def headings():
    for name, text in HEADINGS.items():
        for mode, colour in (("light", INK), ("dark", PORCELAIN)):
            s = Svg(math.ceil(width(text, "bold", 40)) + 86, 60, text)
            glyph(s, 5, 6, 44)
            s.text(80, 44, text, "bold", 40, colour)
            s.save(f"h-{name}-{mode}")


def buttons():
    for name, text, bg, fg in BUTTONS:
        w = math.ceil(width(text, "bold", 16)) + 36
        s = Svg(w, 44, text)
        s.add(f'<rect x=".5" y=".5" width="{w - 1}" height="43" rx="8" fill="{bg}" stroke="{RULE if bg == PETROL else shade(bg, -.15)}"/>')
        s.text(18, 27.5, text, "bold", 16, fg)
        s.save(f"btn-{name}")


def contact():
    w, h = 1200, 330
    s = Svg(w, h, "Let’s talk: hilaytrivedi1224@gmail.com")
    s.defs.append(f'<radialGradient id="warm" cx=".55" cy=".3" r=".8"><stop stop-color="#ff7350"/><stop offset="1" stop-color="#e8482a"/></radialGradient>'
                  f'<clipPath id="frame"><rect width="{w}" height="{h}" rx="18"/></clipPath>')
    s.add('<g clip-path="url(#frame)">', f'<rect width="{w}" height="{h}" fill="url(#warm)"/>')
    floor(s, w, h, 170, "#b8321a", .55)
    s.text(56, 128, "Let’s talk", "bold", 92, INK)
    mail = "hilaytrivedi1224@gmail.com"
    s.text(58, 204, mail, "bold", 46, INK)
    s.add(f'<rect x="58" y="214" width="{width(mail, "bold", 46):.0f}" height="4" fill="{INK}"/>')
    s.text(58, 268, "Ahmedabad, India. Remote, worldwide.", "semi", 25, INK)
    rnd = random.Random(3)
    for _ in range(26):
        s.add(cube(rnd.gauss(1010, 80), rnd.uniform(40, 290), rnd.uniform(7, 24), rnd.choice((LEMON, SKY, PORCELAIN, DARK)), rnd.uniform(-28, 28)))
    s.add("</g>")
    s.save("contact")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for piece in (hero, notchbee, cards, facts, headings, buttons, contact):
        piece()
    print(f"Built {len(list(OUT.glob('*.svg')))} files in {OUT}")
