import os

import nfl_data_py as nfl
import pandas as pd

DATA_DIR = "./data"


def load_pbp_data(year: int) -> pd.DataFrame:
    """Load play-by-play data from a local CSV, or download and cache it."""
    os.makedirs(DATA_DIR, exist_ok=True)
    file_path = os.path.join(DATA_DIR, f"pbp_py_chap_1_{year}.csv")

    if os.path.isfile(file_path):
        print(f"Reading {year} play-by-play data from local file...")
        return pd.read_csv(file_path, low_memory=False)

    print(f"Downloading {year} play-by-play data...")
    pbp_data = nfl.import_pbp_data([year])
    pbp_data.to_csv(file_path, index=False)
    return pbp_data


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
    year = 2022
    pbp_data = load_pbp_data(year)
    summary = summarize_passing_plays(pbp_data)

    print(summary.to_string())


if __name__ == "__main__":
    main()
