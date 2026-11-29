"""The Transit Gap Score: where do the most people need the subway and have the least
access to it? This is the proposal's actual deliverable -- everything in model_ridership*.py
answers a related but different question (how many riders would a *new* station draw),
which feeds a gap score but isn't one by itself.

Pop_day = jobs + students + a x residents (a = share of residents assumed to stay near
home during the day, default 0.5), the daytime-population formula already specified in
the README and used by the frontend's "People" view slider -- here it's finally computed
as a number instead of just a UI toggle.

Gap = how far beyond the walkable distance a hexagon's people have to walk
    = max(0, walk_to_entrance_m - threshold_m)

Score = percentile_rank(Pop_day density) x (walk distance beyond the threshold, in m), on
every hexagon with people in it, excluding hexagons that are mostly parks/airports/
cemeteries/water (nonresidential_nta) or mostly unbuildable land
(share_unbuilt_unlivable > 0.5) -- nobody needing a subway lives there.

This is a product, not a sum, because the proposal's own diagram is conjunctive ("many
people AND far from a station"), not additive: "low gap" requires few people OR a close
station, not just a below-average combination of the two. An earlier version of this
script summed z-scores instead, and it ranked Times Square -- 9 to 150 m from a subway
entrance -- as the #1 "gap," because its daytime population is so far outside the normal
range that it swamped the distance term entirely. A product doesn't have that failure
mode: a hexagon within the walkable threshold has dist_gap_m = 0, so its score is exactly
0 no matter how many people are in it. Population is still percentile-ranked (not used
raw) only so that one extreme hexagon's density can't dominate the product the same way
it dominated the sum.

The default distance is walking distance along streets to the nearest subway entrance
(scripts/features_walk.py). scripts/gap_score_distance_metric.py reruns this with
straight-line distance instead (nearest_station_m, from scripts/build_hexgrid.py) and
checks how much that changes the ranking -- the proposal asks this directly.

Writes data/model/results/:
  transit_gap_score.csv   one row per hexagon: Pop_day, the distance gap, the score, rank
  transit_gap_summary.md  top 20 by gap score, the Midtown/Lower Manhattan sanity check,
                          one page
Usage: python scripts/transit_gap_score.py [--threshold-m 800] [--stay-home-share 0.5]
"""

import argparse
from datetime import date

import numpy as np
import pandas as pd

from features_common import DATA

FEATURES = DATA / "features"
OUT = DATA / "model" / "results"

# well-served neighborhoods the proposal names explicitly -- the gap score should rank these low
SANITY_CHECK_NTAS = ["Midtown-Times Square", "Midtown South-Flatiron-Union Square",
                     "East Midtown-Turtle Bay", "Financial District-Battery Park City",
                     "Tribeca-Civic Center", "Greenwich Village"]


def score(threshold_m, stay_home_share, hexes=None, distance_col="walk_to_entrance_m"):
    """Compute the gap score for every hexagon. Returns the full table (including the
    ineligible hexagons, with NaN score) sorted by rank. Pure function, no file writes --
    `main()` below handles output, and scripts/gap_score_sensitivity.py and
    scripts/gap_score_distance_metric.py call this directly to compare thresholds or
    distance metrics without re-reading the CSV or re-printing anything each time.

    distance_col: which distance to use as "how far from the subway" -- the default,
    walk_to_entrance_m, is along streets (scripts/features_walk.py); passing
    nearest_station_m instead uses straight-line distance (scripts/build_hexgrid.py), which
    is what a naive version of this score would use if nobody had built a walking network."""
    if hexes is None:
        hexes = pd.read_csv(FEATURES / "hex_features.csv", comment="#")
    hexes = hexes.copy()

    hexes["pop_day"] = hexes.jobs + hexes.students + stay_home_share * hexes.population
    hexes["pop_day_density"] = hexes.job_density + hexes.student_density + stay_home_share * hexes.pop_density
    hexes["dist_gap_m"] = (hexes[distance_col] - threshold_m).clip(lower=0)

    eligible = (hexes.nonresidential_nta != 1) & (hexes.share_unbuilt_unlivable <= 0.5)

    hexes["pop_day_density_pct"] = np.nan
    hexes.loc[eligible, "pop_day_density_pct"] = hexes.loc[eligible, "pop_day_density"].rank(pct=True)
    hexes["gap_score"] = hexes.pop_day_density_pct * hexes.dist_gap_m

    hexes["rank"] = np.nan
    hexes.loc[eligible, "rank"] = hexes.loc[eligible, "gap_score"].rank(ascending=False).astype(int)
    hexes["eligible"] = eligible

    cols = ["hex_id", "borough", "nta2020", "ntaname", "population", "jobs", "students", "pop_day",
            "pop_day_density", "pop_day_density_pct", distance_col, "dist_gap_m", "gap_score",
            "rank", "eligible"]
    return hexes[cols].sort_values("rank")


def main(threshold_m, stay_home_share):
    OUT.mkdir(parents=True, exist_ok=True)
    out = score(threshold_m, stay_home_share)
    eligible = out.eligible
    print(f"{len(out)} hexagons, {eligible.sum()} eligible (excludes parks/airports/cemeteries and "
          f"mostly-unbuildable land), walkable threshold {threshold_m} m, stay-home share {stay_home_share}")
    out.drop(columns="eligible").to_csv(OUT / "transit_gap_score.csv", index=False)

    # sanity check: well-served Manhattan neighborhoods should score near 0, not top the list
    sanity = out[out.ntaname.isin(SANITY_CHECK_NTAS)].groupby("ntaname").agg(
        hexagons=("hex_id", "count"), mean_walk_m=("walk_to_entrance_m", "mean"),
        mean_pop_day=("pop_day", "mean"), mean_gap_score=("gap_score", "mean"),
        median_rank=("rank", "median")).round(1).sort_values("mean_gap_score")
    print("\nSanity check -- well-served neighborhoods (should have low gap_score, high/large rank number):")
    print(sanity.to_string())

    top20 = out.head(20)
    fmt = lambda df: df.round(2).to_markdown(index=False)
    lines = [
        f"# Transit Gap Score ({date.today().isoformat()})",
        "",
        f"`gap_score = percentile_rank(daytime-population density) x max(0, walk distance - {threshold_m} m)`, "
        f"on {eligible.sum()} of {len(out)} hexagons (excludes parks/airports/cemeteries and mostly-"
        f"unbuildable land). Daytime population: `Pop_day = jobs + students + {stay_home_share} x residents`.",
        "",
        "## Sanity check: well-served neighborhoods should score low",
        "",
        "The proposal calls for this explicitly: \"areas we know are well served, like Midtown and Lower "
        "Manhattan, should score low.\" A product-based score passes; an earlier additive (summed z-score) "
        "version of this script did not -- it ranked Midtown-Times Square's densest hexagon #1, because its "
        "enormous daytime population swamped the distance term. Multiplying by `dist_gap_m` (zero for "
        "anything within the walkable threshold) fixes that: population alone can no longer produce a high "
        "score.",
        "", fmt(sanity.reset_index()), "",
        "## Top 20 hexagons by gap score",
        "", fmt(top20[["hex_id", "borough", "ntaname", "pop_day", "walk_to_entrance_m", "gap_score", "rank"]]),
        "",
    ]
    (OUT / "transit_gap_summary.md").write_text("\n".join(lines), encoding="utf-8")

    print("\nTop 10 by gap score:")
    print(top20[["hex_id", "borough", "ntaname", "pop_day", "walk_to_entrance_m", "gap_score"]]
          .head(10).round(1).to_string(index=False))
    print(f"\nwrote {OUT.relative_to(DATA.parent)}/: transit_gap_score.csv, transit_gap_summary.md")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--threshold-m", type=float, default=800, help="walkable distance, meters (default 800)")
    p.add_argument("--stay-home-share", type=float, default=0.5, help="share of residents assumed to stay "
                                                                       "near home during the day (default 0.5)")
    args = p.parse_args()
    main(args.threshold_m, args.stay_home_share)
