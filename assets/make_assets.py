#!/usr/bin/env python3
"""Generate the profile README images (dark + light variants, transparent backgrounds).

Direction (unslop): exact, curious, plain-spoken. World: attribution graphs.
Moment: a real statetrace case-study prompt, tokens as keycaps along the bottom, a faint
layered graph behind the text, and one traced path in amber that draws once to the answer.
No gradient text, no looping motion; one entrance; honours prefers-reduced-motion.

Run: python3 assets/make_assets.py
"""
import math
import random
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent
SANS = "Geist, 'Inter', ui-sans-serif, system-ui, -apple-system, 'Segoe UI', sans-serif"
MONO = "'Geist Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
EASE = "cubic-bezier(0.22,1,0.36,1)"

# Ink ramp (technical world) from the unslop tokens; one amber accent from the warm side for the traced path.
THEMES = {
    "dark": dict(primary="#eef0f5", secondary="#a3a9b8", muted="#7a8296", hair="rgba(238,240,245,0.10)",
                 edge="rgba(238,240,245,0.16)", node_fill="#11141c", key_fill="rgba(238,240,245,0.04)",
                 accent="#e9a23b", accent_soft="rgba(233,162,59,0.14)"),
    "light": dict(primary="#111827", secondary="#4b5565", muted="#6b7487", hair="rgba(17,24,39,0.10)",
                  edge="rgba(17,24,39,0.16)", node_fill="#ffffff", key_fill="rgba(17,24,39,0.03)",
                  accent="#a8630b", accent_soft="rgba(168,99,11,0.10)"),
}

# Real prompt and output probability from statetrace experiments/case_study_prompts.json (Qwen3.5-0.8B).
TOKENS = ["The", "author", "of", "Romeo", "and", "Juliet", "is", "William"]
TRACED = {"Romeo", "Juliet", "William"}
ANSWER, P_ANSWER = "Shakespeare", "0.986"


def css(t):
    return f"""
  .sans {{ font-family: {SANS}; }}
  .mono {{ font-family: {MONO}; font-variant-numeric: tabular-nums; }}
  .in {{ opacity: 0; transform: translateY(8px); animation: in 700ms {EASE} forwards; }}
  .fade {{ opacity: 0; animation: fade 600ms {EASE} forwards; }}
  .draw {{ animation: draw 1400ms {EASE} forwards; }}
  @keyframes in {{ to {{ opacity: 1; transform: translateY(0); }} }}
  @keyframes fade {{ to {{ opacity: 1; }} }}
  @keyframes draw {{ to {{ stroke-dashoffset: 0; }} }}
  @media (prefers-reduced-motion: reduce) {{
    .in, .fade {{ animation: none; opacity: 1; transform: none; }}
    .draw {{ animation: none; stroke-dashoffset: 0; }}
  }}
"""


def d(ms):
    return f'style="animation-delay:{ms}ms"'


def svg(w, h, body, t, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{escape(label)}"><title>{escape(label)}</title>'
            f"<style>{css(t)}</style>{body}</svg>\n")


def keycap(x, y, text, t, accent=False, delay=0, size=13):
    w = 16 + len(text) * size * 0.62
    fill = t["accent_soft"] if accent else t["key_fill"]
    stroke = t["accent"] if accent else t["hair"]
    color = t["accent"] if accent else t["secondary"]
    return (w, f'<g class="fade" {d(delay)}><rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="34" rx="6" fill="{fill}" stroke="{stroke}"/>'
               f'<text class="mono" x="{x + w / 2:.1f}" y="{y + 23}" font-size="{size}" fill="{color}" text-anchor="middle">{escape(text)}</text></g>')


def hero(theme):
    t = THEMES[theme]
    W, H = 1200, 430
    rnd = random.Random(42)
    parts = []

    # token row, centred under where the answer sits
    widths = [16 + len(tok) * 16 * 0.62 for tok in TOKENS]
    row_w = sum(widths) + 8 * (len(TOKENS) - 1)
    cx = 860
    x, ky = cx - row_w / 2, 382
    token_pos = {}
    for i, tok in enumerate(TOKENS):
        w, g = keycap(x, ky, tok, t, accent=tok in TRACED, delay=200 + i * 50, size=16)
        parts.append(g)
        token_pos[tok] = (x + w / 2, ky)
        x += w + 8
    aw = 16 + len(ANSWER) * 17 * 0.62
    ax = cx - aw / 2
    _, g = keycap(ax, 24, ANSWER, t, accent=True, delay=1700, size=17)
    parts.append(g)
    answer_pt = (cx, 58)
    parts.append(f'<text class="mono fade" x="{ax + aw + 12:.0f}" y="44" font-size="16" fill="{t["muted"]}" {d(1800)}>'
                 f'Qwen3.5-0.8B · p = {P_ANSWER}</text>')

    # background graph across the full width: evenly spaced layers, local edges only
    layers, top, bottom = 7, 96, 356
    cols = []
    for li in range(layers):
        y = bottom - li * (bottom - top) / (layers - 1)
        n = 16
        step = 1180 / n
        cols.append([(step * (j + 0.5) + rnd.uniform(-step * 0.3, step * 0.3), y + rnd.uniform(-7, 7)) for j in range(n)])
    bg = []
    for li in range(layers - 1):
        for a in cols[li]:
            near = sorted(cols[li + 1], key=lambda b: abs(b[0] - a[0]))[:3]
            for b in rnd.sample(near, k=2):
                bg.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{t["edge"]}" stroke-width="1"/>')
    for col in cols:
        for (xx, yy) in col:
            bg.append(f'<circle cx="{xx:.1f}" cy="{yy:.1f}" r="3" fill="{t["node_fill"]}" stroke="{t["muted"]}" stroke-width="1"/>')
    # fade the background graph under the text (alpha mask, no hue change)
    parts.insert(0, f'<defs><linearGradient id="fadeL" x1="0" x2="1" y1="0" y2="0">'
                    f'<stop offset="0" stop-color="#fff" stop-opacity="0.18"/><stop offset="0.38" stop-color="#fff" stop-opacity="0.28"/>'
                    f'<stop offset="0.55" stop-color="#fff" stop-opacity="1"/><stop offset="1" stop-color="#fff" stop-opacity="1"/></linearGradient>'
                    f'<mask id="m"><rect width="{W}" height="{H}" fill="url(#fadeL)"/></mask></defs>'
                    f'<g class="fade" mask="url(#m)" {d(250)}>' + "".join(bg) + '</g>')

    # traced paths: each traced token climbs layer by layer, drifting toward the answer, then joins it
    def nearest(col, xx):
        return min(col, key=lambda q: abs(q[0] - xx))
    for k, tok in enumerate(sorted(TRACED, key=TOKENS.index)):
        sx, sy = token_pos[tok]
        pts = [(sx, sy)]
        for li in range(layers):
            frac = ((li + 1) / layers) ** 1.4
            pts.append(nearest(cols[li], sx + (answer_pt[0] - sx) * frac))
        pts.append(answer_pt)
        path = "M" + " L".join(f"{px:.1f},{py:.1f}" for px, py in pts)
        L = sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))
        parts.append(f'<path class="draw" d="{path}" fill="none" stroke="{t["accent"]}" stroke-width="2" stroke-linejoin="round" '
                     f'stroke-dasharray="{L:.0f}" stroke-dashoffset="{L:.0f}" {d(800 + k * 140)}/>')
        for (px, py) in pts[1:-1]:
            parts.append(f'<circle class="fade" cx="{px:.1f}" cy="{py:.1f}" r="3.5" fill="{t["accent"]}" {d(1300 + k * 140)}/>')

    # text block on the calm left side (sized for GitHub's ~830px column: the image is scaled to ~0.7x)
    parts += [
        f'<text class="sans in" x="0" y="104" font-size="68" font-weight="500" letter-spacing="-2" fill="{t["primary"]}" {d(100)}>Madhav</text>',
        f'<text class="sans in" x="0" y="176" font-size="68" font-weight="500" letter-spacing="-2" fill="{t["primary"]}" {d(160)}>Bhanushali</text>',
        f'<text class="sans in" x="0" y="236" font-size="27" fill="{t["secondary"]}" {d(300)}>I build tools that show how</text>',
        f'<text class="sans in" x="0" y="272" font-size="27" fill="{t["secondary"]}" {d(330)}>language models compute</text>',
        f'<text class="sans in" x="0" y="308" font-size="27" fill="{t["secondary"]}" {d(360)}>an answer.</text>',
        f'<text class="mono fade" x="0" y="384" font-size="17" fill="{t["muted"]}" {d(600)}>Final year CSE, MIT-WPU</text>',
        f'<text class="mono fade" x="0" y="410" font-size="17" fill="{t["muted"]}" {d(640)}>Pune, India</text>',
    ]
    return svg(W, H, "".join(parts), t, "Madhav Bhanushali. I build tools that show how language models compute an answer. "
               "Illustration: the prompt 'The author of Romeo and Juliet is William' traced to the answer Shakespeare (Qwen3.5-0.8B, p = 0.986).")


def statetrace_card(theme):
    t = THEMES[theme]
    W, H = 1200, 280
    figs = [("1.2e-6", ["largest additivity residual"]), ("3e-6", ["error vs circuit-tracer"]),
            ("8,400", ["ablations per model"]), ("98%", ["of 660 prompts still right", "with the recurrent route cut"])]
    parts = [f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="16" fill="none" stroke="{t["hair"]}"/>',
             f'<text class="sans in" x="40" y="68" font-size="34" font-weight="500" letter-spacing="-0.5" fill="{t["primary"]}" {d(80)}>statetrace</text>',
             f'<text class="mono fade" x="222" y="66" font-size="17" fill="{t["muted"]}" {d(120)}>paper · doi 10.5281/zenodo.24715992</text>',
             f'<text class="sans in" x="40" y="112" font-size="21" fill="{t["secondary"]}" {d(160)}>A closed form for frozen Gated DeltaNet heads makes attribution graphs exact on hybrid</text>',
             f'<text class="sans in" x="40" y="142" font-size="21" fill="{t["secondary"]}" {d(190)}>models, and shows that attribution and causal necessity disagree.</text>']
    cw = (W - 80) / 4
    for i, (num, lab) in enumerate(figs):
        x = 40 + i * cw
        accent = i == 3
        parts.append(f'<text class="mono in" x="{x:.0f}" y="208" font-size="38" font-weight="500" fill="{t["accent"] if accent else t["primary"]}" {d(260 + i*70)}>{num}</text>')
        for j, ln in enumerate(lab):
            parts.append(f'<text class="sans in" x="{x:.0f}" y="{238 + j*22}" font-size="17" fill="{t["muted"]}" {d(300 + i*70)}>{escape(ln)}</text>')
    return svg(W, H, "".join(parts), t, "statetrace: exact attribution graphs for hybrid linear attention models. "
               "Largest additivity residual 1.2e-6, 3e-6 error vs circuit-tracer, 8,400 ablations per model, "
               "98% of 660 prompts still right with the recurrent route cut.")


def main():
    for old in OUT.glob("*.svg"):
        old.unlink()
    for theme in THEMES:
        (OUT / f"hero-{theme}.svg").write_text(hero(theme))
        (OUT / f"statetrace-{theme}.svg").write_text(statetrace_card(theme))
    print("wrote", len(list(OUT.glob("*.svg"))), "SVGs")


if __name__ == "__main__":
    main()
