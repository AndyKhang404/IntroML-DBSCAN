"""Scene 01: why density-based clustering (Ester et al., KDD-96).

Owner: M5 (Manim video).
"""

from __future__ import annotations

import numpy as np
from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Create,
    DashedLine,
    FadeIn,
    FadeOut,
    Write,
)
from theme import (
    ORANGE,
    TEAL,
    WHITE,
    DBSCANScene,
    body,
    load_points,
    point_cloud,
    source,
    title,
)


class IntroScene(DBSCANScene):
    """Contrast a convex partition with DBSCAN's arbitrary-shape clusters."""

    def construct(self) -> None:
        points, labels = load_points("db2.csv")
        points, labels = points[::2], labels[::2]

        heading = title("Why density-based clustering?")
        self.play(Write(heading), run_time=1.2)

        left_center = LEFT * 3.5 + DOWN * 0.15
        right_center = RIGHT * 3.5 + DOWN * 0.15
        half_plane = (points[:, 0] > 0.5).astype(np.intp)
        convex_cloud = point_cloud(
            points, half_plane, scale=3.1, center=np.array(left_center), radius=0.035
        )
        dbscan_cloud = point_cloud(
            points, labels, scale=3.1, center=np.array(right_center), radius=0.035
        )

        left_title = body("k-means / CLARANS", 26, ORANGE).next_to(
            left_center + UP * 1.95, UP, buff=0.05
        )
        right_title = body("DBSCAN", 26, TEAL).next_to(
            right_center + UP * 1.95, UP, buff=0.05
        )
        cut = DashedLine(
            left_center + UP * 1.65,
            left_center + DOWN * 1.65,
            color=WHITE,
            stroke_width=3,
            dash_length=0.16,
        )
        cut_label = body("convex split", 20, WHITE).next_to(cut, RIGHT, buff=0.12)

        self.play(FadeIn(left_title), FadeIn(convex_cloud), run_time=1.4)
        self.play(Create(cut), FadeIn(cut_label), run_time=1.0)
        self.wait(2.0)
        self.play(FadeIn(right_title), FadeIn(dbscan_cloud), run_time=1.4)

        left_note = body("one straight boundary\ntears the arcs apart", 22, ORANGE)
        left_note.next_to(left_center + DOWN * 2.05, DOWN, buff=0.05)
        right_note = body("arbitrary shapes\n+ explicit noise", 22, TEAL)
        right_note.next_to(right_center + DOWN * 2.05, DOWN, buff=0.05)
        self.play(FadeIn(left_note), FadeIn(right_note), run_time=1.0)

        citation = source("Ester et al., KDD-96; Ng & Han, CLARANS 2002")
        self.play(FadeIn(citation), run_time=0.6)
        self.wait(2.0)
        self.play(FadeOut(cut_label), FadeOut(left_note), FadeOut(right_note), run_time=0.6)
        self.finish("01", 60.0)
