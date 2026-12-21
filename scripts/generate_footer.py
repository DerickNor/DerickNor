"""Generates assets/footer.svg: a glyph field with a message that decodes in the middle."""
import random, sys

random.seed(7)
W, H = 860, 170
CELL_W, CELL_H = 14, 24
COLS, ROWS = W // CELL_W, 6
X0 = (W - (COLS - 1) * CELL_W) / 2
Y0 = (H - (ROWS - 1) * CELL_H) / 2 + 5
GLYPHS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789@#$%&*+=<>/{}[]"
PALETTE = ["#14264d", "#1a3366", "#22448a", "#2f5fbf", "#3d8bff", "#9ec5ff"]
CYCLE = 9.0  # seconds per loop of the message

esc = lambda c: {"<": "&lt;", ">": "&gt;", "&": "&amp;"}.get(c, c)
out = []
out.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="thanks for stopping by">')
out.append('''  <style>
    .g { font-family: "SFMono-Regular", Menlo, Consolas, "Liberation Mono", monospace; font-size: 14px; text-anchor: middle; }
    .m { font-family: "SFMono-Regular", Menlo, Consolas, "Liberation Mono", monospace; font-size: 19px; font-weight: 600; text-anchor: middle; }
  </style>
  <defs>
    <radialGradient id="fade" cx="50%" cy="50%" r="50%">
      <stop offset="0.55" stop-color="#fff"/>
      <stop offset="1" stop-color="#fff" stop-opacity="0"/>
    </radialGradient>
    <mask id="vignette"><rect width="100%" height="100%" fill="url(#fade)"/></mask>
    <radialGradient id="glow" cx="50%" cy="50%" r="50%">
      <stop offset="0" stop-color="#7c5cff" stop-opacity="0.28"/>
      <stop offset="1" stop-color="#7c5cff" stop-opacity="0"/>
    </radialGradient>
  </defs>''')

# --- twinkling glyph field (with falling light in a few columns) ---
rain_cols = set(random.sample(range(COLS), 7))
out.append('  <g mask="url(#vignette)">')
for r in range(ROWS):
    for c in range(COLS):
        x, y = X0 + c * CELL_W, Y0 + r * CELL_H
        ch = esc(random.choice(GLYPHS))
        color = random.choice(PALETTE[:4])
        if c in rain_cols:
            # light travels down the column: each row lights up a little later
            dur = 2.6
            begin = (r * 0.18 + (c % 5) * 0.4) % dur
            anim = f'<animate attributeName="fill" values="{color};#c9bbff;{color};{color}" keyTimes="0;0.08;0.3;1" dur="{dur}s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
        else:
            lo, hi = random.uniform(0.25, 0.5), random.uniform(0.7, 1)
            anim = f'<animate attributeName="opacity" values="{lo:.2f};{hi:.2f};{lo:.2f}" dur="{random.uniform(2, 5):.1f}s" begin="{random.uniform(0, 3):.1f}s" repeatCount="indefinite"/>'
        out.append(f'    <text x="{x:.1f}" y="{y:.1f}" class="g" fill="{color}">{ch}{anim}</text>')
out.append("  </g>")

# --- message panel ---
msg = "// thanks for stopping by"
mw = len(msg) * 11.6 + 56
out.append(f'  <rect x="{W/2 - mw/2 - 40:.1f}" y="{H/2 - 45}" width="{mw + 80:.1f}" height="90" fill="url(#glow)"/>')
out.append(f'  <rect x="{W/2 - mw/2:.1f}" y="{H/2 - 22}" width="{mw:.1f}" height="44" rx="10" fill="#0d1117" fill-opacity="0.92" stroke="#30363d"/>')

# each letter: a few random glyphs flash in turn, then the real letter holds, then everything fades for the next loop
start, stagger, flash = 0.4, 0.07, 0.07
hold_until = CYCLE - 1.0
cw = 11.6
mx0 = W / 2 - (len(msg) - 1) * cw / 2
for i, ch in enumerate(msg):
    if ch == " ":
        continue
    x = mx0 + i * cw
    color = "#a78bfa" if i < 2 else "#e6edf3"
    t = start + i * stagger
    for k in range(3):
        a, b = t + k * flash, t + (k + 1) * flash
        g = esc(random.choice(GLYPHS))
        out.append(f'  <text x="{x:.1f}" y="{H/2 + 6.5}" class="m" fill="#8b74ff" opacity="0">{g}<animate attributeName="opacity" values="0;1;0" keyTimes="0;{a/CYCLE:.4f};{b/CYCLE:.4f}" calcMode="discrete" dur="{CYCLE}s" repeatCount="indefinite"/></text>')
    real = t + 3 * flash
    out.append(f'  <text x="{x:.1f}" y="{H/2 + 6.5}" class="m" fill="{color}" opacity="0">{esc(ch)}<animate attributeName="opacity" values="0;1;0" keyTimes="0;{real/CYCLE:.4f};{hold_until/CYCLE:.4f}" calcMode="discrete" dur="{CYCLE}s" repeatCount="indefinite"/></text>')

# blinking cursor after the message
cx = mx0 + len(msg) * cw - 2
done = start + len(msg) * stagger + 3 * flash
out.append(f'  <rect x="{cx:.1f}" y="{H/2 - 9}" width="9" height="18" fill="#a78bfa" opacity="0"><animate attributeName="opacity" values="0;1;0;1;0;1;0" keyTimes="0;{done/CYCLE:.4f};{(done+0.5)/CYCLE:.4f};{(done+1)/CYCLE:.4f};{(done+1.5)/CYCLE:.4f};{(done+2)/CYCLE:.4f};{hold_until/CYCLE:.4f}" calcMode="discrete" dur="{CYCLE}s" repeatCount="indefinite"/></rect>')
out.append("</svg>")
open(sys.argv[1], "w").write("\n".join(out) + "\n")
print("written", sys.argv[1])
