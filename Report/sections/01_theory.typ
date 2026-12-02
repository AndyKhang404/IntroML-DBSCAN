= Theory and Paper Analysis

== Paper Selection and Motivation <sec:paper-choice>
// Owner: M1

We study @ester1996dbscan, *A Density-Based Algorithm for Discovering Clusters in Large Spatial Databases with Noise* (KDD-96). This paper satisfies all three selection criteria of the course project:
1. *Peer-reviewed venue:* Published at the Second International Conference on Knowledge Discovery and Data Mining (KDD-96), a flagship peer-reviewed data mining conference.
2. *Conceptual alignment with CSC14005:* Its core mechanism—neighborhood density, distance metrics, hyperparameter trade-offs, and non-parametric cluster discovery—directly builds on unsupervised learning and nearest-neighbor concepts taught in Introduction to Machine Learning.
3. *Reproducible empirical evaluation:* The paper provides explicit pseudocode (`DBSCAN`, `ExpandCluster`), a parameter-selection heuristic (sorted $k$-dist graph), and clear comparisons against CLARANS on synthetic spatial shapes and SEQUOIA 2000 scaling benchmarks.

*Problem and Real-World Motivation.* Spatial databases—such as geographic information systems (GIS), satellite imagery, and urban mobility logs—store millions of coordinate points where clusters take arbitrary, non-convex shapes (e.g., river networks, coastlines, road corridors, or earthquake fault zones) and are surrounded by background sensor noise. For example, when analyzing earthquake epicenters along a tectonic fault line, seismic events form elongated, curved bands interspersed with isolated tremors. Partitioning methods like $k$-means or $k$-medoids force spherical/convex Voronoi cells, splitting a single fault line into artificial segments and pulling cluster centers toward isolated noise. DBSCAN addresses three requirements simultaneously: minimal domain knowledge to set parameters, discovery of clusters of arbitrary shape, and $O(n log n)$ efficiency on large spatial databases.

== Core Method and Mathematical Formulation <sec:core-method>
// Owner: M5 (definitions, lemmas, algorithm, complexity), M1 (prior work, contributions, pipeline, paper experiments), & M4 (course links)

=== Prior Approaches and Limitations

Ester et al. @ester1996dbscan position DBSCAN against two major clustering families that preceded it:

1. *Partitioning / Medoid Methods (PAM & CLARANS):* Partitioning Around Medoids (PAM) @kaufman1990pam and its randomized large-scale extension CLARANS @ng2002clarans select $k$ representative medoids and assign every object to its nearest medoid, minimizing total dissimilarity. *Limitations:* (i) the user must know the true cluster count $k$ in advance; (ii) nearest-medoid assignment induces convex Voronoi partitions, failing on non-convex shapes such as nested rings or interlocking arcs; (iii) every point is forced into a cluster, offering no explicit noise handling; and (iv) CLARANS assumes all objects fit in main memory and scales poorly ($O(n^2)$) on large databases.
2. *Hierarchical Single-Link Clustering (SLINK):* Single-link agglomerative clustering @sibson1973slink merges clusters based on the minimum pairwise distance between any two points across clusters, effectively cutting a minimum spanning tree at a distance threshold. *Limitations:* without a minimum local density requirement, a sparse bridge of outlier points can link two distinct dense clusters into one (*chaining effect*), and computing/storing the full dendrogram or pairwise distance matrix is $O(n^2)$ in naive settings.

=== Main Contributions

The paper's contributions span three categories:
- *Theoretical:* Formalizes density-based clustering via `Eps`-neighborhoods, core/border points, density-reachability, and density-connectivity, and proves Lemmas 1 and 2 guaranteeing that any cluster is uniquely and completely recovered starting from any of its core points.
- *Technical / Algorithmic:* Introduces the `DBSCAN` and `ExpandCluster` algorithms backed by a spatial index (R\*-tree) to achieve $O(n log n)$ average runtime, alongside the sorted $k$-dist graph heuristic for estimating `Eps` with minimal domain knowledge.
- *Empirical:* Demonstrates on synthetic 2D databases (DB1–3) that DBSCAN recovers non-convex and nested clusters with noise where CLARANS fails, and shows on SEQUOIA 2000 (1,252–6,256 points) that DBSCAN scales nearly linearly while outperforming CLARANS by $245times$–$1013times$.

=== Formal Definitions and Notation

Let $D$ be a finite set of $n$ points in a metric feature space, and let
$"dist"(dot, dot)$ be the distance function (Euclidean in the paper's
experiments). DBSCAN receives two parameters: a radius $epsilon > 0$ and an
integer $"MinPts" >= 1$. Unlike $k$-means or CLARANS, it is not told the number
of clusters $k$. Its output is a set of clusters of arbitrary shape together
with a noise set, so the method must decide both the partition and which points
do not belong to any cluster.

#figure(
  table(
    columns: (auto, 1fr),
    align: (left, left),
    inset: 4pt,
    [*Symbol*], [*Meaning*],
    [$D$], [finite set of $n$ points],
    [$epsilon$], [neighborhood radius, written `Eps` in the pseudocode],
    [$"MinPts"$], [minimum neighborhood size for a core point],
    [$N_epsilon (p)$], [$epsilon$-neighborhood of $p$],
    [$"dist"(dot, dot)$], [distance function used for all neighborhoods],
  ),
  caption: [Summary of notation used in the formal DBSCAN definitions.],
) <tbl:notation>

*Definition 1 (Eps-neighborhood).* The $epsilon$-neighborhood of a point
$p in D$ is
$ N_epsilon (p) = { q in D | "dist"(p, q) <= epsilon } . $
The point itself is always included because $"dist"(p, p) = 0 <= epsilon$, and
this self-inclusion is what lets the implementation compare $|N_epsilon (p)|$
directly with $"MinPts"$.

*Definition 2 (core point).* A point $p$ is a core point if
$ |N_epsilon (p)| >= "MinPts" . $
A point inside a neighborhood that does not itself satisfy this condition is a
border point if it belongs to some cluster and a noise point otherwise.
Intuitively, $epsilon$ fixes the radius of a dense region and $"MinPts"$ fixes
the smallest mass of points that counts as dense.

*Definition 3 (directly density-reachable).* A point $p$ is directly
density-reachable from $q$ if $p in N_epsilon (q)$ and $q$ is a core point.
This relation is symmetric only when both points are core points.

*Definition 4 (density-reachable).* A point $p$ is density-reachable from $q$
if there is a chain $p_1, dots, p_m$ with $p_1 = q$, $p_m = p$, and $p_(i+1)$
directly density-reachable from $p_i$ for every $i$. Density-reachability is
transitive but not symmetric: a border point can be reached from a core point
without reaching the core point back, because the border point does not satisfy
the core condition.

*Definition 5 (density-connected).* Two points $p$ and $q$ are
density-connected if there is a point $o in D$ such that both $p$ and $q$ are
density-reachable from $o$. Density-connectivity is symmetric, and it is the
relation that groups two border points of the same cluster even when neither is
reachable from the other.

*Definition 6 (cluster).* A cluster $C$ is a non-empty subset of $D$ such
that (i) maximality holds: if $p in C$ and $q$ is density-reachable from $p$,
then $q in C$; and (ii) connectivity holds: every pair $p, q in C$ is
density-connected.

*Definition 7 (noise).* Given clusters $C_1, dots, C_k$, noise is the set of
points in $D$ that belong to none of them.

=== Algorithm Pipeline and Structural Lemmas

#figure(
  image("../figures/dbscan_pipeline.png", width: 95%),
  caption: [Self-drawn end-to-end DBSCAN data flow: spatial indexing, sequential scan, core-point check, and breadth-first `ExpandCluster`.],
) <fig:dbscan-pipeline>

As shown in @fig:dbscan-pipeline, DBSCAN iterates sequentially over all points in $D$. Unclassified points with fewer than `"MinPts"` neighbors are temporarily marked `NOISE`; unclassified core points initiate a new cluster via `ExpandCluster`, which uses a breadth-first queue to collect all density-reachable points (reclaiming `NOISE` border points without re-expanding them).

The two lemmas below justify the expansion strategy of DBSCAN: a cluster can be
recovered by starting from any of its core points and collecting everything
density-reachable from it.

*Lemma 1.* Let $p in D$ with $|N_epsilon (p)| >= "MinPts"$. Then the set
$ O = { o in D | o " is density-reachable from " p } $
is a cluster with respect to $epsilon$ and $"MinPts"$.

*Interpretation.* A core point anchors a dense region, and every point that can
be reached from it through overlapping dense neighborhoods belongs to the same
maximal region. Maximality of $O$ follows from transitivity of
density-reachability; connectivity follows because every point in $O$ shares a
reachability chain back to the core point $p$ and can therefore be connected
through $p$.

*Lemma 2.* Let $C$ be a cluster with respect to $epsilon$ and $"MinPts"$, and
let $p in C$ be a core point. Then
$ C = { o in D | o " is density-reachable from " p } . $

*Interpretation.* The cluster recovered from a core point does not depend on
which core point of $C$ is chosen first. This is why the sequential scan in
DBSCAN is correct: when the scan encounters an unclassified core point,
expanding from it recovers exactly one whole cluster, and a later core point of
the same cluster cannot open a second copy of it.

=== Complexity and Comparison with CLARANS

The dominant operation is the region query that returns $N_epsilon (p)$. DBSCAN
performs at most one region query per point, so its running time is $O(n q)$,
where $q$ is the cost of one query. With a brute-force scan, $q = O(n)$ and the
total is $O(n^2)$. With a spatial index such as an R\*-tree @beckmann1990rstar
or an in-memory KD-tree, the average query cost for low-dimensional data is
$O(log n)$, giving the average $O(n log n)$ bound reported in Section 4.1 of
@ester1996dbscan. The worst case remains $O(n^2)$ when the index degenerates or
when the neighborhoods are large. Space is $O(n)$ for points, labels, and core
flags, plus the storage of the spatial index.

CLARANS @ng2002clarans is a randomized $k$-medoid method. It requires the
number of clusters $k$ in advance and minimizes the sum of distances from each
point to its nearest medoid. Because each cluster is represented by one medoid
and points are assigned to the nearest one, the resulting partition corresponds
to Voronoi cells, so cluster shapes are convex; this splits non-convex arcs and
rings and cannot express noise, since every point is assigned to some medoid.
The paper also notes that the method assumes all objects reside in main memory
and that its runtime is prohibitive on large databases. DBSCAN replaces the
fixed-$k$, convex-partition objective with a local density criterion, which
lets it recover clusters of arbitrary shape and an explicit noise set, at the
cost of two parameters and a single global $epsilon$ shared by all clusters.

=== Summary of Original Paper Experiments

Ester et al. @ester1996dbscan evaluate DBSCAN along two axes:
- *Effectiveness (DB1–DB3 vs. CLARANS):* Using `"MinPts" = 4` and `"Eps"` chosen from the sorted 4-dist graph, DBSCAN visually recovers all non-convex shapes (four clusters of varying sizes/shapes in DB1, interlocking shapes in DB2, and four clusters of different shapes/sizes in DB3) while isolating uniform noise. CLARANS ($k = 4$) splits elongated/curved clusters across Voronoi boundaries and absorbs noise points.
- *Efficiency (SEQUOIA 2000 Benchmark):* On 2D spatial subsets of size 1,252 to 6,256, R\*-tree-indexed DBSCAN scales from 3.1 s to 17.8 s ($5.7times$ growth), whereas CLARANS scales from 758 s to 18,029 s ($23.8times$ growth)—making DBSCAN $245times$ to $1013times$ faster on their 1996 hardware.

=== Connection to Course Fundamentals
// Owner: M4

*Unsupervised learning and cluster representation.* DBSCAN, $k$-means, and $k$-medoids all infer groups from unlabeled observations.
Both prototype-based methods take $k$ as input and assign each observation to its nearest representative.
In $k$-means, the representative is the cluster mean and the objective is to minimize the sum of squared distances to those means.
In $k$-medoids, each representative is an observed point and the objective is to minimize the total dissimilarity to the chosen medoids.
DBSCAN uses density connectivity among observations, so the number of clusters emerges from the data for a given choice of `Eps` and `MinPts`.
This makes its cluster representation nonparametric in the sense that it has no fixed set of prototypes.
For example, DBSCAN can recover two separated crescent-shaped bands by following chains of nearby core points along each band.
A nearest-prototype partition can cut across the same bands @ester1996dbscan.

*Distance and feature representation.* As in nearest-neighbor methods, distances depend on how observations are represented.
With Euclidean distance, a feature with a much wider numerical range can dominate the distance and determine which points fall within `Eps`.
Standardizing features can make their scales comparable when they are intended to have similar influence.
In high-dimensional data with many irrelevant features, near and far distances can become similar relative to their magnitude @beyer1999nearest.
When this happens, a small change in `Eps` can substantially change neighborhood counts and which points qualify as core points.

*Hyperparameters and cluster granularity.* At fixed `MinPts`, a small `Eps` can fragment a cluster or leave points labeled as noise.
A larger radius can join distinct groups through a chain of core points.
At fixed `Eps`, increasing `MinPts` raises the local density requirement and can remove sparse clusters.
Decreasing it can let sparse bridges connect groups.
This resembles the model-complexity trade-off discussed in CSC14005.
A clustering can be too coarse to preserve meaningful groups or too sensitive to local fluctuations to recover a stable structure.
A single global setting can therefore struggle when dense and sparse clusters coexist @ester1996dbscan.

== Technical Evaluation and Critique <sec:evaluation>
// Owner: M1

=== Technical Strengths

1. *Arbitrary-shape discovery and explicit noise robustness:* Unlike centroid/medoid methods, DBSCAN imposes no convexity assumption and isolates outliers as `-1`. Our reproduction confirms this advantage: DBSCAN achieves `ARI = 0.977` on interlocking arcs (DB2) and `0.941` on concentric rings (DB3), compared to `0.281` and `-0.000` for CLARANS (@sec:results).
2. *No prior cluster count $k$:* The number of clusters emerges naturally from connected dense components, avoiding model-selection sweeps over $k$ when cluster cardinality is unknown.
3. *Sub-quadratic scaling in low dimensions:* Decoupling clustering logic from `RegionQuery` allows a spatial index (R\*-tree or KD-tree) to reduce empirical scaling from $O(n^2)$ to $O(n log n)$ on 2D spatial data, corroborated by our KD-tree speedup over brute force in @sec:results.

=== Testable Limitations and Implicit Assumptions

1. *Single global density threshold (`Eps`, `MinPts`):* DBSCAN assumes all meaningful clusters share a comparable minimum density. When a dataset contains both tight dense clusters and a diffuse sparse cluster, no single `Eps` can separate the dense pair while preserving the sparse group (verified in @sec:bonus).
2. *High-dimensional distance concentration and index degradation:* As dimensionality grows, Euclidean distances concentrate (@beyer1999nearest), collapsing the gap between nearest and farthest neighbors and degrading KD-tree pruning toward $O(n^2)$ (verified from $d = 2$ to $512$ in @sec:bonus).
3. *Hyperparameter sensitivity and border-point order dependence:* Small shifts in `Eps` or `MinPts` can abruptly merge or fragment clusters, and border points reachable from multiple clusters are claimed by whichever cluster is expanded first (verified by `test_border_point_assignment_depends_on_scan_order` and the 32-point sensitivity grid in @sec:bonus).

=== Proposed Improvements Linked to Limitations

To address the *single global density threshold* limitation, *OPTICS* @ankerst1999optics orders points by reachability distance to expose multi-density cluster structure without committing to a single `Eps`, while *HDBSCAN* @campello2013hdbscan constructs a mutual-reachability minimum spanning tree and extracts stable clusters across varying density levels. We empirically test both alternatives against fixed-`Eps` DBSCAN on our varying-density benchmark in @sec:bonus. For high-dimensional data, pairing DBSCAN with dimensionality reduction (e.g., PCA/UMAP) or cosine/learned metrics mitigates distance concentration before clustering.

=== Team Critical Perspective

DBSCAN remains a strong default for 2D/3D spatial and low-dimensional tabular clustering when cluster shapes are non-convex and outlier rejection matters. In modern ML pipelines, however, its single-radius assumption and sensitivity to feature scaling mean it should be paired with standardized features, $k$-dist inspection, or upgraded to HDBSCAN when clusters exhibit heterogeneous densities.
