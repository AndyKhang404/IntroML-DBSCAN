"""Experiment 04: DBSCAN limitations and a real two-dimensional dataset.

Owner: M4.
"""

from __future__ import annotations

import argparse
from dataclasses import replace
from itertools import product
from pathlib import Path
from time import perf_counter

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from dbscan_repro.config import load_config, set_seed, write_run_metadata
from dbscan_repro.datasets import make_synthetic_db
from dbscan_repro.dbscan import NOISE_LABEL, DBSCANScratch
from dbscan_repro.metrics import ari_noise_as_singleton, clustering_summary
from dbscan_repro.plotting import apply_paper_style, save_figure
from matplotlib.axes import Axes
from numpy.typing import NDArray
from scipy.spatial.distance import pdist, squareform
from sklearn.cluster import HDBSCAN, OPTICS, AgglomerativeClustering, KMeans
from sklearn.datasets import make_moons
from sklearn.mixture import GaussianMixture
from sklearn.preprocessing import StandardScaler

type Points = NDArray[np.float64]
type Labels = NDArray[np.intp]

DENSITY_GROUPS = ("Dense A", "Dense B", "Sparse")
PENGUIN_FEATURES = ("bill_length_mm", "flipper_length_mm")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--config",
        type=Path,
        default=Path("Source/experiments/configs/default.yaml"),
        help="Path to experiment YAML config.",
    )
    return parser.parse_args()


def make_varying_density_data(rng: np.random.Generator) -> tuple[Points, Labels]:
    """Sample two close, dense disks and one distant, sparse disk."""
    groups = ((-0.17, 0.13, 150), (0.17, 0.13, 150), (1.20, 0.36, 60))
    point_groups = []
    labels = []
    for label, (center_x, radius, count) in enumerate(groups):
        theta = rng.uniform(0, 2 * np.pi, count)
        r = radius * np.sqrt(rng.random(count))
        point_groups.append(np.column_stack((center_x + r * np.cos(theta), r * np.sin(theta))))
        labels.append(np.full(count, label, dtype=np.intp))
    points = np.vstack(point_groups)
    truth = np.concatenate(labels)
    order = rng.permutation(len(truth))
    return points[order], truth[order]


def fit_labels(points: Points, eps: float, min_pts: int) -> Labels:
    return DBSCANScratch(eps=eps, min_pts=min_pts, algorithm="kdtree").fit_predict(points)


def summarize_density(truth: Labels, labels: Labels) -> dict[str, float | bool]:
    """Report sparse-cluster loss and dense-cluster mixing alongside partition scores."""
    dense_a = set(labels[truth == 0]) - {NOISE_LABEL}
    dense_b = set(labels[truth == 1]) - {NOISE_LABEL}
    return {
        **clustering_summary(truth, labels),
        "ari_noise_singleton": ari_noise_as_singleton(truth, labels),
        "sparse_noise_ratio": float(np.mean(labels[truth == 2] == NOISE_LABEL)),
        "dense_groups_share_cluster": bool(dense_a & dense_b),
    }


def scatter_labels(
    ax: Axes, points: Points, labels: Labels, names: tuple[str, ...] | None = None
) -> None:
    palette = plt.get_cmap("tab10")
    for label in np.unique(labels):
        selected = points[labels == label]
        if label == NOISE_LABEL:
            color, name = "#8a8a8a", "Noise"
        else:
            color = palette(int(label) % 10)
            name = names[int(label)] if names else f"Cluster {label + 1}"
        ax.scatter(selected[:, 0], selected[:, 1], color=color, s=11, alpha=0.8, label=name)


def run_varying_density(
    points: Points, truth: Labels, eps_values: list[float], min_pts: int, results: Path
) -> None:
    eps_values = sorted(set(eps_values))
    if not eps_values:
        raise ValueError("varying_density.eps_values must contain at least one radius")

    fig, panels = plt.subplots(
        1,
        len(eps_values) + 1,
        figsize=(3 * (len(eps_values) + 1), 2.4),
        sharex=True,
        sharey=True,
        squeeze=False,
    )
    truth_ax, *prediction_axes = panels[0]
    scatter_labels(truth_ax, points, truth, DENSITY_GROUPS)
    truth_ax.set(title="Ground truth", ylabel="y")
    rows = []
    for eps, ax in zip(eps_values, prediction_axes, strict=True):
        labels = fit_labels(points, eps, min_pts)
        rows.append({"eps": eps, "min_pts": min_pts, **summarize_density(truth, labels)})
        scatter_labels(ax, points, labels)
        ax.set_title(f"Eps = {eps:g}")

    for ax in panels[0]:
        ax.set(xlabel="x", aspect="equal")
    fig.suptitle(f"Varying density at MinPts = {min_pts}  |  Gray points are noise")
    save_figure(fig, results / "varying_density.png")
    pd.DataFrame(rows).to_csv(results / "varying_density.csv", index=False)


def run_high_dimensional(
    rng: np.random.Generator,
    seed: int,
    dimensions: list[int],
    min_pts: int,
    radius_quantile: float,
    results: Path,
) -> None:
    dimensions = sorted(set(dimensions))
    if not dimensions or dimensions[0] != 2:
        raise ValueError("high_dimensional.dimensions must start at 2")

    moons, truth = make_moons(n_samples=300, noise=0.05, random_state=seed)
    if not 2 <= min_pts <= len(truth) or not 0 < radius_quantile <= 1:
        raise ValueError("Expected 2 <= min_pts <= 300 and 0 < radius_quantile <= 1")

    signal = StandardScaler().fit_transform(moons)
    # Each dimension uses the same signal and a prefix of the same noise features.
    noise = rng.standard_normal((len(truth), dimensions[-1] - 2))
    rows = []
    sweep_rows = []
    quantiles = (0.05, 0.10, 0.25, 0.50, 0.75, 0.90)
    fixed_eps = 0.0
    for dimension in dimensions:
        points = np.column_stack((signal, noise[:, : dimension - 2]))
        distances = squareform(pdist(points))
        # The zero self-distance occupies rank 0, as MinPts includes the point itself.
        ranks = np.partition(distances, (1, min_pts - 1), axis=1)
        nearest = ranks[:, 1]
        farthest = distances.max(axis=1)
        contrast = float(np.mean((farthest - nearest) / farthest))
        retuned_eps = float(np.quantile(ranks[:, min_pts - 1], radius_quantile))
        if dimension == 2:
            fixed_eps = retuned_eps
        for q in quantiles:
            q_eps = float(np.quantile(ranks[:, min_pts - 1], q))
            q_labels = fit_labels(points, q_eps, min_pts)
            sweep_rows.append(
                {
                    "dimensions": dimension,
                    "quantile": q,
                    "eps": q_eps,
                    **clustering_summary(truth, q_labels),
                }
            )
        t0 = perf_counter()
        DBSCANScratch(eps=retuned_eps, min_pts=min_pts, algorithm="brute").fit_predict(points)
        brute_sec = perf_counter() - t0
        t0 = perf_counter()
        DBSCANScratch(eps=retuned_eps, min_pts=min_pts, algorithm="kdtree").fit_predict(points)
        kdtree_sec = perf_counter() - t0
        for strategy, eps in (("fixed_2d", fixed_eps), ("retuned", retuned_eps)):
            labels = fit_labels(points, eps, min_pts)
            rows.append(
                {
                    "dimensions": dimension,
                    "eps_strategy": strategy,
                    "eps": eps,
                    "min_pts": min_pts,
                    "mean_relative_distance_contrast": contrast,
                    "brute_seconds": brute_sec,
                    "kdtree_seconds": kdtree_sec,
                    **clustering_summary(truth, labels),
                }
            )

    summary = pd.DataFrame(rows)
    sweep_df = pd.DataFrame(sweep_rows)
    sweep_df.to_csv(results / "high_dimensional_sweep.csv", index=False)
    best_retuned = sweep_df.groupby("dimensions", as_index=False)["ari"].max()
    retuned = summary.loc[summary["eps_strategy"] == "retuned"]
    fig, (contrast_ax, ari_ax, noise_ax) = plt.subplots(1, 3, figsize=(11, 3.2), sharex=True)
    contrast_ax.plot(retuned["dimensions"], retuned["mean_relative_distance_contrast"], "o-")
    for strategy, label, style in (
        ("fixed_2d", "Fixed 2D Eps", "o-"),
        ("retuned", "Retuned (q=0.9)", "x--"),
    ):
        selected = summary.loc[summary["eps_strategy"] == strategy]
        ari_ax.plot(selected["dimensions"], selected["ari"], style, label=label)
        noise_ax.plot(selected["dimensions"], selected["noise_ratio"], style, label=label)
    ari_ax.plot(
        best_retuned["dimensions"], best_retuned["ari"], "s:", label="Best q in [0.05..0.9]"
    )
    for ax in (contrast_ax, ari_ax, noise_ax):
        ax.set(xlabel="Number of dimensions", xscale="log")
        ax.set_xticks(dimensions, labels=dimensions)
    contrast_ax.set(ylabel="Mean relative distance contrast", ylim=(0, 1.02))
    ari_ax.set(ylabel="Adjusted Rand index")
    noise_ax.set(ylabel="Fraction labeled noise", ylim=(-0.04, 1.04))
    ari_ax.legend()
    save_figure(fig, results / "high_dimensional.png")
    summary.to_csv(results / "high_dimensional.csv", index=False)


def run_sensitivity(
    points: Points,
    truth: Labels,
    eps_values: list[float],
    min_pts_values: list[int],
    results: Path,
) -> None:
    if not eps_values or not min_pts_values:
        raise ValueError("The sensitivity grid must contain Eps and MinPts values")
    rows = []
    for min_pts, eps in product(sorted(set(min_pts_values)), sorted(set(eps_values))):
        labels = fit_labels(points, eps, min_pts)
        rows.append({"eps": eps, "min_pts": min_pts, **summarize_density(truth, labels)})

    summary = pd.DataFrame(rows)
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 3.3), sharey=True)
    for ax, metric, title, limits in (
        (axes[0], "ari", "ARI (noise counts as a label)", (-1, 1)),
        (axes[1], "sparse_noise_ratio", "Fraction of sparse group labeled noise", (0, 1)),
    ):
        grid = summary.pivot(index="min_pts", columns="eps", values=metric)
        image = ax.imshow(
            grid.to_numpy(), origin="lower", aspect="auto", vmin=limits[0], vmax=limits[1]
        )
        ax.set_xticks(range(len(grid.columns)), labels=[f"{eps:g}" for eps in grid.columns])
        ax.set_yticks(range(len(grid.index)), labels=grid.index)
        ax.set(title=title, xlabel="Eps")
        ax.grid(False)
        fig.colorbar(image, ax=ax)
    axes[0].set_ylabel("MinPts")
    save_figure(fig, results / "sensitivity.png")
    summary.to_csv(results / "sensitivity.csv", index=False)


def run_backup_dataset(eps: float, min_pts: int, results: Path, seed: int = 42) -> None:
    data_file = Path(__file__).with_name("data") / "penguins.csv"
    observations = pd.read_csv(data_file, usecols=[*PENGUIN_FEATURES, "species"])
    complete = observations.dropna()
    raw_points = complete.loc[:, list(PENGUIN_FEATURES)].to_numpy(dtype=np.float64)
    species, truth = np.unique(complete["species"].to_numpy(), return_inverse=True)
    points = StandardScaler().fit_transform(raw_points)
    labels = fit_labels(points, eps, min_pts)
    summary = {
        "n_input_samples": len(observations),
        "n_samples": len(complete),
        "n_species": len(species),
        "eps": eps,
        "min_pts": min_pts,
        **clustering_summary(truth, labels),
    }
    pd.DataFrame([summary]).to_csv(results / "penguins.csv", index=False)

    # Confusion matrix and KMeans / GMM baselines for context
    confusion = pd.crosstab(
        pd.Series(complete["species"].to_numpy(), name="species"),
        pd.Series(labels, name="dbscan_label"),
    )
    confusion.to_csv(results / "penguins_confusion.csv")

    n_k = len(species)
    baseline_rows = [
        {"method": f"DBSCAN (Eps={eps:g}, MinPts={min_pts})", **clustering_summary(truth, labels)},
        {
            "method": f"KMeans (k={n_k})",
            **clustering_summary(
                truth, KMeans(n_clusters=n_k, random_state=seed, n_init=10).fit_predict(points)
            ),
        },
        {
            "method": f"GMM (k={n_k})",
            **clustering_summary(
                truth, GaussianMixture(n_components=n_k, random_state=seed).fit_predict(points)
            ),
        },
    ]
    pd.DataFrame(baseline_rows).to_csv(results / "penguins_baselines.csv", index=False)

    fig, (truth_ax, pred_ax) = plt.subplots(1, 2, figsize=(8.4, 3.5), sharex=True, sharey=True)
    scatter_labels(truth_ax, raw_points, truth, tuple(species))
    scatter_labels(pred_ax, raw_points, labels)
    for ax, title in ((truth_ax, "Recorded species"), (pred_ax, "DBSCAN labels")):
        ax.set(title=title, xlabel="Bill length (mm)")
        ax.legend()
    truth_ax.set_ylabel("Flipper length (mm)")
    save_figure(fig, results / "penguins.png")


def run_varying_density_improvement(
    points: Points,
    truth: Labels,
    min_pts: int,
    min_cluster_size: int,
    optics_min_samples: int,
    optics_xi: float,
    results: Path,
) -> None:
    """Compare fixed-Eps DBSCAN against OPTICS and HDBSCAN on varying-density clusters."""
    methods: list[tuple[str, Labels]] = [
        ("DBSCAN (Eps=0.055)", fit_labels(points, 0.055, min_pts)),
        ("DBSCAN (Eps=0.24)", fit_labels(points, 0.24, min_pts)),
        (
            f"OPTICS (xi={optics_xi:g})",
            OPTICS(min_samples=optics_min_samples, xi=optics_xi).fit_predict(points),
        ),
        (
            f"HDBSCAN (min_size={min_cluster_size})",
            HDBSCAN(min_cluster_size=min_cluster_size, copy=True).fit_predict(points),
        ),
    ]

    fig, panels = plt.subplots(
        1,
        len(methods),
        figsize=(3 * len(methods), 2.5),
        sharex=True,
        sharey=True,
        squeeze=False,
    )
    rows = []
    for (name, labels), ax in zip(methods, panels[0], strict=True):
        rows.append({"method": name, **summarize_density(truth, labels)})
        scatter_labels(ax, points, labels)
        ax.set(title=name, xlabel="x", aspect="equal")
    panels[0][0].set_ylabel("y")
    fig.suptitle("Varying density: fixed-Eps DBSCAN vs OPTICS and HDBSCAN")
    save_figure(fig, results / "varying_density_improvement.png")
    pd.DataFrame(rows).to_csv(results / "varying_density_improvement.csv", index=False)

    # Parameter sweeps for OPTICS (xi) and HDBSCAN (min_cluster_size)
    sweep_rows = []
    for xi in (0.01, 0.05, 0.1, 0.2, 0.3):
        lbl = OPTICS(min_samples=optics_min_samples, xi=xi).fit_predict(points)
        sweep_rows.append(
            {"algorithm": "OPTICS", "param": f"xi={xi:g}", **summarize_density(truth, lbl)}
        )
    for mcs in (5, 10, 15, 25, 40):
        lbl = HDBSCAN(min_cluster_size=min(mcs, len(points) - 1), copy=True).fit_predict(points)
        sweep_rows.append(
            {
                "algorithm": "HDBSCAN",
                "param": f"min_cluster_size={mcs}",
                **summarize_density(truth, lbl),
            }
        )
    pd.DataFrame(sweep_rows).to_csv(results / "varying_density_sweeps.csv", index=False)


def run_chaining_ablation(seed: int, results: Path) -> None:
    """Verify that dropping the core-point check (MinPts=1) equals single-linkage."""
    points, truth = make_synthetic_db("db1", n_samples=1000, seed=seed)
    eps = 0.03
    rows = []
    for mp in (1, 2, 4):
        lbl = fit_labels(points, eps, mp)
        rows.append({"method": f"DBSCAN (MinPts={mp})", **clustering_summary(truth, lbl)})
    sl_lbl = AgglomerativeClustering(
        n_clusters=None, distance_threshold=eps, linkage="single"
    ).fit_predict(points)
    rows.append({"method": "Single-linkage (d<=0.03)", **clustering_summary(truth, sl_lbl)})
    pd.DataFrame(rows).to_csv(results / "chaining_ablation.csv", index=False)


def main() -> None:
    args = parse_args()
    cfg = load_config(args.config)
    rng = set_seed(cfg.seed)
    settings = cfg.params["limitations"]
    results = cfg.results_dir / "limitations"
    results.mkdir(parents=True, exist_ok=True)
    plt.switch_backend("Agg")
    apply_paper_style()

    points, truth = make_varying_density_data(rng)
    run_varying_density(points, truth, **settings["varying_density"], results=results)
    run_high_dimensional(rng, cfg.seed, **settings["high_dimensional"], results=results)
    run_sensitivity(points, truth, **settings["sensitivity"], results=results)
    backup = settings["backup_2d"]
    run_backup_dataset(backup["eps"], backup["min_pts"], results, seed=cfg.seed)
    improvement = settings["varying_density_improvement"]
    run_varying_density_improvement(
        points,
        truth,
        min_pts=int(settings["varying_density"]["min_pts"]),
        **improvement,
        results=results,
    )
    run_chaining_ablation(cfg.seed, results)
    write_run_metadata(replace(cfg, results_dir=results), "limitations")


if __name__ == "__main__":
    main()
