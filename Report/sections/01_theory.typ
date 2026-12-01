= Theory and Paper Analysis

== Paper Selection and Motivation <sec:paper-choice>
// Owner: M1
// TODO(M1): Summarize why Ester et al. (KDD-96) meets §1.1.1 criteria:
// peer-reviewed venue (KDD-96), explains clustering via density definitions,
// includes effectiveness + efficiency experiments.

We study @ester1996dbscan, which introduces DBSCAN to address three requirements for clustering large spatial databases: minimal domain knowledge for parameter selection, discovery of clusters of arbitrary shape, and efficiency on large datasets.

== Core Method and Mathematical Formulation <sec:core-method>
// Owner: M5 (definitions, lemmas, algorithm, complexity)
Let $D$ be a finite set of $n$ points in a metric feature space, and let
$"dist"(dot, dot)$ be the distance function (Euclidean in the paper's
experiments). DBSCAN receives two parameters: a radius $epsilon > 0$ and an
integer $"MinPts" >= 1$. Unlike $k$-means or CLARANS, it is not told the number
of clusters $k$. Its output is a set of clusters of arbitrary shape together
with a noise set, so the method must decide both the partition and which points
do not belong to any cluster.

#table(
  columns: (auto, 1fr),
  align: (left, left),
  inset: 4pt,
  [*Symbol*], [*Meaning*],
  [$D$], [finite set of $n$ points],
  [$epsilon$], [neighborhood radius, written `Eps` in the pseudocode],
  [$"MinPts"$], [minimum neighborhood size for a core point],
  [$N_epsilon (p)$], [$epsilon$-neighborhood of $p$],
  [$"dist"(dot, dot)$], [distance function used for all neighborhoods],
)

=== Density-Based Definitions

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

=== Structural Lemmas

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

=== Connection to Course Fundamentals
// Owner: M4
// TODO(M4): Connect DBSCAN to CSC14005 foundations:
// - Unsupervised learning & non-parametric vs parametric clustering (k-means/k-medoids)
// - Distance metrics & curse of dimensionality
// - Hyperparameter trade-offs (Eps, MinPts) and bias-variance / under- vs over-segmentation analogy

== Technical Evaluation and Critique <sec:evaluation>
// Owner: M1
// TODO(M1): Provide:
// - >= 2 technical strengths backed by paper/reproduction evidence
// - >= 2 testable limitations / implicit assumptions (e.g., single global Eps, high-dim distance concentration)
// - >= 1 improvement / alternative directly linked to a stated limitation (e.g., OPTICS/HDBSCAN)
// - Team's critical perspective on practical effectiveness
