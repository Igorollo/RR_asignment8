import csv
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("MPLCONFIGDIR", str(ROOT / ".matplotlib"))
os.environ.setdefault("XDG_CACHE_HOME", str(ROOT / ".cache"))
os.environ.setdefault("MPLBACKEND", "Agg")

import matplotlib.pyplot as plt


DATA_PATH = ROOT / "data" / "csi_miami_season_viewership.csv"
FIGURES_DIR = ROOT / "report" / "figures"


def read_rows():
    with DATA_PATH.open(newline="") as handle:
        rows = list(csv.DictReader(handle))
    for row in rows:
        row["season"] = int(row["season"])
        row["episodes"] = int(row["episodes"])
        row["rank"] = int(row["rank"])
        row["avg_us_viewers_millions"] = float(row["avg_us_viewers_millions"])
        row["season_to_season_change_millions"] = (
            float(row["season_to_season_change_millions"])
            if row["season_to_season_change_millions"]
            else None
        )
    return rows


def style_axis(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", color="#d8d8d8", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(axis="both", labelsize=10)


def plot_viewership(rows):
    seasons = [row["season"] for row in rows]
    viewers = [row["avg_us_viewers_millions"] for row in rows]

    fig, ax = plt.subplots(figsize=(8.0, 4.5))
    ax.plot(seasons, viewers, color="#c7502f", linewidth=2.5, marker="o", markersize=6)
    ax.fill_between(seasons, viewers, min(viewers) - 0.8, color="#f4c36a", alpha=0.28)
    style_axis(ax)
    ax.set_title("CSI: Miami average U.S. viewers by season", fontsize=14, pad=14)
    ax.set_xlabel("Season", fontsize=11)
    ax.set_ylabel("Average viewers (millions)", fontsize=11)
    ax.set_xticks(seasons)
    ax.set_ylim(9.5, 20.0)

    peak_row = max(rows, key=lambda row: row["avg_us_viewers_millions"])
    ax.annotate(
        "Peak: 19.00M",
        xy=(peak_row["season"], peak_row["avg_us_viewers_millions"]),
        xytext=(peak_row["season"] + 0.6, peak_row["avg_us_viewers_millions"] - 0.4),
        arrowprops={"arrowstyle": "->", "color": "#555555", "lw": 1.0},
        fontsize=10,
    )

    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "viewership_over_time.png", dpi=180)
    plt.close(fig)


def plot_changes(rows):
    change_rows = [row for row in rows if row["season_to_season_change_millions"] is not None]
    labels = [f"S{row['season'] - 1}->S{row['season']}" for row in change_rows]
    changes = [row["season_to_season_change_millions"] for row in change_rows]
    colors = ["#3f7f5f" if value >= 0 else "#c7502f" for value in changes]

    fig, ax = plt.subplots(figsize=(8.0, 4.5))
    ax.bar(labels, changes, color=colors, width=0.68)
    style_axis(ax)
    ax.axhline(0, color="#555555", linewidth=1.0)
    ax.set_title("Season-to-season change in average U.S. viewers", fontsize=14, pad=14)
    ax.set_xlabel("Season transition", fontsize=11)
    ax.set_ylabel("Change in viewers (millions)", fontsize=11)
    ax.set_ylim(-3.5, 1.9)
    ax.tick_params(axis="x", rotation=35)

    for index, value in enumerate(changes):
        y_position = value + 0.12 if value >= 0 else value - 0.28
        ax.text(index, y_position, f"{value:+.2f}", ha="center", va="center", fontsize=9)

    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "viewership_change.png", dpi=180)
    plt.close(fig)


def main():
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    rows = read_rows()
    plot_viewership(rows)
    plot_changes(rows)


if __name__ == "__main__":
    main()
