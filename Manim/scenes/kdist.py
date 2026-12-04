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
    FadeIn,
    Text,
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

        heading = title("Choosing Eps from the sorted k-dist graph", 38)
        explanation = body(
            "Pick the knee: points to its left are candidates for noise.",
            20,
            WHITE,
        ).next_to(heading, DOWN, buff=0.28)
        formula = body("Nε(p) = {q ∈ D | dist(p,q) ≤ ε}", 20, TEAL).next_to(
            explanation, DOWN, buff=0.16
        )

        axes = Axes(
            x_range=[0, 1000, 250],
            y_range=[0, 0.34, 0.1],
            x_length=7.6,
            y_length=3.55,
            axis_config={"include_tip": False, "stroke_color": GREY, "stroke_width": 2},
            tips=False,
        ).shift(DOWN * 0.65)
        x_label = body("points sorted by decreasing 4-dist", 17, GREY).next_to(
            axes.x_axis, DOWN, buff=0.12
        )
        y_label = Text("4-dist", font="DejaVu Sans", font_size=17, color=GREY)
        y_label.next_to(axes.y_axis, LEFT, buff=0.16)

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
        eps_label = body(f"Eps ≈ {eps:.3f}", 20, CORAL).move_to(
            axes.c2p(360, eps + 0.035)
        )
        noise_label = body("noise", 18, GREY).next_to(v_line, LEFT, buff=0.12)
        cluster_label = body("clusters", 18, TEAL).move_to(axes.c2p(265, 0.13))

        self.play(Write(heading), run_time=1.0)
        self.play(FadeIn(explanation), FadeIn(formula), run_time=0.8)
        self.play(Create(axes), FadeIn(x_label), FadeIn(y_label), run_time=1.2)
        self.play(Create(graph), run_time=3.2)
        self.play(Create(v_line), Create(h_line), run_time=1.0)
        self.play(
            FadeIn(eps_label), FadeIn(noise_label), FadeIn(cluster_label), run_time=0.8
        )

        note = body("k = 4 in this reproduction", 18, GREY).to_corner(LEFT + DOWN, buff=0.45)
        citation = source("Ester et al., KDD-96, Section 4.2")
        self.play(FadeIn(note), FadeIn(citation), run_time=0.6)
        self.wait(2.0)
        self.finish("05", 60.0)
