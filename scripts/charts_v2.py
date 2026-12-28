"""Charts and covers for two published posts, redrawn in the new site design (December 28, 2026).

    labor-force-september-2026          4 charts and the cover
    five-takeaways-labor-force-decline  16 charts and the cover

Follows ~/.claude/d4tp-process/CHARTS.md, "Rebuilding an older chart": only the look changes.

Data. The September post uses the saved files in data/ (BLS files of October 28, 2026). The takeaways
post was published from the earlier BLS files, and the October 28 files revised July 2026. Those earlier
July 2026 values are read from the map build saved in git (commit 085708e), which holds every county's
labor force. All other months are the same in both, so they come from data/. The script stops if the
rebuilt data does not give the map's own bands and watch flags for every county.

Each chart writes a PNG, a CSV (date, value, series) and a .meta.json to posts/<slug>/images/v2/.

Run:  .venv/bin/python scripts/charts_v2.py [slug ...]
"""
from __future__ import annotations

import base64
import csv
import gzip
import json
import os
import re
import subprocess
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.collections import PatchCollection
from matplotlib.patches import Polygon
from matplotlib.patheffects import withStroke
from matplotlib.ticker import FuncFormatter
from PIL import Image

from lfd import CLASSIFIED_PATH, DATA, PANEL_PATH, ROOT
from lfd.classify import LABELS, STRUCTURAL_LOSS, classify
from lfd.watch import NEGATIVE, POSITIVE, compute

sys.path.insert(0, os.path.expanduser("~/.claude/d4tp-process"))
import d4tp_chart_style as d4  # noqa: E402

BLUE, GRAY = d4.ACCENT, d4.CONTEXT
DOWN, UP = d4.DIVERGING[0], d4.DIVERGING[2]      # below and above a middle value
DOWN_TEXT, UP_TEXT = d4.SERIES_TEXT[6], d4.SERIES_TEXT[0]
LAUS = "U.S. Bureau of Labor Statistics (LAUS); Data 4 The People analysis"
METHOD = "https://github.com/Data4ThePeople/laus/blob/main/DATASETS.md"
BOLD = {"fontweight": "semibold"}
OFF = {"textcoords": "offset points"}
JULY_BUILD = "085708e:dist/index.html"
JULY = pd.Timestamp("2026-07-01")
T = pd.Timestamp
d4.use()

HALO = {"path_effects": [withStroke(linewidth=4, foreground=d4.BG)]}     # keeps gridlines off the letters
pct = FuncFormatter(lambda v, _: f"{v:.0f}%")


def signed(v, digits=1):
    return f"{v:+.{digits}f}%".replace("-", "−")


class Post:
    def __init__(self, slug):
        self.slug = slug
        self.dir = ROOT / "posts" / slug / "images" / "v2"
        self.dir.mkdir(parents=True, exist_ok=True)

    def out(self, fig, stem, rows, *, source=LAUS, carousel=False, **meta):
        d4.save(fig, self.dir / f"{stem}.png")
        plt.close(fig)
        with open(self.dir / f"{stem}.csv", "w", newline="") as fh:
            w = csv.writer(fh, lineterminator="\n")
            w.writerow(["date", "value", "series"])
            w.writerows((f"{d:%Y-%m-%d}" if isinstance(d, pd.Timestamp) else d, v, s) for d, v, s in rows)
        d4.write_meta(self.dir / stem, source=source, method_link=METHOD, **meta)
        if carousel:                    # the site draws the slide caption over the bottom of the picture
            im = Image.open(self.dir / f"{stem}.png").convert("RGB")
            pad = Image.new("RGB", (im.width, round(im.height * 1.06)), d4.BG)
            pad.paste(im, (0, 0))
            pad.save(self.dir / f"{stem}-carousel.png")

    def cover(self, headline, sub, draw):
        """1680x1080: words on the left, the chart on the right."""
        fig = plt.figure(figsize=(1680 / 200, 1080 / 200), dpi=200)
        ax = fig.add_axes([775 / 1680, 250 / 1080, 775 / 1680, 580 / 1080])
        draw(ax)
        ax.tick_params(labelsize=11, pad=6)

        def t(y, s, size, font, c, w):
            fig.text(140 / 1680, 1 - y / 1080, s, fontsize=size * 0.36, family=font, color=c, fontweight=w, va="top")
        y = 300
        fig.add_artist(plt.Rectangle((140 / 1680, 1 - (y + 8) / 1080), 64 / 1680, 8 / 1080, color=BLUE,
                                     transform=fig.transFigure))
        t(y + 40, "DATA STORY", 30, "Inter", BLUE, "semibold")
        y += 102
        for s in headline:
            t(y, s, 64, "Schibsted Grotesk", d4.TEXT, "bold")
            y += 76
        y += 26
        for s in sub:
            t(y, s, 36, "Inter", d4.TEXT_MUTED, "normal")
            y += 48
        t(942, "Data 4 The People", 28, "Inter", d4.TEXT, "semibold")
        d4.save(fig, self.dir / f"{self.slug}-hero-1680x1080.png")
        plt.close(fig)


# ---- data ---------------------------------------------------------------------------------------

def july_data():
    """(classified, labor force by month and county, watch flags for July 2026), as first published."""
    page = subprocess.run(["git", "-C", str(ROOT), "show", JULY_BUILD], check=True, capture_output=True, text=True).stdout
    meta = json.loads(re.search(r"const META = (.*?);\nconst BLOCKS", page, re.S)[1])
    blocks = json.loads(re.search(r"const BLOCKS = (\{.*?\});", page, re.S)[1])
    n, nF, nM = meta["nC"], meta["nF"], meta["nM"]
    fips = [c["f"] for c in meta["counties"]]

    def block(k):
        return np.frombuffer(gzip.decompress(base64.b64decode(blocks[k])), np.uint8)
    a = block("lf").astype(np.int64)
    q = np.cumsum((a[:n * nM] + 256 * a[n * nM:]).reshape(n, nM), axis=1) & 0xFFFF
    values = np.where(q == 65535, np.nan, q * np.array(meta["lfScale"])[:, None]).T
    months = pd.date_range(meta["lfStart"] + "-01", periods=nM, freq="MS")
    then = pd.DataFrame(np.rint(values), months, fips)

    panel = pd.read_parquet(PANEL_PATH)
    lf = panel.pivot(index="date", columns="fips", values="labor_force").reindex(months)
    then = then[lf.columns]
    slack = np.maximum(then * 1e-4, 3)              # the map stores large counties to the nearest 0.01%
    earlier = lf.index < JULY
    if ((lf - then).abs() > slack)[earlier].any().any() or (lf.isna() != then.isna())[earlier].any().any():
        raise SystemExit("a month before July 2026 differs between data/ and the saved map build")
    lf.loc[JULY] = then.loc[JULY]

    long = lf.stack(future_stack=True).rename("labor_force").rename_axis(["date", "fips"]).reset_index()
    long = long.join(panel.drop_duplicates("fips").set_index("fips")[["area", "state"]], on="fips")
    long["year"], long["month"] = long.date.dt.year.astype("int16"), long.date.dt.month
    cl = classify(long)
    code = cl.category.astype(str).map({c: i for i, c in enumerate(LABELS)}).to_numpy()
    bands = pd.DataFrame(block("cat").reshape(nF, n), pd.date_range(meta["frameStart"] + "-01", periods=nF, freq="MS"), fips)
    want = bands.stack()
    want = want[want < 255]
    got = pd.Series(code, pd.MultiIndex.from_frame(cl[["date", "fips"]])).reindex(want.index)
    if len(got) != len(cl) or (got != want).any():
        raise SystemExit("rebuilt bands do not match the saved map build")
    w = compute(long.sort_values(["fips", "date"]))
    flags = w[w.date == JULY].set_index("fips").flag
    saved = pd.Series(block("watch").reshape(nF, n)[-1], fips).reindex(flags.index)
    if (flags != saved).any():
        raise SystemExit("rebuilt watch flags do not match the saved map build")
    return cl, lf, flags


def loss_share(cl):
    g = cl.groupby("date").category.agg(total="size", sl=lambda c: (c.astype(str) == STRUCTURAL_LOSS).sum())
    g = g[g.total > 1000]                # October 2025: Puerto Rico only, not a national reading
    g["share"] = g.sl / g.total * 100
    return g.reindex(pd.date_range(g.index.min(), g.index.max(), freq="MS"))


# ---- labor-force-september-2026 -----------------------------------------------------------------

def september(p):
    cl = pd.read_parquet(CLASSIFIED_PATH)
    s = cl[(cl.date.dt.month == 9) & (cl.date <= "2026-09-01")]
    bands = pd.crosstab(s.date.dt.year, s.category.astype(str)).reindex(columns=LABELS).tail(15)
    total = bands.sum(axis=1)
    share = bands.div(total, axis=0) * 100
    sl = share[STRUCTURAL_LOSS]
    colors = [BLUE if y == 2026 else GRAY for y in sl.index]

    def bars(ax, step=2):
        ax.bar(sl.index, sl, color=colors, width=0.74)
        ax.set_ylim(0, 44)
        ax.set_yticks(range(0, 41, 10))
        ax.yaxis.set_major_formatter(pct)
        ax.set_xticks(range(2012, 2027, step))
        ax.set_xlim(2011.4, 2026.6)

    fig, ax = d4.figure()
    bars(ax)
    for y, v in sl.items():
        ax.annotate(f"{v:.1f}", (y, v), xytext=(0, 5), **OFF, ha="center", va="bottom", fontsize=13.5,
                    color=UP_TEXT if y == 2026 else d4.TEXT, fontweight="bold" if y == 2026 else "normal")
    p.out(fig, "sep26-01-septembers", [(T(f"{y}-09-01"), round(v, 4), "Structural loss, percent of counties") for y, v in sl.items()],
          title="Structural labor force loss, every September since 2012", data_through="2026-09-01", cadence="yearly",
          caption="Percent of U.S. counties and Puerto Rico municipios whose labor force is more than 10% below the same "
                  "month 20 years earlier. September 2026: 1,132 of 3,214.",
          alt="Bar chart of the share of U.S. counties and Puerto Rico municipios in structural labor force loss each "
              "September from 2012 to 2026. The share rises from 12.3% in 2012 to 26.6% in 2019, jumps to 33.8% in 2020, "
              "peaks at 36.2% in 2022, falls to 31.6% in 2024, then rises to 34.0% in 2025 and 35.2% in 2026. The 2026 bar "
              "is blue and the earlier years are gray.")

    short = ["Structural Loss", "At-risk Contraction", "Below-trend Growth", "Keeping Pace", "Superstars", "Hyper-Growth"]
    rng = ["below −10%", "−10% to 0%", "0% to 10%", "10% to 20%", "20% to 40%", "above 40%"]
    fig, axes = plt.subplots(2, 3, figsize=(8, 6.2), dpi=d4.DPI, sharey=True)
    for ax, lab, name, r in zip(axes.flat, LABELS, short, rng):
        v = share[lab]
        ax.bar(v.index, v, color=colors, width=0.78, linewidth=0.5)
        for y, x, ha, near, c, w in ((2012, 2011.5, "left", v.loc[:2015], d4.TEXT, "normal"),
                                     (2026, 2026.5, "right", v.loc[2023:], UP_TEXT, "bold")):
            top = near.max()                   # clear of the bars the label runs across
            ax.annotate(f"{v[y]:.1f}%", (x, top), xytext=(0, 4), **OFF, ha=ha, va="bottom", fontsize=13, color=c, fontweight=w, **HALO)
            if top - v[y] > 1.5:
                ax.plot([y, y], [v[y] + 0.4, top + 1], color=d4.TEXT_MUTED, lw=0.9)
        ax.text(0, 1.17, name, transform=ax.transAxes, fontsize=14, color=d4.TEXT, **BOLD)
        ax.text(0, 1.03, r, transform=ax.transAxes, fontsize=13, color=d4.TEXT_MUTED)
        ax.set_xticks([2012, 2026])
        ax.get_xticklabels()[0].set_ha("left")
        ax.get_xticklabels()[1].set_ha("right")
        ax.set_xlim(2011.5, 2026.5)
        ax.set_ylim(0, 42)
        ax.set_yticks(range(0, 41, 10))
        ax.yaxis.set_major_formatter(pct)
        ax.tick_params(labelsize=13)
    fig.subplots_adjust(left=0.085, right=0.985, top=0.86, bottom=0.085, hspace=0.62, wspace=0.13)
    p.out(fig, "sep26-09-septembers-bands",
          [(T(f"{y}-09-01"), round(share.loc[y, lab], 4), f"{n} ({r})") for lab, n, r in zip(LABELS, short, rng) for y in share.index],
          title="Fewest fast-growing counties of any September since 2012", data_through="2026-09-01", cadence="yearly",
          width="wide",
          caption="Percent of U.S. counties and Puerto Rico municipios in each band, by change in labor force from the same "
                  "month 20 years earlier. September of each year.",
          alt="Six small bar charts, one per band, showing the share of U.S. counties and Puerto Rico municipios in that band "
              "each September from 2012 to 2026, with 2026 in blue. Structural Loss rises from 12.3% to 35.2%. At-risk "
              "Contraction rises from 18.0% to 25.0%. Below-trend Growth falls from 22.9% to 18.2%. Keeping Pace falls from "
              "16.1% to 9.9%. Superstars falls from 18.2% to 7.4%. Hyper-Growth falls from 12.4% to 4.3%.")

    c = pd.read_csv(DATA / "ces" / "mi_ces.csv", parse_dates=["date"])
    w = c.pivot(index="date", columns="series", values="jobs_k").loc["2024-01-01":"2026-09-01"]
    base = T("2025-01-01")
    emp = w.mi_laus_employed_sa / w.mi_laus_employed_sa[base] * 100 - 100
    jobs = w.mi_total_nonfarm_sa / w.mi_total_nonfarm_sa[base] * 100 - 100
    fig, ax = d4.figure()
    d4.zero_line(ax)
    last = emp.index[-1]
    for slot, v, name in ((1, jobs, "Payroll\njobs"), (0, emp, "Employed\nresidents")):
        ax.plot(v.index, v, color=d4.SERIES[slot], lw=3.2, zorder=3 + (slot == 0))
        ax.plot([last], [v[last]], "o", color=d4.SERIES[slot], zorder=5, clip_on=False)
        ax.annotate(f"{name}\n{signed(v[last])}", (last, v[last]), xytext=(12, 0), **OFF, va="center", ha="left",
                    fontsize=d4.TICK_PT, color=d4.SERIES_TEXT[slot], annotation_clip=False, linespacing=1.15, **BOLD)
    ax.set_xlim(emp.index[0], last)
    ax.set_xticks([T(f"{y}-01-01") for y in (2024, 2025, 2026)], ["Jan 2024", "Jan 2025", "Jan 2026"])
    ax.get_xticklabels()[0].set_ha("left")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: signed(v, 0) if v else "0%"))
    gap = T("2025-10-01")
    assert emp[emp.isna()].index.tolist() == [gap]
    ax.annotate("No estimate,\nOctober 2025", (gap, emp.interpolate()[gap]), xytext=(0, -46), **OFF, ha="center", va="top",
                fontsize=d4.NOTE_PT, color=d4.TEXT_MUTED, linespacing=1.25,
                bbox=dict(facecolor=d4.BG, edgecolor="none", pad=1),
                arrowprops=dict(arrowstyle="-", color=GRAY, lw=1, shrinkA=2, shrinkB=5))
    p.out(fig, "sep26-03-mi-labor-force-jobs",
          [(d, "" if pd.isna(x) else round(x, 4), n) for n, v in (("Employed residents", emp), ("Payroll jobs", jobs)) for d, x in v.items()],
          title="Michigan’s two measures of work split apart in 2026", data_through="2026-09-01", cadence="monthly",
          source="U.S. Bureau of Labor Statistics (LAUS, CES); Data 4 The People analysis",
          caption="Percent change since January 2025, seasonally adjusted. Employed residents counts people living in Michigan "
                  "who have a job. Payroll jobs counts nonfarm jobs at Michigan employers.",
          alt="Line chart from January 2024 to September 2026 showing the change since January 2025 in two Michigan series, "
              "seasonally adjusted. Payroll jobs, in orange, stay within a fraction of a percent of zero and end at plus 0.2%. "
              "Employed residents, in blue, decline slowly through 2025, then fall faster in 2026 and end at minus 4.5%. The "
              "employed residents line has a gap at October 2025, when no estimate was published.")

    m = pd.read_csv(DATA / "ces" / "state_gaps_monthly.csv", parse_dates=["date"])
    m = m[(m.fips != "US") & (m.date >= "2015-01-01")]
    t = m.groupby("date").agg(src=("source", "first"), trail=("gap", lambda x: (x <= -2).sum()),
                              ahead=("gap", lambda x: (x >= 2).sum()), n=("gap", "count"))
    t = t.reindex(pd.date_range(t.index.min(), t.index.max(), freq="MS"))
    ok = t.n > 0
    ces = (t.src == "CES") & ok
    fig, ax = d4.figure()
    kw = dict(width=25, linewidth=0)
    ax.bar(t.index[ok], t.ahead[ok], color=UP, **kw)
    ax.bar(t.index[ok & ~ces], -t.trail[ok & ~ces], color=DOWN, **kw)
    ax.bar(t.index[ces], -t.trail[ces], color=matplotlib.colors.to_rgba(DOWN, 0.45), width=25, edgecolor=DOWN, linewidth=0.7)
    d4.zero_line(ax)
    covid = T("2020-02-15")              # between the February and March 2020 bars
    ax.axvline(covid, color=d4.TEXT, lw=1.1, ls=(0, (3, 3)))
    white = dict(facecolor=d4.BG, edgecolor="none", pad=1.2)
    ax.text(covid - pd.Timedelta(days=45), 29.3, "COVID-19\nMarch 2020", ha="right", va="top", fontsize=d4.NOTE_PT,
            linespacing=1.2, **BOLD)
    ax.text(T("2014-12-20"), 15.2, "Employed residents ran\n2+ points ahead of jobs", color=UP_TEXT, fontsize=d4.NOTE_PT, va="center",
            linespacing=1.2, **BOLD)
    ax.text(T("2014-12-20"), -15.2, "Employed residents trailed\njobs by 2+ points", color=DOWN_TEXT, fontsize=d4.NOTE_PT,
            va="center", linespacing=1.2, **BOLD)
    for d, ha, x in ((T("2021-08-01"), "center", T("2021-08-01")), (T("2026-06-01"), "right", T("2026-10-10"))):
        ax.annotate(f"{d:%b %Y}: {t.trail[d]:.0f}", (x, -t.trail[d]), xytext=(0, -7), **OFF, ha=ha, va="top",
                    fontsize=d4.NOTE_PT, bbox=white, **BOLD)
    ax.plot([T("2026-03-20"), T("2026-09-12")], [6.5, 6.5], color=d4.TEXT_MUTED, lw=1.2)
    ax.text(T("2026-10-10"), 7.2, "Payroll survey", ha="right", va="bottom", color=d4.TEXT_MUTED, fontsize=d4.NOTE_PT)
    ax.set_ylim(-24, 30)
    ax.set_yticks(range(-20, 31, 10))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{abs(v):.0f}"))
    ax.set_xlim(T("2014-12-01"), T("2026-10-20"))
    ax.set_xticks([T(f"{y}-01-01") for y in range(2016, 2027, 2)], range(2016, 2027, 2))
    p.out(fig, "sep26-11-state-gaps",
          [(d, "" if not ok[d] else int(t.loc[d, k]), n) for k, n in (("ahead", "States where employed residents ran 2+ points ahead of jobs"),
                                                                     ("trail", "States where employed residents trailed jobs by 2+ points"))
           for d in t.index],
          title="States where residents’ jobs and employers’ jobs disagree", data_through="2026-09-01", cadence="monthly",
          source="U.S. Bureau of Labor Statistics (LAUS, QCEW, CES); Data 4 The People analysis", width="wide",
          caption="Number of states, of 50 plus DC, where the one-year change in employed residents differs from the one-year "
                  "change in jobs by 2 points or more. Not seasonally adjusted. Jobs from tax records through March 2026, then "
                  "the payroll survey. No estimate for October 2025.",
          alt="Monthly bar chart, January 2015 to September 2026: the number of states, of 50 plus DC, where the one-year change "
              "in employed residents differs from jobs by 2 points or more. Blue bars above the line: residents ran ahead. Orange "
              "bars below: they trailed. A dashed line marks March 2020. Before it, counts stay under 5. Up to 28 states ran "
              "ahead in 2020 and early 2021. Trailing counts reach 18 in August 2021, are 0 to 3 in 2025, then 18 in June "
              "2026 and 14 in September.")
    p.cover(["Labor force", "loss across", "U.S. counties"], ["Share in structural", "loss, each September"], lambda ax: bars(ax, 7))


# ---- five-takeaways-labor-force-decline ---------------------------------------------------------

STATES = {"VT": "Vermont", "MI": "Michigan", "WY": "Wyoming", "CO": "Colorado", "IL": "Illinois", "SC": "South Carolina",
          "NV": "Nevada", "ND": "North Dakota", "AR": "Arkansas", "AK": "Alaska"}


def watch_states(p, stem, s, flag, **meta):
    """Five states with the largest share of counties carrying this flag."""
    down = flag == NEGATIVE
    other, word = (POSITIVE, "positive") if down else (NEGATIVE, "negative")
    g = s.groupby("state").agg(n=("flag", "size"), k=("flag", lambda f: (f == flag).sum()), o=("flag", lambda f: (f == other).sum())).astype(int)
    g["pct"] = 100 * g.k / g.n
    g = g[g.n >= 10].sort_values("pct", ascending=False).head(5)
    fig, ax = d4.figure(1600, 1100)
    ax.barh(range(5), g.pct, height=0.42, color=DOWN if down else UP)
    for i, (st, r) in enumerate(g.iterrows()):
        name = ax.annotate(STATES[st], (0, i - 0.24), xytext=(0, 5), **OFF, va="bottom", ha="left", fontsize=d4.LABEL_PT, **BOLD)
        fig.canvas.draw()
        ax.annotate(f"{r.k:.0f} of {r.n:.0f} counties, {'none' if r.o == 0 else int(r.o)} on {word} watch", (1, 0),
                    xycoords=name, xytext=(8, 0), **OFF, va="bottom", ha="left", fontsize=d4.NOTE_PT, color=d4.TEXT_MUTED)
        ax.annotate(f"{r.pct:.0f}%", (r.pct, i), xytext=(8, 0), **OFF, va="center", fontsize=d4.LABEL_PT, **BOLD)
    ax.set_xlim(0, 104)
    ax.set_ylim(4.35, -0.75)
    ax.set_axis_off()
    p.out(fig, stem, [(JULY, round(r.pct, 4), f"{STATES[st]}: {r.k:.0f} of {r.n:.0f} counties, {r.o:.0f} on {word} watch")
                      for st, r in g.iterrows()], data_through="2026-07-01", **meta)
    return g


def watch_map(p, stem, s, state, flag, labels, **meta):
    down = flag == NEGATIVE
    geo = json.loads((DATA / "geo.json").read_text())
    q = s[s.state == state].set_index("fips")
    fig = plt.figure(figsize=(8, 6.4), dpi=d4.DPI)
    ax = fig.add_axes([0.02, 0.02, 0.96, 0.88])
    shapes, colors, pts, mid = [], [], [], {}
    for c in geo["counties"]:
        if c["fips"] not in q.index:
            continue
        for ring in c["rings"]:
            r = np.array(ring, float).reshape(-1, 2) / geo["units"]
            shapes.append(Polygon(r, closed=True))
            colors.append((DOWN if down else UP) if q.flag[c["fips"]] == flag else "#c9ced4")
            pts.append(r)
        b = c["bbox"]
        mid[c["name"]] = ((b[0] + b[2]) / 2 / geo["units"], (b[1] + b[3]) / 2 / geo["units"])
    ax.add_collection(PatchCollection(shapes, facecolor=colors, edgecolor=d4.BG, linewidth=0.9))
    r = np.vstack(pts)
    (x0, y0), (x1, y1) = r.min(0), r.max(0)
    ax.set_xlim(x0 - 1, x1 + (x1 - x0) * 0.34)
    ax.set_ylim(y1 + 1, y0 - 1)                    # y runs downward
    ax.set_aspect("equal")
    ax.set_axis_off()
    for name, (dx, dy, ha) in labels.items():
        ax.annotate(name, mid[name], xytext=(dx, dy), **OFF, ha=ha, va="center", fontsize=d4.TICK_PT, **BOLD,
                    arrowprops=dict(arrowstyle="-", color=d4.TEXT, lw=1, shrinkA=3, shrinkB=0))
    fig.text(0.03, 0.945, "Negative watch" if down else "Positive watch", fontsize=d4.LABEL_PT,
             color=DOWN_TEXT if down else UP_TEXT, va="center", **BOLD)
    fig.text(0.36, 0.945, "Not flagged", fontsize=d4.LABEL_PT, color=d4.TEXT_MUTED, va="center", **BOLD)
    word = "Negative watch" if down else "Positive watch"
    p.out(fig, stem, [(JULY, word if f == flag else "Not flagged", a) for a, f in zip(q.area, q.flag)],
          data_through="2026-07-01", width="wide", **meta)
    return q


def takeaways(p):
    cl, lf, flags = july_data()
    s = cl[cl.date == JULY].copy()
    s["flag"] = s.fips.map(flags)

    g = loss_share(cl)
    bridged = g.share.interpolate()
    oct25 = T("2025-10-01")
    assert g.index[g.share.isna()].tolist() == [oct25]
    top = g.loc[JULY]

    def line(ax, lw=2.8):
        ax.fill_between(g.index, 0, bridged, color=BLUE, alpha=0.10, linewidth=0)
        ax.plot(bridged.loc["2025-09-01":"2025-11-01"], color=BLUE, lw=lw * 0.8, ls=(0, (1.6, 1.4)), zorder=3)
        ax.plot(g.index, g.share, color=BLUE, lw=lw, zorder=4)
        ax.plot([JULY], [top.share], "o", color=BLUE, zorder=5, clip_on=False)
        ax.set_ylim(0, 48)
        ax.set_yticks(range(0, 41, 10))
        ax.yaxis.set_major_formatter(pct)
        ax.set_xlim(g.index[0], JULY + pd.DateOffset(months=4))

    lead = dict(arrowstyle="-", color=GRAY, lw=1, shrinkA=2, shrinkB=5)
    fig, ax = d4.figure()
    line(ax)
    ax.set_xticks([T(f"{y}-01-01") for y in range(2010, 2027, 4)], range(2010, 2027, 4))
    ax.get_xticklabels()[0].set_ha("left")
    ax.annotate(f"July 2026: {top.share:.0f}% of counties,\n{top.sl:,.0f} of {top.total:,.0f}", (JULY, top.share), xytext=(6, 16), **OFF,
                ha="right", va="bottom", fontsize=d4.TICK_PT, linespacing=1.2, color=UP_TEXT, **BOLD)
    peak = g.share.loc["2020"].idxmax()
    ax.annotate(f"COVID peak,\n{peak:%B %Y}: {g.share[peak]:.1f}%", (peak, g.share[peak]), xytext=(T("2019-06-01"), 36), textcoords="data",
                ha="right", va="center", fontsize=d4.NOTE_PT, color=d4.TEXT_MUTED, linespacing=1.2, arrowprops=lead)
    first = g.iloc[0]
    ax.annotate(f"January 2010: {first.share:.0f}%, {first.sl:.0f} counties", (g.index[0], first.share), xytext=(T("2010-11-01"), 2.6),
                textcoords="data", ha="left", va="center", fontsize=d4.NOTE_PT, color=d4.TEXT_MUTED, arrowprops=lead)
    ax.annotate("No county data,\nOctober 2025", (T("2026-07-01"), 24.6), ha="right", va="center", fontsize=d4.NOTE_PT, color=d4.TEXT_MUTED, linespacing=1.2)
    ax.plot([oct25, oct25], [28, bridged[oct25] - 1], color=GRAY, lw=1)
    p.out(fig, "01-structural-loss-over-time", [(d, "" if pd.isna(v) else round(v, 4), "Structural loss, percent of counties") for d, v in g.share.items()],
          title="Counties in structural labor force loss, 2010 to 2026", data_through="2026-07-01", cadence="monthly",
          caption="Percent of U.S. counties whose labor force is more than 10% below the same month 20 years earlier, monthly.",
          alt="Line chart of the share of U.S. counties in structural labor force loss, every month from January 2010 through July "
              "2026. The line climbs from 7% of counties, or 219, at the start to 40%, or 1,281 of 3,214, in July 2026, which is the "
              "highest reading on record. It passes the previous peak of 38.8% set in May 2020.")

    rows = []
    for y in range(1990, 2027):
        r = (lf.loc[T(f"{y}-07-01")] / lf.loc[T(f"{y}-01-01")] - 1).dropna()
        rows.append((y, (r < 0).mean() * 100))
    t = pd.Series(dict(rows))
    med = t.loc[1990:2019].median()
    fig, ax = d4.figure()
    ax.bar(t.index, t, color=DOWN, width=0.8, linewidth=0)
    ax.bar(t.index, 100 - t, bottom=t, color=[0.28 * a + 0.72 for a in matplotlib.colors.to_rgb(UP)], width=0.8, linewidth=0)
    ax.axhline(med, color=d4.TEXT, lw=1.3, ls=(0, (4, 3)))
    box = dict(facecolor=d4.BG, edgecolor="none", pad=1.5)
    ax.annotate(f"1990 to 2019 median: {med:.0f}%", (1989.6, 36), ha="left", va="center", fontsize=d4.NOTE_PT, bbox=box, **BOLD)
    ax.plot([1993, 1993], [33, med + 0.4], color=d4.TEXT, lw=1)
    for y, x, ha, v in ((2020, 2020, "center", t[2020] + 1.4), (2025, 2025.4, "right", t[2025] + 1.4), (2026, 2026.6, "right", t[2026] + 7.5)):
        ax.annotate(f"{t[y]:.0f}%", (x, v), ha=ha, va="bottom", fontsize=d4.TICK_PT, bbox=dict(box, pad=1), **BOLD)
    ax.plot([2026, 2026], [t[2026], t[2026] + 7.5], color=d4.TEXT, lw=1)
    ax.set_ylim(0, 100)
    ax.set_yticks(range(0, 101, 25))
    ax.yaxis.set_major_formatter(pct)
    ax.set_xticks([1990, 1995, 2000, 2005, 2010, 2015, 2020, 2026])
    ax.set_xlim(1989.4, 2026.7)
    ax.get_xticklabels()[0].set_ha("left")
    for x, w, c in ((0, "Lost labor force", DOWN_TEXT), (0.36, "Gained or held", UP_TEXT)):
        ax.text(x, 1.05, w, transform=ax.transAxes, fontsize=d4.LABEL_PT, color=c, **BOLD)
    p.out(fig, "02-january-to-july", [(T(f"{y}-07-01"), round(v, 4), n) for n, q in (("Lost labor force, percent of counties", t),
                                                                                    ("Gained or held, percent of counties", 100 - t)) for y, v in q.items()],
          title="The weakest first seven months outside the pandemic", data_through="2026-07-01", cadence="yearly",
          caption="Percent of U.S. counties whose labor force fell from January to July of each year, 1990 to 2026.",
          alt="Stacked bar chart, one bar per year from 1990 to 2026, showing the share of U.S. counties whose labor force fell "
              "between January and July of the same year. The orange share, counties that lost labor force, is 38% in 2026 and 35% "
              "in 2025, against a 1990 to 2019 median of 21%. Only 2020, at 61%, was worse.")

    watch_states(p, "03a-negative-watch-states", s, NEGATIVE, title="Five states with the largest share on negative watch",
                 caption="Percent of each state’s counties on negative watch, July 2026: labor force down from a year ago and from "
                         "three years ago.",
                 alt="Horizontal bar chart of the five states with the largest share of counties on negative watch in July 2026. "
                     "Vermont leads at 93%, or 13 of 14 counties, then Michigan at 87% with 72 of 83, Wyoming at 83% with 19 of 23, "
                     "Colorado at 56% with 36 of 64, and Illinois at 49% with 50 of 102. Only Illinois has any counties on positive "
                     "watch, with four.")
    q = watch_map(p, "03b-mi-negative-watch", s, "MI", NEGATIVE,
                  {"Macomb": (62, 34, "left"), "Oakland": (80, 0, "left"), "Wayne": (62, -36, "left")},
                  title="Michigan: 72 of 83 counties are losing labor force",
                  caption="Counties on negative watch, July 2026. No Michigan county is on positive watch.",
                  alt="Map of Michigan’s 83 counties for July 2026. Seventy-two are shaded orange for negative watch and eleven are "
                      "gray. The gray exceptions include the Detroit metro counties of Wayne, Oakland and Macomb, which are labeled. "
                      "No Michigan county is on positive watch.")
    assert ((q.flag == NEGATIVE).sum(), len(q), (q.flag == POSITIVE).sum()) == (72, 83, 0)

    co = s[s.state == "CO"].nlargest(10, "labor_force").copy()
    co["yoy"] = [(lf.loc[JULY, f] / lf.loc[T("2025-07-01"), f] - 1) * 100 for f in co.fips]
    co["name"] = co.area.str.replace(", CO", "").str.replace(" County/city", "").str.replace(" County", "")
    assert co[co.flag == NEGATIVE].name.tolist() == ["Boulder"]
    fig, ax = d4.figure(1600, 1200)
    ax.barh(range(10), co.yoy, height=0.62, color=DOWN)
    for i, r in enumerate(co.itertuples()):
        ax.annotate(signed(r.yoy), (r.yoy, i), xytext=(-7, 0), **OFF, ha="right", va="center", fontsize=d4.TICK_PT, **BOLD)
        ax.annotate(f"{r.labor_force / 1000:,.0f}K workers", (0, i), xytext=(10, 0), **OFF, ha="left", va="center",
                    fontsize=d4.NOTE_PT, color=d4.TEXT_MUTED, annotation_clip=False)
    ax.axvline(0, color=d4.TEXT_MUTED, lw=1)
    ax.set_yticks(range(10), co.name)
    ax.tick_params(axis="y", labelcolor=d4.TEXT)
    ax.set_ylim(9.5, -0.5)
    ax.set_xlim(co.yoy.min() * 1.27, 0)
    ax.set_xticks([])
    ax.grid(False)
    ax.spines["bottom"].set_visible(False)
    p.out(fig, "03c-co-largest-counties", [(JULY, round(r.yoy, 4), f"{r.name}, percent change since July 2025") for r in co.itertuples()]
          + [(JULY, int(r.labor_force), f"{r.name}, labor force") for r in co.itertuples()],
          title="Colorado’s largest counties are all shrinking", data_through="2026-07-01",
          caption="Percent change in labor force, July 2025 to July 2026, and labor force in July 2026. Only Boulder is on negative watch.",
          alt="Horizontal bar chart of the year-over-year change in labor force for Colorado’s ten largest counties, July 2025 to July "
              "2026. Every bar is negative, from Larimer at 0.8% down to Mesa at 2.7%. Denver, the largest at 448,000 workers, is down "
              "1.8%. Only Boulder is on negative watch.")

    watch_states(p, "04a-positive-watch-states", s, POSITIVE, title="Five states with the largest share on positive watch",
                 caption="Percent of each state’s counties on positive watch, July 2026: labor force climbing off a low and above "
                         "where it was three years ago.",
                 alt="Horizontal bar chart of the five states with the largest share of counties on positive watch in July 2026. South "
                     "Carolina leads at 85%, or 39 of 46 counties, then Nevada at 76% with 13 of 17, North Dakota at 68% with 36 of 53, "
                     "Arkansas at 52% with 39 of 75, and Alaska at 48% with 11 of 23. No South Carolina county is on negative watch.")
    q = watch_map(p, "04b-sc-positive-watch", s, "SC", POSITIVE,
                  {"Cherokee": (104, 14, "left"), "Georgetown": (52, 0, "left"), "Orangeburg": (-150, -62, "center")},
                  title="South Carolina: 39 of 46 counties are turning back up",
                  caption="Counties on positive watch, July 2026. No South Carolina county is on negative watch.",
                  alt="Map of South Carolina’s 46 counties for July 2026. Thirty-nine are shaded blue for positive watch and seven are "
                      "gray, including Orangeburg, Georgetown and Cherokee, which are labeled. No county in the state is on negative watch.")
    assert ((q.flag == POSITIVE).sum(), len(q), (q.flag == NEGATIVE).sum()) == (39, 46, 0)

    yoy = (lf / lf.shift(12) - 1) * 100
    share = {}
    for d, k in cl[cl.category.astype(str) == LABELS[-1]].groupby("date"):
        v = yoy.loc[d, k.fips].dropna()
        if len(v) >= 20:
            share[d] = (v < 0).mean() * 100
    h = pd.Series(share).sort_index()
    h = h.reindex(pd.date_range(h.index.min(), h.index.max(), freq="MS"))
    fig, ax = d4.figure()
    ax.fill_between(h.index, 0, h.interpolate(), color=BLUE, alpha=0.10, linewidth=0)
    ax.plot(h.index, h, color=BLUE, lw=2.6)
    ax.plot([JULY], [h[JULY]], "o", color=BLUE, zorder=5)
    ax.set_ylim(0, 92)
    ax.set_yticks(range(0, 81, 20))
    ax.yaxis.set_major_formatter(pct)
    ax.set_xlim(h.index[0], JULY + pd.DateOffset(months=4))
    ax.set_xticks([T(f"{y}-01-01") for y in range(2010, 2027, 4)], range(2010, 2027, 4))
    ax.get_xticklabels()[0].set_ha("left")
    ax.annotate(f"July 2026: {h[JULY]:.0f}%", (JULY + pd.DateOffset(months=4), 65), ha="right",
                va="center", fontsize=d4.TICK_PT, color=UP_TEXT, **BOLD)
    ax.plot([JULY, JULY], [h[JULY] + 2, 61], color=GRAY, lw=1)
    d = T("2020-04-01")
    ax.annotate(f"Pandemic: {h[d]:.0f}%", (d, h[d]), xytext=(T("2020-10-01"), 86), textcoords="data", ha="left", va="center",
                fontsize=d4.NOTE_PT, color=d4.TEXT_MUTED, arrowprops=lead)
    d = T("2023-07-01")
    ax.annotate(f"Three years\nago: {h[d]:.0f}%", (d, h[d]), xytext=(T("2023-02-01"), 26), textcoords="data", ha="center", va="center",
                fontsize=d4.NOTE_PT, color=d4.TEXT_MUTED, linespacing=1.2, arrowprops=lead)
    p.out(fig, "05a-hypergrowth-falling", [(d, "" if pd.isna(v) else round(v, 4), "Hyper-growth counties below a year earlier, percent") for d, v in h.items()],
          title="Even the fastest-growing counties have stopped growing", data_through="2026-07-01", cadence="monthly",
          caption="Percent of hyper-growth counties whose labor force is below the same month a year earlier, monthly.",
          alt="Line chart of the share of hyper-growth counties whose labor force is below the same month a year earlier, monthly from "
              "2010 to 2026. The share stays under 9% from 2022 through 2024, then climbs to 48% by July 2026. The pandemic peak was 77% "
              "in April 2020.")

    counties = [("05-1-wake-nc", "37183", "Wake County, North Carolina"), ("05-2-mecklenburg-nc", "37119", "Mecklenburg County, North Carolina"),
                ("05-3-denver-co", "08031", "Denver County, Colorado"), ("05-4-loudoun-va", "51107", "Loudoun County, Virginia"),
                ("05-5-pinal-az", "04021", "Pinal County, Arizona"), ("05-6-benton-ar", "05007", "Benton County, Arkansas"),
                ("05-7-charleston-sc", "45019", "Charleston County, South Carolina"), ("05-8-midland-tx", "48329", "Midland County, Texas")]
    twenty = s.set_index("fips")["pct_change"] * 100
    for stem, f, name in counties:
        county(p, stem, name, lf[f].loc["2016-01-01":], twenty[f])

    def cover(ax):
        line(ax, 2.4)
        ax.set_xticks([T(f"{y}-01-01") for y in (2010, 2018, 2026)], (2010, 2018, 2026))
        ax.get_xticklabels()[0].set_ha("left")
    p.cover(["U.S. counties", "with a smaller", "labor force"], ["Share in structural", "loss, 2010 to 2026"], cover)


def county(p, stem, name, v, over20):
    now, ago = v[JULY], v[T("2025-07-01")]
    yoy = (now / ago - 1) * 100
    rising, peak = yoy > 0, v.idxmax()
    color = UP if rising else DOWN
    fig, ax = d4.figure()
    ax.axvspan(T("2025-07-01"), JULY, color=d4.TEXT, alpha=0.07, lw=0)
    ax.plot(v.index, v, color=color, lw=3)
    ax.plot([JULY], [now], "o", color=color, zorder=5)
    lo, hi = v.min(), v.max()
    if not rising:
        ax.plot([peak], [hi], "o", color=d4.TEXT_MUTED, zorder=5)
        ax.annotate(f"peak {peak:%b %Y}", (peak, hi), xytext=(0, 12), **OFF, ha="center", va="bottom", fontsize=d4.NOTE_PT, color=d4.TEXT, **HALO)
    ax.set_ylim(lo - (hi - lo) * 0.12, hi + (hi - lo) * 0.24)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x / 1000:,.0f}K"))
    ax.set_xticks([T(f"{y}-01-01") for y in range(2016, 2027, 2)], range(2016, 2027, 2))
    ax.annotate("past 12\nmonths", (T("2026-01-01"), 0.02), xycoords=("data", "axes fraction"), ha="center", va="bottom",
                fontsize=d4.NOTE_PT, color=d4.TEXT_MUTED, linespacing=1.15)
    top = f"peaks in {peak:%B %Y}" if not rising else "ends at its highest point"
    p.out(fig, stem, [(d, "" if pd.isna(x) else int(x), f"{name}, labor force") for d, x in v.items()], carousel=True,
          title=name, data_through="2026-07-01", cadence="monthly",
          caption=f"Labor force, monthly. Up {over20:.0f}% over 20 years, and {'up' if rising else 'down'} {abs(yoy):.1f}% in the past year.",
          alt=f"Line chart of {name}’s monthly labor force from 2016 to July 2026, in {'blue' if rising else 'orange'}. It starts near "
              f"{v.iloc[0] / 1000:,.0f},000 and {top}, {'at' if rising else 'near'} {'about ' if rising else ''}{hi / 1000:,.0f},000. "
              + (f"It is up {yoy:.1f}% over the past year." if rising else f"It is at about {now / 1000:,.0f},000 in July 2026, down {-yoy:.1f}% over the past year."))


POSTS = {"labor-force-september-2026": september, "five-takeaways-labor-force-decline": takeaways}


def main():
    for slug in sys.argv[1:] or POSTS:
        POSTS[slug](Post(slug))
        print("done", slug)


if __name__ == "__main__":
    main()
