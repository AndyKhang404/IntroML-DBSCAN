"""End-to-end CLI integration tests for experiment scripts 01–04."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import yaml


def _write_fast_config(tmp_path: Path) -> Path:
    cfg = {
        "seed": 42,
        "results_dir": str(tmp_path / "results"),
        "effectiveness": {
            "n_samples": 60,
            "min_pts": 4,
            "eps_by_db": {"db1": 0.08, "db2": 0.08, "db3": 0.08},
            "clarans_clusters": 4,
            "clarans_clusters_by_db": {"db1": 4, "db2": 2, "db3": 2},
            "clarans_num_local": 1,
            "clarans_max_neighbor": 5,
        },
        "kdist": {"k": 4},
        "runtime": {
            "sample_sizes": [30, 50],
            "warmup_runs": 0,
            "repeats": 1,
            "min_pts": 4,
            "eps": 0.08,
            "clarans_clusters": 4,
            "clarans_num_local": 1,
            "clarans_max_neighbor": 5,
        },
        "limitations": {
            "varying_density": {"eps_values": [0.055, 0.24], "min_pts": 8},
            "high_dimensional": {"dimensions": [2, 8], "min_pts": 8, "radius_quantile": 0.9},
            "sensitivity": {"eps_values": [0.055, 0.24], "min_pts_values": [4, 8]},
            "backup_2d": {"eps": 0.28, "min_pts": 7},
            "varying_density_improvement": {
                "min_cluster_size": 15,
                "optics_min_samples": 8,
                "optics_xi": 0.05,
            },
        },
    }
    cfg_path = tmp_path / "fast.yaml"
    cfg_path.write_text(yaml.safe_dump(cfg), encoding="utf-8")
    return cfg_path


def test_experiment_scripts_cli_end_to_end(tmp_path: Path) -> None:
    cfg_path = _write_fast_config(tmp_path)
    results = tmp_path / "results"

    for script in (
        "Source/experiments/01_effectiveness.py",
        "Source/experiments/02_kdist.py",
        "Source/experiments/03_runtime.py",
        "Source/experiments/04_limitations.py",
    ):
        proc = subprocess.run(
            [sys.executable, script, "--config", str(cfg_path)],
            capture_output=True,
            text=True,
            check=False,
        )
        assert proc.returncode == 0, f"{script} failed:\n{proc.stderr}"

    expected_files = [
        results / "effectiveness.csv",
        results / "effectiveness_metadata.json",
        results / "effectiveness_db1.png",
        results / "kdist_summary.csv",
        results / "kdist_metadata.json",
        results / "kdist_db1.png",
        results / "runtime_scaling.csv",
        results / "runtime_metadata.json",
        results / "runtime_scaling.png",
        results / "limitations" / "varying_density.csv",
        results / "limitations" / "varying_density.png",
        results / "limitations" / "varying_density_improvement.csv",
        results / "limitations" / "varying_density_improvement.png",
        results / "limitations" / "high_dimensional.csv",
        results / "limitations" / "high_dimensional.png",
        results / "limitations" / "sensitivity.csv",
        results / "limitations" / "sensitivity.png",
        results / "limitations" / "penguins.csv",
        results / "limitations" / "penguins.png",
        results / "limitations" / "limitations_metadata.json",
    ]
    for path in expected_files:
        assert path.exists(), f"Missing expected artifact: {path}"
