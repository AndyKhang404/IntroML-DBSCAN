"""Scene 05: Choosing Epsilon via the Sorted k-dist Graph (3Blue1Brown style).

Owner: M5 (Manim video).
"""

from __future__ import annotations

import numpy as np
from manim import (
    DOWN,
    LEFT,
    ORIGIN,
    RIGHT,
    UP,
    Circle,
    Create,
    DashedLine,
    Dot,
    FadeIn,
    FadeOut,
    LaggedStart,
    Line,
    MathTex,
    Polygon,
    VGroup,
    VMobject,
    Write,
    smooth,
)
from theme import (
    BLUE,
    CORAL,
    GOLD,
    GREY,
    LIGHT_GREY,
    TEAL,
    WHITE,
    YELLOW,
    BeatScene,
    body,
    chapter_badge,
    citation_tag,
    clean_axes,
    glass_card,
    glow_dot,
    knee_index,
    load_kdist,
    subtle_plane,
)


class KDistScene(BeatScene):
    """Build geometric intuition for k-dist, then animate the real DB2 sorted 4-dist curve."""

    SCENE_ID = "05"

    def construct(self) -> None:
        plane = subtle_plane(opacity=0.24)
        badge = chapter_badge("05", "Choosing Epsilon", accent=YELLOW)
        cite = citation_tag("Ester et al., KDD-96, §4.2")

        # Beat 1: Pose the central practical question
        q_tex = MathTex(r"\text{How do we choose }\; \varepsilon \; ?", font_size=50, color=WHITE)
        q_tex[0][-2].set_color(YELLOW)
        q_card = glass_card(q_tex, buff=0.34, stroke_color=YELLOW)
        q_group = VGroup(q_card, q_tex).move_to(ORIGIN + UP * 0.25)

        with self.beat("s05_01_question") as b:
            self.play(FadeIn(plane, badge, cite), run_time=0.6)
            self.play(FadeIn(q_card, scale=0.95), Write(q_tex), run_time=b.frac(0.65))

        # Beat 2: Geometric definition of 4-dist(p)
        p_center = np.array([-2.2, 0.15, 0.0])
        neighbors_rel = [
            np.array([0.48, 0.35, 0.0]),
            np.array([-0.55, 0.42, 0.0]),
            np.array([0.30, -0.78, 0.0]),
            np.array([-1.05, -0.58, 0.0]),  # 4th nearest neighbor!
            np.array([1.55, 0.72, 0.0]),
            np.array([-1.65, 0.85, 0.0]),
        ]
        n_pts = [p_center + d for d in neighbors_rel]
        dists_n = [float(np.linalg.norm(d)) for d in neighbors_rel]
        order = np.argsort(dists_n)
        k4_dist = dists_n[order[3]]

        p_glow = glow_dot(p_center, color=YELLOW, radius=0.11).set_z_index(6)
        p_lbl = MathTex("p", font_size=32, color=YELLOW).next_to(p_center, UP, buff=0.18)
        n_dots = VGroup(
            *[Dot(pt, radius=0.08, color=BLUE, fill_opacity=0.9).set_z_index(5) for pt in n_pts]
        )

        lines_123 = VGroup(
            *[
                DashedLine(
                    p_center, n_pts[order[i]], color=LIGHT_GREY, stroke_width=2.0, dash_length=0.08
                )
                for i in range(3)
            ]
        )
        line_4 = Line(p_center, n_pts[order[3]], color=YELLOW, stroke_width=3.6).set_z_index(4)
        k4_circle = Circle(
            radius=k4_dist, color=YELLOW, stroke_width=2.4, fill_color=YELLOW, fill_opacity=0.07
        ).move_to(p_center)
        k4_lbl = MathTex(r"4\text{-dist}(p)", font_size=30, color=YELLOW).next_to(
            line_4.get_center(), DOWN + RIGHT, buff=0.18
        )

        def_card_tex = VGroup(
            body("Sorted k-dist Heuristic", font_size=26, color=YELLOW, weight="BOLD"),
            MathTex(
                r"k\text{-dist}(p) = \text{distance to } k\text{-th nearest neighbor}",
                font_size=24,
                color=WHITE,
            ),
            MathTex(r"k = 4 \;\;\text{(2D spatial data)}", font_size=24, color=BLUE),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.16)
        def_card_tex.move_to(np.array([2.95, 0.25, 0.0]))
        def_card = VGroup(glass_card(def_card_tex, buff=0.24, stroke_color=YELLOW), def_card_tex)

        with self.beat("s05_02_kdist_def") as b:
            self.play(FadeOut(q_group), run_time=0.45)
            self.play(
                FadeIn(p_glow, p_lbl, n_dots),
                FadeIn(def_card, shift=LEFT * 0.15),
                run_time=b.frac(0.30),
            )
            self.play(
                LaggedStart(*[Create(ln) for ln in lines_123], lag_ratio=0.18),
                run_time=b.frac(0.28),
            )
            self.play(
                Create(line_4),
                Create(k4_circle),
                Write(k4_lbl),
                run_time=b.frac(0.32),
            )

        part2_all = VGroup(p_glow, p_lbl, n_dots, lines_123, line_4, k4_circle, k4_lbl, def_card)

        # Beat 3: Contrast dense point (tiny 4-dist) vs noise point (huge 4-dist)
        dense_c = np.array([-3.2, 0.25, 0.0])
        dense_ring = Circle(
            radius=0.55, color=BLUE, stroke_width=2.8, fill_color=BLUE, fill_opacity=0.14
        ).move_to(dense_c)
        dense_pts = VGroup(
            glow_dot(dense_c, color=BLUE, radius=0.09),
            *[
                Dot(
                    dense_c + np.array([0.38 * np.cos(a), 0.38 * np.sin(a), 0.0]),
                    radius=0.07,
                    color=BLUE,
                )
                for a in np.linspace(0.3, 5.4, 5)
            ],
        )
        dense_lbl = (
            VGroup(
                body("Dense Cluster Point", font_size=24, color=BLUE, weight="BOLD"),
                MathTex(r"\text{small } 4\text{-dist}", font_size=26, color=BLUE),
            )
            .arrange(DOWN, buff=0.10)
            .next_to(dense_ring, DOWN, buff=0.45)
        )

        noise_c = np.array([2.6, 0.25, 0.0])
        noise_ring = Circle(
            radius=1.75, color=CORAL, stroke_width=2.8, fill_color=CORAL, fill_opacity=0.08
        ).move_to(noise_c)
        noise_pts = VGroup(
            glow_dot(noise_c, color=CORAL, radius=0.09),
            *[
                Dot(
                    noise_c + np.array([1.75 * np.cos(a), 1.75 * np.sin(a), 0.0]),
                    radius=0.07,
                    color=GREY,
                )
                for a in (0.4, 1.9, 3.6, 5.2)
            ],
        )
        noise_lbl = (
            VGroup(
                body("Isolated Noise Point", font_size=24, color=CORAL, weight="BOLD"),
                MathTex(r"\text{large } 4\text{-dist}", font_size=26, color=CORAL),
            )
            .arrange(DOWN, buff=0.10)
            .next_to(noise_ring, DOWN, buff=0.25)
        )

        with self.beat("s05_03_contrast") as b:
            self.play(FadeOut(part2_all), run_time=0.45)
            self.play(
                FadeIn(dense_pts),
                Create(dense_ring),
                FadeIn(dense_lbl),
                run_time=b.frac(0.38),
            )
            self.play(
                FadeIn(noise_pts),
                Create(noise_ring),
                FadeIn(noise_lbl),
                run_time=b.frac(0.42),
            )

        part3_all = VGroup(dense_pts, dense_ring, dense_lbl, noise_pts, noise_ring, noise_lbl)

        # Beat 4: Real sorted 4-dist curve from kdist_db2.csv
        ranks, values = load_kdist("kdist_db2.csv")
        y_max = float(np.ceil(values.max() * 10.0) / 10.0) + 0.02
        axes = clean_axes(
            x_range=(0, int(ranks[-1]), 200),
            y_range=(0.0, y_max, 0.1),
            x_length=9.6,
            y_length=4.4,
            include_numbers=True,
        )
        axes.move_to(ORIGIN + DOWN * 0.10)

        x_lbl = body("Points sorted by descending 4-dist", font_size=20, color=LIGHT_GREY)
        x_lbl.next_to(axes.x_axis, DOWN, buff=0.36)
        y_lbl = MathTex(r"4\text{-dist}", font_size=26, color=BLUE).next_to(
            axes.y_axis, UP, buff=0.16
        )

        # Subsample cleanly for smooth Bezier curve rendering
        step = max(1, len(ranks) // 250)
        curve_pts = [
            axes.c2p(float(ranks[i]), float(values[i])) for i in range(0, len(ranks), step)
        ]
        curve_pts.append(axes.c2p(float(ranks[-1]), float(values[-1])))
        curve = VMobject(color=BLUE, stroke_width=3.6)
        curve.set_points_as_corners(curve_pts)

        with self.beat("s05_04_curve") as b:
            self.play(FadeOut(part3_all), run_time=0.5)
            self.play(Create(axes), FadeIn(x_lbl, y_lbl), run_time=b.frac(0.28))
            self.play(Create(curve), run_time=b.frac(0.55), rate_func=smooth)

        # Beat 5: Highlight the elbow / knee threshold eps ≈ 0.025
        k_idx, k_val = knee_index(values)
        knee_rank = float(ranks[k_idx])
        knee_pt = axes.c2p(knee_rank, k_val)

        h_line = DashedLine(
            axes.c2p(0, k_val), axes.c2p(float(ranks[-1]), k_val), color=YELLOW, stroke_width=2.4
        )
        v_line = DashedLine(axes.c2p(knee_rank, 0), knee_pt, color=YELLOW, stroke_width=2.2)
        knee_glow = glow_dot(knee_pt, color=YELLOW, radius=0.10).set_z_index(8)

        # Shade left (candidate noise) and right (cluster points)
        noise_shade = Polygon(
            axes.c2p(0, 0),
            axes.c2p(knee_rank, 0),
            axes.c2p(knee_rank, y_max),
            axes.c2p(0, y_max),
            fill_color=CORAL,
            fill_opacity=0.09,
            stroke_width=0,
        ).set_z_index(-1)
        cluster_shade = Polygon(
            axes.c2p(knee_rank, 0),
            axes.c2p(float(ranks[-1]), 0),
            axes.c2p(float(ranks[-1]), k_val),
            axes.c2p(knee_rank, k_val),
            fill_color=TEAL,
            fill_opacity=0.10,
            stroke_width=0,
        ).set_z_index(-1)

        eps_callout = MathTex(
            rf"\varepsilon \approx {k_val:.3f}",
            font_size=32,
            color=YELLOW,
        )
        eps_callout.next_to(knee_pt, UP + RIGHT, buff=0.35).shift(UP * 0.25)
        eps_callout_box = glass_card(eps_callout, buff=0.16, stroke_color=YELLOW)
        eps_badge = VGroup(eps_callout_box, eps_callout)

        noise_tag = body("← Candidate Noise", font_size=19, color=CORAL).move_to(
            axes.c2p(195, y_max * 0.72)
        )
        cluster_tag = body("Dense Cluster Points", font_size=20, color=TEAL).move_to(
            axes.c2p(float(ranks[-1]) * 0.58, y_max * 0.34)
        )

        with self.beat("s05_05_knee") as b:
            self.play(
                FadeIn(knee_glow, scale=1.5),
                Create(h_line),
                Create(v_line),
                run_time=b.frac(0.35),
            )
            self.play(
                FadeIn(noise_shade, cluster_shade, noise_tag, cluster_tag, eps_badge),
                run_time=b.frac(0.45),
            )

        # Beat 6: Convention subtlety + heuristic caveat
        note_content = VGroup(
            MathTex(
                r"4\text{-dist excludes } p,\;\; N_\varepsilon(p)\text{ includes } p",
                font_size=22,
                color=WHITE,
            ),
            MathTex(r"\Rightarrow\;\; |N_\varepsilon(p)| \ge 5", font_size=22, color=TEAL),
            body("Heuristic: varying densities can blur one elbow", font_size=18, color=GOLD),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        note_content.move_to(np.array([2.25, 1.45, 0.0]))
        note_box = glass_card(note_content, buff=0.20, stroke_color=GOLD)
        note_card = VGroup(note_box, note_content)

        with self.beat("s05_06_caveat") as b:
            self.play(FadeIn(note_card, shift=DOWN * 0.14), run_time=b.frac(0.45))

        self.finish_scene()
