# 生成 assets/hero.svg：文字全部转成路径，访客无需装字体，排版处处一致。
# 运行：uv run --with fonttools scripts/hero.py
# ponytail: 字体写死本机思源宋体路径；要在 Action 里跑时再下载字体。
from pathlib import Path

from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

FONT_DIR = Path.home() / ".local/share/fonts/noto-sc"
OUT = Path(__file__).resolve().parent.parent / "assets/hero.svg"

W, H, MX = 800, 210, 6
# 灰阶抄 GitHub 页面本身，全页只有一个 accent（同 ccch1mneyyy 的做法）
CSS = (
    ".t{fill:#1f2328}.s{fill:#59636e}.m{fill:#818b98}.l{fill:#d1d9e0}.a{fill:#4b6fff}"
    "@media(prefers-color-scheme:dark){"
    ".t{fill:#f0f6fc}.s{fill:#9198a1}.m{fill:#7d8590}.l{fill:#30363d}.a{fill:#7c95ff}}"
)

_fonts = {}


def font(weight):
    if weight not in _fonts:
        _fonts[weight] = TTFont(FONT_DIR / f"NotoSerifCJKsc-{weight}.otf")
    return _fonts[weight]


def measure(text, f, size, spacing):
    gs, cmap, upem = f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm
    return sum(gs[cmap[ord(c)]].width * size / upem + spacing for c in text) - spacing


def draw(text, weight, size, x, y, cls, spacing=0):
    f = font(weight)
    gs, cmap, upem = f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm
    scale = size / upem
    out = []
    for ch in text:
        assert ord(ch) in cmap, f"字体缺字: {ch!r}"
        glyph = gs[cmap[ord(ch)]]
        pen = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        glyph.draw(TransformPen(pen, (scale, 0, 0, -scale, x, y)))
        if d := pen.getCommands():
            out.append(f'<path class="{cls}" d="{d}"/>')
        x += glyph.width * scale + spacing
    return "".join(out)


site = "home.gqy20.top"
body = (
    draw("葛庆宇", "Medium", 46, MX, 64, "t")
    + draw("QINGYU GE", "Regular", 14, MX, 96, "m", spacing=6)
    + f'<rect x="{MX}" y="118" width="{W - 2 * MX}" height="1" class="l"/>'
    + draw("喜欢构建有趣而实用的工具", "Regular", 18, MX, 152, "s")
    + draw("AI Agent · 开发者工具 · 开源实践", "Regular", 14, MX, 184, "m")
    + draw(site, "Regular", 14, W - MX - measure(site, font("Regular"), 14, 0), 184, "a")
)

OUT.parent.mkdir(exist_ok=True)
OUT.write_text(
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
    f'role="img" aria-label="葛庆宇 — 喜欢构建有趣而实用的工具"><style>{CSS}</style>{body}</svg>\n'
)
print(f"{OUT} ({OUT.stat().st_size / 1024:.0f} KB)")
