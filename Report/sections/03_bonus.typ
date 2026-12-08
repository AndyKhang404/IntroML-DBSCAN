= Extensions and Limitation Verification (Bonus) <sec:bonus>
// Owner: M4 (limitations & backup dataset), M1 (OPTICS/HDBSCAN comparison & formatting)

We evaluate the limitations identified in @sec:evaluation through controlled synthetic experiments, an empirical comparison with variable-density extensions (OPTICS and HDBSCAN), and an external real-world dataset. All tables and figures are exported in `Source/results/limitations/`.

== Single Global Radius on Varying-Density Clusters

Using our `DBSCANScratch` implementation on synthetic clusters of unequal density (two dense disks of 150 points each and one sparse disk of 60 points), we fixed `MinPts` at 8. With `Eps` set to 0.055, the two dense clusters stayed separate and every point in the sparse cluster was labeled as noise (`sparse_noise_ratio = 1.0`). At an intermediate threshold (`Eps = 0.13`), the sparse cluster began to break into partial fragments and noise while the two dense clusters remained separate. Increasing `Eps` to 0.24 recovered the sparse cluster (`sparse_noise_ratio = 0.0`) but merged the two dense clusters into one (@fig:varying-density). This directly verifies the single-global-radius trade-off noted in Section 4.1 of @ester1996dbscan.

#figure(
  image("../figures/varying_density.png", width: 100%),
  caption: [Varying-density benchmark at `MinPts = 8`: small `Eps` (0.055) drops the sparse group as noise; large `Eps` (0.24) merges the two dense groups.],
) <fig:varying-density>

== Variable-Density Improvement: OPTICS and HDBSCAN

To test the improvement proposed in @sec:evaluation, we compared fixed-`Eps` DBSCAN against `OPTICS` @ankerst1999optics (`min_samples = 8`, `xi = 0.05`) and `HDBSCAN` @campello2013hdbscan (`min_cluster_size = 15`) on the same varying-density dataset (@tbl:improvement and @fig:improvement). To prevent standard ARI from rewarding a clustering that discards an entire group as `-1`, @tbl:improvement also reports `ARI (sing.)`, which treats each noise point as a singleton cluster.

#figure(
  table(
    columns: (1.4fr, auto, auto, auto, auto, auto, auto, auto),
    align: (left, center, center, center, center, center, center, center),
    inset: 4pt,
    [*Method*], [*ARI*], [*ARI (sing.)*], [*NMI*], [*Clusters*], [*Noise*], [*Sparse Noise*], [*Dense Merged*],
    [DBSCAN (`Eps = 0.055`)], [1.000], [0.941], [1.000], [2], [16.7%], [100.0%], [No],
    [DBSCAN (`Eps = 0.24`)], [0.374], [0.374], [0.609], [2], [0.0%], [0.0%], [Yes],
    [OPTICS (`xi = 0.05`)], [0.138], [0.073], [0.392], [12], [51.1%], [23.3%], [No],
    [HDBSCAN (`min_size = 15`)], [1.000], [1.000], [1.000], [3], [0.0%], [0.0%], [No],
  ),
  caption: [Varying-density benchmark comparing fixed-`Eps` DBSCAN with OPTICS and HDBSCAN. `ARI (sing.)` assigns each `-1` noise point its own singleton cluster.],
) <tbl:improvement>

#figure(
  image("../figures/varying_density_improvement.png", width: 100%),
  caption: [Comparison of fixed-`Eps` DBSCAN against OPTICS and HDBSCAN on the varying-density benchmark.],
) <fig:improvement>

To avoid comparing against a single straw-man configuration, we swept `OPTICS` across `xi` in `{0.01, 0.05, 0.1, 0.2, 0.3}` and `HDBSCAN` across `min_cluster_size` in `{5, 10, 15, 25, 40}` (`varying_density_sweeps.csv`). For `OPTICS`, small steepness thresholds (`xi <= 0.1`) over-segment the uniform-density disks into `6`–`16` micro-clusters (`ARI <= 0.138`), whereas raising `xi` to `0.2` (`3` clusters, `ARI = 0.986`, `ARI (sing.) = 0.942`) and `0.3` (`3` clusters, `ARI = 1.000`, `0%` noise) recovers all three groups cleanly. Conversely, `HDBSCAN` achieves `ARI = 1.000` for `min_cluster_size` in `{5, 10, 15}` on this well-separated synthetic benchmark, but merges the two dense disks into one cluster (`ARI = 0.374`) once `min_cluster_size >= 25`.

== High-Dimensional Distance Concentration

We appended standard Gaussian noise features to a standardized two-dimensional two-moons signal ($n = 300$). From 2 to 512 dimensions, mean relative distance contrast fell monotonically from `0.984` to `0.144` (@beyer1999nearest), and the adjusted Rand index (ARI) fell from `0.993` to nearly zero (@fig:high-dim). With `Eps` fixed at the 2D value (`0.224`), all points became noise (`100%`) at $d >= 8$; at the 90th-percentile retuned `Eps` (`2.72` at $d=8$ up to `31.03` at $d=512$), DBSCAN collapsed all points into a single cluster (`ARI ~ 0.0`). To verify that this collapse is not an artifact of choosing the 90th percentile, we swept `Eps` across the `{5, 10, 25, 50, 75, 90}`th percentiles of 8-NN radii (`high_dimensional_sweep.csv`): the highest ARI across all tested quantiles never exceeded `0.021` ($d=8$), `0.000` ($d=32$), `0.004` ($d=128$), and `0.003` ($d=512$). Consistent with index degradation, KD-tree DBSCAN was faster than brute force at $d=2$ (`2.47 ms` vs `2.96 ms`), but slower than brute force from $d=8$ onward (`5.02 ms` vs `4.13 ms` at $d=8$; `45.25 ms` vs `42.79 ms` at $d=512$).

#figure(
  image("../figures/high_dimensional.png", width: 95%),
  caption: [Distance contrast collapse, ARI degradation (fixed 2D `Eps`, 90th-percentile `Eps`, and best quantile in `[0.05..0.9]`), and noise ratio from $d = 2$ to $512$.],
) <fig:high-dim>

== Hyperparameter Sensitivity Sweep

A grid sweep across 32 combinations of `Eps` ($0.035$ to $0.34$) and `MinPts` ($4, 8, 12, 16$) on the varying-density dataset (@fig:sensitivity) revealed an important evaluation pitfall: ARI reached `1.0` even when the entire sparse cluster was labeled as noise (`sparse_noise_ratio = 1.0`, e.g., at `Eps = 0.055, MinPts = 8`). Because ARI compares partitions up to label permutation, it treated the noise label `-1` as a valid third group—reinforcing why `n_clusters`, `sparse_noise_ratio`, and singleton-noise ARI must be reported alongside standard ARI.

#figure(
  image("../figures/sensitivity.png", width: 92%),
  caption: [32-point `(Eps, MinPts)` sensitivity heatmap showing ARI (left) and fraction of the sparse cluster marked as noise (right).],
) <fig:sensitivity>

== Real-World External Dataset: Palmer Penguins

Finally, we evaluated `DBSCANScratch` on 342 complete observations from Palmer Penguins @horst2022palmer using standardized bill length and flipper length (`Eps = 0.28`, `MinPts = 7`, chosen as an exploratory 2D setting near `2d`–`2d+3` neighbors without tuning against species labels). DBSCAN recovered three clusters, achieved an ARI of `0.726` (`NMI = 0.655`) against the recorded species labels, and marked `7.3%` (`25/342`) of the samples as noise (@fig:penguins).

However, the confusion matrix (@tbl:penguins-confusion) shows that the three clusters do not correspond one-to-one with the three species: Cluster 2 cleanly isolates Gentoo (`116/123`), Cluster 3 isolates a subset of `31` Chinstrap penguins, and Cluster 1 merges `143` Adelie with `22` overlapping Chinstrap penguins (`12` more Chinstrap are marked noise). On the same standardized features (@tbl:penguins-confusion, right), `KMeans (k = 3)` achieves `ARI = 0.887` (`NMI = 0.820`) and `GMM (k = 3)` achieves `ARI = 0.864` (`NMI = 0.796`), outperforming single-radius DBSCAN because the species form roughly elliptical, overlapping modes rather than density-separated non-convex bands.

#figure(
  grid(
    columns: 2,
    gutter: 12pt,
    table(
      columns: (auto, auto, auto, auto, auto),
      align: center,
      inset: 4pt,
      [*Species*], [*Noise*], [*Cluster 1*], [*Cluster 2*], [*Cluster 3*],
      [Adelie], [6], [143], [2], [0],
      [Chinstrap], [12], [22], [3], [31],
      [Gentoo], [7], [0], [116], [0],
    ),
    table(
      columns: (auto, auto, auto, auto),
      align: center,
      inset: 4pt,
      [*Method*], [*ARI*], [*NMI*], [*Noise*],
      [DBSCAN (`0.28, 7`)], [0.726], [0.655], [7.3%],
      [KMeans (`k = 3`)], [0.887], [0.820], [0.0%],
      [GMM (`k = 3`)], [0.864], [0.796], [0.0%],
    ),
  ),
  caption: [Palmer Penguins confusion matrix for DBSCAN (left) and comparison with `KMeans` and `GMM` baselines (right).],
) <tbl:penguins-confusion>

#figure(
  image("../figures/penguins.png", width: 88%),
  caption: [Palmer Penguins (`n = 342` complete records): recorded species labels (left) versus standardized-feature DBSCAN labels at `Eps = 0.28, MinPts = 7` (right).],
) <fig:penguins>
