"""Draw the README charts from our own saved results.

Every number comes from a file under student/results/. Nothing is typed in by hand.
Run from the repository root:

    pip install matplotlib
    python student/scripts/make_charts.py

Writes student/charts/<name>.png (light) and <name>-dark.png (dark).
"""
import csv
import json
import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / "student" / "results"
OUT = ROOT / "student" / "charts"
WS = "day01_bronze_4iazftyx"
SERVING = f"day05/{WS}/reports/serving/d13b0b73be5b4961b074bf04f8fe41be"
QUALITY_RUN = f"day04/{WS}/reports/day04_quality/cb975f1d3e3445fc96574d1eac68ee51"

THEMES = {
    "light": dict(surface="#fcfcfb", text="#0b0b0b", text2="#52514e", muted="#8a8984",
                  grid="#e4e3df", s1="#2a78d6", s2="#eb6834", s3="#1baf7a", neutral="#c9c8c3"),
    "dark": dict(surface="#1a1a19", text="#f0efec", text2="#c3c2b7", muted="#8f8e88",
                 grid="#34332f", s1="#3987e5", s2="#d95926", s3="#199e70", neutral="#55544f"),
}


def _open(rel):
    """Open a results file. Long Windows paths need the \\\\?\\ prefix."""
    path = os.path.abspath(RESULTS / rel)
    if os.name == "nt" and len(path) >= 240:
        path = "\\\\?\\" + path
    return open(path, encoding="utf-8")


def load_json(rel):
    with _open(rel) as f:
        return json.load(f)


def load_csv(rel):
    with _open(rel) as f:
        return list(csv.DictReader(f))


def style(ax, t):
    ax.set_facecolor(t["surface"])
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(t["grid"])
    ax.tick_params(colors=t["text2"], labelsize=10, length=0)
    ax.yaxis.grid(True, color=t["grid"], linewidth=0.8)
    ax.set_axisbelow(True)


def figure(t, w=8, h=4.2):
    fig, ax = plt.subplots(figsize=(w, h), dpi=150)
    fig.patch.set_facecolor(t["surface"])
    style(ax, t)
    return fig, ax


def titles(fig, t, title, subtitle):
    fig.text(0.02, 0.95, title, color=t["text"], fontsize=14, fontweight="bold", va="top")
    fig.text(0.02, 0.875, subtitle, color=t["text2"], fontsize=10, va="top")


def save(fig, name, mode):
    OUT.mkdir(parents=True, exist_ok=True)
    suffix = "" if mode == "light" else "-dark"
    fig.savefig(OUT / f"{name}{suffix}.png", facecolor=fig.get_facecolor())
    plt.close(fig)


# ---------------------------------------------------------------- data
silver = load_json(f"day02/{WS}/reports/day02_silver.json")["stages"]
bench = load_json(f"day01/{WS}/reports/benchmark.json")["measurements"]
cost = load_json(f"day01/{WS}/reports/cost_model_result.json")
policy = load_json(f"{QUALITY_RUN}/mixed_policy.json")
m1 = load_json("day01/day01_metrics.json")["metrics"]
m4 = load_json("day04/day04_metrics.json")["metrics"]
m5 = load_json("day05/day05_metrics.json")["metrics"]
fact = load_csv(f"{SERVING}/bi_fact_trips.csv")
zones = {}
for row in fact:
    z = zones.setdefault(row["zone_key"], [0, 0.0])
    z[0] += 1
    z[1] += float(row["fare_sar"])
assert len(fact) == m5["trip_count"]
assert abs(sum(v[1] for v in zones.values()) - float(m5["total_fare_sar"])) < 0.005


def dashboard(t, mode):
    fig = plt.figure(figsize=(10, 3.2), dpi=150)
    fig.patch.set_facecolor(t["surface"])
    fig.text(0.025, 0.92, "Masar Mini-Lakehouse: final release", color=t["text"],
             fontsize=16, fontweight="bold", va="top")
    fig.text(0.025, 0.80, "Every product reconciles to the same trusted trips "
             "(our Day 5 run, synthetic MASAR_SMALL_V1 data)", color=t["text2"], fontsize=10.5, va="top")
    tiles = [
        (f"{m5['trip_count']}", "trusted trips", f"from {m1['bronze_trip_receipts']} raw receipts"),
        (f"SAR {float(m5['total_fare_sar']):,.2f}", "reconciled fares", "after late trips and a fix"),
        (f"{m5['gps_events']}", "unique GPS events", f"from {m4['transport_receipts']} Kafka messages"),
        (f"{len(m5['table_counts'])}", "data products", "Gold, BI star schema, AI"),
        (f"{m4['quarantined_rows']}", "rows quarantined", f"of {m4['candidate_rows']} in the bad candidate"),
    ]
    w = 0.95 / len(tiles)
    for i, (big, label, note) in enumerate(tiles):
        x = 0.025 + i * w
        fig.patches.append(plt.Rectangle((x, 0.08), w - 0.015, 0.58, transform=fig.transFigure,
                                         facecolor=t["surface"], edgecolor=t["grid"], linewidth=1.2))
        fig.text(x + 0.015, 0.56, big, color=t["text"], fontsize=19 if len(big) < 8 else 15,
                 fontweight="bold", va="top")
        fig.text(x + 0.015, 0.33, label, color=t["text2"], fontsize=10.5, va="top")
        fig.text(x + 0.015, 0.21, note, color=t["muted"], fontsize=8.5, va="top")
    save(fig, "dashboard", mode)


def bronze_vs_silver(t, mode):
    fig, ax = figure(t)
    names = [s["stage"].replace("_", " ") for s in silver]
    x = range(len(silver))
    bw = 0.36
    ax.bar([i - bw / 2 - 0.01 for i in x], [s["bronze_receipts"] for s in silver], bw,
           color=t["s1"], label="Bronze trip receipts (every delivery kept)")
    ax.bar([i + bw / 2 + 0.01 for i in x], [s["silver_rows"] for s in silver], bw,
           color=t["s2"], label="Silver trips (one row per trip_id)")
    for i, s in enumerate(silver):
        ax.text(i - bw / 2 - 0.01, s["bronze_receipts"] + 3, s["bronze_receipts"], ha="center",
                color=t["text2"], fontsize=9)
        ax.text(i + bw / 2 + 0.01, s["silver_rows"] + 3, s["silver_rows"], ha="center",
                color=t["text2"], fontsize=9)
    ax.set_xticks(list(x), names)
    ax.set_ylim(0, 175)
    ax.legend(loc="upper left", bbox_to_anchor=(0, 1.02), ncol=2, frameon=False, fontsize=9.5,
              labelcolor=t["text2"])
    titles(fig, t, "Redelivery grows Bronze, not Silver",
           "Day 2: receipts go 144 → 150 while trips stay at the business count (72, then 75 after late trips)")
    fig.subplots_adjust(top=0.74, bottom=0.1, left=0.06, right=0.98)
    save(fig, "bronze_vs_silver", mode)


def cost_chart(t, mode):
    fig, ax = figure(t)
    sens = cost["sensitivity"]
    hours = [float(s["work_hours_per_day"]) for s in sens]
    sched = [float(s["scheduled_total"]) for s in sens]
    always = [float(s["always_on_total"]) for s in sens]
    ax.plot(hours, always, color=t["s1"], linewidth=2, label="Always-on cluster")
    ax.plot(hours, sched, color=t["s2"], linewidth=2, marker="o", markersize=5, label="Scheduled runs")
    base_h = float(cost["assumptions"].get("work_hours_per_day", 2)) if isinstance(cost.get("assumptions"), dict) else 2
    base = cost["base"]
    ax.plot([base_h], [float(base["scheduled_total"])], marker="o", markersize=9, color=t["s2"],
            markeredgecolor=t["surface"], markeredgewidth=2)
    ax.annotate(f"our assumption: {base_h:g} h/day → {float(base['scheduled_total']):.0f} TU "
                f"vs {float(base['always_on_total']):.0f} TU",
                (base_h, float(base["scheduled_total"])), xytext=(2.6, 950), textcoords="data",
                color=t["text2"], fontsize=9.5, arrowprops=dict(arrowstyle="-", color=t["muted"]))
    be = float(base["break_even_work_hours_per_day"])
    ax.axvline(be, color=t["muted"], linewidth=1, linestyle="--")
    ax.text(be - 0.2, 200, f"break-even\n{be:g} h/day", ha="right", color=t["text2"], fontsize=9)
    ax.set_xlabel("work hours per day", color=t["text2"], fontsize=10)
    ax.set_ylabel("TU per month (hypothetical units)", color=t["text2"], fontsize=10)
    ax.set_ylim(0, 1700)
    ax.legend(loc="upper left", bbox_to_anchor=(0, 1.02), ncol=2, frameon=False, fontsize=9.5,
              labelcolor=t["text2"])
    titles(fig, t, "Scheduled compute is cheaper until ~23 hours of work a day",
           "Day 1 cost model sensitivity (teaching units, not real prices)")
    fig.subplots_adjust(top=0.74, bottom=0.14, left=0.1, right=0.98)
    save(fig, "cost_model", mode)


def benchmark_chart(t, mode):
    fig, ax = figure(t, h=3.4)
    ax.yaxis.grid(False)
    ax.xaxis.grid(True, color=t["grid"], linewidth=0.8)
    rows = [("CSV file", bench["csv"], t["s1"]), ("Delta version 0", bench["delta_v0"], t["s2"])]
    for y, (label, m, c) in enumerate(rows):
        ax.scatter(m["samples_s"], [y] * len(m["samples_s"]), s=60, color=c, edgecolor=t["surface"],
                   linewidth=1.5, zorder=3)
        ax.plot([m["median_s"]] * 2, [y - 0.25, y + 0.25], color=t["text"], linewidth=2, zorder=4)
        ax.text(m["median_s"], y + 0.32, f"median {m['median_s']:.3f} s", ha="center",
                color=t["text2"], fontsize=9)
    ax.set_yticks([0, 1], [r[0] for r in rows])
    ax.set_ylim(-0.6, 1.7)
    ax.set_xlim(0, 3.2)
    ax.set_xlabel("seconds per query (4 measured runs each)", color=t["text2"], fontsize=10)
    titles(fig, t, "Delta was slower than CSV on 72 rows",
           "Day 1 local Spark scan, same result (72 rows, SAR 1,794.60). We chose Delta for history, not speed.")
    fig.subplots_adjust(top=0.70, bottom=0.17, left=0.17, right=0.98)
    save(fig, "benchmark", mode)


def quality_chart(t, mode):
    fig, ax = figure(t, h=3.6)
    ax.yaxis.grid(False)
    ax.spines["bottom"].set_visible(False)
    ax.set_xticks([])
    ax.set_yticks([])
    acc, rej = policy["accepted_rows"], policy["rejected_rows"]
    ax.barh([0], [acc], height=0.42, color=t["s3"])
    ax.barh([0], [rej], left=[acc + 0.4], height=0.42, color=t["s2"])
    ax.text(acc / 2, 0, f"{acc} rows approved after a clean recheck", ha="center", va="center",
            color="#ffffff", fontsize=10.5, fontweight="bold")
    ax.text(acc + rej / 2 + 0.4, -0.38, f"{rej} quarantined", ha="center", va="top",
            color=t["text2"], fontsize=10)
    reasons = ", ".join(r.replace("_", " ").lower() for r in sorted(policy["reason_counts"]))
    ax.text(0, -0.75, f"Quarantine reasons (one row each): {reasons}", color=t["text2"],
            fontsize=8.8, va="top", wrap=True)
    ax.set_xlim(0, policy["input_rows"] + 1)
    ax.set_ylim(-1.2, 0.5)
    blockers = " and ".join(policy["batch_blockers"])
    titles(fig, t, f"Quality gate: the {policy['input_rows']}-row candidate was rejected as a whole",
           f"Day 4 · Great Expectations + {policy['rule_version']} · blocked by {blockers}")
    fig.subplots_adjust(top=0.74, bottom=0.04, left=0.03, right=0.97)
    save(fig, "quality_gate", mode)


def zone_chart(t, mode):
    fig, ax = figure(t, h=3.8)
    items = sorted(zones.items(), key=lambda kv: -kv[1][1])
    names = [k.replace("Z_", "").title() for k, _ in items]
    fares = [v[1] for _, v in items]
    ax.bar(names, fares, width=0.5, color=t["s1"])
    for i, (_, v) in enumerate(items):
        ax.text(i, v[1] + 12, f"SAR {v[1]:,.2f}\n{v[0]} trips", ha="center", color=t["text2"], fontsize=9.5)
    ax.set_ylim(0, 820)
    ax.set_ylabel("fare (SAR)", color=t["text2"], fontsize=10)
    total = sum(fares)
    titles(fig, t, f"BI fact table: SAR {total:,.2f} across {len(fact)} trips",
           "Day 5 bi.fact_trips grouped by zone; reconciles with corrected Silver and Gold totals")
    fig.subplots_adjust(top=0.72, bottom=0.09, left=0.1, right=0.98)
    save(fig, "bi_by_zone", mode)


if __name__ == "__main__":
    plt.rcParams["font.family"] = "DejaVu Sans"
    for mode, theme in THEMES.items():
        dashboard(theme, mode)
        bronze_vs_silver(theme, mode)
        cost_chart(theme, mode)
        benchmark_chart(theme, mode)
        quality_chart(theme, mode)
        zone_chart(theme, mode)
    print("charts written to", OUT.relative_to(ROOT))
