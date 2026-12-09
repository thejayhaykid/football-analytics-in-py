import logging

import pandas as pd

from fb_analytics.data import get_play_by_play_data
from helpers.logger import setup_logging


def summarize_passing_plays(
    pbp_data: pd.DataFrame, minimum_attempts: int = 100
) -> pd.DataFrame:
    """Summarize average air yards for passers above the attempt threshold."""
    passing_plays = pbp_data.query('play_type == "pass" and air_yards.notnull()')

    passer_summary = passing_plays.groupby(["passer_id", "passer"]).agg(
        air_yards_count=("air_yards", "count"), air_yards_mean=("air_yards", "mean")
    )

    return passer_summary.query("air_yards_count > @minimum_attempts").sort_values(
        "air_yards_mean", ascending=False
    )


def main() -> None:
    setup_logging()
    year = 2022
    pbp_data = get_play_by_play_data(year)
    summary = summarize_passing_plays(pbp_data)

    logging.info(summary.to_string())


if __name__ == "__main__":
    main()
