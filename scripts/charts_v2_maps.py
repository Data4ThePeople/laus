"""County maps for two published posts, redrawn in the new site design (December 28, 2026).

    betting-the-house-on-billionaires   the Nebraska and Arkansas animated maps (the cover is a photo-style
                                        illustration and stays)
    labor-force-history-viz             the cover, for the latest month in data/classified.parquet

Follows ~/.claude/d4tp-process/CHARTS.md, "Rebuilding an older chart": only the look changes. The bands are the ones
first published for the animations, from the July 2026 map build saved in git (see charts_v2.july_data, which stops if data/ and that
build disagree). The animations keep the old frames, order, timing and loop: every January, April, July and October
from January 2010 to July 2026 (October 2025 has no county data), then January 2010 and July 2026 in turn, three times.

Structural Loss is the orange and Hyper-Growth the blue of the approved v2 maps; the bands between are lighter steps.

Run:  .venv/bin/python scripts/charts_v2_maps.py [slug ...]
"""
from __future__ import annotations

import csv
import json
import sys

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.collections import PatchCollection
from matplotlib.colors import to_hex, to_rgb
from matplotlib.patches import Polygon, Rectangle
from PIL import Image

from charts_v2 import BLUE, BOLD, DATA, DOWN, JULY, LABELS, LAUS, METHOD, UP, Post, T, d4, july_data


def mix(color, share, base=d4.DIVERGING[1]):
    """A step between the neutral gray (or another base) and a color."""
    return to_hex([a + (b - a) * share for a, b in zip(to_rgb(base), to_rgb(color))])


# LABELS order, worst to best
COLORS = [DOWN, mix(DOWN, 0.45), mix(UP, 0.22), mix(UP, 0.46), mix(UP, 0.72), UP]
NAMES = ["Structural Loss (below −10%)", "At-risk Contraction (−10% to 0%)", "Below-trend Growth (0% to 10%)",
         "Keeping Pace (10% to 20%)", "Superstars (20% to 40%)", "Hyper-Growth (above 40%)"]
NODATA = "#c9ced4"                      # the gray of the approved v2 maps
MONTHS = [T(f"{y}-{m:02d}-01") for y in range(2010, 2027) for m in (1, 4, 7, 10)]
MONTHS = [m for m in MONTHS if m <= JULY and m != T("2025-10-01")]
FIRST = MONTHS[0]
FRAMES = MONTHS + [FIRST, JULY] * 3
TIMES = [300] * 65 + [1200] * 3 + [800] * 3 + [2000]
assert len(FRAMES) == len(TIMES) == 72


def shapes():
    """[(fips, state, region, rings in reference pixels)] for every county."""
    geo = json.loads((DATA / "geo.json").read_text())
    return [(c["fips"], c["state"], c["region"], [np.array(r, float).reshape(-1, 2) / geo["units"] for r in c["rings"]])
            for c in geo["counties"]]


def band_table(cl):
    """Band number (0 worst to 5 best) by month and county."""
    code = cl.category.astype(str).map({lab: i for i, lab in enumerate(LABELS)})
    return cl.assign(code=code).pivot(index="date", columns="fips", values="code")


def animate(p, bands, state, stem, **meta):
    cs = [c for c in shapes() if c[2] == "conus"]
    pts = np.vstack([r for c in cs if c[1] == state for r in c[3]])
    (x0, y0), (x1, y1) = pts.min(0), pts.max(0)
    W, H, MW, MH = 1600, 1380, 1540, 1015
    # the old maps' window: the state fills 86% of the height or 84% of the width, neighbors around it
    scale = min(0.86 * MH / (y1 - y0), 0.84 * MW / (x1 - x0))
    cx, cy, hw, hh = (x0 + x1) / 2, (y0 + y1) / 2, MW / scale / 2, MH / scale / 2
    fig = plt.figure(figsize=(W / d4.DPI, H / d4.DPI), dpi=d4.DPI)
    ax = fig.add_axes([30 / W, 235 / H, MW / W, MH / H])
    ax.set_xlim(cx - hw, cx + hw)
    ax.set_ylim(cy + hh, cy - hh)                    # y runs downward
    ax.set_axis_off()
    layers = []
    for inside in (False, True):
        ids, patches = [], []
        for f, s, _, rings in cs:
            if (s == state) != inside:
                continue
            for r in rings:
                if r[:, 0].max() < cx - hw or r[:, 0].min() > cx + hw or r[:, 1].max() < cy - hh or r[:, 1].min() > cy + hh:
                    continue
                ids.append(f)
                patches.append(Polygon(r, closed=True))
        pc = PatchCollection(patches, edgecolor=d4.BG, linewidth=1.1 if inside else 0.7)
        ax.add_collection(pc)
        layers.append((ids, pc, inside))
    date = fig.text(30 / W, 1 - 62 / H, "", fontsize=24, va="center", **BOLD)
    pt = d4.NOTE_PT
    for i in range(6):                              # best to worst, down two columns
        k = 5 - i
        x, y = 30 + 790 * (i // 3), 175 - 62 * (i % 3)
        fig.add_artist(Rectangle((x / W, (y - 17) / H), 46 / W, 34 / H, facecolor=COLORS[k], edgecolor="none", transform=fig.transFigure))
        fig.text((x + 62) / W, y / H, NAMES[k], fontsize=pt, va="center", color=d4.TEXT)

    tmp = p.dir / f"{stem}.png"
    done, gray = {}, set()
    for d in [*MONTHS[1:], FIRST]:                   # January 2010 last, so its PNG is the one that stays
        row = bands.loc[d]
        for ids, pc, inside in layers:
            col = [COLORS[int(row[f])] if f in row.index and not np.isnan(row[f]) else NODATA for f in ids]
            gray |= {(d, f, inside) for f, c in zip(ids, col) if c == NODATA}
            pc.set_facecolor(col if inside else [mix(c, 0.18, d4.BG) for c in col])
        date.set_text(f"{d:%B %Y}")
        d4.save(fig, tmp)
        done[d] = Image.open(tmp).convert("RGB").resize((990, round(990 * H / W)), Image.Resampling.LANCZOS)
    plt.close(fig)
    sheet = Image.new("RGB", (990, done[FIRST].height * 3))
    for i, d in enumerate((FIRST, T("2017-07-01"), JULY)):
        sheet.paste(done[d], (0, i * done[FIRST].height))
    pal = sheet.quantize(128, dither=Image.Dither.NONE)
    flat = [np.array(done[d].quantize(palette=pal, dither=Image.Dither.NONE)) for d in FRAMES]
    out, table = [], pal.getpalette()[:384]
    white = 3 * int(flat[0][2, 2])
    table[white:white + 3] = [255, 255, 255]         # the page background stays pure white
    for i, a in enumerate(flat):                     # pixels that did not change are left clear, which keeps the file small
        im = Image.fromarray(np.where(a == flat[i - 1], 128, a).astype(np.uint8) if i else a, "P")
        im.putpalette(table + [255, 255, 255])
        out.append(im)
    path = p.dir / f"{stem}.gif"
    out[0].save(path, save_all=True, append_images=out[1:], duration=TIMES, loop=0, transparency=128, optimize=False, disposal=1)
    print(f"{path.name}  {out[0].size}  {len(out)} frames  {path.stat().st_size / 1e6:.2f} MB; counties drawn without data: {sorted(gray)}")

    own = [f for f, s, *_ in cs if s == state]
    names = {c["fips"]: c["name"] for c in json.loads((DATA / "geo.json").read_text())["counties"]}
    with open(p.dir / f"{stem}.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["date", "value", "series"])
        w.writerows((f"{d:%Y-%m-%d}", LABELS[int(bands.loc[d, f])], f"{names[f]} County") for f in own for d in MONTHS)
    d4.write_meta(p.dir / stem, source=LAUS, method_link=METHOD, width="wide", data_through="2026-07-01", cadence="quarterly", **meta)
    n = {d: int((bands.loc[d, own] == 0).sum()) for d in (FIRST, JULY)}
    return n[FIRST], n[JULY], len(own)


def billionaires(p, bands):
    got = animate(p, bands, "NE", "01-labor-force-nebraska", title="Nebraska’s labor force by county, 2010 to 2026",
                  caption="20-year change in labor force by county, January 2010 to July 2026. Structural loss, in orange, goes from "
                          "4 counties to 59 of 93.",
                  alt="Animated map of Nebraska, January 2010 to July 2026, with each county shaded by the change in its civilian labor "
                      "force against the same month 20 years earlier. Counties turn from blue to orange across most of the state, "
                      "leaving a blue cluster around Omaha in the east. Sarpy County is the darkest blue at 52% growth, with Douglas "
                      "County next to it at 24%.")
    assert got == (4, 59, 93), got
    got = animate(p, bands, "AR", "02-labor-force-arkansas", title="Arkansas’s labor force by county, 2010 to 2026",
                  caption="20-year change in labor force by county, January 2010 to July 2026. Structural loss, in orange, goes from "
                          "12 counties to 45 of 75.",
                  alt="Animated map of Arkansas, January 2010 to July 2026, with each county shaded by the change in its civilian labor "
                      "force against the same month 20 years earlier. Orange spreads across the south and east of the state while the "
                      "northwest corner stays dark blue. Benton County, home of Walmart, is in the darkest blue at 71% growth, with "
                      "Washington County next to it at 41%.")
    assert got == (12, 45, 75), got


def history(p, _):
    bands = band_table(pd.read_parquet(DATA / "classified.parquet"))
    month = bands.index.max()
    row = bands.loc[month].dropna().astype(int)
    print(f"{month:%B %Y}: {(row == 0).sum():,} of {len(row):,} counties in Structural Loss")
    fig = plt.figure(figsize=(1680 / d4.DPI, 1080 / d4.DPI), dpi=d4.DPI)
    k = 72 / d4.DPI

    def t(x, y, s, size, c, w="normal", font="Inter", **kw):
        fig.text(x / 1680, 1 - y / 1080, s, fontsize=size * k, family=font, color=c, fontweight=w, **{"va": "top", **kw})
    fig.add_artist(Rectangle((140 / 1680, 1 - 308 / 1080), 64 / 1680, 8 / 1080, color=BLUE, transform=fig.transFigure))
    t(140, 340, "INTERACTIVE MAP", 30, BLUE, "semibold")
    for i, s in enumerate(("Labor force", "trends by", "county")):
        t(140, 402 + 76 * i, s, 64, d4.TEXT, "bold", "Schibsted Grotesk")
    for i, s in enumerate(("Every U.S. county,", f"{month:%B %Y}")):
        t(140, 656 + 48 * i, s, 36, d4.TEXT_MUTED)
    t(140, 942, "Data 4 The People", 28, d4.TEXT, "semibold")

    ax = fig.add_axes([660 / 1680, 1 - 800 / 1080, 890 / 1680, 587 / 1080])
    ax.set_xlim(35, 1000)
    ax.set_ylim(650, 13.5)
    ax.set_aspect("equal")
    ax.set_axis_off()
    patches, colors = [], []
    for f, _, _, rings in shapes():
        for r in rings:
            patches.append(Polygon(r, closed=True))
            colors.append(COLORS[row[f]] if f in row.index else NODATA)
    ax.add_collection(PatchCollection(patches, facecolor=colors, edgecolor=d4.BG, linewidth=0.18))
    t(1105, 838, "Change in labor force over 20 years", 28, d4.TEXT, "semibold", ha="center", va="center")
    w, left = 90, 835
    for i, c in enumerate(COLORS):
        fig.add_artist(Rectangle(((left + i * w) / 1680, 1 - 896 / 1080), w / 1680, 30 / 1080, facecolor=c, edgecolor="none",
                                 transform=fig.transFigure))
    for i, s in enumerate(("−10%", "0%", "10%", "20%", "40%")):
        t(left + (i + 1) * w, 920, s, 25, d4.TEXT_MUTED, ha="center", va="center")
    t(left - 16, 881, "Smaller", 26, d4.TEXT_MUTED, ha="right", va="center")
    t(left + 6 * w + 16, 881, "Larger", 26, d4.TEXT_MUTED, ha="left", va="center")
    d4.save(fig, p.dir / f"{p.slug}-hero-1680x1080.png")
    plt.close(fig)


POSTS = {"betting-the-house-on-billionaires": billionaires, "labor-force-history-viz": history}


def main():
    slugs = sys.argv[1:] or list(POSTS)
    bands = band_table(july_data()[0]) if "betting-the-house-on-billionaires" in slugs else None
    for slug in slugs:
        POSTS[slug](Post(slug), bands)
        print("done", slug)


if __name__ == "__main__":
    main()
