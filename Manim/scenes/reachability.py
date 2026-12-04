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
    BackgroundRectangle,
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
    BACKGROUND,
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

    def _caption(self, caption, circle) -> VGroup:
        caption.next_to(circle, DOWN, buff=0.35)
        background = BackgroundRectangle(
            caption, color=BACKGROUND, fill_opacity=0.92, buff=0.12
        )
        background.set_z_index(3)
        caption.set_z_index(4)
        return VGroup(background, caption)

    def construct(self) -> None:
        heading = title("From local neighborhoods to a cluster", 40)
        self.play(Write(heading), run_time=1.0)

        definitions = VGroup(
            body("direct: p ∈ Nε(q) and q is core", 25, CORAL),
            body("reachable: transitive chain of direct steps", 25, ORANGE),
            body("connected: both reachable from one core", 25, BLUE),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.36)
        definitions.move_to(RIGHT * 3.55 + DOWN * 0.10)

        radius = 1.8
        center = LEFT * 3.1 + UP * 0.55
        q = Dot(center + LEFT * 0.55 * radius, radius=0.14, color=TEAL)
        p = Dot(center, radius=0.12, color=ORANGE)
        r = Dot(center + RIGHT * 0.55 * radius, radius=0.12, color=ORANGE)
        q_label = body("q", 30, TEAL).next_to(q, UP, buff=0.16)
        p_label = body("p", 30, ORANGE).next_to(p, UP, buff=0.16)
        r_label = body("r", 30, ORANGE).next_to(r, UP, buff=0.16)

        # Stage 1: direct reachability. q is core; p lies well inside Nε(q).
        q_eps = Circle(radius=radius, color=TEAL, stroke_width=3, stroke_opacity=0.8).move_to(q)
        direct_arrow = Arrow(
            q.get_center(), p.get_center(), buff=0.22, color=CORAL, stroke_width=5
        )
        direct_caption = self._caption(body("directly density-reachable", 23, CORAL), q_eps)

        self.play(FadeIn(q), FadeIn(p), FadeIn(q_label), FadeIn(p_label), run_time=0.8)
        self.play(Create(q_eps), GrowArrow(direct_arrow), run_time=1.0)
        self.play(FadeIn(direct_caption), FadeIn(definitions[0]), run_time=0.8)
        self.wait(6.0)
        self.play(FadeOut(q_eps), FadeOut(direct_arrow), FadeOut(direct_caption), run_time=0.6)

        # Stage 2: density-reachability. Each step has its own epsilon circle.
        p_eps = Circle(radius=radius, color=TEAL, stroke_width=3, stroke_opacity=0.8).move_to(p)
        q_to_p = Arrow(q.get_center(), p.get_center(), buff=0.22, color=ORANGE, stroke_width=5)
        p_to_r = Arrow(p.get_center(), r.get_center(), buff=0.22, color=ORANGE, stroke_width=5)
        chain_caption = self._caption(
            body("density-reachable: follow a chain", 23, ORANGE), p_eps
        )
        self.play(p.animate.set_color(TEAL), FadeIn(r), FadeIn(r_label), run_time=0.8)
        self.play(Create(p_eps), GrowArrow(q_to_p), GrowArrow(p_to_r), run_time=1.2)
        self.play(FadeIn(chain_caption), FadeIn(definitions[1]), run_time=0.8)
        self.wait(6.0)
        self.play(
            FadeOut(p_eps),
            FadeOut(q_to_p),
            FadeOut(p_to_r),
            FadeOut(chain_caption),
            FadeOut(q),
            FadeOut(q_label),
            FadeOut(p),
            FadeOut(p_label),
            FadeOut(r),
            FadeOut(r_label),
            run_time=0.7,
        )

        # Stage 3: connectivity. p and s are both inside Nε(o).
        connect_center = LEFT * 3.1 + UP * 0.10
        o = Dot(connect_center, radius=0.14, color=TEAL)
        p2 = Dot(connect_center + LEFT * 0.50 * radius, radius=0.12, color=ORANGE)
        s = Dot(connect_center + RIGHT * 0.50 * radius, radius=0.12, color=ORANGE)
        o_label = body("o", 30, TEAL).next_to(o, UP, buff=0.16)
        p2_label = body("p", 30, ORANGE).next_to(p2, UP, buff=0.16)
        s_label = body("s", 30, ORANGE).next_to(s, UP, buff=0.16)
        o_eps = Circle(radius=radius, color=BLUE, stroke_width=3, stroke_opacity=0.8).move_to(o)
        o_to_p = Arrow(o.get_center(), p2.get_center(), buff=0.22, color=BLUE, stroke_width=5)
        o_to_s = Arrow(o.get_center(), s.get_center(), buff=0.22, color=BLUE, stroke_width=5)
        connect_caption = self._caption(
            body("density-connected via common core o", 23, BLUE), o_eps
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
        self.play(FadeIn(connect_caption), FadeIn(definitions[2]), run_time=0.8)
        self.wait(7.0)

        citation = source("Ester et al., KDD-96, Definitions 3–7, Lemmas 1–2")
        self.play(FadeIn(citation), run_time=0.5)
        self.wait(2.0)
        self.finish("03", 90.0)
