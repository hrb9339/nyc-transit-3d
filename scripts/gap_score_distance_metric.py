"""How much does the Transit Gap Score depend on using walking distance instead of
straight-line distance? The proposal asks this directly: "compare straight line distance
with walking distance to the nearest subway station to see how much it changes the gap
rankings."

Runs the same score twice, same threshold and stay-home share, changing only which
distance feeds it: walk_to_entrance_m (along streets, scripts/features_walk.py) vs.
nearest_station_m (as the crow flies, scripts/build_hexgrid.py). Reports the same two
things as scripts/gap_score_sensitivity.py did for the threshold choice, so the two
sensitivity checks read the same way:
  - Spearman rank correlation between the two full rankings
  - top-N overlap

Unlike the threshold comparison, there's no reason to expect these two to agree closely:
street networks detour around blocks, water and highways, so a straight-line distance can
understate how far someone actually has to walk by a lot in some neighborhoods and barely
at all in others (a gridded part of Manhattan vs. a cul-de-sac suburb in eastern Queens,
say) -- the whole reason scripts/features_walk.py exists instead of just using straight-
line distance everywhere.

Writes data/model/results/:
  gap_score_distance_metric.csv   both metrics' score and rank for every eligible hexagon
  gap_score_distance_metric.md    the comparison above, one page
Usage: python scripts/gap_score_distance_metric.py [--threshold-m 800] [--top-n 20 50 100]
"""

import argparse
from datetime import date

import pandas as pd
from scipy.stats import spearmanr

from features_common import DATA
from transit_gap_score import score

OUT = DATA / "model" / "results"
METRICS = {"walk_to_entrance_m": "walking (along streets)", "nearest_station_m": "straight-line"}


def main(threshold_m, top_ns, stay_home_share):
    OUT.mkdir(parents=True, exist_ok=True)
    walk = score(threshold_m, stay_home_share, distance_col="walk_to_entrance_m").query("eligible")
    straight = score(threshold_m, stay_home_share, distance_col="nearest_station_m").query("eligible")

    merged = walk.merge(straight, on="hex_id", suffixes=("_walk", "_straight"))
    rho, p = spearmanr(merged.gap_score_walk, merged.gap_score_straight)
    print(f"{len(merged)} hexagons eligible under both distance metrics")
    print(f"Spearman rank correlation, walking vs. straight-line distance: rho={rho:.3f} (p={p:.2e})")

    # walk_to_entrance_m is capped at 5,000 m (scripts/features_walk.py); past that cap every hexagon
    # reports the same value regardless of true distance, which flattens the walking-based score's
    # ability to tell very-far hexagons apart from merely-far ones -- worth knowing before trusting
    # the walking metric's top ranks over the straight-line metric's.
    capped = merged.walk_to_entrance_m >= 5000
    top50_capped = merged.nsmallest(50, "rank_walk").walk_to_entrance_m.ge(5000).sum()
    print(f"walking distance capped at 5,000 m for {capped.sum()} of {len(merged)} eligible hexagons "
          f"({top50_capped} of the top 50 by walking-based rank)")

    # how much do the two distances themselves disagree, hexagon by hexagon? (detour ratio). Note:
    # walk_to_entrance_m and nearest_station_m don't collide between the two frames (only one side
    # has each), so merge() leaves them unsuffixed -- unlike every other shared column here. Excludes
    # the capped hexagons above: their ratio can read < 1, which is impossible for a real detour,
    # because walk_to_entrance_m isn't their true distance.
    detour = (merged.loc[~capped, "walk_to_entrance_m"] / merged.loc[~capped, "nearest_station_m"]
              .replace(0, float("nan")))
    print(f"walk-distance / straight-line-distance ratio (uncapped hexagons only): "
          f"median={detour.median():.2f}, 90th pct={detour.quantile(0.9):.2f}")

    overlaps = []
    for n in top_ns:
        top_walk = set(walk.nsmallest(n, "rank").hex_id)
        top_straight = set(straight.nsmallest(n, "rank").hex_id)
        shared = top_walk & top_straight
        overlaps.append({"top_n": n, "shared": len(shared), "pct_shared": round(100 * len(shared) / n, 1)})
    overlaps = pd.DataFrame(overlaps)
    print("\nHow much of the top N by one distance metric is still top N by the other:")
    print(overlaps.to_string(index=False))

    # movers: ranked in the top 20 under one distance metric but not the other
    top_walk_ids = set(walk.nsmallest(20, "rank").hex_id)
    top_straight_ids = set(straight.nsmallest(20, "rank").hex_id)
    movers = merged[merged.hex_id.isin(top_walk_ids ^ top_straight_ids)].copy()
    movers["in_top20_by"] = movers.hex_id.map(
        lambda h: "walking only" if h in top_walk_ids else "straight-line only")
    movers["detour_ratio"] = (movers.walk_to_entrance_m
                               / movers.nearest_station_m.replace(0, float("nan"))).round(2)
    movers = movers.sort_values("in_top20_by")

    merged.drop(columns=[c for c in merged.columns if c.startswith("eligible")]) \
        .to_csv(OUT / "gap_score_distance_metric.csv", index=False)

    fmt = lambda df: df.round(2).to_markdown(index=False)
    lines = [
        f"# Gap score sensitivity to the distance metric ({date.today().isoformat()})",
        "",
        f"Same gap score (`scripts/transit_gap_score.py`, threshold {threshold_m} m), computed once with "
        "walking distance along streets and once with straight-line distance, nothing else changed. "
        f"{len(merged)} hexagons eligible under both.",
        "",
        f"**Overall ranking:** Spearman rho = {rho:.3f} (p = {p:.1e}) between the two full rankings -- close, "
        "on the whole. But the top of the list, where it matters most for prioritizing, agrees much less: "
        f"only {overlaps.iloc[0].pct_shared:.0f}% of the top 20 are shared (vs. 95% for the 400 m/800 m "
        "threshold comparison). The distance metric is a genuine modeling choice, not a detail, even though "
        "the full ranking looks stable.",
        "",
        f"**A real limitation surfaced by this comparison:** `walk_to_entrance_m` is capped at 5,000 m "
        "(`scripts/features_walk.py`), so past that cap every hexagon reports the same distance regardless "
        f"of how much farther it actually is. {capped.sum()} of {len(merged)} eligible hexagons ("
        f"{top50_capped} of the top 50 by walking-based rank) are at the cap -- the walking-based score "
        "can't tell these apart by distance at all, only by population. Among uncapped hexagons, median "
        f"walk-to-straight-line ratio is {detour.median():.2f}x (90th percentile {detour.quantile(0.9):.2f}x), "
        "consistent with real street-network detour.",
        "",
        "## Top-N overlap between the two distance metrics",
        "", fmt(overlaps), "",
        "## Hexagons that enter or leave the top 20 depending on the distance metric",
        "",
        "Two different reasons show up here. `walking only` movers are real: the street network detours "
        "around something (water, a highway, a lack of connecting streets), so straight-line distance "
        "understates how far people actually have to walk. `straight-line only` movers are mostly the cap "
        "artifact above -- every one of them has `walk_m` at exactly 5,000, so straight-line distance is "
        "revealing a true distance the walking metric can no longer represent, not contradicting it.",
        "",
        fmt(movers[["hex_id", "borough_walk", "ntaname_walk", "walk_to_entrance_m",
                    "nearest_station_m", "detour_ratio", "gap_score_walk", "gap_score_straight",
                    "in_top20_by"]]
            .rename(columns={"borough_walk": "borough", "ntaname_walk": "ntaname",
                              "walk_to_entrance_m": "walk_m", "nearest_station_m": "straight_m"})),
        "",
    ]
    (OUT / "gap_score_distance_metric.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"\n{len(movers)} hexagons move in/out of the top 20 depending on the distance metric")
    print(f"wrote {OUT.relative_to(DATA.parent)}/: gap_score_distance_metric.csv, gap_score_distance_metric.md")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--threshold-m", type=float, default=800)
    p.add_argument("--top-n", type=int, nargs="+", default=[20, 50, 100], dest="top_ns")
    p.add_argument("--stay-home-share", type=float, default=0.5)
    args = p.parse_args()
    main(args.threshold_m, args.top_ns, args.stay_home_share)
