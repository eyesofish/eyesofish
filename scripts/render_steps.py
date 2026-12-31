#!/usr/bin/env python3
"""Draw the step chart shown under the name on the profile README.

The chart plots task success for each policy in ads-agent-post-training-lab on
its frozen 100-scenario closed-loop benchmark. Every number and every note is
taken from that repository's REPORT.md; update RUNS below when the report changes.

Six files are written to assets/: a wide, a medium and a narrow layout, each in
a light and a dark palette. The README picks one by window width. All lettering
is converted to outlines, so the image looks the same on every machine and
fetches nothing when it loads.

Fonts are read from --fonts (they are not kept in this repository):

    npm install @fontsource-variable/newsreader @fontsource/ibm-plex-sans
    newsreader-latin-opsz-normal.woff2, newsreader-latin-opsz-italic.woff2
    ibm-plex-sans-latin-{400,500,600}-normal.woff2
    NotoSerifCJK-Regular.ttc  (Debian/Ubuntu: fonts-noto-cjk)

    pip install fonttools brotli uharfbuzz
    python scripts/render_steps.py --fonts path/to/fonts
"""

from __future__ import annotations

import argparse
import io
from dataclasses import dataclass
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTCollection, TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parents[1]

# --- What the chart says ----------------------------------------------------
# Task success, frozen 100-scenario closed-loop benchmark, REPORT.md.
BASE, SFT_V2, DPO_V1, DPO_V2, RL_5, RL_150, GUARDED = 20, 63, 30, 74, 73, 67, 100

HEAD = ("Some training runs", "made things worse.")
SUB = "Those results are still in the report."
SUB_ZH = "这里有项目代码，也有一些没跑赢 baseline 的实验。"

TITLE = "Some training runs made things worse. Those results are still in the report."
DESC = (
    "Step chart of task success on a frozen 100-scenario benchmark. "
    f"Base model {BASE}%. SFT v2 {SFT_V2}%. The first DPO run fell to {DPO_V1}%. "
    f"DPO v2 reached {DPO_V2}% and is the selected policy. Online RL held {RL_5}% after "
    f"5 updates and regressed to {RL_150}% after 150. With an evidence verifier the "
    f"system reaches {GUARDED}%, a deterministic guard rather than raw model accuracy."
)

# Notes drawn inside the wide chart.
PIT = ("Pairwise metrics improved,", "task success fell. Its", "negatives weren’t aligned", "with the real action space.")
LOW = ("150 online updates regressed", "to 67%. Kept as a negative", "result, not the selected policy.")
RAIL_LABEL = "with an evidence verifier"
RAIL_NOTE = "A deterministic guard, not raw model accuracy."

# Notes listed under the medium and narrow charts: (mark, lines).
BELOW = {
    "medium": (
        ("down", ("DPO v1: pairwise metrics improved, task success fell to 30%.", "Its negatives weren’t aligned with the real action space.")),
        ("down", ("Online RL: 150 updates regressed to 67%. Kept as a negative result,", "not the selected policy. DPO v2 stays selected at 74%.")),
        ("rail", ("100% is DPO v2 with an evidence verifier: a deterministic guard,", "not raw model accuracy.")),
    ),
    "narrow": (
        ("down", ("DPO v1: pairwise metrics improved, task success", "fell to 30%. Its negatives weren’t aligned with", "the real action space.")),
        ("down", ("Online RL: 150 updates regressed to 67%.", "Kept as a negative result, not the selected", "policy. DPO v2 stays selected at 74%.")),
        ("rail", ("100% is DPO v2 with an evidence verifier:", "a deterministic guard, not raw model accuracy.")),
    ),
}

FOOT = {
    "wide": ("Task success on a frozen 100-scenario benchmark in a synthetic ads environment, with SmolLM2-135M as the base model.",
             "From REPORT.md in ads-agent-post-training-lab."),
    "medium": ("Task success on a frozen 100-scenario benchmark in a synthetic ads environment,",
               "with SmolLM2-135M as the base model. From REPORT.md in ads-agent-post-training-lab."),
    "narrow": ("Task success on a frozen 100-scenario benchmark in a",
               "synthetic ads environment, with SmolLM2-135M as the",
               "base model. From REPORT.md in ads-agent-post-training-lab."),
}

NAMES = {
    "wide": (("base", ""), ("SFT v2", "LoRA"), ("DPO v1", "first run"),
             ("DPO v2", "candidate-aligned"), ("online RL", "5 updates"), ("online RL", "150 updates")),
    "medium": (("base", ""), ("SFT v2", ""), ("DPO v1", ""), ("DPO v2", ""), ("online RL ×5", ""), ("online RL ×150", "")),
    "narrow": (("base", ""), ("SFT v2", ""), ("DPO v1", ""), ("DPO v2", ""), ("RL ×5", ""), ("RL ×150", "")),
}

PALETTES = {
    "light": {"ink": "#1f2328", "quiet": "#59636e", "hair": "#d1d9e0", "down": "#c22d3a"},
    "dark": {"ink": "#f0f6fc", "quiet": "#9198a1", "hair": "#3d444d", "down": "#ff7168"},
}


# --- Lettering --------------------------------------------------------------
class Face:
    """One font at one weight: shapes text and hands out glyph outlines."""

    def __init__(self, key: str, tt: TTFont, data: bytes, index: int = 0):
        self.key, self.tt = key, tt
        self.upm = tt["head"].unitsPerEm
        self.glyphs = tt.getGlyphSet()
        self.font = hb.Font(hb.Face(data, index))

    @classmethod
    def static(cls, key: str, path: Path) -> "Face":
        tt = TTFont(path)
        tt.flavor = None
        buf = io.BytesIO()
        tt.save(buf)
        return cls(key, TTFont(io.BytesIO(buf.getvalue())), buf.getvalue())

    @classmethod
    def instance(cls, key: str, path: Path, **axes: float) -> "Face":
        tt = instantiateVariableFont(TTFont(path), axes)
        tt.flavor = None
        buf = io.BytesIO()
        tt.save(buf)
        return cls(key, TTFont(io.BytesIO(buf.getvalue())), buf.getvalue())

    @classmethod
    def collection(cls, key: str, path: Path, family: str) -> "Face":
        fonts = TTCollection(path).fonts
        index = next(i for i, f in enumerate(fonts) if f["name"].getDebugName(1) == family)
        return cls(key, fonts[index], path.read_bytes(), index)

    def shape(self, text: str):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.font, buf, {"kern": True, "liga": True})
        return buf.glyph_infos, buf.glyph_positions


def load_faces(fonts: Path) -> dict[str, Face]:
    roman = fonts / "newsreader-latin-opsz-normal.woff2"
    italic = fonts / "newsreader-latin-opsz-italic.woff2"
    return {
        "head": Face.instance("h", roman, wght=500, opsz=72),
        "sub": Face.instance("s", italic, wght=400, opsz=36),
        "note": Face.instance("n", italic, wght=400, opsz=16),
        "num": Face.static("b", fonts / "ibm-plex-sans-latin-600-normal.woff2"),
        "name": Face.static("m", fonts / "ibm-plex-sans-latin-500-normal.woff2"),
        "text": Face.static("r", fonts / "ibm-plex-sans-latin-400-normal.woff2"),
        "zh": Face.collection("z", fonts / "NotoSerifCJK-Regular.ttc", "Noto Serif CJK SC"),
    }


class Sheet:
    """Collects glyph outlines once and the drawing that refers to them."""

    def __init__(self, faces: dict[str, Face]):
        self.faces = faces
        self.defs: dict[tuple[str, int], tuple[str, str]] = {}
        self.body: list[str] = []
        self.right = 0.0   # furthest right any lettering reaches

    def _glyph(self, face: Face, gid: int) -> str | None:
        key = (face.key, gid)
        if key not in self.defs:
            pen = SVGPathPen(face.glyphs, ntos=lambda v: str(int(round(v))))
            face.glyphs[face.tt.getGlyphName(gid)].draw(pen)
            self.defs[key] = (f"{face.key}{len(self.defs):x}", pen.getCommands())
        ident, d = self.defs[key]
        return ident if d else None

    def width(self, text: str, face: str, size: float) -> float:
        f = self.faces[face]
        _, pos = f.shape(text)
        return sum(p.x_advance for p in pos) * size / f.upm

    def text(self, text: str, face: str, size: float, x: float, y: float,
             cls: str, anchor: str = "start", style: str = "") -> float:
        f = self.faces[face]
        infos, pos = f.shape(text)
        scale = size / f.upm
        width = sum(p.x_advance for p in pos) * scale
        x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
        self.right = max(self.right, x + width)
        uses, pen = [], 0
        for info, p in zip(infos, pos):
            ident = self._glyph(f, info.codepoint)
            if ident:
                gx, gy = pen + p.x_offset, p.y_offset
                where = (f' x="{gx}"' if gx else "") + (f' y="{gy}"' if gy else "")
                uses.append(f'<use href="#{ident}"{where}/>')
            pen += p.x_advance
        style = f' style="{style}"' if style else ""
        self.body.append(
            f'<g class="{cls}"{style} transform="translate({x:.1f} {y:.1f}) '
            f'scale({scale:.5f} -{scale:.5f})">{"".join(uses)}</g>'
        )
        return width

    def add(self, markup: str) -> None:
        self.body.append(markup)


# --- Layout -----------------------------------------------------------------
@dataclass(frozen=True)
class Layout:
    name: str
    width: int
    height: int
    left: int
    columns: tuple[int, ...]       # base, SFT v2, DPO v1, DPO v2, RL x5, RL x150
    y0: float                      # y of 0 %
    per_point: float               # units per percentage point
    stroke: float
    head: tuple[float, float, tuple[float, ...]]  # size, x, baselines
    sub: tuple[float, float]       # size, baseline
    zh: tuple[float, float]
    num: float
    name_size: float
    note: float
    note_lead: float
    foot: float


WIDE = Layout(
    name="wide", width=1000, height=670, left=3,
    columns=(96, 104, 244, 158, 146, 246),
    y0=540, per_point=3.82, stroke=5,
    head=(52, 0, (58, 114)), sub=(26, 154), zh=(20.5, 189),
    num=30, name_size=18.5, note=20, note_lead=26, foot=16,
)

MEDIUM = Layout(
    name="medium", width=720, height=880, left=3,
    columns=(92, 100, 128, 118, 132, 144),
    y0=536, per_point=2.95, stroke=5,
    head=(52, 0, (54, 110)), sub=(26.5, 150), zh=(21, 185),
    num=26, name_size=18.5, note=21, note_lead=28, foot=16.5,
)

NARROW = Layout(
    name="narrow", width=520, height=1040, left=3,
    columns=(64, 71, 90, 78, 78, 133),
    y0=606, per_point=3.7, stroke=5,
    head=(52, 0, (54, 110)), sub=(26.5, 150), zh=(21, 185),
    num=25, name_size=18.5, note=21, note_lead=28, foot=16.5,
)

SPEED = 330.0      # drawing speed, units per second
START = 0.35


def render(layout: Layout, theme: str, faces: dict[str, Face]) -> str:
    L, pal, s = layout, PALETTES[theme], Sheet(faces)
    wide = L.name == "wide"
    half = L.stroke / 2

    def y(value: float) -> float:
        return round(L.y0 - value * L.per_point, 1)

    edges = [L.left]
    for w in L.columns:
        edges.append(edges[-1] + w)
    right = edges[-1]

    def fade(at: float) -> str:
        return f"animation-delay:{at:.2f}s"

    # Headline block: set in the empty upper left, above the low first steps.
    size, hx, lines = L.head
    for line, base in zip(HEAD, lines):
        s.text(line, "head", size, hx, base, "ink")
    s.text(SUB, "sub", L.sub[0], hx, L.sub[1], "quiet")
    s.text(SUB_ZH, "zh", L.zh[0], hx, L.zh[1], "quiet")

    # Zero line.
    ticks = "".join(f"M{x} {L.y0}v6" for x in edges[:-1])
    s.add(f'<path class="hair" d="M{L.left} {L.y0}H{right}{ticks}"/>')

    # The path: one piece per policy, drawn in order.
    values = (BASE, SFT_V2, DPO_V1, DPO_V2, RL_5, RL_150)
    went_down = (False, False, True, False, False, True)
    names = NAMES[L.name]

    clock = START
    tread_at: list[float] = []
    done_at: list[float] = []
    for i, value in enumerate(values):
        x0, x1 = edges[i], edges[i + 1]
        over = half if i < len(values) - 1 else 0
        rise = abs(y(value) - y(values[i - 1])) if i else 0
        d = (f"M{x0} {y(values[i - 1])}V{y(value)}" if i else f"M{x0} {y(value)}") + f"H{x1 + over}"
        length = rise + (x1 + over - x0)
        duration = length / SPEED
        cls = "path down" if went_down[i] else "path"
        s.add(f'<path class="{cls}" pathLength="1" d="{d}" '
              f'style="animation-delay:{clock:.2f}s;animation-duration:{duration:.2f}s"/>')
        tread_at.append(clock + rise / SPEED)
        clock += duration
        done_at.append(clock)

    # Where the online-RL branch stops.
    end_y = y(RL_150)
    s.add(f'<path class="path down f" d="M{right} {end_y - 9}V{end_y + 9}" style="{fade(clock)}"/>')

    # The guard: DPO v2 plus an evidence verifier, drawn as a rail from the fork.
    fork, top = edges[4], y(GUARDED)
    gap = 3.2
    rail_len = (y(DPO_V2) - top) + (right - fork)
    rail_time = rail_len / (SPEED * 1.5)
    rail_at = clock + 0.25
    for sign in (-1, 1):
        s.add(f'<path class="rail" pathLength="1" d="M{fork - sign * gap:.1f} {y(DPO_V2) - half:.1f}'
              f'V{top + sign * gap:.1f}H{right}" '
              f'style="animation-delay:{rail_at:.2f}s;animation-duration:{rail_time:.2f}s"/>')
    rail_done = rail_at + rail_time

    # Numbers: above a step that went up, below one that went down.
    pad = 9 if wide else 6
    for i, value in enumerate(values):
        label = f"{value}%"
        nx = edges[i] + pad + (gap + 3 if i == 4 else 0)
        if went_down[i]:
            s.text(label, "num", L.num, nx, y(value) + L.num * 1.02 + 5, "down f", style=fade(tread_at[i]))
        else:
            s.text(label, "num", L.num, nx, y(value) - 11, "ink f", style=fade(tread_at[i]))
            if wide and i == 3:
                s.text("selected", "text", L.name_size, nx, y(value) + L.name_size + 9, "quiet f", style=fade(done_at[i]))
    num_w = s.text(f"{GUARDED}%", "num", L.num, fork + pad + gap + 3, top - 12, "ink f", style=fade(rail_done - 0.25))

    # Policy names under the zero line.
    for i, (name, detail) in enumerate(names):
        nx = edges[i] + (pad if wide else 5)
        s.text(name, "name", L.name_size, nx, L.y0 + L.name_size + 10, "ink f", style=fade(tread_at[i]))
        if detail:
            s.text(detail, "text", L.name_size - 1.5, nx, L.y0 + 2 * L.name_size + 14, "quiet f", style=fade(tread_at[i]))

    def notes(lines: tuple[str, ...], x: float, first: float, at: float) -> float:
        for n, line in enumerate(lines):
            s.text(line, "note", L.note, x, first + n * L.note_lead, "quiet f", style=fade(at))
        return first + len(lines) * L.note_lead

    if wide:
        # In the pit above the DPO v1 step, under the online-RL step, along the rail.
        notes(PIT, edges[2] + 17, y(DPO_V1) - 15 - (len(PIT) - 1) * L.note_lead, done_at[2] - 0.2)
        notes(LOW, edges[5] + pad, y(RL_150) + L.num * 1.02 + 5 + 35, done_at[5] - 0.2)
        s.text(RAIL_LABEL, "text", L.name_size, fork + pad + gap + 3 + num_w + 10, top - 12, "quiet f", style=fade(rail_done))
        s.text(RAIL_NOTE, "note", L.note, fork + pad + gap + 3, top + 31, "quiet f", style=fade(rail_done + 0.15))
        fy = L.y0 + 2 * L.name_size + 14 + 40
    else:
        # Notes sit under the chart, each keyed by the mark it explains.
        ny = L.y0 + L.name_size + 10 + 52
        tx = L.left + 36
        for (kind, lines), at in zip(BELOW[L.name], (done_at[2], done_at[5], rail_done)):
            my = ny - L.note * 0.3
            if kind == "down":
                s.add(f'<path class="path down f" d="M{L.left} {my:.1f}h22" style="{fade(at)}"/>')
            else:
                s.add(f'<path class="rail f" d="M{L.left} {my - gap:.1f}h22M{L.left} {my + gap:.1f}h22" style="{fade(at)}"/>')
            ny = notes(lines, tx, ny, at) + 16
        fy = ny + 14
    foot = FOOT[L.name]
    for n, line in enumerate(foot):
        s.text(line, "text", L.foot, L.left, fy + n * L.foot * 1.45, "quiet")

    if s.right > L.width - 2:
        raise ValueError(f"{L.name}: lettering runs to x={s.right:.0f}, past the {L.width}-unit canvas")
    defs = "".join(f'<path id="{ident}" d="{d}"/>' for ident, d in s.defs.values() if d)
    css = (
        f".ink{{fill:{pal['ink']}}}.quiet{{fill:{pal['quiet']}}}.down{{fill:{pal['down']}}}"
        f".hair{{fill:none;stroke:{pal['hair']};stroke-width:1}}"
        f".path{{fill:none;stroke:{pal['ink']};stroke-width:{L.stroke};stroke-linejoin:miter;"
        "stroke-dasharray:1;animation:draw linear both}"
        f".path.down{{stroke:{pal['down']}}}"
        f".rail{{fill:none;stroke:{pal['ink']};stroke-width:1.7;stroke-dasharray:1;animation:draw linear both}}"
        ".f{animation:show .45s ease-out both}.path.f,.rail.f{stroke-dasharray:none}"
        "@keyframes draw{from{stroke-dashoffset:1}}@keyframes show{from{opacity:0}}"
        "@media(prefers-reduced-motion:reduce){.path,.rail,.f{animation:none}}"
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {L.width} {L.height}" role="img" '
        f'aria-labelledby="t d"><title id="t">{TITLE}</title><desc id="d">{DESC}</desc>'
        f"<style>{css}</style><defs>{defs}</defs>{''.join(s.body)}</svg>\n"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--fonts", type=Path, required=True, help="directory holding the font files")
    parser.add_argument("--out", type=Path, default=ROOT / "assets")
    args = parser.parse_args()
    faces = load_faces(args.fonts)
    for layout in (WIDE, MEDIUM, NARROW):
        for theme in PALETTES:
            path = args.out / f"steps-{layout.name}-{theme}.svg"
            path.write_text(render(layout, theme, faces), encoding="utf-8")
            print(f"{path.relative_to(ROOT)}  {path.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
