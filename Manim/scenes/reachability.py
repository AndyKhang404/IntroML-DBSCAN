"""Scene 03: Density-Reachability, Connectivity, and Lemmas 1–2 (3Blue1Brown style).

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
    Cross,
    CurvedArrow,
    DashedVMobject,
    Dot,
    FadeIn,
    FadeOut,
    Indicate,
    LaggedStart,
    MathTex,
    VGroup,
    smooth,
)
from theme import (
    BLUE,
    CORAL,
    GOLD,
    GREEN,
    GREY,
    TEAL,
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


class ReachabilityScene(BeatScene):
    """Animate direct reachability, asymmetry, chains, connectivity, and Lemmas 1–2."""

    SCENE_ID = "03"

    def construct(self) -> None:
        plane = subtle_plane(opacity=0.25)
        badge = chapter_badge("03", "Reachability & Connectivity", accent=TEAL)
        cite = citation_tag("Ester et al., KDD-96, Defs. 2–6 & Lemmas 1–2")

        # --- PART 1: Direct Density-Reachability & Asymmetry ---
        q_pos = np.array([-3.3, 0.2, 0.0])
        p_pos = np.array([-1.75, 0.55, 0.0])
        eps_r = 1.75

        q_helpers = [
            np.array([-4.35, 0.95, 0.0]),
            np.array([-4.45, -0.50, 0.0]),
            np.array([-3.10, -0.95, 0.0]),
        ]
        q_circle = Circle(
            radius=eps_r, color=BLUE, stroke_width=2.6, fill_color=BLUE, fill_opacity=0.09
        ).move_to(q_pos)
        q_dot = glow_dot(q_pos, color=BLUE, radius=0.11).set_z_index(6)
        p_dot = glow_dot(p_pos, color=GOLD, radius=0.11).set_z_index(6)
        helper_dots = VGroup(
            *[
                Dot(pt, radius=0.075, color=BLUE, fill_opacity=0.85).set_z_index(5)
                for pt in q_helpers
            ]
        )

        q_lbl = MathTex("q", font_size=34, color=BLUE).next_to(q_pos, DOWN + LEFT, buff=0.14)
        p_lbl = MathTex("p", font_size=34, color=GOLD).next_to(p_pos, UP + RIGHT, buff=0.14)

        dir_arrow = Arrow(
            q_pos,
            p_pos,
            buff=0.20,
            color=YELLOW,
            stroke_width=3.6,
            max_tip_length_to_length_ratio=0.18,
        ).set_z_index(7)

        panel_x = 3.25
        card1_title = body("Directly Density-Reachable", font_size=26, color=YELLOW, weight="BOLD")
        cond1 = MathTex(r"1.\;\; p \in N_\varepsilon(q)", font_size=28, color=WHITE)
        cond2 = MathTex(r"2.\;\; |N_\varepsilon(q)| \ge \mathrm{MinPts}", font_size=28, color=BLUE)
        card1_content = VGroup(card1_title, cond1, cond2).arrange(
            DOWN, aligned_edge=LEFT, buff=0.20
        )
        card1_content.move_to(np.array([panel_x, 0.70, 0.0]))
        card1_box = glass_card(card1_content, buff=0.26, stroke_color=YELLOW)
        card1 = VGroup(card1_box, card1_content)

        # Beat 1: Direct density-reachability
        with self.beat("s03_01_direct") as b:
            self.play(FadeIn(plane, badge, cite), run_time=0.6)
            self.play(
                FadeIn(q_dot, p_dot, helper_dots, q_lbl, p_lbl),
                Create(q_circle),
                run_time=b.frac(0.35),
            )
            self.play(
                Create(dir_arrow),
                FadeIn(card1, shift=UP * 0.14),
                run_time=b.frac(0.45),
            )

        # Beat 2: Asymmetry — border point p cannot reach back to core point q
        p_circle = DashedVMobject(
            Circle(
                radius=eps_r, color=GOLD, stroke_width=2.4, fill_color=GOLD, fill_opacity=0.05
            ).move_to(p_pos),
            num_dashes=36,
        )
        rev_arrow = CurvedArrow(
            p_pos + DOWN * 0.18,
            q_pos + DOWN * 0.18,
            angle=-0.45,
            color=CORAL,
            stroke_width=3.0,
        ).set_z_index(7)
        cross_x = (
            Cross(scale_factor=0.22, color=CORAL, stroke_width=4.5)
            .move_to(rev_arrow.point_from_proportion(0.5))
            .set_z_index(8)
        )

        asym_content = VGroup(
            body("Not Symmetric", font_size=26, color=CORAL, weight="BOLD"),
            MathTex(
                r"|N_\varepsilon(p)| = 2 < 4 \;\Rightarrow\; p \not\to q", font_size=26, color=CORAL
            ),
        ).arrange(DOWN, buff=0.14)
        asym_content.move_to(np.array([panel_x, -1.25, 0.0]))
        asym_box = glass_card(asym_content, buff=0.22, stroke_color=CORAL)
        asym_card = VGroup(asym_box, asym_content)

        with self.beat("s03_02_asymmetry") as b:
            self.play(Create(p_circle), run_time=b.frac(0.28))
            self.play(Create(rev_arrow), run_time=b.frac(0.25))
            self.play(
                Create(cross_x),
                FadeIn(asym_card, shift=UP * 0.12),
                run_time=b.frac(0.32),
            )

        part1_all = VGroup(
            q_circle,
            q_dot,
            p_dot,
            helper_dots,
            q_lbl,
            p_lbl,
            dir_arrow,
            p_circle,
            rev_arrow,
            cross_x,
            card1,
            asym_card,
        )

        # --- PART 2: Density-Reachability Chain ---
        chain_pts = [
            np.array([-4.6, -0.7, 0.0]),
            np.array([-2.6, 0.35, 0.0]),
            np.array([-0.4, 0.85, 0.0]),
            np.array([1.8, 0.25, 0.0]),
            np.array([3.9, -0.55, 0.0]),
        ]
        chain_r = 2.35
        chain_dots = VGroup()
        chain_lbls = VGroup()
        for i, pt in enumerate(chain_pts):
            is_last = i == len(chain_pts) - 1
            col = GOLD if is_last else BLUE
            chain_dots.add(glow_dot(pt, color=col, radius=0.11).set_z_index(6))
            lbl = MathTex(f"p_{i + 1}", font_size=30, color=col).next_to(pt, DOWN, buff=0.22)
            chain_lbls.add(lbl)

        chain_circles = VGroup(
            *[
                Circle(
                    radius=chain_r,
                    color=BLUE,
                    stroke_width=1.8,
                    stroke_opacity=0.55,
                    fill_color=BLUE,
                    fill_opacity=0.05,
                ).move_to(pt)
                for pt in chain_pts[:-1]
            ]
        )
        chain_arrows = VGroup(
            *[
                Arrow(
                    chain_pts[i],
                    chain_pts[i + 1],
                    buff=0.22,
                    color=TEAL,
                    stroke_width=3.6,
                    max_tip_length_to_length_ratio=0.15,
                ).set_z_index(7)
                for i in range(len(chain_pts) - 1)
            ]
        )

        chain_header_tex = MathTex(
            r"\text{Density-Reachable:}\quad p_1 \to p_2 \to p_3 \to p_4 \to p_5",
            font_size=30,
            color=WHITE,
        )
        chain_header_tex.to_edge(UP, buff=0.95)
        chain_header_box = glass_card(chain_header_tex, buff=0.18, stroke_color=TEAL)
        chain_header = VGroup(chain_header_box, chain_header_tex)

        # Beat 3: Chain of stepping stones
        with self.beat("s03_03_chain") as b:
            self.play(FadeOut(part1_all), run_time=0.55)
            self.play(
                FadeIn(chain_header, shift=DOWN * 0.12),
                FadeIn(chain_dots[0], chain_lbls[0]),
                run_time=0.6,
            )
            step_t = b.frac(0.68) / 4.0
            for i in range(4):
                self.play(
                    Create(chain_circles[i]),
                    Create(chain_arrows[i]),
                    FadeIn(chain_dots[i + 1], scale=1.3),
                    FadeIn(chain_lbls[i + 1]),
                    run_time=step_t,
                )

        part2_all = VGroup(chain_dots, chain_lbls, chain_circles, chain_arrows, chain_header)

        # --- PART 3: Density-Connectivity (Symmetric via common core o) ---
        o_pos = np.array([0.0, 1.35, 0.0])
        l1_pos = np.array([-1.95, 0.55, 0.0])
        p_end = np.array([-3.85, -0.55, 0.0])
        r1_pos = np.array([1.95, 0.55, 0.0])
        q_end = np.array([3.85, -0.55, 0.0])

        o_dot = glow_dot(o_pos, color=YELLOW, radius=0.12).set_z_index(6)
        l1_dot = glow_dot(l1_pos, color=BLUE, radius=0.10).set_z_index(6)
        r1_dot = glow_dot(r1_pos, color=BLUE, radius=0.10).set_z_index(6)
        p_bdot = glow_dot(p_end, color=GOLD, radius=0.12).set_z_index(6)
        q_bdot = glow_dot(q_end, color=GOLD, radius=0.12).set_z_index(6)

        o_lbl = MathTex("o", font_size=34, color=YELLOW).next_to(o_pos, UP, buff=0.20)
        pb_lbl = MathTex("p", font_size=34, color=GOLD).next_to(p_end, DOWN, buff=0.22)
        qb_lbl = MathTex("q", font_size=34, color=GOLD).next_to(q_end, DOWN, buff=0.22)

        left_arrows = VGroup(
            Arrow(o_pos, l1_pos, buff=0.20, color=TEAL, stroke_width=3.4),
            Arrow(l1_pos, p_end, buff=0.20, color=TEAL, stroke_width=3.4),
        )
        right_arrows = VGroup(
            Arrow(o_pos, r1_pos, buff=0.20, color=TEAL, stroke_width=3.4),
            Arrow(r1_pos, q_end, buff=0.20, color=TEAL, stroke_width=3.4),
        )

        sym_tex = VGroup(
            body("Density-Connected", font_size=26, color=GREEN, weight="BOLD"),
            MathTex(
                r"\exists\, o:\; o \rightsquigarrow p \;\;\text{and}\;\; o \rightsquigarrow q",
                font_size=28,
                color=WHITE,
            ),
            body("Symmetric!", font_size=20, color=GREEN),
        ).arrange(DOWN, buff=0.10)
        sym_tex.move_to(np.array([0.0, -1.65, 0.0]))
        sym_box = glass_card(sym_tex, buff=0.20, stroke_color=GREEN)
        sym_card = VGroup(sym_box, sym_tex)

        # Beat 4: Density-connectivity
        with self.beat("s03_04_connected") as b:
            self.play(FadeOut(part2_all), run_time=0.55)
            self.play(
                FadeIn(p_bdot, q_bdot, pb_lbl, qb_lbl),
                run_time=b.frac(0.22),
            )
            self.play(
                FadeIn(o_dot, o_lbl, scale=1.4),
                FadeIn(l1_dot, r1_dot),
                run_time=b.frac(0.22),
            )
            self.play(
                Create(left_arrows[0]),
                Create(right_arrows[0]),
                run_time=b.frac(0.18),
            )
            self.play(
                Create(left_arrows[1]),
                Create(right_arrows[1]),
                FadeIn(sym_card, shift=UP * 0.14),
                run_time=b.frac(0.26),
            )

        part3_all = VGroup(
            o_dot,
            l1_dot,
            r1_dot,
            p_bdot,
            q_bdot,
            o_lbl,
            pb_lbl,
            qb_lbl,
            left_arrows,
            right_arrows,
            sym_card,
        )

        # --- PART 4: Cluster Definition + Lemmas 1 & 2 ---
        rng = np.random.default_rng(7)
        t_vals = np.linspace(-2.2, 2.2, 16)
        cluster_pts = np.array(
            [
                [x - 2.3, 0.65 * np.sin(x * 1.15) + 0.15 + rng.uniform(-0.22, 0.22), 0.0]
                for x in t_vals
            ]
        )
        noise_pts = np.array([[-4.9, 1.85, 0.0], [-0.2, -1.65, 0.0], [-2.5, -1.75, 0.0]])

        c_dots = VGroup(
            *[
                Dot(p, radius=0.095, color=BLUE, fill_opacity=0.92).set_z_index(5)
                for p in cluster_pts
            ]
        )
        n_dots = VGroup(
            *[Dot(p, radius=0.085, color=GREY, fill_opacity=0.55).set_z_index(4) for p in noise_pts]
        )

        def_title = body("Cluster C  (Def. 5)", font_size=26, color=BLUE, weight="BOLD")
        def_max = body("1. Maximality: closed under reachability", font_size=20, color=WHITE)
        def_con = body("2. Connectivity: all pairs density-connected", font_size=20, color=WHITE)
        def_noise = body("Noise: points outside every cluster", font_size=19, color=GREY)
        def_grp = VGroup(def_title, def_max, def_con, def_noise).arrange(
            DOWN, aligned_edge=LEFT, buff=0.16
        )
        def_grp.move_to(np.array([3.05, 0.85, 0.0]))
        def_box = glass_card(def_grp, buff=0.24, stroke_color=BLUE)
        def_card = VGroup(def_box, def_grp)

        # Beat 5: Cluster definition
        with self.beat("s03_05_cluster_def") as b:
            self.play(FadeOut(part3_all), run_time=0.55)
            self.play(
                LaggedStart(*[FadeIn(d, scale=0.6) for d in c_dots], lag_ratio=0.03),
                FadeIn(n_dots),
                run_time=b.frac(0.35),
            )
            self.play(FadeIn(def_card, shift=UP * 0.14), run_time=b.frac(0.45))

        # Beat 6: Lemmas 1 & 2 — starting from ANY core point recovers the exact same C
        lemma_tex = MathTex(
            r"C = \{ o \in D \mid o \text{ is density-reachable from } p \}",
            font_size=25,
            color=YELLOW,
        )
        lemma_sub = body("Same cluster from ANY core point p ∈ C", font_size=20, color=TEAL)
        lemma_grp = VGroup(lemma_tex, lemma_sub).arrange(DOWN, buff=0.14)
        lemma_grp.move_to(np.array([3.05, -1.20, 0.0]))
        lemma_box = glass_card(lemma_grp, buff=0.22, stroke_color=YELLOW)
        lemma_card = VGroup(lemma_box, lemma_grp)

        left_core = glow_dot(cluster_pts[2], color=YELLOW, radius=0.12).set_z_index(8)
        right_core = glow_dot(cluster_pts[-3], color=YELLOW, radius=0.12).set_z_index(8)

        with self.beat("s03_06_lemmas") as b:
            self.play(FadeIn(lemma_card, shift=UP * 0.12), run_time=0.6)
            # Wave 1 from left core -> BLUE
            self.play(
                *[d.animate.set_color(WHITE).set_opacity(0.4) for d in c_dots],
                FadeIn(left_core, scale=1.4),
                run_time=0.45,
            )
            order_l = np.argsort(np.linalg.norm(cluster_pts - cluster_pts[2], axis=1))
            self.play(
                LaggedStart(
                    *[c_dots[i].animate.set_color(BLUE).set_opacity(1.0) for i in order_l],
                    lag_ratio=0.04,
                ),
                run_time=b.frac(0.32),
            )
            # Wave 2 from right core -> TEAL (exact same cluster!)
            self.play(
                FadeOut(left_core),
                FadeIn(right_core, scale=1.4),
                run_time=0.4,
            )
            order_r = np.argsort(np.linalg.norm(cluster_pts - cluster_pts[-3], axis=1))
            self.play(
                LaggedStart(
                    *[c_dots[i].animate.set_color(TEAL).set_opacity(1.0) for i in order_r],
                    lag_ratio=0.04,
                ),
                run_time=b.frac(0.32),
            )
            self.play(Indicate(lemma_tex, color=YELLOW), run_time=0.6, rate_func=smooth)

        self.finish_scene()
