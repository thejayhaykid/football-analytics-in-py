from pathlib import Path

import nfl_data_py as nfl
import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def get_play_by_play_data(years: int | range) -> pd.DataFrame:
    """Load one or more seasons, caching each season as its own Parquet file."""
    season_years = [years] if isinstance(years, int) else list(years)

    if not season_years:
        raise ValueError("At least one season year is required.")

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    yearly_data = []

    for year in season_years:
        cache_file = DATA_DIR / f"pbp_{year}.parquet"

        if cache_file.exists():
            print(f"Loading cached data for {year} from {cache_file}")
            season_data = pd.read_parquet(cache_file)
        else:
            print(f"Downloading play-by-play data for {year}")
            season_data = nfl.import_pbp_data([year])
            season_data.to_parquet(cache_file, index=False)
            print(f"Saved cache to {cache_file}")

        yearly_data.append(season_data)

    return pd.concat(yearly_data, ignore_index=True)
