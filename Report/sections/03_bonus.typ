= Extensions and Limitation Verification (Bonus)
// Owner: M4

*Limitation described in the original paper.* Using our `DBSCANScratch`
implementation on synthetic clusters of unequal density, we fixed `MinPts` at 8.
With `Eps` set to 0.055, the two dense clusters stayed separate and every point
in the sparse cluster was labeled as noise. Increasing `Eps` to 0.24 recovered
the sparse cluster and merged the two dense clusters. This illustrates the
trade-off of using a single global neighborhood radius discussed in Section 4.1
of @ester1996dbscan.

*Extensions to the original evaluation.* First, we appended Gaussian noise
features to a two-dimensional signal. From 2 to 512 dimensions, mean relative
distance contrast fell from 0.984 to 0.144 and the adjusted Rand index (ARI) fell
from 0.993 to nearly zero. This held even when we retuned `Eps` for each
dimensionality using the 90th percentile of the radii needed to meet `MinPts`.
Second, a sweep of 32 combinations of `Eps` and `MinPts` showed that ARI could
reach 1.0 even when the entire sparse cluster was labeled as noise. ARI compares
partitions up to relabeling, so it counted those noise points as one group.
Third, we ran DBSCAN on 342 complete observations from Palmer Penguins
@horst2022palmer using standardized bill length and flipper length. DBSCAN found
three clusters, achieved an ARI of 0.726 against the recorded species labels,
and marked 7.3% of the samples as noise. The experiment tables and figures are
available in `Source/results/limitations/`.
