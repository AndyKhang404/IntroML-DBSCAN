"""Beat-by-beat educational narration script for the DBSCAN Manim video.

Each scene is broken into short, natural spoken beats so that every Manim
animation can synchronize frame-accurately to the narrator's voice.

Owner: M5 (Manim video).
"""

from __future__ import annotations

VOICE = "en-US-AndrewMultilingualNeural"
RATE = "+7%"
BEAT_GAP_SECONDS = 0.28
SCENE_TAIL_SECONDS = 0.65

SCENES: dict[str, list[tuple[str, str]]] = {
    "01": [
        (
            "s01_01_hook",
            "Take a look at this cloud of points. Even without a single formula, your eyes "
            "immediately see two curved crescents, plus a handful of stray outliers.",
        ),
        (
            "s01_02_kmeans_setup",
            "Now suppose we hand this dataset to a classic partitioning method, like k-means "
            "or CLARANS. First, we have to guess the number of clusters in advance.",
        ),
        (
            "s01_03_kmeans_fail",
            "Because these methods assign every point to its nearest center, they carve the "
            "space with straight, convex boundaries. That single cut slices both crescents "
            "right in half, and forces every outlier into a cluster.",
        ),
        (
            "s01_04_shift",
            "So here is the key shift in perspective. What if we stopped asking which center "
            "a point is closest to, and instead asked: where is the data locally dense?",
        ),
        (
            "s01_05_dbscan_wave",
            "That is the core idea behind DBSCAN. By following chains of dense neighborhoods, "
            "it effortlessly traces curved, interlocking shapes, discovers the number of "
            "clusters on its own, and leaves isolated points untouched as noise.",
        ),
        (
            "s01_06_title",
            "Introduced by Ester, Kriegel, Sander, and Xu at KDD in 1996, DBSCAN stands for "
            "Density-Based Spatial Clustering of Applications with Noise. Let's unpack how "
            "such a simple local rule produces such clean global structure.",
        ),
    ],
    "02": [
        (
            "s02_01_params",
            "Everything in DBSCAN rests on just two parameters: a radius called epsilon, "
            "and a density threshold called MinPts.",
        ),
        (
            "s02_02_neighborhood",
            "Pick any point p in our dataset. Its epsilon-neighborhood is simply the set of "
            "all points whose distance to p is at most epsilon.",
        ),
        (
            "s02_03_self_include",
            "One small detail from the 1996 paper: p itself is always included in its own "
            "neighborhood, because its distance to itself is zero.",
        ),
        (
            "s02_04_core",
            "Now let's count the points inside this circle. When the count reaches at least "
            "MinPts—here, four or more—we call p a core point. Core points live in the dense "
            "interior of a cluster.",
        ),
        (
            "s02_05_border",
            "What if we slide the same epsilon-circle over to the edge? This point has fewer "
            "than four points inside its circle, so it cannot be a core point. Yet it still "
            "lies within epsilon of a core point, so it joins that cluster as a border point.",
        ),
        (
            "s02_06_noise",
            "Finally, move to an isolated point out in sparse space. Its neighborhood has "
            "too few points, and no core point can reach it. DBSCAN classifies it as noise.",
        ),
        (
            "s02_07_summary",
            "Core, border, and noise. With no global loss function and no fixed number of "
            "clusters, this single local test is the entire foundation of the algorithm.",
        ),
    ],
    "03": [
        (
            "s03_01_direct",
            "Local neighborhoods tell us which points are dense. Next, we need a way to "
            "stitch those neighborhoods together into full clusters. We say a point p is "
            "directly density-reachable from q if p lies inside q's epsilon-neighborhood, "
            "and q is a core point.",
        ),
        (
            "s03_02_asymmetry",
            "Notice something subtle here: this relation is not symmetric. A core point q "
            "can reach a border point p, because q has enough neighbors. But from p's point "
            "of view, its circle is too sparse, so p cannot reach back to q.",
        ),
        (
            "s03_03_chain",
            "Now string these steps together. If we can hop from point to point through a "
            "chain of direct density-reachable steps, then the final point is density-reachable "
            "from the start. Every stepping stone along the way must be a core point, while "
            "the very last point may be a border point.",
        ),
        (
            "s03_04_connected",
            "This still leaves a question: how do two border points on opposite edges of the "
            "same cluster relate to each other? Neither can reach the other. Instead, we call "
            "them density-connected if some core point o can reach both of them. That restores "
            "symmetry.",
        ),
        (
            "s03_05_cluster_def",
            "With that, Ester and colleagues define a cluster cleanly: it is a non-empty set "
            "that is both maximal—every point reachable from inside is already included—and "
            "density-connected—every pair shares a common core ancestor. Anything left out "
            "is noise.",
        ),
        (
            "s03_06_lemmas",
            "And this leads to the paper's two key lemmas. Starting from any core point in a "
            "cluster and collecting everything density-reachable from it recovers the exact "
            "same cluster, no matter which core point you picked first.",
        ),
    ],
    "04": [
        (
            "s04_01_scan",
            "Those two lemmas turn directly into a wonderfully simple algorithm. DBSCAN scans "
            "through the dataset one unclassified point at a time, running a RegionQuery to "
            "find every point within distance epsilon.",
        ),
        (
            "s04_02_noise_first",
            "Suppose the first point we inspect is isolated. Its neighborhood has fewer than "
            "MinPts points, so DBSCAN tentatively labels it as noise and moves on.",
        ),
        (
            "s04_03_seed_core",
            "Next, we hit a core point. Immediately, it sparks a brand-new cluster. Every "
            "point in its epsilon-neighborhood is assigned to this cluster and placed into "
            "a live seed queue.",
        ),
        (
            "s04_04_expand",
            "Now DBSCAN drains the queue one seed at a time. Whenever a popped seed is itself "
            "a core point, its newly discovered neighbors join the cluster and enter the queue. "
            "Even a point previously marked as noise can be rescued as a border point.",
        ),
        (
            "s04_05_border_stop",
            "When a popped seed turns out to be a border point, its neighborhood is too small "
            "to expand further, so the wave naturally stops at the boundary.",
        ),
        (
            "s04_06_finish_clusters",
            "Once the queue empties, Cluster 1 is complete. The scan continues until it meets "
            "another unclassified core point, igniting Cluster 2, while true outliers remain "
            "labelled as noise.",
        ),
        (
            "s04_07_complexity",
            "How fast is this? Because each point triggers at most one RegionQuery, a naive "
            "brute-force scan checks all pairs in O of n squared time. But with a spatial "
            "index—an R-star tree in the paper, or a KD-tree in our implementation—each query "
            "prunes distant regions in O of log n time, bringing total runtime down to O of n "
            "log n on average, with linear memory.",
        ),
    ],
    "05": [
        (
            "s05_01_question",
            "DBSCAN freed us from guessing the number of clusters. Yet a crucial practical "
            "question remains: how do we pick a good value for epsilon?",
        ),
        (
            "s05_02_kdist_def",
            "The paper offers a clean geometric heuristic called the sorted k-dist graph. "
            "Fix k, typically four for two-dimensional data. For every point p, measure the "
            "distance to its k-th nearest neighbor.",
        ),
        (
            "s05_03_contrast",
            "Points packed inside a dense cluster have a very small k-dist. Isolated noise "
            "points sitting far from everyone else have a much larger k-dist.",
        ),
        (
            "s05_04_curve",
            "Now sort every point in the dataset from largest k-dist on the left to smallest "
            "on the right. On our synthetic DB2 dataset, this produces a sharp drop followed "
            "by a long, flat plateau.",
        ),
        (
            "s05_05_knee",
            "Look right at the elbow, or first valley, of the curve. Ester and colleagues "
            "propose setting epsilon right at that threshold—here, around 0.025. "
            "Everything to the left becomes candidate noise, and everything to the right "
            "is dense enough to cluster.",
        ),
        (
            "s05_06_caveat",
            "Remember that k-dist excludes the point itself while N epsilon includes it, so "
            "setting epsilon to the 4-dist guarantees at least five points in a core "
            "neighborhood. Still, this is a heuristic: when clusters have different densities, "
            "a single elbow can be ambiguous.",
        ),
    ],
    "06": [
        (
            "s06_01_repro",
            "Let's see how DBSCAN performs in our full reproduction of the paper's three "
            "synthetic benchmarks against CLARANS, measured by Adjusted Rand Index.",
        ),
        (
            "s06_02_bars",
            "On DB1, DBSCAN reaches 0.924 versus 0.860 for CLARANS. On the interlocking "
            "crescents of DB2, the gap explodes: 0.977 versus 0.281. And on DB3's nested "
            "structures, DBSCAN scores 0.941 while CLARANS drops to 0.",
        ),
        (
            "s06_03_limitation_density",
            "Yet DBSCAN is not magic. Its first major limitation comes from using one global "
            "epsilon everywhere. Imagine two tight, dense clusters sitting next to one wide, "
            "sparse cluster.",
        ),
        (
            "s06_04_density_tradeoff",
            "With a small epsilon, the dense clusters separate cleanly, but the sparse cluster "
            "dissolves into noise. Increase epsilon enough to capture the sparse cluster, and "
            "the two dense clusters merge into one.",
        ),
        (
            "s06_05_highdim",
            "Second, in high-dimensional spaces, distances concentrate: the ratio between "
            "nearest and farthest neighbors collapses from 0.98 in two dimensions down to "
            "0.14 at 512 dimensions, making any fixed epsilon lose contrast.",
        ),
        (
            "s06_06_descendants",
            "To overcome that single-scale limit, later algorithms generalized the idea: "
            "OPTICS orders points by reachability across all radii at once, and HDBSCAN "
            "extracts stable clusters from an entire hierarchy of densities.",
        ),
        (
            "s06_07_outro",
            "Nearly thirty years on, DBSCAN remains a cornerstone of unsupervised learning: "
            "no fixed k, arbitrary shapes, and explicit noise detection from one elegant local "
            "rule. All references are on screen. Thanks for watching.",
        ),
    ],
}
