"""Scene 02: Epsilon-Neighborhood, Core, Border, and Noise (3Blue1Brown style).

Owner: M5 (Manim video).
"""

from __future__ import annotations

import numpy as np
from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Arrow,
    Circle,
    Create,
    DashedLine,
    Dot,
    FadeIn,
    FadeOut,
    Indicate,
    LaggedStart,
    Line,
    MathTex,
    ReplacementTransform,
    ValueTracker,
    VGroup,
    Write,
    always_redraw,
    smooth,
)
from theme import (
    BLUE,
    CORAL,
    GOLD,
    GREY,
    LIGHT_GREY,
    WHITE,
    YELLOW,
    BeatScene,
    body,
    chapter_badge,
    citation_tag,
    glass_card,
    glow_dot,
    subtle_plane,
)


class DefinitionsScene(BeatScene):
    """Build intuition for N_eps(p) and Core / Border / Noise with live geometry."""

    SCENE_ID = "02"

    def construct(self) -> None:
        plane = subtle_plane(opacity=0.25)
        badge = chapter_badge("02", "Local Definitions", accent=BLUE)
        cite = citation_tag("Ester et al., KDD-96, Defs. 1–2 & 6")

        # Curated 2D constellation on the left-center canvas (x in [-5.4, 0.4], y in [-2.1, 2.2])
        # Designed so eps = 1.25, MinPts = 4 cleanly separates Core, Border, and Noise.
        pts = np.array(
            [
                [-3.20, 0.20, 0.0],  # 0: Focal CORE point p (6 pts within 1.25)
                [-3.95, 0.70, 0.0],  # 1: Core
                [-3.85, -0.45, 0.0],  # 2: Core
                [-2.55, 0.85, 0.0],  # 3: Core
                [-2.40, -0.35, 0.0],  # 4: Core
                [-3.15, -0.80, 0.0],  # 5: Core
                [-4.65, 0.15, 0.0],  # 6: Core/Border
                [-4.45, 1.35, 0.0],  # 7: Border
                [-2.90, 1.65, 0.0],  # 8: Border
                [-1.45, 0.25, 0.0],  # 9: Focal BORDER point (inside eps of #3 & #4; count = 3)
                [-1.55, -0.95, 0.0],  # 10: Border
                [-4.10, -1.45, 0.0],  # 11: Border
                [-0.10, 1.55, 0.0],  # 12: Focal NOISE point (isolated; count = 1)
                [-0.25, -1.70, 0.0],  # 13: Noise
                [-5.25, -1.35, 0.0],  # 14: Noise
            ],
            dtype=float,
        )
        eps = 1.25
        min_pts = 4

        dists = np.linalg.norm(pts[:, None, :2] - pts[None, :, :2], axis=2)
        in_eps = dists <= eps
        counts = in_eps.sum(axis=1)
        is_core = counts >= min_pts
        is_border = (~is_core) & (in_eps & is_core[None, :]).any(axis=1)

        core_idx = 0
        border_idx = 9
        noise_idx = 12

        dots = VGroup(
            *[
                Dot(p, radius=0.085, color=WHITE, fill_opacity=0.88, stroke_width=0).set_z_index(4)
                for p in pts
            ]
        )

        # Right-hand panel anchor
        panel_x = 3.55

        # Parameter cards
        eps_tex = MathTex(r"\varepsilon", font_size=44, color=YELLOW)
        eps_desc = body("radius", font_size=20, color=LIGHT_GREY)
        eps_grp = VGroup(eps_tex, eps_desc).arrange(DOWN, buff=0.08)
        eps_box = glass_card(eps_grp, buff=0.22, stroke_color=YELLOW)
        eps_card = VGroup(eps_box, eps_grp)

        mp_tex = MathTex(r"\mathrm{MinPts} = 4", font_size=36, color=BLUE)
        mp_desc = body("density threshold", font_size=20, color=LIGHT_GREY)
        mp_grp = VGroup(mp_tex, mp_desc).arrange(DOWN, buff=0.08)
        mp_box = glass_card(mp_grp, buff=0.22, stroke_color=BLUE)
        mp_card = VGroup(mp_box, mp_grp)

        param_row = VGroup(eps_card, mp_card).arrange(RIGHT, buff=0.28)
        param_row.move_to(np.array([panel_x, 1.85, 0.0]))

        # Beat 1: Parameters
        with self.beat("s02_01_params") as b:
            self.play(FadeIn(plane, badge, cite), run_time=0.7)
            self.play(
                LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.03),
                run_time=b.frac(0.40),
            )
            self.play(
                FadeIn(eps_card, shift=UP * 0.15),
                FadeIn(mp_card, shift=UP * 0.15),
                run_time=b.frac(0.38),
            )

        # Beat 2: Grow epsilon-neighborhood around focal point p
        r_tracker = ValueTracker(0.01)
        center_pos = pts[core_idx]
        eps_circle = always_redraw(
            lambda: Circle(
                radius=max(0.01, r_tracker.get_value()),
                color=YELLOW,
                stroke_width=2.8,
                fill_color=YELLOW,
                fill_opacity=0.09,
            ).move_to(center_pos)
        )
        p_halo = glow_dot(center_pos, color=YELLOW, radius=0.10, glow_factor=2.4).set_z_index(6)
        p_lbl = (
            MathTex("p", font_size=32, color=YELLOW)
            .next_to(center_pos, UP + RIGHT, buff=0.10)
            .set_z_index(7)
        )

        neps_formula = MathTex(
            r"N_{\varepsilon}(p)",
            r"=",
            r"\{ q \in D \mid \mathrm{dist}(p, q) \le \varepsilon \}",
            font_size=28,
        )
        neps_formula[0].set_color(YELLOW)
        neps_formula.move_to(np.array([panel_x, 0.35, 0.0]))
        neps_card = glass_card(neps_formula, buff=0.20, stroke_color=YELLOW)
        neps_group = VGroup(neps_card, neps_formula)

        rad_arrow = Arrow(
            center_pos,
            center_pos + RIGHT * eps,
            buff=0.0,
            stroke_width=2.6,
            max_tip_length_to_length_ratio=0.16,
            color=YELLOW,
        ).set_z_index(6)
        rad_lbl = MathTex(r"\varepsilon", font_size=28, color=YELLOW).next_to(
            rad_arrow, UP, buff=0.08
        )

        with self.beat("s02_02_neighborhood") as b:
            self.add(eps_circle)
            self.play(FadeIn(p_halo, scale=1.5), Write(p_lbl), run_time=0.6)
            self.play(r_tracker.animate.set_value(eps), run_time=b.frac(0.45), rate_func=smooth)
            self.play(
                Create(rad_arrow),
                Write(rad_lbl),
                FadeIn(neps_group, shift=UP * 0.12),
                run_time=b.frac(0.35),
            )

        # Beat 3: Self-inclusion (dist(p, p) = 0 <= eps)
        self_note = MathTex(
            r"\mathrm{dist}(p, p) = 0 \le \varepsilon \;\Rightarrow\; p \in N_\varepsilon(p)",
            font_size=24,
            color=LIGHT_GREY,
        )
        self_note.move_to(np.array([panel_x, -0.55, 0.0]))

        with self.beat("s02_03_self_include") as b:
            self.play(Indicate(p_halo, color=YELLOW, scale_factor=1.5), run_time=b.frac(0.4))
            self.play(Write(self_note), run_time=b.frac(0.45))

        # Beat 4: Count neighbors -> Core point!
        core_neighbors = [int(i) for i in np.where(in_eps[core_idx])[0] if i != core_idx]
        tethers = VGroup(
            *[
                Line(
                    center_pos, pts[i], color=BLUE, stroke_width=2.0, stroke_opacity=0.65
                ).set_z_index(2)
                for i in core_neighbors
            ]
        )

        status_core = VGroup(
            body("Core Point", font_size=30, color=BLUE, weight="BOLD"),
            MathTex(
                rf"|N_\varepsilon(p)| = {int(counts[core_idx])} \ge \mathrm{{MinPts}}",
                font_size=30,
                color=BLUE,
            ),
        ).arrange(DOWN, buff=0.14)
        status_core.move_to(np.array([panel_x, -1.60, 0.0]))
        status_core_box = glass_card(status_core, buff=0.22, stroke_color=BLUE)
        status_card = VGroup(status_core_box, status_core)

        # Replace dynamic circle with a movable static circle for smooth gliding later
        static_circle = Circle(
            radius=eps, color=YELLOW, stroke_width=2.8, fill_color=YELLOW, fill_opacity=0.09
        ).move_to(center_pos)
        self.remove(eps_circle)
        self.add(static_circle)

        with self.beat("s02_04_core") as b:
            self.play(FadeOut(rad_arrow, rad_lbl, self_note), run_time=0.45)
            self.play(
                LaggedStart(*[Create(t) for t in tethers], lag_ratio=0.14),
                *[dots[i].animate.set_color(BLUE) for i in core_neighbors],
                run_time=b.frac(0.40),
            )
            self.play(
                static_circle.animate.set_stroke(BLUE).set_fill(BLUE, opacity=0.12),
                p_halo.animate.set_color(BLUE),
                dots[core_idx].animate.set_color(BLUE),
                FadeIn(status_card, shift=UP * 0.14),
                run_time=b.frac(0.42),
            )

        # Beat 5: Glide epsilon-circle to Border point
        border_pos = pts[border_idx]
        border_core_neighbors = [int(i) for i in np.where(in_eps[border_idx])[0] if is_core[i]]
        border_links = VGroup(
            *[
                DashedLine(border_pos, pts[i], color=BLUE, stroke_width=2.6, dash_length=0.10)
                for i in border_core_neighbors
            ]
        ).set_z_index(3)

        status_border = VGroup(
            body("Border Point", font_size=30, color=GOLD, weight="BOLD"),
            MathTex(
                rf"|N_\varepsilon(p)| = {int(counts[border_idx])} < \mathrm{{MinPts}}",
                font_size=28,
                color=GOLD,
            ),
            body("reachable from a core point", font_size=19, color=BLUE),
        ).arrange(DOWN, buff=0.10)
        status_border.move_to(np.array([panel_x, -1.65, 0.0]))
        status_border_box = glass_card(status_border, buff=0.22, stroke_color=GOLD)
        border_card = VGroup(status_border_box, status_border)

        with self.beat("s02_05_border") as b:
            self.play(FadeOut(tethers), run_time=0.35)
            self.play(
                static_circle.animate.move_to(border_pos)
                .set_stroke(GOLD)
                .set_fill(GOLD, opacity=0.11),
                p_halo.animate.move_to(border_pos).set_color(GOLD),
                p_lbl.animate.next_to(border_pos, UP + RIGHT, buff=0.10).set_color(GOLD),
                ReplacementTransform(status_card, border_card),
                run_time=b.frac(0.42),
                rate_func=smooth,
            )
            self.play(
                dots[border_idx].animate.set_color(GOLD),
                Create(border_links),
                *[Indicate(dots[i], color=BLUE, scale_factor=1.6) for i in border_core_neighbors],
                run_time=b.frac(0.38),
            )

        # Beat 6: Glide epsilon-circle to Noise point
        noise_pos = pts[noise_idx]
        status_noise = VGroup(
            body("Noise Point", font_size=30, color=CORAL, weight="BOLD"),
            MathTex(
                rf"|N_\varepsilon(p)| = {int(counts[noise_idx])} < \mathrm{{MinPts}}",
                font_size=28,
                color=CORAL,
            ),
            body("no core neighbor within ε", font_size=19, color=GREY),
        ).arrange(DOWN, buff=0.10)
        status_noise.move_to(np.array([panel_x, -1.65, 0.0]))
        status_noise_box = glass_card(status_noise, buff=0.22, stroke_color=CORAL)
        noise_card = VGroup(status_noise_box, status_noise)

        with self.beat("s02_06_noise") as b:
            self.play(FadeOut(border_links), run_time=0.35)
            self.play(
                static_circle.animate.move_to(noise_pos)
                .set_stroke(CORAL)
                .set_fill(CORAL, opacity=0.08),
                p_halo.animate.move_to(noise_pos).set_color(CORAL),
                p_lbl.animate.next_to(noise_pos, UP + RIGHT, buff=0.10).set_color(CORAL),
                ReplacementTransform(border_card, noise_card),
                run_time=b.frac(0.45),
                rate_func=smooth,
            )
            self.play(
                dots[noise_idx].animate.set_color(GREY).set_opacity(0.6),
                static_circle.animate.set_stroke(GREY, opacity=0.45).set_fill(opacity=0.02),
                run_time=b.frac(0.35),
            )

        # Beat 7: Illuminate the entire constellation in Core / Border / Noise
        def role_color(idx: int) -> str:
            if is_core[idx]:
                return BLUE
            if is_border[idx]:
                return GOLD
            return GREY

        legend_rows = VGroup(
            VGroup(Dot(radius=0.09, color=BLUE), body("Core  (|Nε| ≥ MinPts)", 22, BLUE)).arrange(
                RIGHT, buff=0.16
            ),
            VGroup(Dot(radius=0.09, color=GOLD), body("Border  (near core)", 22, GOLD)).arrange(
                RIGHT, buff=0.16
            ),
            VGroup(Dot(radius=0.09, color=GREY), body("Noise  (isolated)", 22, GREY)).arrange(
                RIGHT, buff=0.16
            ),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.22)
        legend_rows.move_to(np.array([panel_x, -1.55, 0.0]))
        legend_box = glass_card(legend_rows, buff=0.24, stroke_color=BLUE)
        legend_card = VGroup(legend_box, legend_rows)

        with self.beat("s02_07_summary") as b:
            self.play(
                FadeOut(static_circle, p_halo, p_lbl),
                ReplacementTransform(noise_card, legend_card),
                LaggedStart(
                    *[
                        dots[i]
                        .animate.set_color(role_color(i))
                        .set_opacity(0.55 if role_color(i) == GREY else 1.0)
                        for i in range(len(dots))
                    ],
                    lag_ratio=0.04,
                ),
                run_time=b.frac(0.65),
            )

        self.finish_scene()
