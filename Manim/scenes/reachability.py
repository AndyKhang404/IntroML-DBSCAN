"""Scene 03: direct reachability, density-reachability, and connectivity.

Owner: M5 (Manim video).
"""

from __future__ import annotations

from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Arrow,
    Circle,
    Create,
    Dot,
    FadeIn,
    FadeOut,
    GrowArrow,
    VGroup,
    Write,
)
from theme import (
    BLUE,
    CORAL,
    ORANGE,
    TEAL,
    DBSCANScene,
    body,
    source,
    title,
)


class ReachabilityScene(DBSCANScene):
    """Build the three density relations one stage at a time."""

    def construct(self) -> None:
        heading = title("From local neighborhoods to a cluster")
        self.play(Write(heading), run_time=1.0)

        q = Dot(LEFT * 4.6 + UP * 1.4, radius=0.13, color=TEAL)
        p = Dot(LEFT * 2.7 + UP * 1.4, radius=0.13, color=TEAL)
        r = Dot(LEFT * 0.8 + UP * 1.4, radius=0.13, color=TEAL)
        s = Dot(RIGHT * 1.1 + UP * 1.4, radius=0.11, color=ORANGE)
        o = Dot(LEFT * 1.7 + DOWN * 1.35, radius=0.13, color=BLUE)
        t = Dot(RIGHT * 0.3 + DOWN * 1.35, radius=0.11, color=ORANGE)
        points = VGroup(q, p, r, s, o, t)
        labels = VGroup(
            body("q", 28, TEAL).next_to(q, DOWN, buff=0.12),
            body("p", 28, TEAL).next_to(p, DOWN, buff=0.12),
            body("r", 28, TEAL).next_to(r, DOWN, buff=0.12),
            body("s", 28, ORANGE).next_to(s, DOWN, buff=0.12),
            body("o", 28, BLUE).next_to(o, DOWN, buff=0.12),
            body("t", 28, ORANGE).next_to(t, DOWN, buff=0.12),
        )
        self.play(FadeIn(points), FadeIn(labels), run_time=1.0)

        q_eps = Circle(radius=1.0, color=TEAL, stroke_width=3, stroke_opacity=0.75).move_to(q)
        o_eps = Circle(radius=1.5, color=BLUE, stroke_width=3, stroke_opacity=0.75).move_to(o)

        direct_arrow = Arrow(
            q.get_center(), p.get_center(), buff=0.16, color=CORAL, stroke_width=5
        )
        direct = body("directly density-reachable", 24, CORAL).next_to(
            direct_arrow, UP, buff=0.12
        )
        self.play(GrowArrow(direct_arrow), run_time=0.8)
        self.play(Write(direct), run_time=0.7)
        self.play(Create(q_eps), run_time=0.8)
        self.wait(1.0)
        self.play(FadeOut(q_eps), FadeOut(direct_arrow), FadeOut(direct), run_time=0.5)

        step_one = Arrow(p.get_center(), r.get_center(), buff=0.16, color=ORANGE, stroke_width=5)
        step_two = Arrow(q.get_center(), p.get_center(), buff=0.16, color=ORANGE, stroke_width=5)
        chain = body("density-reachable: follow a chain", 24, ORANGE).next_to(
            VGroup(step_one, step_two), UP, buff=0.25
        )
        self.play(GrowArrow(step_one), GrowArrow(step_two), run_time=1.2)
        self.play(Write(chain), run_time=0.8)
        self.wait(1.2)
        self.play(FadeOut(step_one), FadeOut(step_two), FadeOut(chain), run_time=0.5)

        o_to_p = Arrow(o.get_center(), p.get_center(), buff=0.16, color=BLUE, stroke_width=5)
        o_to_s = Arrow(o.get_center(), s.get_center(), buff=0.16, color=BLUE, stroke_width=5)
        connect = body("density-connected via a common core o", 24, BLUE).next_to(
            VGroup(o_to_p, o_to_s), UP, buff=0.25
        )
        self.play(Create(o_eps), run_time=0.8)
        self.play(GrowArrow(o_to_p), GrowArrow(o_to_s), run_time=1.2)
        self.play(Write(connect), run_time=0.8)

        definitions = VGroup(
            body("direct: p ∈ Nε(q) and q is core", 17, CORAL),
            body("reachable: transitive chain of direct steps", 17, ORANGE),
            body("connected: both reachable from one core", 17, BLUE),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        definitions.to_corner(UP + LEFT, buff=0.45).shift(DOWN * 0.55)

        self.play(FadeIn(definitions), run_time=1.0)
        citation = source("Ester et al., KDD-96, Definitions 3–5")
        self.play(FadeIn(citation), run_time=0.5)
        self.wait(2.0)
        self.finish("03", 90.0)
