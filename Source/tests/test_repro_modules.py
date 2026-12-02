"""Unit tests for CLARANS, datasets, metrics, and config utilities."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest
from dbscan_repro.clarans import CLARANS
from dbscan_repro.config import ExperimentConfig, write_run_metadata
from dbscan_repro.datasets import make_spatial_scaling_dataset, make_synthetic_db
from dbscan_repro.metrics import (
    ari_noise_as_singleton,
    clustering_summary,
    measure_runtime_seconds,
)
from sklearn.datasets import make_blobs
from sklearn.metrics import adjusted_rand_score


def test_clarans_deterministic_and_recovers_blobs() -> None:
    X, y_true = make_blobs(n_samples=90, centers=3, cluster_std=0.35, random_state=42)
    m1 = CLARANS(n_clusters=3, num_local=2, max_neighbor=30, random_state=42).fit(X)
    m2 = CLARANS(n_clusters=3, num_local=2, max_neighbor=30, random_state=42)
    labels2 = m2.fit_predict(X)

    assert m1.labels_ is not None
    assert m1.medoid_indices_ is not None
    assert m1.medoid_indices_.shape == (3,)
    assert m1.n_distance_evals_ > 0
    np.testing.assert_array_equal(m1.labels_, labels2)
    assert adjusted_rand_score(y_true, m1.labels_) > 0.95


def test_clarans_validation_errors() -> None:
    X = np.array([[0.0, 0.0], [1.0, 1.0]])
    with pytest.raises(ValueError):
        CLARANS(n_clusters=0)
    with pytest.raises(ValueError):
        CLARANS(num_local=0)
    with pytest.raises(ValueError):
        CLARANS(max_neighbor=0)
    with pytest.raises(ValueError):
        CLARANS(n_clusters=3).fit(X)
    with pytest.raises(ValueError):
        CLARANS(n_clusters=1).fit(np.zeros(4))
    with pytest.raises(ValueError):
        CLARANS(n_clusters=1).fit(np.array([[0.0, np.nan], [1.0, 1.0]]))


@pytest.mark.parametrize(
    ("name", "expected_clusters"),
    [("db1", 4), ("db2", 2), ("db3", 2)],
)
def test_make_synthetic_db_properties_and_determinism(
    name: str, expected_clusters: int
) -> None:
    X1, y1 = make_synthetic_db(name, n_samples=200, seed=42)  # type: ignore[arg-type]
    X2, y2 = make_synthetic_db(name, n_samples=200, seed=42)  # type: ignore[arg-type]

    assert X1.shape == (200, 2)
    assert y1.shape == (200,)
    assert np.all(np.isfinite(X1))
    assert -1 in y1
    assert set(np.unique(y1[y1 != -1])) == set(range(expected_clusters))
    np.testing.assert_array_equal(X1, X2)
    np.testing.assert_array_equal(y1, y2)


def test_datasets_validation_and_scaling_bounds() -> None:
    with pytest.raises(ValueError):
        make_synthetic_db("db99", n_samples=50)  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        make_synthetic_db("db1", n_samples=0)
    with pytest.raises(ValueError):
        make_spatial_scaling_dataset(0)

    pts1 = make_spatial_scaling_dataset(120, seed=7)
    pts2 = make_spatial_scaling_dataset(120, seed=7)
    assert pts1.shape == (120, 2)
    assert np.all((pts1 >= 0.0) & (pts1 <= 1.0))
    np.testing.assert_array_equal(pts1, pts2)


def test_metrics_edge_cases() -> None:
    y_true = np.array([0, 0, 1, 1], dtype=np.intp)
    all_noise = np.full(4, -1, dtype=np.intp)
    summary = clustering_summary(y_true, all_noise)
    assert summary["n_clusters"] == 0.0
    assert summary["noise_ratio"] == pytest.approx(1.0)
    assert ari_noise_as_singleton(y_true, all_noise) == pytest.approx(0.0)

    with pytest.raises(ValueError):
        clustering_summary(np.array([], dtype=np.intp), np.array([], dtype=np.intp))
    with pytest.raises(ValueError):
        clustering_summary(y_true, np.array([0, 1], dtype=np.intp))
    with pytest.raises(ValueError):
        measure_runtime_seconds(lambda: None, repeats=0)


def test_write_run_metadata(tmp_path: Path) -> None:
    cfg = ExperimentConfig(seed=42, results_dir=tmp_path, params={"kdist": {"k": 4}})
    out = write_run_metadata(cfg, "unit_check")
    payload = json.loads(out.read_text(encoding="utf-8"))
    assert payload["experiment"] == "unit_check"
    assert payload["seed"] == 42
    assert payload["config"] == {"kdist": {"k": 4}}
    assert "python" in payload and "packages" in payload
