"""Scene 05: choosing Eps from the sorted 4-dist graph.

Owner: M5 (Manim video).
"""

from __future__ import annotations

from manim import (
    DOWN,
    LEFT,
    PI,
    RIGHT,
    UP,
    Axes,
    Create,
    DashedLine,
    Dot,
    FadeIn,
    Text,
    VGroup,
    Write,
)
from theme import (
    CORAL,
    GREY,
    TEAL,
    WHITE,
    DBSCANScene,
    body,
    knee_index,
    load_kdist,
    source,
    title,
)


class KDistScene(DBSCANScene):
    """Explain the paper's visual heuristic for choosing one global Eps."""

    def construct(self) -> None:
        ranks, values = load_kdist("kdist_db2.csv")
        knee, eps = knee_index(values)
        n_points = int(ranks.max())

        heading = title("Choosing ε: the sorted k-dist graph", 38)
        explanation = body(
            "Pick the knee: left = noise candidates, right = dense region.",
            20,
            WHITE,
        ).next_to(heading, DOWN, buff=0.22)
        formula = body(
            "4-dist(p) = distance to the 4th nearest neighbor (p excluded)",
            19,
            TEAL,
        ).next_to(explanation, DOWN, buff=0.12)
        min_pts_note = body(
            "MinPts = 4 → ε = 4-dist gives |Nε| = 5 (4 neighbors + p)",
            18,
            WHITE,
        ).next_to(formula, DOWN, buff=0.10)
        analogue_note = body("k = 4, synthetic analogue of DB2", 16, GREY)
        analogue_note.next_to(min_pts_note, DOWN, buff=0.08)

        axes = Axes(
            x_range=[0, n_points, n_points / 4],
            y_range=[0, 0.30, 0.05],
            x_length=8.8,
            y_length=3.0,
            axis_config={"include_tip": False, "stroke_color": GREY, "stroke_width": 2},
            tips=False,
        ).move_to(UP * 0.02)
        x_label = body("points sorted by decreasing 4-dist", 22, GREY).next_to(
            axes.x_axis, DOWN, buff=0.55
        )
        y_label = Text("4-dist", font="Noto Sans", font_size=24, color=GREY)
        y_label.rotate(PI / 2).next_to(axes.y_axis, LEFT, buff=0.95).shift(UP * 0.55)

        x_ticks = VGroup(
            *[
                body(str(value), 24, GREY).next_to(
                    axes.c2p(value, 0), DOWN, buff=0.08
                )
                for value in (0, n_points // 2, n_points)
            ]
        )
        y_ticks = VGroup(
            *[
                body(f"{value:.1f}", 24, GREY).next_to(
                    axes.c2p(0, value), LEFT, buff=0.12
                )
                for value in (0.1, 0.2, 0.3)
            ]
        )

        graph = axes.plot_line_graph(
            ranks.tolist(),
            values.tolist(),
            line_color=TEAL,
            stroke_width=3,
            add_vertex_dots=False,
        )

        rank = knee + 1
        v_line = DashedLine(
            axes.c2p(rank, 0),
            axes.c2p(rank, eps),
            color=CORAL,
            stroke_width=3,
            dash_length=0.09,
        )
        h_line = DashedLine(
            axes.c2p(0, eps),
            axes.c2p(rank, eps),
            color=CORAL,
            stroke_width=3,
            dash_length=0.09,
        )
        knee_dot = Dot(axes.c2p(rank, eps), radius=0.07, color=CORAL)
        eps_axis_label = body(f"{eps:.3f}", 22, CORAL)
        eps_axis_label.next_to(axes.c2p(0, eps), LEFT, buff=0.12).shift(UP * 0.08)
        eps_label = body(f"ε ≈ {eps:.3f}", 24, CORAL).move_to(axes.c2p(285, 0.13))
        noise_label = body("noise", 22, GREY).next_to(
            axes.c2p(0, 0.29), RIGHT, buff=0.12
        )
        cluster_label = body("clusters", 24, TEAL).move_to(axes.c2p(520, 0.18))

        self.play(Write(heading), run_time=1.0)
        self.play(
            FadeIn(explanation),
            FadeIn(formula),
            FadeIn(min_pts_note),
            FadeIn(analogue_note),
            run_time=0.9,
        )
        self.play(
            Create(axes),
            FadeIn(x_label),
            FadeIn(y_label),
            FadeIn(x_ticks),
            FadeIn(y_ticks),
            run_time=1.2,
        )
        self.play(Create(graph), run_time=3.2)
        self.play(Create(v_line), Create(h_line), FadeIn(knee_dot), run_time=1.0)
        self.play(
            FadeIn(eps_axis_label),
            FadeIn(eps_label),
            FadeIn(noise_label),
            FadeIn(cluster_label),
            run_time=0.8,
        )

        citation = source("Ester et al., KDD-96, Section 4.2")
        self.play(FadeIn(citation), run_time=0.6)
        self.wait(4.0)
        self.finish("05", 60.0)
