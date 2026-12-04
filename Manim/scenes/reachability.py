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
    """Build the three density relations in three clean visual stages."""

    def construct(self) -> None:
        heading = title("From local neighborhoods to a cluster", 40)
        self.play(Write(heading), run_time=1.0)

        definitions = VGroup(
            body("direct: p ∈ Nε(q) and q is core", 21, CORAL),
            body("reachable: transitive chain of direct steps", 21, ORANGE),
            body("connected: both reachable from one core", 21, BLUE),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.30)
        definitions.move_to(RIGHT * 4.0 + DOWN * 0.15)

        # Stage 1: direct reachability. q is core, p is inside Nε(q).
        q = Dot(LEFT * 4.2 + UP * 1.15, radius=0.13, color=TEAL)
        p = Dot(LEFT * 2.8 + UP * 1.15, radius=0.11, color=ORANGE)
        q_label = body("q", 28, TEAL).next_to(q, UP, buff=0.18)
        p_label = body("p", 28, ORANGE).next_to(p, UP, buff=0.18)
        q_eps = Circle(radius=1.55, color=TEAL, stroke_width=3, stroke_opacity=0.7).move_to(q)
        direct_arrow = Arrow(
            q.get_center(), p.get_center(), buff=0.22, color=CORAL, stroke_width=5
        )
        direct_text = body("directly density-reachable", 22, CORAL).next_to(
            direct_arrow, DOWN, buff=0.18
        )
        self.play(FadeIn(q), FadeIn(p), FadeIn(q_label), FadeIn(p_label), run_time=0.8)
        self.play(Create(q_eps), GrowArrow(direct_arrow), run_time=1.0)
        self.play(Write(direct_text), FadeIn(definitions[0]), run_time=0.8)
        self.wait(5.0)
        self.play(
            FadeOut(q_eps),
            FadeOut(direct_arrow),
            FadeOut(direct_text),
            run_time=0.5,
        )

        # Stage 2: density-reachability. p becomes core and reaches r.
        r = Dot(LEFT * 1.4 + UP * 1.15, radius=0.11, color=ORANGE)
        r_label = body("r", 28, ORANGE).next_to(r, UP, buff=0.18)
        p_eps = Circle(radius=1.45, color=TEAL, stroke_width=3, stroke_opacity=0.7).move_to(p)
        q_to_p = Arrow(q.get_center(), p.get_center(), buff=0.22, color=ORANGE, stroke_width=5)
        p_to_r = Arrow(p.get_center(), r.get_center(), buff=0.22, color=ORANGE, stroke_width=5)
        chain_text = body("density-reachable: follow a chain", 22, ORANGE).next_to(
            VGroup(q_to_p, p_to_r), DOWN, buff=0.18
        )
        self.play(p.animate.set_color(TEAL), FadeIn(r), FadeIn(r_label), run_time=0.8)
        self.play(Create(p_eps), GrowArrow(q_to_p), GrowArrow(p_to_r), run_time=1.2)
        self.play(Write(chain_text), FadeIn(definitions[1]), run_time=0.8)
        self.wait(5.0)
        self.play(
            FadeOut(p_eps),
            FadeOut(q_to_p),
            FadeOut(p_to_r),
            FadeOut(chain_text),
            FadeOut(q),
            FadeOut(q_label),
            FadeOut(p),
            FadeOut(p_label),
            FadeOut(r),
            FadeOut(r_label),
            run_time=0.6,
        )

        # Stage 3: connectivity. o reaches border p and border s.
        o = Dot(LEFT * 2.8 + DOWN * 0.65, radius=0.13, color=TEAL)
        p2 = Dot(LEFT * 4.0 + DOWN * 0.65, radius=0.11, color=ORANGE)
        s = Dot(LEFT * 1.6 + DOWN * 0.65, radius=0.11, color=ORANGE)
        o_label = body("o", 28, TEAL).next_to(o, DOWN, buff=0.18)
        p2_label = body("p", 28, ORANGE).next_to(p2, DOWN, buff=0.18)
        s_label = body("s", 28, ORANGE).next_to(s, DOWN, buff=0.18)
        o_eps = Circle(radius=1.45, color=BLUE, stroke_width=3, stroke_opacity=0.7).move_to(o)
        o_to_p = Arrow(o.get_center(), p2.get_center(), buff=0.22, color=BLUE, stroke_width=5)
        o_to_s = Arrow(o.get_center(), s.get_center(), buff=0.22, color=BLUE, stroke_width=5)
        connect_text = body("density-connected via a common core o", 22, BLUE).next_to(
            o, UP, buff=0.30
        )
        self.play(
            FadeIn(o),
            FadeIn(p2),
            FadeIn(s),
            FadeIn(o_label),
            FadeIn(p2_label),
            FadeIn(s_label),
            run_time=0.8,
        )
        self.play(Create(o_eps), GrowArrow(o_to_p), GrowArrow(o_to_s), run_time=1.2)
        self.play(Write(connect_text), FadeIn(definitions[2]), run_time=0.8)
        self.wait(6.0)

        citation = source("Ester et al., KDD-96, Definitions 3–7, Lemmas 1–2")
        self.play(FadeIn(citation), run_time=0.5)
        self.wait(3.0)
        self.finish("03", 90.0)
