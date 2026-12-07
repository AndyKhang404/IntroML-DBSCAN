"""3Blue1Brown-inspired visual system and beat-synchronized scene base.

Owner: M5 (Manim video).
"""

from __future__ import annotations

import csv
import json
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
from manim import (
    LEFT,
    ORIGIN,
    RIGHT,
    UP,
    Axes,
    Circle,
    Dot,
    Mobject,
    NumberPlane,
    RoundedRectangle,
    Scene,
    Text,
    VGroup,
)

MANIM_ROOT = Path(__file__).resolve().parents[1]
SCENE_DATA_DIR = MANIM_ROOT / "assets" / "scene_data"
BEATS_PATH = MANIM_ROOT / "audio" / "beats.json"

# 3Blue1Brown-inspired dark-slate palette
FONT = "Noto Sans"
BACKGROUND = "#0B0F19"
GRID_COLOR = "#172238"
SURFACE = "#121A2B"
BORDER_SUBTLE = "#263554"

BLUE = "#58C4DD"  # Signature 3B1B cyan-blue (Cluster 1 / Core)
TEAL = "#5CD0B3"  # Luminous teal (Cluster 2 / Reachable paths)
YELLOW = "#F7D060"  # Warm golden yellow (Focal point p / Epsilon ring)
GOLD = "#F0AC5F"  # Warm amber (Border points)
CORAL = "#FC6255"  # Vivid coral-red (k-means failure / Noise warning)
PURPLE = "#B185DB"  # Soft violet (Cluster 3 / OPTICS-HDBSCAN)
GREEN = "#83C167"  # Clean green (Checks / Positive)
GREY = "#7E8A9E"  # Muted slate (Noise / Unvisited / Citations)
LIGHT_GREY = "#B8C2D4"
WHITE = "#F2F5FA"

# Keep legacy aliases for any helper callers
ORANGE = GOLD
LABEL_COLORS = (BLUE, TEAL, PURPLE, GOLD, CORAL, GREEN)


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


def load_beats(scene_id: str) -> dict[str, Any]:
    """Load beat timing metadata for a scene from ``Manim/audio/beats.json``."""
    if not BEATS_PATH.is_file():
        return {"duration": 60.0, "beats": []}
    data = json.loads(BEATS_PATH.read_text(encoding="utf-8"))
    return data.get(scene_id, {"duration": 60.0, "beats": []})


def label_color(label: int) -> str:
    if label < 0:
        return GREY
    return LABEL_COLORS[label % len(LABEL_COLORS)]


def subtle_plane(opacity: float = 0.28) -> NumberPlane:
    """Create a calm, low-contrast 3B1B-style coordinate plane."""
    return NumberPlane(
        x_range=(-8, 8, 1),
        y_range=(-5, 5, 1),
        background_line_style={
            "stroke_color": GRID_COLOR,
            "stroke_width": 1.2,
            "stroke_opacity": opacity,
        },
        axis_config={
            "stroke_color": BORDER_SUBTLE,
            "stroke_width": 1.4,
            "stroke_opacity": opacity * 1.15,
        },
        faded_line_ratio=2,
        faded_line_style={
            "stroke_color": GRID_COLOR,
            "stroke_width": 0.6,
            "stroke_opacity": opacity * 0.45,
        },
    )


def glow_dot(
    point: np.ndarray,
    color: str = BLUE,
    radius: float = 0.08,
    glow_factor: float = 2.6,
    glow_opacity: float = 0.22,
) -> VGroup:
    """A luminous dot with a soft multi-ring radial halo."""
    outer = Circle(
        radius=radius * glow_factor,
        fill_color=color,
        fill_opacity=glow_opacity * 0.45,
        stroke_width=0,
    ).move_to(point)
    mid = Circle(
        radius=radius * (glow_factor * 0.62),
        fill_color=color,
        fill_opacity=glow_opacity,
        stroke_width=0,
    ).move_to(point)
    core = Dot(point, radius=radius, color=color, fill_opacity=1.0, stroke_width=0)
    return VGroup(outer, mid, core)


def chapter_badge(scene_num: str, label: str, accent: str = BLUE) -> VGroup:
    """Minimal top-left chapter indicator (leaves the canvas open for visuals)."""
    num_txt = Text(scene_num, font=FONT, font_size=18, color=accent, weight="BOLD")
    sep = Text("·", font=FONT, font_size=18, color=GREY)
    lbl_txt = Text(label.upper(), font=FONT, font_size=16, color=LIGHT_GREY)
    row = VGroup(num_txt, sep, lbl_txt).arrange(RIGHT, buff=0.14)
    pill = RoundedRectangle(
        corner_radius=0.12,
        width=row.width + 0.36,
        height=row.height + 0.22,
        fill_color=SURFACE,
        fill_opacity=0.82,
        stroke_color=BORDER_SUBTLE,
        stroke_width=1.2,
    ).move_to(row)
    return VGroup(pill, row).to_corner(UP + LEFT, buff=0.32)


def citation_tag(text: str) -> Text:
    """Unobtrusive academic citation in the top-right corner (safe from subtitles)."""
    return Text(text, font=FONT, font_size=15, color=GREY).to_corner(UP + RIGHT, buff=0.36)


def glass_card(
    content: Mobject,
    *,
    buff: float = 0.24,
    stroke_color: str = BORDER_SUBTLE,
    fill_opacity: float = 0.85,
) -> RoundedRectangle:
    """Translucent dark-slate card behind key LaTeX equations or callouts."""
    return RoundedRectangle(
        corner_radius=0.16,
        width=content.width + 2 * buff,
        height=content.height + 2 * buff,
        fill_color=SURFACE,
        fill_opacity=fill_opacity,
        stroke_color=stroke_color,
        stroke_width=1.5,
    ).move_to(content)


def body(text: str, font_size: int = 24, color: str = WHITE, weight: str = "NORMAL") -> Text:
    return Text(text, font=FONT, font_size=font_size, color=color, weight=weight)


def map_points(
    points: np.ndarray,
    *,
    scale: float = 4.6,
    center: np.ndarray | None = None,
) -> np.ndarray:
    """Map [0, 1]^2 points into Manim 3D scene coordinates centered at ``center``."""
    offset = ORIGIN if center is None else np.asarray(center, dtype=float)
    mins = points.min(axis=0)
    maxs = points.max(axis=0)
    span = max(float(np.max(maxs - mins)), 1e-6)
    mid = 0.5 * (mins + maxs)
    xy = (points - mid) / span * scale
    z = np.zeros((points.shape[0], 1), dtype=float)
    return np.hstack([xy, z]) + offset


def point_cloud(
    points: np.ndarray,
    labels: np.ndarray,
    *,
    scale: float = 4.6,
    center: np.ndarray | None = None,
    radius: float = 0.042,
    opacity: float = 0.92,
    fixed_color: str | None = None,
) -> VGroup:
    """Create a VGroup of crisp dots mapped cleanly to Manim coordinates."""
    coords = map_points(points, scale=scale, center=center)
    group = VGroup()
    for pos, lbl in zip(coords, labels, strict=True):
        color = fixed_color if fixed_color is not None else label_color(int(lbl))
        group.add(
            Dot(
                pos,
                radius=radius,
                color=color,
                fill_opacity=opacity,
                stroke_width=0,
            )
        )
    return group


def clean_axes(
    *,
    x_range: tuple[float, float, float],
    y_range: tuple[float, float, float],
    x_length: float = 7.6,
    y_length: float = 4.2,
    include_numbers: bool = False,
) -> Axes:
    return Axes(
        x_range=list(x_range),
        y_range=list(y_range),
        x_length=x_length,
        y_length=y_length,
        axis_config={
            "include_tip": True,
            "tip_length": 0.16,
            "tip_width": 0.12,
            "stroke_color": LIGHT_GREY,
            "stroke_width": 2.0,
            "include_numbers": include_numbers,
            "font_size": 18,
            "color": LIGHT_GREY,
        },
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


@dataclass
class BeatHandle:
    """Timing helper yielded inside ``with self.beat(beat_id) as b:``."""

    scene: BeatScene
    beat_id: str
    start_target: float
    end_target: float
    speech: float
    slot: float

    def frac(self, proportion: float, *, minimum: float = 0.25) -> float:
        """Return a safe animation ``run_time`` proportional to speech duration."""
        return max(minimum, self.speech * proportion)

    def remaining(self) -> float:
        """Seconds left until the end of this beat's slot."""
        return max(0.0, self.end_target - self.scene.renderer.time)


class BeatScene(Scene):
    """Base scene with 3B1B dark backdrop and drift-free beat synchronization."""

    SCENE_ID: str = "01"

    def setup(self) -> None:
        self.camera.background_color = BACKGROUND
        meta = load_beats(self.SCENE_ID)
        self._scene_duration: float = float(meta.get("duration", 60.0))
        self._beats_by_id: dict[str, dict[str, Any]] = {b["id"]: b for b in meta.get("beats", [])}

    @contextmanager
    def beat(self, beat_id: str, fallback_duration: float = 6.0) -> Iterator[BeatHandle]:
        info = self._beats_by_id.get(beat_id)
        if info is not None:
            start_t = float(info["start"])
            speech_d = float(info["speech_duration"])
            slot_d = float(info["slot_duration"])
            end_t = start_t + slot_d
        else:
            start_t = self.renderer.time
            speech_d = fallback_duration
            slot_d = fallback_duration
            end_t = start_t + slot_d

        # If we're slightly ahead of this beat's audio start, catch up silently
        lead = start_t - self.renderer.time
        if lead > 0.02:
            self.wait(lead)

        handle = BeatHandle(
            scene=self,
            beat_id=beat_id,
            start_target=start_t,
            end_target=end_t,
            speech=speech_d,
            slot=slot_d,
        )
        yield handle

        rem = end_t - self.renderer.time
        if rem > 0.02:
            self.wait(rem)

    def finish_scene(self) -> None:
        """Pad the final frame to match the exact scene audio duration."""
        rem = self._scene_duration - self.renderer.time
        if rem > 0.02:
            self.wait(rem)


# Alias for backward compatibility
DBSCANScene = BeatScene
