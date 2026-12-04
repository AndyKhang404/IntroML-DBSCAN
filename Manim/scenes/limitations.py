"""Scene 06: reproduction results, limitations, alternatives, and references.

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
    Text,
    Transform,
    VGroup,
    Write,
)
from theme import (
    BLUE,
    CORAL,
    GREY,
    LIGHT_GREY,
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
    """Show the measured results, then the two failure modes and references."""

    def construct(self) -> None:
        heading = title("What the reproduction shows", 38)
        self.play(Write(heading), run_time=1.0)

        results_title = body("DBSCAN vs CLARANS on synthetic analogues", 23, WHITE)
        results_title.next_to(heading, DOWN, buff=0.30)
        mono = "DejaVu Sans Mono"
        table = VGroup(
            Text("Dataset    DBSCAN ARI    CLARANS ARI", font=mono, font_size=22, color=WHITE),
            Text("DB1        0.924         0.860", font=mono, font_size=22, color=TEAL),
            Text("DB2        0.977         0.281", font=mono, font_size=22, color=TEAL),
            Text("DB3        0.941        -0.000", font=mono, font_size=22, color=TEAL),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.20)
        table.next_to(results_title, DOWN, buff=0.35)

        caveats = VGroup(
            body("Synthetic analogues, seed 42 — not the original paper points.", 17, LIGHT_GREY),
            body("DB2/DB3 have two groups; CLARANS uses k = 2.", 17, LIGHT_GREY),
            body("DBSCAN reports explicit noise; CLARANS assigns every point.", 17, LIGHT_GREY),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        caveats.next_to(table, DOWN, buff=0.35)

        results_group = VGroup(results_title, table, caveats)
        self.play(FadeIn(results_title), run_time=0.6)
        self.play(FadeIn(table, shift=DOWN * 0.2), run_time=1.0)
        self.play(FadeIn(caveats), run_time=0.8)
        self.wait(30.0)
        self.play(FadeOut(results_group), run_time=0.8)

        new_heading = title("Limitations and alternatives", 38)
        self.play(Transform(heading, new_heading), run_time=1.0)

        points, labels = load_points("db3.csv")
        cloud = point_cloud(
            points,
            labels,
            scale=3.35,
            center=np.array(LEFT * 3.45 + UP * 0.15),
            radius=0.028,
        )
        left_title = body("One global ε", 24, ORANGE).next_to(cloud, UP, buff=0.15)
        left_note = body("One ε cannot fit\nboth densities.", 18, WHITE).next_to(
            cloud, DOWN, buff=0.10
        )
        alternatives = body("Alternatives: OPTICS, HDBSCAN", 17, TEAL)
        alternatives.next_to(left_note, DOWN, buff=0.12).align_to(left_note, LEFT)

        dense_point = cloud[int(np.where(labels == 0)[0][0])].get_center()
        sparse_point = cloud[int(np.where(labels == 1)[0][0])].get_center()
        dense_ring = Circle(radius=0.18, color=CORAL, stroke_width=3).move_to(dense_point)
        sparse_ring = Circle(radius=0.18, color=CORAL, stroke_width=3).move_to(sparse_point)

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
            x_length=4.7,
            y_length=2.75,
            axis_config={"include_tip": False, "stroke_color": GREY, "stroke_width": 2},
            tips=False,
        ).move_to(RIGHT * 3.55 + UP * 0.20)
        low_graph = axes.plot_line_graph(
            centers.tolist(),
            low_hist.tolist(),
            line_color=BLUE,
            stroke_width=3,
            add_vertex_dots=False,
        )
        high_graph = axes.plot_line_graph(
            centers.tolist(),
            high_hist.tolist(),
            line_color=CORAL,
            stroke_width=3,
            add_vertex_dots=False,
        )
        right_title = body("Distance concentration", 24, BLUE).next_to(axes, UP, buff=0.10)
        x_label = body("normalized distance", 15, GREY).next_to(axes.x_axis, DOWN, buff=0.06)
        y_label = body("density", 16, GREY).next_to(axes.y_axis, LEFT, buff=0.20)
        legend = VGroup(
            body("2-D: spread out", 15, BLUE),
            body("50-D: distances bunch together", 15, CORAL),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.06)
        legend.next_to(x_label, DOWN, buff=0.08).align_to(axes, LEFT)

        self.play(FadeIn(cloud), FadeIn(left_title), run_time=1.0)
        self.play(Create(dense_ring), Create(sparse_ring), run_time=0.7)
        self.play(FadeIn(left_note), FadeIn(alternatives), run_time=0.7)
        self.play(
            FadeIn(right_title),
            Create(axes),
            Create(low_graph),
            Create(high_graph),
            FadeIn(x_label),
            FadeIn(y_label),
            run_time=1.8,
        )
        self.play(FadeIn(legend), run_time=0.7)

        citation = source("Ester et al., KDD-96; Ng & Han, 2002; OPTICS, 1999", right=True)
        self.play(FadeIn(citation), run_time=0.5)
        self.wait(28.0)

        panels = VGroup(
            cloud,
            left_title,
            left_note,
            alternatives,
            dense_ring,
            sparse_ring,
            right_title,
            axes,
            low_graph,
            high_graph,
            x_label,
            y_label,
            legend,
            citation,
        )
        self.play(FadeOut(heading), FadeOut(panels), run_time=1.0)

        references = VGroup(
            body("References", 30, WHITE),
            body("Ester, Kriegel, Sander, Xu. DBSCAN. KDD-96, pp. 226–231.", 19, LIGHT_GREY),
            body("Ng, Han. CLARANS. IEEE TKDE 14(5), 2002.", 19, LIGHT_GREY),
            body("Beckmann et al. The R*-tree. ACM SIGMOD 1990.", 19, LIGHT_GREY),
            body("Ankerst et al. OPTICS. SIGMOD 1999.", 19, LIGHT_GREY),
            body("Pedregosa et al. Scikit-learn. JMLR 12, 2011.", 19, LIGHT_GREY),
            body("Campello et al. HDBSCAN. PAKDD 2013.", 19, LIGHT_GREY),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.16)
        references.move_to(UP * 0.15)
        self.play(FadeIn(references, shift=UP * 0.2), run_time=1.0)
        self.wait(8.0)
        self.finish("06", 60.0)
