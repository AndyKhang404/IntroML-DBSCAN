= Extensions and Limitation Verification (Bonus) <sec:bonus>
// Owner: M4 (limitations & backup dataset), M1 (OPTICS/HDBSCAN comparison & formatting)

We evaluate the limitations identified in @sec:evaluation through controlled synthetic experiments, an empirical comparison with variable-density extensions (OPTICS and HDBSCAN), and an external real-world dataset. All tables and figures are exported in `Source/results/limitations/`.

== Single Global Radius on Varying-Density Clusters

Using our `DBSCANScratch` implementation on synthetic clusters of unequal density (two dense disks of 150 points each and one sparse disk of 60 points), we fixed `MinPts` at 8. With `Eps` set to 0.055, the two dense clusters stayed separate and every point in the sparse cluster was labeled as noise (`sparse_noise_ratio = 1.0`). Increasing `Eps` to 0.24 recovered the sparse cluster (`sparse_noise_ratio = 0.0`) but merged the two dense clusters into one (@fig:varying-density). This directly verifies the single-global-radius trade-off noted in Section 4.1 of @ester1996dbscan.

#figure(
  image("../figures/varying_density.png", width: 95%),
  caption: [Varying-density benchmark at `MinPts = 8`: small `Eps` (0.055) drops the sparse group as noise; large `Eps` (0.24) merges the two dense groups.],
) <fig:varying-density>

== Variable-Density Improvement: OPTICS and HDBSCAN

To test the improvement proposed in @sec:evaluation, we compared fixed-`Eps` DBSCAN against `OPTICS` @ankerst1999optics (`min_samples = 8`, `xi = 0.05`) and `HDBSCAN` @campello2013hdbscan (`min_cluster_size = 15`) on the same varying-density dataset (@tbl:improvement and @fig:improvement).

#figure(
  table(
    columns: (1.5fr, auto, auto, auto, auto, auto, auto),
    align: (left, center, center, center, center, center, center),
    inset: 4pt,
    [*Method*], [*ARI*], [*NMI*], [*Clusters*], [*Noise*], [*Sparse Noise*], [*Dense Merged*],
    [DBSCAN (`Eps = 0.055`)], [1.000], [1.000], [2], [16.7%], [100.0%], [No],
    [DBSCAN (`Eps = 0.24`)], [0.374], [0.609], [2], [0.0%], [0.0%], [Yes],
    [OPTICS (`xi = 0.05`)], [0.138], [0.392], [12], [51.1%], [23.3%], [No],
    [HDBSCAN (`min_size = 15`)], [1.000], [1.000], [3], [0.0%], [0.0%], [No],
  ),
  caption: [Varying-density benchmark comparing fixed-`Eps` DBSCAN with OPTICS and HDBSCAN.],
) <tbl:improvement>

#figure(
  image("../figures/varying_density_improvement.png", width: 95%),
  caption: [Comparison of fixed-`Eps` DBSCAN against OPTICS and HDBSCAN on the varying-density benchmark.],
) <fig:improvement>

While `OPTICS` with `xi = 0.05` over-segmented the uniform-density disks into 12 micro-clusters due to small local reachability fluctuations, `HDBSCAN` recovered all three ground-truth clusters (`ARI = 1.000`, `NMI = 1.000`, 0% noise) without merging the dense pair or discarding the sparse cluster.

== High-Dimensional Distance Concentration

We appended standard Gaussian noise features to a standardized two-dimensional two-moons signal ($n = 300$). From 2 to 512 dimensions, mean relative distance contrast fell monotonically from `0.984` to `0.144` (@beyer1999nearest), and the adjusted Rand index (ARI) fell from `0.993` to nearly zero (@fig:high-dim). With `Eps` fixed at the 2D value (`0.224`), all points became noise (`100%`) at $d >= 8$; even when `Eps` was retuned at each dimensionality using the 90th percentile of the 8-NN radii (`2.72` at $d=8$ up to `31.03` at $d=512$), DBSCAN collapsed all points into a single cluster (`ARI ~ 0.0`).

#figure(
  image("../figures/high_dimensional.png", width: 95%),
  caption: [Distance contrast collapse, ARI degradation, and noise ratio from $d = 2$ to $512$ under fixed 2D `Eps` and 90th-percentile retuned `Eps`.],
) <fig:high-dim>

== Hyperparameter Sensitivity Sweep

A grid sweep across 32 combinations of `Eps` ($0.035$ to $0.34$) and `MinPts` ($4, 8, 12, 16$) on the varying-density dataset (@fig:sensitivity) revealed an important evaluation pitfall: ARI reached `1.0` even when the entire sparse cluster was labeled as noise (`sparse_noise_ratio = 1.0`, e.g., at `Eps = 0.055, MinPts = 8`). Because ARI compares partitions up to label permutation, it treated the noise label `-1` as a valid third group—reinforcing why `n_clusters` and `sparse_noise_ratio` must be reported alongside ARI.

#figure(
  image("../figures/sensitivity.png", width: 92%),
  caption: [32-point `(Eps, MinPts)` sensitivity heatmap showing ARI (left) and fraction of the sparse cluster marked as noise (right).],
) <fig:sensitivity>

== Real-World External Dataset: Palmer Penguins

Finally, we evaluated `DBSCANScratch` on 342 complete observations from Palmer Penguins @horst2022palmer using standardized bill length and flipper length (`Eps = 0.28`, `MinPts = 7`). DBSCAN recovered three clusters, achieved an ARI of `0.726` (`NMI = 0.655`) against the recorded species labels, and marked `7.3%` of the samples as noise (@fig:penguins).

#figure(
  image("../figures/penguins.png", width: 88%),
  caption: [Palmer Penguins (`n = 342` complete records): recorded species labels (left) versus standardized-feature DBSCAN labels at `Eps = 0.28, MinPts = 7` (right).],
) <fig:penguins>
