import logging
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns

from fb_analytics.data import get_play_by_play_data
from helpers.logger import setup_logging

logger = logging.getLogger(__name__)


def load_play_by_play(seasons):
    """Load play-by-play data for the requested seasons."""
    return get_play_by_play_data(seasons)


def prepare_pass_data(pbp):
    """Filter to pass plays with air yards and classify pass length."""
    logger.info("Filtering pass plays and classifying pass length...")
    passes = pbp.query("play_type == 'pass' & air_yards.notnull()").reset_index()

    passes["pass_length_air_yards"] = np.where(
        passes["air_yards"] >= 20, "long", "short"
    )

    logger.info("Replacing missing passing yards with 0...")
    passes["passing_yards"] = np.where(
        passes["passing_yards"].isnull(), 0, passes["passing_yards"]
    )

    return passes


def log_pass_summaries(passes):
    """Log passing-yards and EPA summaries for short and long passes."""
    for length in ("short", "long"):
        subset = passes.query("pass_length_air_yards == @length")

        logger.info(
            "Passing-yards summary for %s passes:\n%s",
            length,
            subset["passing_yards"].describe(),
        )
        logger.info("EPA summary for %s passes:\n%s", length, subset["epa"].describe())


def save_distribution_plot(data, output_path, *, binwidth=None):
    """Save a passing-yards distribution plot."""
    options = {"data": data, "x": "passing_yards"}
    if binwidth is not None:
        options["binwidth"] = binwidth

    plot = sns.displot(**options)

    if binwidth is not None:
        plot.set_axis_labels("Yards gained (or lost) during a passing play", "Count")

    plot.figure.savefig(output_path)
    plt.close(plot.figure)
    logger.info("Saved plot to %s", output_path)


def save_pass_length_boxplot(passes, output_path):
    """Save a boxplot comparing short and long passes."""
    fig, ax = plt.subplots()

    sns.boxplot(
        data=passes,
        x="pass_length_air_yards",
        y="passing_yards",
        ax=ax,
    )
    ax.set(
        xlabel="Pass length (long >= 20 yards, short < 20 yards)",
        ylabel="Yards gained (or lost) during a passing play",
    )

    fig.savefig(output_path)
    plt.close(fig)
    logger.debug("Saved plot to %s", output_path)


def save_plots(pbp, passes, output_dir="data"):
    """Save the passing-yards distribution plots and boxplot."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    save_distribution_plot(
        pbp,
        output_dir / "chapter_02_plot_1.png",
    )

    for length in ("short", "long"):
        subset = passes.query("pass_length_air_yards == @length")
        save_distribution_plot(
            subset,
            output_dir / f"chapter_02_plot_2_{length}.png",
            binwidth=1,
        )

    save_pass_length_boxplot(
        passes,
        output_dir / "chapter_02_boxplot_1.png",
    )


def summarize_passer_seasons(passes):
    """Group passing yards by passer and season, then log the summary."""
    grouped = passes.groupby(["passer_id", "passer", "season"]).agg(
        {"passing_yards": ["mean", "count"]}
    )
    grouped.columns = ["_".join(columns) for columns in grouped.columns]
    grouped = grouped.rename(
        columns={
            "passing_yards_mean": "ypa",
            "passing_yards_count": "n",
        }
    )

    logger.info("Passer-season summary:\n%s", grouped.describe())
    return grouped


def main():
    seasons = range(2016, 2023)
    pbp = load_play_by_play(seasons)
    passes = prepare_pass_data(pbp)

    log_pass_summaries(passes)
    save_plots(pbp, passes)
    summarize_passer_seasons(passes)


if __name__ == "__main__":
    setup_logging()
    main()
