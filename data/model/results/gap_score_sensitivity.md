# Gap score sensitivity to the walkable-distance threshold (2026-11-29)

Same gap score (`scripts/transit_gap_score.py`), computed once at 400 m and once at 800 m walkable distance, nothing else changed. 1020 hexagons eligible at both.

**Overall ranking:** Spearman rho = 0.916 (p = 0.0e+00) between the two full rankings -- the threshold choice barely matters: nearly the same hexagons come out on top either way.

## Top-N overlap between the two thresholds

|   top_n |   shared |   pct_shared |
|--------:|---------:|-------------:|
|      20 |       19 |           95 |
|      50 |       47 |           94 |
|     100 |       96 |           96 |

## Hexagons that enter or leave the top 20 when the threshold tightens from 800 m to 400 m

`gap_score` scales continuously with `(walk_m - threshold)`, so tightening the threshold lowers *every* hexagon's score beyond it by `(hi - lo) x its own population percentile` -- a different amount per hexagon. That can reshuffle rankings near the top-20 cutoff even for hexagons that are nowhere near either threshold themselves (both movers below sit at 2,594 m and 5,000 m, well past both 400 m and 800 m) -- it is not limited to hexagons whose own walk distance crosses between the two thresholds.

| hex_id   | borough   | ntaname           |   walk_to_entrance_m |   gap_score_400m |   gap_score_800m | in_top20_at   |
|:---------|:----------|:------------------|---------------------:|-----------------:|-----------------:|:--------------|
| r037c042 | Queens    | Kew Gardens Hills |                 2594 |          2054.19 |          1679.68 | 400m only     |
| r038c052 | Queens    | Bellerose         |                 5000 |          1997.84 |          1824.12 | 800m only     |
