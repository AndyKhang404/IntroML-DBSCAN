"""Shared visual language and data helpers for the DBSCAN video scenes.

Owner: M5 (Manim video).
"""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

import numpy as np
from manim import (
    DOWN,
    LEFT,
    ORIGIN,
    RIGHT,
    UP,
    Axes,
    Dot,
    Scene,
    Text,
    VGroup,
)

MANIM_ROOT = Path(__file__).resolve().parents[1]
SCENE_DATA_DIR = MANIM_ROOT / "assets" / "scene_data"

FONT = "Noto Sans"
BACKGROUND = "#0B1020"
TEAL = "#2EC4B6"
ORANGE = "#FF9F1C"
PURPLE = "#A78BFA"
GOLD = "#F4D35E"
CORAL = "#EF476F"
BLUE = "#4CC9F0"
GREY = "#9CA3AF"
LIGHT_GREY = "#C8CDD8"
WHITE = "#F8FAFC"

LABEL_COLORS = (TEAL, ORANGE, PURPLE, GOLD, BLUE, CORAL)


def load_points(name: str) -> tuple[np.ndarray, np.ndarray]:
    """Load an ``x,y,label`` scene-data CSV."""
    path = SCENE_DATA_DIR / name
    points: list[list[float]] = []
    labels: list[int] = []
    with path.open("r", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            points.append([float(row["x"]), float(row["y"])])
            labels.append(int(row["label"]))
    return np.asarray(points, dtype=np.float64), np.asarray(labels, dtype=np.intp)


def load_kdist(name: str) -> tuple[np.ndarray, np.ndarray]:
    """Load a ``rank,kdist`` curve sorted in descending distance order."""
    path = SCENE_DATA_DIR / name
    ranks: list[int] = []
    values: list[float] = []
    with path.open("r", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            ranks.append(int(row["rank"]))
            values.append(float(row["kdist"]))
    return np.asarray(ranks, dtype=np.intp), np.asarray(values, dtype=np.float64)


def load_manifest() -> dict[str, Any]:
    path = MANIM_ROOT / "scenes" / "manifest.json"
    return json.loads(path.read_text(encoding="utf-8"))


def scene_seconds(scene_id: str, default: float) -> float:
    """Return the planned duration, allowing a generated timing file to override it."""
    path = Path(__file__).with_name("durations.json")
    if not path.is_file():
        return default
    durations = json.loads(path.read_text(encoding="utf-8"))
    return float(durations.get(scene_id, default))


def label_color(label: int) -> str:
    if label < 0:
        return GREY
    return LABEL_COLORS[label % len(LABEL_COLORS)]


def title(text: str, font_size: int = 42) -> Text:
    heading = Text(
        text, font=FONT, font_size=font_size, color=WHITE, weight="BOLD"
    )
    if heading.width > 12.4:
        heading.scale_to_fit_width(12.4)
    return heading.to_edge(UP, buff=0.38)


def body(text: str, font_size: int = 28, color: str = WHITE) -> Text:
    return Text(text, font=FONT, font_size=font_size, color=color)


def source(text: str, *, right: bool = False) -> Text:
    label = Text(f"Source: {text}", font=FONT, font_size=15, color=GREY)
    corner = DOWN + RIGHT if right else DOWN + LEFT
    return label.to_corner(corner, buff=0.28).shift(UP * 1.20)


def point_cloud(
    points: np.ndarray,
    labels: np.ndarray,
    *,
    scale: float = 5.4,
    center: np.ndarray | None = None,
    radius: float = 0.045,
    opacity: float = 0.95,
) -> VGroup:
    """Map unit-square points to Manim coordinates and colour them by label."""
    offset = ORIGIN if center is None else np.asarray(center, dtype=float)
    group = VGroup()
    for (x, y), label in zip(points, labels, strict=True):
        position = offset + np.array([(x - 0.5) * scale, (y - 0.5) * scale, 0.0])
        group.add(
            Dot(
                position,
                radius=radius,
                color=label_color(int(label)),
                fill_opacity=opacity,
                stroke_width=0,
            )
        )
    return group


def unit_axes(
    *,
    x_length: float = 5.2,
    y_length: float = 4.2,
    x_range: tuple[float, float, float] = (0.0, 1.0, 0.25),
    y_range: tuple[float, float, float] = (0.0, 1.0, 0.25),
) -> Axes:
    return Axes(
        x_range=list(x_range),
        y_range=list(y_range),
        x_length=x_length,
        y_length=y_length,
        axis_config={"include_tip": False, "stroke_color": GREY, "stroke_width": 2},
        tips=False,
    )


def knee_index(curve: np.ndarray) -> tuple[int, float]:
    """Return the knee index and value of a descending curve (kneedle heuristic)."""
    values = np.asarray(curve, dtype=float)
    n = values.size
    if n < 3:
        return int(np.argmin(values)), float(values.min())
    x = np.linspace(0.0, 1.0, n)
    y = (values - values.min()) / (values.max() - values.min() + 1e-12)
    x1, y1, x2, y2 = x[0], y[0], x[-1], y[-1]
    area = np.abs((x2 - x1) * (y1 - y) - (x1 - x) * (y2 - y1))
    index = int(np.argmax(area))
    return index, float(values[index])


class DBSCANScene(Scene):
    """Base scene with a consistent background and exact scene duration."""

    def setup(self) -> None:
        self.camera.background_color = BACKGROUND

    def finish(self, scene_id: str, default: float) -> None:
        remaining = scene_seconds(scene_id, default) - self.renderer.time
        if remaining > 0:
            self.wait(remaining)
