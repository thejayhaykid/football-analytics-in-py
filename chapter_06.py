import pandas as pd
import statsmodels.formula.api as smf
import statsmodels.api as sm
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
from scipy.stats import poisson

from fb_analytics.data import get_play_by_play_data
from helpers.logger import setup_logging


def load_passing_plays(seasons: range) -> pd.DataFrame:
    pbp = get_play_by_play_data(seasons)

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


def graph_touchdowns(summary: pd.DataFrame) -> None:
    touchdowns = pd.Series(
        pd.to_numeric(summary["pass_td_y"], errors="coerce"),
        dtype="float64",
    ).dropna()

    mean_summary = float(touchdowns.mean())

    plot_pos_py = pd.DataFrame(
        {
            "x": range(0, 7),
            "expected": [poisson.pmf(x, mean_summary) for x in range(0, 7)],
        }
    )

    sns.histplot(x=touchdowns.to_numpy(), stat="probability")
    plt.plot(plot_pos_py.x, plot_pos_py.expected)
    plt.show()


def get_x(summary: pd.DataFrame, seasons: range) -> pd.DataFrame:
    geq10 = summary.query("n_passes >= 10")
    weeks_in_a_season = range(1, 22 + 1)

    # take the average touchdown passes for each QB for the previous season
    # and current season up to the current game
    x_py = pd.DataFrame()
    for season_idx in seasons:
        for week_idx in weeks_in_a_season:
            q = f"(season == {str(season_idx -1)}) | (season == {str(season_idx)} & week < {str(week_idx)})"
            week_calc_py = (
                geq10.query(q)
                .groupby(["passer_id", "passer"])
                .agg({"pass_td_y": ["count", "mean"]})
            )
            week_calc_py.columns = list(map("_".join, week_calc_py.columns))
            week_calc_py.reset_index()
            week_calc_py.rename(
                columns={
                    "pass_td_y_count": "prior_games_count",
                    "pass_td_y_mean": "pass_td_rate",
                }
            )
            week_calc_py["season"] = season_idx
            week_calc_py["week"] = week_idx
            x_py = pd.concat([x_py, week_calc_py])

    geq10 = (
        geq10.query("season != 2016")
        .merge(x_py, on=["season", "week", "passer_id", "passer"], how="inner")
        .rename(
            columns={
                "pass_td_y_count": "prior_games_count",
                "pass_td_y_mean": "pass_td_rate",
            }
        )
    )
    return geq10


def expected_td_calc(pass_fit: pd.DataFrame):
    model = smf.glm(
        formula="pass_td_y ~ pass_td_rate + total_line",
        data=pass_fit,
        family=sm.families.Poisson(),
    ).fit()

    pass_fit = pass_fit.copy()
    pass_fit["exp_pass_td"] = model.predict()
    # logging.info(pass_fit_py.summary())
    return pass_fit, model


def print_mahomes(exp_td: pd.DataFrame) -> None:
    filter_by = 'passer == "P.Mahomes" & season == 2022 & week == 22'
    cols_look = [
        "season",
        "week",
        "passer",
        "total_line",
        "prior_games_count",
        "pass_td_rate",
        "exp_pass_td",
    ]

    print(exp_td.query(filter_by)[cols_look])


def main() -> None:
    setup_logging()
    seasons = range(2016, 2022 + 1)
    passing = get_play_by_play_data(seasons)
    summary = summarize_passing_touchdowns(passing)
    # counts = count_groups_by_touchdown(summary)
    # graph_touchdowns(summary)
    x = get_x(summary, seasons)
    exp_td, model = expected_td_calc(x)
    print(np.exp(model.params))
    print_mahomes(exp_td)
    # logging.info(x.query('passer == "J.Burrow"').tail())

    # logging.info(counts)
    # counts.describe()


if __name__ == "__main__":
    main()
