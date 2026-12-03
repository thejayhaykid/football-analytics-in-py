import os

import nfl_data_py as nfl
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
import statsmodels.api as sm
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import poisson

from fb_analytics.data import get_play_by_play_data

from pathlib import Path


def load_passing_plays(seasons: range) -> pd.DataFrame:
    pbp = load_pbp_data(seasons)

    # Keep only plays with a passer, and avoid adding an unused index column.
    passing = pbp.loc[pbp["passer_id"].notna()].reset_index(drop=True).copy()

    passing["pass_touchdown"] = passing["pass_touchdown"].fillna(0)
    passing["passer"] = passing["passer"].fillna("none")

    return passing


def summarize_passing_touchdowns(passing: pd.DataFrame) -> pd.DataFrame:
    summary = (
        passing.groupby(["season", "week", "passer_id", "passer"])
        .agg(
            pass_td_y=("pass_touchdown", "sum"),
            n_passes=("total_line", "count"),
            total_line=("total_line", "mean"),
        )
        .reset_index()
    )

    return summary.loc[summary["n_passes"] >= 10].copy()


def count_groups_by_touchdown(summary: pd.DataFrame) -> pd.DataFrame:
    return summary.groupby("pass_td_y").agg(group_count=("n_passes", "count"))


def graph_touchdowns(summary: pd.DataFrame) -> pd.DataFrame:
    mean_summary = summary.pass_td_y.mean()
    plot_pos_py = pd.DataFrame(
        {
            "x": range(0, 7),
            "expected": [poisson.pmf(x, mean_summary) for x in range(0, 7)],
        }
    )

    sns.histplot(summary["pass_td_y"], stat="probability")
    plt.plot(plot_pos_py.x, plot_pos_py.expected)
    plt.show()


def main() -> None:
    seasons = range(2016, 2023)
    passing = get_play_by_play_data(seasons)
    summary = summarize_passing_touchdowns(passing)
    counts = count_groups_by_touchdown(summary)
    graph_touchdowns(summary)

    # print(counts)
    # counts.describe()


if __name__ == "__main__":
    main()
