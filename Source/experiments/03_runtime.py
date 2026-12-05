"""Experiment 03: Runtime scaling (brute vs KD-tree DBSCAN vs CLARANS).

Owner: M3.
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import TypedDict

import matplotlib.pyplot as plt
from dbscan_repro.clarans import CLARANS
from dbscan_repro.config import load_config, set_seed, write_run_metadata
from dbscan_repro.datasets import make_spatial_scaling_dataset
from dbscan_repro.dbscan import DBSCANScratch
from dbscan_repro.metrics import measure_runtime_seconds
from dbscan_repro.plotting import apply_paper_style, save_figure


class RuntimeResult(TypedDict):
    n_samples: int
    method: str
    mean_seconds: float
    std_seconds: float
    distance_evals: int
    repeats: int
    warmups: int
    seed: int


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--config",
        type=Path,
        default=Path("Source/experiments/configs/default.yaml"),
        help="Path to experiment YAML config.",
    )
    return parser.parse_args()


def _run_asymptotic_scaling(
    sizes: list[int], base_eps: float, base_n: int, min_pts: int, seed: int, results_dir: Path
) -> None:
    """Measure brute vs KD-tree scaling up to large n with constant expected neighborhood size."""
    import math

    rows = []
    for n_samples in sizes:
        X = make_spatial_scaling_dataset(n_samples, seed)
        # Scale eps ~ 1/sqrt(n) so expected |N_eps(p)| stays O(1) instead of O(n).
        scaled_eps = base_eps * math.sqrt(base_n / n_samples)
        for method, algo in (("DBSCAN brute", "brute"), ("DBSCAN KD-tree", "kdtree")):
            _, mean, std = measure_runtime_seconds(
                lambda d=X, e=scaled_eps, a=algo: DBSCANScratch(
                    eps=e, min_pts=min_pts, algorithm=a
                ).fit_predict(d),
                repeats=1,
            )
            rows.append(
                {
                    "n_samples": n_samples,
                    "eps": scaled_eps,
                    "method": method,
                    "mean_seconds": mean,
                    "std_seconds": std,
                }
            )
    with (results_dir / "runtime_asymptotic.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    args = parse_args()
    cfg = load_config(args.config)
    set_seed(cfg.seed)
    settings = cfg.params["runtime"]
    sizes = settings["sample_sizes"]
    warmups = int(settings.get("warmup_runs", 1))
    cfg.results_dir.mkdir(parents=True, exist_ok=True)
    apply_paper_style()
    rows: list[RuntimeResult] = []
    write_run_metadata(cfg, "runtime")
    for n_samples in sizes:
        X = make_spatial_scaling_dataset(n_samples, cfg.seed)
        clarans_evals = 0

        def run_clarans(data: object = X) -> object:
            nonlocal clarans_evals
            model = CLARANS(
                n_clusters=settings.get("clarans_clusters", 8),
                num_local=settings.get("clarans_num_local", 2),
                max_neighbor=settings.get("clarans_max_neighbor", 250),
                random_state=cfg.seed,
            ).fit(data)  # type: ignore[arg-type]
            clarans_evals = model.n_distance_evals_
            return model.labels_

        methods = {
            "DBSCAN brute": (
                lambda data=X: DBSCANScratch(
                    eps=settings["eps"], min_pts=settings["min_pts"], algorithm="brute"
                ).fit_predict(data),
                n_samples * n_samples,
            ),
            "DBSCAN KD-tree": (
                lambda data=X: DBSCANScratch(
                    eps=settings["eps"], min_pts=settings["min_pts"], algorithm="kdtree"
                ).fit_predict(data),
                -1,
            ),
            "CLARANS": (run_clarans, 0),
        }
        for method, (run, fixed_evals) in methods.items():
            for _ in range(warmups):
                run()
            _, mean, std = measure_runtime_seconds(run, repeats=settings["repeats"])
            evals = clarans_evals if method == "CLARANS" else fixed_evals
            rows.append(
                {
                    "n_samples": n_samples,
                    "method": method,
                    "mean_seconds": mean,
                    "std_seconds": std,
                    "distance_evals": evals,
                    "repeats": settings["repeats"],
                    "warmups": warmups,
                    "seed": cfg.seed,
                }
            )

    with (cfg.results_dir / "runtime_scaling.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    if "asymptotic_sizes" in settings:
        _run_asymptotic_scaling(
            settings["asymptotic_sizes"],
            float(settings["eps"]),
            int(sizes[0]),
            int(settings["min_pts"]),
            cfg.seed,
            cfg.results_dir,
        )

    fig, ax = plt.subplots(figsize=(6.5, 4.0))
    for method in ("DBSCAN brute", "DBSCAN KD-tree", "CLARANS"):
        selected = [row for row in rows if row["method"] == method]
        ax.errorbar(
            [row["n_samples"] for row in selected],
            [row["mean_seconds"] for row in selected],
            yerr=[row["std_seconds"] for row in selected],
            marker="o",
            capsize=3,
            label=method,
        )
    ax.set(
        xlabel="Number of points",
        ylabel="Runtime (seconds)",
        yscale="log",
        title="Runtime scaling",
    )
    ax.legend()
    save_figure(fig, cfg.results_dir / "runtime_scaling.png")


if __name__ == "__main__":
    main()
