# Gap score sensitivity to the distance metric (2026-11-29)

Same gap score (`scripts/transit_gap_score.py`, threshold 800 m), computed once with walking distance along streets and once with straight-line distance, nothing else changed. 1020 hexagons eligible under both.

**Overall ranking:** Spearman rho = 0.957 (p = 0.0e+00) between the two full rankings -- close, on the whole. But the top of the list, where it matters most for prioritizing, agrees much less: only 60% of the top 20 are shared (vs. 95% for the 400 m/800 m threshold comparison). The distance metric is a genuine modeling choice, not a detail, even though the full ranking looks stable.

**A real limitation surfaced by this comparison:** `walk_to_entrance_m` is capped at 5,000 m (`scripts/features_walk.py`), so past that cap every hexagon reports the same distance regardless of how much farther it actually is. 133 of 1020 eligible hexagons (33 of the top 50 by walking-based rank) are at the cap -- the walking-based score can't tell these apart by distance at all, only by population. Among uncapped hexagons, median walk-to-straight-line ratio is 1.20x (90th percentile 1.53x), consistent with real street-network detour.

## Top-N overlap between the two distance metrics

|   top_n |   shared |   pct_shared |
|--------:|---------:|-------------:|
|      20 |       12 |           60 |
|      50 |       34 |           68 |
|     100 |       84 |           84 |

## Hexagons that enter or leave the top 20 depending on the distance metric

Two different reasons show up here. `walking only` movers are real: the street network detours around something (water, a highway, a lack of connecting streets), so straight-line distance understates how far people actually have to walk. `straight-line only` movers are mostly the cap artifact above -- every one of them has `walk_m` at exactly 5,000, so straight-line distance is revealing a true distance the walking metric can no longer represent, not contradicting it.

| hex_id   | borough       | ntaname                                      |   walk_m |   straight_m |   detour_ratio |   gap_score_walk |   gap_score_straight | in_top20_by        |
|:---------|:--------------|:---------------------------------------------|---------:|-------------:|---------------:|-----------------:|---------------------:|:-------------------|
| r025c050 | Queens        | Rosedale                                     |     5000 |         5892 |           0.85 |          1607.94 |              1949.44 | straight-line only |
| r038c053 | Queens        | Glen Oaks-Floral Park-New Hyde Park          |     5000 |         6739 |           0.74 |          1535.88 |              2171.81 | straight-line only |
| r019c009 | Staten Island | Mariner's Harbor-Arlington-Graniteville      |     5000 |         6365 |           0.79 |          1523.53 |              2018.68 | straight-line only |
| r021c010 | Staten Island | Mariner's Harbor-Arlington-Graniteville      |     5000 |         6571 |           0.76 |          1519.41 |              2087.74 | straight-line only |
| r039c052 | Queens        | Glen Oaks-Floral Park-New Hyde Park          |     5000 |         6818 |           0.73 |          1511.18 |              2165.3  | straight-line only |
| r037c053 | Queens        | Glen Oaks-Floral Park-New Hyde Park          |     5000 |         6771 |           0.74 |          1387.65 |              1972.77 | straight-line only |
| r022c009 | Staten Island | Mariner's Harbor-Arlington-Graniteville      |     5000 |         7873 |           0.64 |          1264.12 |              2128.83 | straight-line only |
| r042c051 | Queens        | Douglaston-Little Neck                       |     5000 |         7661 |           0.65 |          1214.71 |              1984.31 | straight-line only |
| r063c033 | Bronx         | Riverdale-Spuyten Duyvil                     |     4455 |         3050 |           1.46 |          2981.33 |              1835.29 | walking only       |
| r044c039 | Queens        | College Point                                |     4623 |         3611 |           1.28 |          2076.41 |              1526.76 | walking only       |
| r031c050 | Queens        | Cambria Heights                              |     4760 |         3970 |           1.2  |          2007.18 |              1606.75 | walking only       |
| r042c047 | Queens        | Bayside                                      |     5000 |         4722 |           1.06 |          1972.35 |              1841.8  | walking only       |
| r028c047 | Queens        | Springfield Gardens (North)-Rochdale Village |     3865 |         3424 |           1.13 |          1965.21 |              1682.45 | walking only       |
| r027c048 | Queens        | Springfield Gardens (North)-Rochdale Village |     5000 |         4830 |           1.04 |          1877.65 |              1801.65 | walking only       |
| r021c012 | Staten Island | Port Richmond                                |     5000 |         4846 |           1.03 |          1873.53 |              1804.83 | walking only       |
| r036c051 | Queens        | Bellerose                                    |     4599 |         4494 |           1.02 |          1828.73 |              1778.19 | walking only       |
