"""Scene 06: limitations, alternatives, and the closing reference list.

Owner: M5 (Manim video).
"""

from __future__ import annotations

import numpy as np
from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Axes,
    Circle,
    Create,
    FadeIn,
    FadeOut,
    VGroup,
    Write,
)
from theme import (
    BLUE,
    CORAL,
    GREY,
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


class LimitationsScene(DBSCANScene):
    """Show two failure modes, mention alternatives, and list references."""

    def construct(self) -> None:
        heading = title("Limitations, alternatives, and wrap-up", 38)
        self.play(Write(heading), run_time=1.0)

        points, labels = load_points("db3.csv")
        cloud = point_cloud(
            points,
            labels,
            scale=3.25,
            center=np.array(LEFT * 3.65 + DOWN * 0.55),
            radius=0.029,
        )
        left_title = body("One global Eps", 24, ORANGE).next_to(cloud, UP, buff=0.18)
        left_note = body("One Eps cannot fit\nboth densities.", 19, WHITE).next_to(
            cloud, DOWN, buff=0.18
        )

        dense_point = cloud[int(np.where(labels == 0)[0][0])].get_center()
        sparse_point = cloud[int(np.where(labels == 1)[0][0])].get_center()
        dense_ring = Circle(radius=0.20, color=CORAL, stroke_width=3).move_to(dense_point)
        sparse_ring = Circle(radius=0.20, color=CORAL, stroke_width=3).move_to(sparse_point)

        self.play(FadeIn(cloud), FadeIn(left_title), run_time=1.2)
        self.play(Create(dense_ring), Create(sparse_ring), run_time=0.9)
        self.play(FadeIn(left_note), run_time=0.8)
        self.wait(4.0)

        rng = np.random.default_rng(42)
        low_dim = rng.random((220, 2))
        high_dim = rng.random((220, 50))
        low_values = np.linalg.norm(low_dim[:, None] - low_dim[None, :], axis=2)
        high_values = np.linalg.norm(high_dim[:, None] - high_dim[None, :], axis=2)
        low_values = low_values[np.triu_indices(220, k=1)] / low_values.max()
        high_values = high_values[np.triu_indices(220, k=1)] / high_values.max()

        low_hist, bins = np.histogram(low_values, bins=28, range=(0, 1.05), density=True)
        high_hist, _ = np.histogram(high_values, bins=28, range=(0, 1.05), density=True)
        y_max = float(max(low_hist.max(), high_hist.max())) * 1.12
        centers = (bins[:-1] + bins[1:]) / 2.0

        axes = Axes(
            x_range=[0, 1.05, 0.25],
            y_range=[0, y_max, y_max / 3.0],
            x_length=4.2,
            y_length=2.65,
            axis_config={"include_tip": False, "stroke_color": GREY, "stroke_width": 2},
            tips=False,
        ).move_to(RIGHT * 3.75 + DOWN * 0.85)
        low_graph = axes.plot_line_graph(
            centers.tolist(), low_hist.tolist(), line_color=BLUE, stroke_width=3
        )
        high_graph = axes.plot_line_graph(
            centers.tolist(), high_hist.tolist(), line_color=CORAL, stroke_width=3
        )
        right_title = body("Distance concentration", 24, BLUE).next_to(axes, UP, buff=0.12)
        x_label = body("normalized distance", 16, GREY).next_to(axes.x_axis, DOWN, buff=0.08)
        legend = VGroup(
            body("2-D: spread out", 16, BLUE),
            body("50-D: distances bunch together", 16, CORAL),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.06)
        legend.next_to(x_label, DOWN, buff=0.10).align_to(axes, LEFT)

        self.play(
            FadeIn(right_title),
            Create(axes),
            Create(low_graph),
            Create(high_graph),
            FadeIn(x_label),
            run_time=2.0,
        )
        self.play(FadeIn(legend), run_time=0.8)
        self.wait(4.0)

        alternatives = body("Alternatives: OPTICS, HDBSCAN", 18, TEAL)
        alternatives.next_to(left_note, DOWN, buff=0.25).align_to(left_note, LEFT)
        takeaway = body("Density is powerful, but not parameter-free.", 17, WHITE)
        takeaway.next_to(alternatives, DOWN, buff=0.28).align_to(left_note, LEFT)
        self.play(FadeIn(alternatives), FadeIn(takeaway), run_time=0.8)
        citation = source("Ester et al., KDD-96; OPTICS, 1999")
        self.play(FadeIn(citation), run_time=0.5)
        self.wait(14.0)

        panels = VGroup(
            cloud,
            left_title,
            left_note,
            dense_ring,
            sparse_ring,
            alternatives,
            takeaway,
        )
        right_panels = VGroup(
            right_title, axes, low_graph, high_graph, x_label, legend
        )
        self.play(FadeOut(panels), FadeOut(right_panels), FadeOut(citation), run_time=1.0)

        references = VGroup(
            body("References", 30, WHITE),
            body("Ester, Kriegel, Sander, Xu. A Density-Based Algorithm for Discovering", 18, GREY),
            body("Clusters in Large Spatial Databases with Noise. KDD-96, pp. 226–231.", 18, GREY),
            body("Ng, Han. CLARANS: A Method for Clustering Objects for Spatial Data", 18, GREY),
            body("Mining. IEEE TKDE 14(5), 2002.", 18, GREY),
            body("Beckmann et al. The R*-tree. ACM SIGMOD 1990.", 18, GREY),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        references.move_to(UP * 0.15)
        self.play(FadeIn(references, shift=UP * 0.2), run_time=1.0)
        self.wait(2.0)
        self.finish("06", 60.0)
