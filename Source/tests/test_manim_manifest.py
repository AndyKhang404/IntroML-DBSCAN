"""Validate the Manim scene manifest without importing Manim.

Owner: M5 (Manim video).
"""

from __future__ import annotations

import ast
import csv
import json
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
MANIM_ROOT = REPO_ROOT / "Manim"
SCENE_DIR = MANIM_ROOT / "scenes"
DATA_DIR = MANIM_ROOT / "assets" / "scene_data"
MANIFEST = SCENE_DIR / "manifest.json"
REFS = REPO_ROOT / "Report" / "refs.bib"

EXPECTED = (
    ("01", "intro.py", "IntroScene", 60),
    ("02", "definitions.py", "DefinitionsScene", 90),
    ("03", "reachability.py", "ReachabilityScene", 90),
    ("04", "algorithm.py", "AlgorithmScene", 90),
    ("05", "kdist.py", "KDistScene", 60),
    ("06", "limitations.py", "LimitationsScene", 60),
)
VALID_STATUS = {
    "planned",
    "scripted",
    "coded",
    "previewed",
    "rendered",
    "narrated",
    "assembled",
}


def _classes(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    return {node.name for node in tree.body if isinstance(node, ast.ClassDef)}


def _citation_keys() -> set[str]:
    return set(re.findall(r"@\w+\{([^,]+),", REFS.read_text(encoding="utf-8")))


def test_manifest_shape() -> None:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    scenes = manifest["scenes"]
    assert len(scenes) == 6
    assert [scene["id"] for scene in scenes] == [item[0] for item in EXPECTED]
    assert 300 <= sum(int(scene["target_seconds"]) for scene in scenes) <= 600


def test_scene_files_and_classes() -> None:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    for scene, expected in zip(manifest["scenes"], EXPECTED, strict=True):
        scene_id, filename, class_name, target_seconds = expected
        assert scene["id"] == scene_id
        assert scene["file"] == filename
        assert scene["class"] == class_name
        assert int(scene["target_seconds"]) == target_seconds
        assert scene["status"] in VALID_STATUS
        path = SCENE_DIR / filename
        assert path.is_file(), filename
        assert class_name in _classes(path), filename


def test_data_assets_and_citations() -> None:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    keys = _citation_keys()
    for scene in manifest["scenes"]:
        for asset in scene["data_assets"]:
            assert (DATA_DIR / asset).is_file(), asset
        for citation in scene["citations"]:
            assert citation in keys, citation


def test_point_data_columns() -> None:
    for name in ("db1.csv", "db2.csv", "db3.csv", "algorithm_points.csv"):
        with (DATA_DIR / name).open("r", encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            assert reader.fieldnames == ["x", "y", "label"]
            for row in reader:
                float(row["x"])
                float(row["y"])
                int(row["label"])


def test_kdist_is_sorted() -> None:
    with (DATA_DIR / "kdist_db2.csv").open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        assert reader.fieldnames == ["rank", "kdist"]
        values = [float(row["kdist"]) for row in reader]
    assert values == sorted(values, reverse=True)
