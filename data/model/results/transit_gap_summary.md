# Transit Gap Score (2026-11-29)

`gap_score = percentile_rank(daytime-population density) x max(0, walk distance - 800 m)`, on 1020 of 1402 hexagons (excludes parks/airports/cemeteries and mostly-unbuildable land). Daytime population: `Pop_day = jobs + students + 0.5 x residents`.

## Sanity check: well-served neighborhoods should score low

The proposal calls for this explicitly: "areas we know are well served, like Midtown and Lower Manhattan, should score low." A product-based score passes; an earlier additive (summed z-score) version of this script did not -- it ranked Midtown-Times Square's densest hexagon #1, because its enormous daytime population swamped the distance term. Multiplying by `dist_gap_m` (zero for anything within the walkable threshold) fixes that: population alone can no longer produce a high score.

| ntaname                              |   hexagons |   mean_walk_m |   mean_pop_day |   mean_gap_score |   median_rank |
|:-------------------------------------|-----------:|--------------:|---------------:|-----------------:|--------------:|
| East Midtown-Turtle Bay              |          2 |         508.5 |        79571.2 |              0   |           821 |
| Greenwich Village                    |          2 |         241.5 |        79517.5 |              0   |           821 |
| Midtown South-Flatiron-Union Square  |          2 |         204.5 |       120468   |              0   |           821 |
| Midtown-Times Square                 |          3 |         146.7 |       191550   |              0   |           821 |
| Tribeca-Civic Center                 |          3 |         269.3 |        70092.2 |              0   |           821 |
| Financial District-Battery Park City |          4 |         575.8 |        50623.6 |             47.7 |           821 |

## Top 20 hexagons by gap score

| hex_id   | borough       | ntaname                                       |   pop_day |   walk_to_entrance_m |   gap_score |   rank |
|:---------|:--------------|:----------------------------------------------|----------:|---------------------:|------------:|-------:|
| r040c054 | Queens        | Glen Oaks-Floral Park-New Hyde Park           |    3269.5 |                 5000 |     3701.76 |      1 |
| r040c049 | Queens        | Bayside                                       |   10513   |                 5000 |     3018.24 |      2 |
| r039c053 | Queens        | Glen Oaks-Floral Park-New Hyde Park           |   10451   |                 5000 |     3010    |      3 |
| r063c033 | Bronx         | Riverdale-Spuyten Duyvil                      |    2938.5 |                 4455 |     2981.33 |      4 |
| r016c011 | Staten Island | New Springville-Willowbrook-Bulls Head-Travis |   10088.5 |                 5000 |     2956.47 |      5 |
| r019c007 | Staten Island | New Springville-Willowbrook-Bulls Head-Travis |    7318.5 |                 5000 |     2437.65 |      6 |
| r041c048 | Queens        | Bayside                                       |    7101   |                 5000 |     2421.18 |      7 |
| r020c011 | Staten Island | Mariner's Harbor-Arlington-Graniteville       |    6206.5 |                 5000 |     2252.35 |      8 |
| r041c047 | Queens        | Bayside                                       |    6177.5 |                 5000 |     2244.12 |      9 |
| r039c048 | Queens        | Bayside                                       |    6166.5 |                 5000 |     2240    |     10 |
| r047c045 | Bronx         | Throgs Neck-Schuylerville                     |    1294   |                 5000 |     2161.76 |     11 |
| r044c039 | Queens        | College Point                                 |    2146   |                 4623 |     2076.41 |     12 |
| r031c050 | Queens        | Cambria Heights                               |    5679.5 |                 4760 |     2007.18 |     13 |
| r021c011 | Staten Island | Port Richmond                                 |    5211   |                 5000 |     1988.82 |     14 |
| r042c047 | Queens        | Bayside                                       |    5152.5 |                 5000 |     1972.35 |     15 |
| r028c047 | Queens        | Springfield Gardens (North)-Rochdale Village  |    8669.5 |                 3865 |     1965.21 |     16 |
| r027c048 | Queens        | Springfield Gardens (North)-Rochdale Village  |    4736.5 |                 5000 |     1877.65 |     17 |
| r021c012 | Staten Island | Port Richmond                                 |    4727.5 |                 5000 |     1873.53 |     18 |
| r036c051 | Queens        | Bellerose                                     |    5305   |                 4599 |     1828.73 |     19 |
| r038c052 | Queens        | Bellerose                                     |    4581   |                 5000 |     1824.12 |     20 |
