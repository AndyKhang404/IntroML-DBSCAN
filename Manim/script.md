# Video Storyboard & Narration Script

- **Target length**: 5–10 minutes (delivered ~6:37; the table below keeps the planning budget)
- **Format**: 1080p, 16:9 (YouTube)
- **Language**: English narration (AI voice: `edge-tts`, `en-US-GuyNeural`) + burn-in and SRT subtitles
- **Required hashtags**: `#fithcmus #machinelearning #ai #ml`
- **Visual rules**: All figures are generated in Manim; no raw screenshots from the paper. Sources are cited on screen and the full reference list closes the video.

## Scene Breakdown

| Scene | File | Topic | Target Duration | Status |
|---|---|---|---|---|
| 01 | `scenes/intro.py` | Motivation: why k-means/CLARANS fail on arbitrary shapes & noise | 1:00 | Assembled |
| 02 | `scenes/definitions.py` | Epsilon-neighborhood, Core / Border / Noise points | 1:30 | Assembled |
| 03 | `scenes/reachability.py` | Direct density-reachability, density-reachability, density-connectivity | 1:30 | Assembled |
| 04 | `scenes/algorithm.py` | RegionQuery expansion & cluster growth step-by-step | 1:30 | Assembled |
| 05 | `scenes/kdist.py` | Sorted k-dist graph heuristic for choosing epsilon | 1:00 | Assembled |
| 06 | `scenes/limitations.py` | Reproduction results, limitations, wrap-up & refs | 1:00 | Assembled |

## Scene 01 — Motivation

<!-- scene01 -->

Imagine a dataset with two interlocking arcs and a few stray points. K-means and CLARANS must assign every point to one of k convex cells. That straight boundary tears both arcs apart, and the outliers are forced into a cluster. DBSCAN asks a different question: where is the data locally dense? It grows clusters from dense neighborhoods, so it can follow curved shapes and leave sparse points as noise. The two parameters are epsilon, the neighborhood radius, and MinPts, the minimum number of neighbors. Ester and colleagues introduced this idea at KDD in 1996. CLARANS is the randomized k-medoid baseline from Ng and Han. Same points, very different assumptions.

## Scene 02 — Definitions

<!-- scene02 -->

DBSCAN is built from one local object: the epsilon-neighborhood. For a point p, N epsilon of p is the set of all points q whose distance to p is at most epsilon. The point p itself is included, because its distance to itself is zero. A point is core if its neighborhood contains at least MinPts points. At the bottom-left, the teal point is core: the circle around it contains enough neighbors, and those neighbors are also part of its dense region. A border point is not core, but it lies in the neighborhood of a core point, so it joins that cluster. The orange point is border. A noise point is neither core nor a border point. The grey point has too few neighbors, and no dense region claims it. Notice that the same epsilon is used everywhere, and the point itself counts toward MinPts. The neighborhood size is the number of points inside the circle, including p. This local test is the entire foundation of the algorithm. There is no global objective and no fixed number of clusters.
## Scene 03 — Reachability

<!-- scene03 -->

Now connect these neighborhoods. A point p is directly density-reachable from q if p lies in q's epsilon-neighborhood and q is a core point. This relation is not symmetric: a core point can reach a border point, but the border point cannot reach back. Density-reachability follows a chain of direct steps. Here q reaches p, and p reaches r, so r is density-reachable from q. A border point at the end of a chain is reachable, but it cannot extend the chain. Finally, two points are density-connected if some point o can reach both of them. This relation is symmetric. Density-connectivity is what lets two border points belong to the same cluster even when neither can reach the other. A cluster is a maximal set of density-connected points. Maximality means that every point reachable from a member is already inside, and connectivity means every pair shares a common core source. Noise is everything left outside. The two lemmas in the paper show that expanding from any core point recovers exactly one whole cluster.

## Scene 04 — Algorithm

<!-- scene04 -->

The algorithm is a sequential scan. For each unclassified point p, DBSCAN runs RegionQuery to collect every point within epsilon. If the neighborhood has fewer than MinPts points, p is marked as noise for now. If p is core, it starts a new cluster. The seeds are all points in its neighborhood. The algorithm colors them, then processes the queue. For each queued point, it runs RegionQuery again. A core point adds its unclassified neighbors to the queue. A border point joins the cluster but is not expanded. Previously marked noise can be relabeled when a core neighborhood reaches it. The queue shrinks as the cluster grows. When the queue is empty, the cluster is complete. The scan then continues, and only unclassified core points can start another cluster. The paper uses an R*-tree; our reproduction uses a KD-tree. With a spatial index, the average cost is about n log n. The brute-force version is n squared. Space is linear in the number of points.
## Scene 05 — Choosing Epsilon

<!-- scene05 -->

How do we choose epsilon? The paper uses the sorted k-dist graph. For each point, compute the distance to its k-th nearest neighbor, then sort all distances in decreasing order. Points with a large k-dist are isolated. Points with a small k-dist sit in dense regions. The curve usually has a knee. Ester and colleagues propose choosing epsilon at that knee: everything to the left is a candidate for noise, and everything to the right is dense enough to cluster. Recall that N epsilon includes p, while k-dist excludes it. With MinPts equal to four, epsilon equal to the 4-dist gives a neighborhood of five points: four neighbors plus p itself. For our synthetic analogue of DB2, with k equal to four, the knee gives epsilon about zero point zero two five. This is a heuristic, not a proof. The knee can be ambiguous, and one global epsilon may not fit every cluster.
## Scene 06 — Limitations and Wrap-up

<!-- scene06 -->

The reproduction gives a clear picture. On DB1, DBSCAN reaches ARI zero point nine two four, while CLARANS reaches zero point eight six zero. On DB2, the gap widens: zero point nine seven seven versus zero point two eight one. On DB3, DBSCAN reaches zero point nine four one, while CLARANS is essentially zero. These are synthetic analogues, and CLARANS uses k equal to two for DB2 and DB3. DBSCAN also reports explicit noise; CLARANS assigns every point. Two limitations matter most. First, one global epsilon must serve every cluster, so a dense cluster and a sparse cluster may need different radii. Second, high-dimensional distances concentrate, so epsilon loses contrast. The paper's experiments are low-dimensional and spatial. OPTICS orders points by reachability across scales, and HDBSCAN builds a hierarchy of density clusters. In practice, tune epsilon and MinPts and use a spatial index. DBSCAN remains a strong baseline: no fixed k, arbitrary shapes, and explicit noise. The references are on screen. Thank you for watching.