"""Scene 05: choosing Eps from the sorted 4-dist graph.

Owner: M5 (Manim video).
"""

from __future__ import annotations

from manim import (
    DOWN,
    LEFT,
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

        heading = title("Choosing ε: the sorted k-dist graph", 38)
        explanation = body(
            "Pick the knee: left = noise candidates, right = dense region.",
            20,
            WHITE,
        ).next_to(heading, DOWN, buff=0.24)
        formula = body(
            "4-dist(p) = distance to the 4th nearest neighbor (p excluded)",
            19,
            TEAL,
        ).next_to(explanation, DOWN, buff=0.14)
        min_pts_note = body(
            "MinPts = 4 → ε = 4-dist gives |Nε| = 5 (4 neighbors + p)",
            18,
            WHITE,
        ).next_to(formula, DOWN, buff=0.12)

        axes = Axes(
            x_range=[0, 1000, 250],
            y_range=[0, 0.34, 0.1],
            x_length=8.2,
            y_length=3.35,
            axis_config={"include_tip": False, "stroke_color": GREY, "stroke_width": 2},
            tips=False,
        ).shift(DOWN * 0.70)
        x_label = body("points sorted by decreasing 4-dist", 16, GREY).next_to(
            axes.x_axis, DOWN, buff=0.10
        )
        y_label = Text("4-dist", font="Noto Sans", font_size=16, color=GREY)
        y_label.next_to(axes.y_axis, LEFT, buff=0.16)
        y_ticks = VGroup(
            *[
                body(f"{value:.1f}", 11, GREY).next_to(
                    axes.c2p(0, value), LEFT, buff=0.08
                )
                for value in (0.0, 0.1, 0.2, 0.3)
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
        knee_dot = Dot(axes.c2p(rank, eps), radius=0.06, color=CORAL)
        eps_label = body(f"ε ≈ {eps:.3f}", 20, CORAL).move_to(
            axes.c2p(390, eps + 0.035)
        )
        noise_label = body("noise", 17, GREY).move_to(axes.c2p(145, 0.25))
        cluster_label = body("clusters", 18, TEAL).move_to(axes.c2p(285, 0.13))

        self.play(Write(heading), run_time=1.0)
        self.play(FadeIn(explanation), FadeIn(formula), FadeIn(min_pts_note), run_time=0.9)
        self.play(
            Create(axes),
            FadeIn(x_label),
            FadeIn(y_label),
            FadeIn(y_ticks),
            run_time=1.2,
        )
        self.play(Create(graph), run_time=3.2)
        self.play(Create(v_line), Create(h_line), FadeIn(knee_dot), run_time=1.0)
        self.play(
            FadeIn(eps_label), FadeIn(noise_label), FadeIn(cluster_label), run_time=0.8
        )

        note = body("k = 4, synthetic analogue of DB2", 16, GREY)
        note.next_to(min_pts_note, DOWN, buff=0.08)
        citation = source("Ester et al., KDD-96, Section 4.2", right=True)
        self.play(FadeIn(note), FadeIn(citation), run_time=0.6)
        self.wait(4.0)
        self.finish("05", 60.0)
