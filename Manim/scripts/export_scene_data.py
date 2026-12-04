"""Export deterministic scene-data snapshots for the Manim video.

Owner: M5 (Manim video). Source datasets and DBSCAN implementation belong to
M3/M2; this script only reads them and writes small CSV snapshots so that the
Manim environment does not need the ``dbscan_repro`` package.
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "Source" / "src"))

from dbscan_repro.datasets import make_synthetic_db  # noqa: E402
from dbscan_repro.dbscan import DBSCANScratch  # noqa: E402
from dbscan_repro.kdist import compute_sorted_k_distances  # noqa: E402

DATA_DIR = REPO_ROOT / "Manim" / "assets" / "scene_data"
SEED = 42
MIN_PTS = 4

DB_SETTINGS = {
    "db1": {"n_samples": 600, "eps": 0.045},
    "db2": {"n_samples": 700, "eps": 0.045},
    "db3": {"n_samples": 700, "eps": 0.04},
}


def write_points(name: str, points: np.ndarray, labels: np.ndarray) -> None:
    path = DATA_DIR / f"{name}.csv"
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["x", "y", "label"])
        for (x, y), label in zip(points, labels, strict=True):
            writer.writerow([f"{x:.8f}", f"{y:.8f}", int(label)])


def export_db(name: str) -> None:
    settings = DB_SETTINGS[name]
    points, _truth = make_synthetic_db(name, settings["n_samples"], SEED)
    labels = DBSCANScratch(
        eps=settings["eps"], min_pts=MIN_PTS, algorithm="kdtree"
    ).fit_predict(points)
    write_points(name, points, labels)
    clusters = sorted(int(label) for label in np.unique(labels) if label >= 0)
    noise = int(np.count_nonzero(labels == -1))
    print(f"{name}: n={len(points)} clusters={len(clusters)} noise={noise}")


def export_algorithm_points() -> None:
    rng = np.random.default_rng(SEED)
    cluster_a = rng.normal([0.30, 0.42], [0.055, 0.05], (14, 2))
    cluster_b = rng.normal([0.68, 0.60], [0.06, 0.055], (12, 2))
    noise = np.array(
        [[0.50, 0.84], [0.84, 0.28], [0.16, 0.72], [0.90, 0.88], [0.46, 0.14]]
    )
    points = np.vstack((cluster_a, cluster_b, noise))
    labels = DBSCANScratch(eps=0.17, min_pts=MIN_PTS, algorithm="brute").fit_predict(
        points
    )
    write_points("algorithm_points", points, labels)
    print(
        "algorithm_points: "
        f"n={len(points)} clusters={sorted(set(labels.tolist()))} "
        f"noise={int(np.count_nonzero(labels == -1))}"
    )


def export_kdist() -> None:
    points, _truth = make_synthetic_db("db2", 1000, SEED)
    curve = compute_sorted_k_distances(points, k=4)
    path = DATA_DIR / "kdist_db2.csv"
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["rank", "kdist"])
        for rank, value in enumerate(curve, start=1):
            writer.writerow([rank, f"{value:.8f}"])
    print(f"kdist_db2: n={curve.size} max={curve.max():.5f} min={curve.min():.5f}")


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    for name in ("db1", "db2", "db3"):
        export_db(name)
    export_algorithm_points()
    export_kdist()


if __name__ == "__main__":
    main()
