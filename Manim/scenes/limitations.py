"""Scene 06: Reproduction Results, Limitations, Descendants & References (3B1B style).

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
    Dot,
    FadeIn,
    FadeOut,
    GrowFromEdge,
    LaggedStart,
    Line,
    MathTex,
    Rectangle,
    RoundedRectangle,
    VGroup,
    VMobject,
    Write,
    smooth,
)
from theme import (
    BLUE,
    BORDER_SUBTLE,
    CORAL,
    GOLD,
    GREY,
    LIGHT_GREY,
    PURPLE,
    SURFACE,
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
    load_points,
    point_cloud,
    subtle_plane,
)


class LimitationsScene(BeatScene):
    """Show reproduction ARI results, varying-density & high-D limits, and references."""

    SCENE_ID = "06"

    def construct(self) -> None:
        plane = subtle_plane(opacity=0.24)
        badge = chapter_badge("06", "Results & Limitations", accent=PURPLE)
        cite_repro = citation_tag("Ester et al., KDD-96 · Ng & Han, 2002")
        cite_density = citation_tag("Ester et al., KDD-96")
        cite_highdim = citation_tag("Beyer et al., ICDT'99")
        cite_desc = citation_tag("Ankerst et al., 1999 · Campello et al., 2013")

        # --- PART 1: Reproduction ARI Benchmarks (DB1, DB2, DB3) ---
        db_specs = [
            ("DB1", "db1.csv", 0.924, 0.860, -3.7),
            ("DB2", "db2.csv", 0.977, 0.281, 0.0),
            ("DB3", "db3.csv", 0.941, 0.000, 3.7),
        ]

        previews = VGroup()
        for name, csv_name, _, _, x_pos in db_specs:
            pts, lbls = load_points(csv_name)
            pts, lbls = pts[::3], lbls[::3]
            cloud = point_cloud(
                pts, lbls, scale=1.55, center=np.array([x_pos, 1.75, 0.0]), radius=0.024
            )
            frame = RoundedRectangle(
                corner_radius=0.14,
                width=2.3,
                height=1.95,
                fill_color=SURFACE,
                fill_opacity=0.65,
                stroke_color=BORDER_SUBTLE,
                stroke_width=1.4,
            ).move_to(np.array([x_pos, 1.75, 0.0]))
            tag = body(name, font_size=20, color=WHITE, weight="BOLD").next_to(frame, UP, buff=0.10)
            previews.add(VGroup(frame, cloud, tag))

        # Beat 1: Show DB1, DB2, DB3 benchmarks
        with self.beat("s06_01_repro") as b:
            self.play(FadeIn(plane, badge, cite_repro), run_time=0.6)
            self.play(
                LaggedStart(*[FadeIn(p, shift=DOWN * 0.15) for p in previews], lag_ratio=0.18),
                run_time=b.frac(0.70),
            )

        # Beat 2: Animated ARI grouped bar chart
        base_y = -2.35
        max_h = 2.05
        baseline = Line(
            LEFT * 5.2 + UP * base_y, RIGHT * 5.2 + UP * base_y, color=LIGHT_GREY, stroke_width=2.0
        )
        ari_lbl = (
            body("Adjusted Rand Index (ARI)  —  higher is better ↑", font_size=20, color=LIGHT_GREY)
            .next_to(baseline, LEFT, buff=0.0)
            .move_to(np.array([0.0, base_y - 0.36, 0.0]))
        )

        leg_db = VGroup(
            Rectangle(width=0.22, height=0.22, fill_color=BLUE, fill_opacity=0.95, stroke_width=0),
            body("DBSCAN", font_size=19, color=BLUE),
        ).arrange(RIGHT, buff=0.10)
        leg_cl = VGroup(
            Rectangle(width=0.22, height=0.22, fill_color=CORAL, fill_opacity=0.90, stroke_width=0),
            body("CLARANS", font_size=19, color=CORAL),
        ).arrange(RIGHT, buff=0.10)
        bar_legend = (
            VGroup(leg_db, leg_cl).arrange(RIGHT, buff=0.45).move_to(np.array([0.0, 0.46, 0.0]))
        )

        bars_group = VGroup()
        bar_anims = []
        label_anims = []
        for _, _, db_ari, cl_ari, x_pos in db_specs:
            h_db = max(0.05, db_ari * max_h)
            h_cl = max(0.05, cl_ari * max_h)

            b_db = Rectangle(
                width=0.62,
                height=h_db,
                fill_color=BLUE,
                fill_opacity=0.88,
                stroke_color=BLUE,
                stroke_width=1.5,
            ).move_to(np.array([x_pos - 0.38, base_y + h_db / 2, 0.0]))
            b_cl = Rectangle(
                width=0.62,
                height=h_cl,
                fill_color=CORAL,
                fill_opacity=0.85,
                stroke_color=CORAL,
                stroke_width=1.5,
            ).move_to(np.array([x_pos + 0.38, base_y + h_cl / 2, 0.0]))

            t_db = body(f"{db_ari:.3f}", font_size=19, color=BLUE, weight="BOLD").next_to(
                b_db, UP, buff=0.08
            )
            t_cl = body(f"{cl_ari:.3f}", font_size=19, color=CORAL, weight="BOLD").next_to(
                b_cl, UP, buff=0.08
            )

            bars_group.add(b_db, b_cl, t_db, t_cl)
            bar_anims.extend([GrowFromEdge(b_db, DOWN), GrowFromEdge(b_cl, DOWN)])
            label_anims.extend([FadeIn(t_db, shift=UP * 0.08), FadeIn(t_cl, shift=UP * 0.08)])

        with self.beat("s06_02_bars") as b:
            self.play(Create(baseline), FadeIn(ari_lbl, bar_legend), run_time=0.55)
            self.play(LaggedStart(*bar_anims, lag_ratio=0.10), run_time=b.frac(0.55))
            self.play(LaggedStart(*label_anims, lag_ratio=0.08), run_time=b.frac(0.28))

        part1_all = VGroup(previews, baseline, ari_lbl, bar_legend, bars_group)

        # --- PART 2: Limitation 1 — Varying Density ---
        rng = np.random.default_rng(42)
        dense_a = rng.normal(loc=[-3.3, 0.25], scale=0.30, size=(22, 2))
        dense_b = rng.normal(loc=[-1.75, 0.25], scale=0.30, size=(22, 2))
        sparse_c = rng.normal(loc=[2.4, 0.25], scale=1.05, size=(20, 2))

        def to_dots(arr: np.ndarray, col: str = WHITE) -> VGroup:
            return VGroup(
                *[
                    Dot(
                        np.array([x, y, 0.0]),
                        radius=0.075,
                        color=col,
                        fill_opacity=0.92,
                        stroke_width=0,
                    )
                    for x, y in arr
                ]
            )

        da_dots = to_dots(dense_a)
        db_dots = to_dots(dense_b)
        sc_dots = to_dots(sparse_c)

        lim1_hdr = body(
            "Limitation 1: Varying Cluster Density", font_size=28, color=GOLD, weight="BOLD"
        )
        lim1_hdr.to_edge(UP, buff=0.88)

        # Beat 3: Show two dense clusters + one sparse cluster
        with self.beat("s06_03_limitation_density") as b:
            self.play(FadeOut(part1_all, cite_repro), FadeIn(cite_density), run_time=0.55)
            self.play(
                FadeIn(lim1_hdr, shift=DOWN * 0.12),
                LaggedStart(*[FadeIn(d, scale=0.5) for d in da_dots], lag_ratio=0.02),
                LaggedStart(*[FadeIn(d, scale=0.5) for d in db_dots], lag_ratio=0.02),
                LaggedStart(*[FadeIn(d, scale=0.5) for d in sc_dots], lag_ratio=0.02),
                run_time=b.frac(0.70),
            )

        # Beat 4: Small eps vs Large eps tradeoff
        ring_a_sm = Circle(radius=0.68, color=BLUE, stroke_width=2.2).move_to([-3.3, 0.25, 0.0])
        ring_b_sm = Circle(radius=0.68, color=TEAL, stroke_width=2.2).move_to([-1.75, 0.25, 0.0])
        small_lbl = MathTex(
            r"\text{Small } \varepsilon:\; \text{dense split cleanly, sparse} \to \text{noise}",
            font_size=26,
            color=BLUE,
        ).move_to(np.array([0.0, -2.15, 0.0]))

        ring_merge = RoundedRectangle(
            corner_radius=1.15, width=3.15, height=2.15, color=CORAL, stroke_width=2.6
        ).move_to([-2.52, 0.25, 0.0])
        ring_sp_lg = Circle(radius=1.85, color=PURPLE, stroke_width=2.4).move_to([2.4, 0.25, 0.0])
        large_lbl = MathTex(
            r"\text{Large } \varepsilon:\; \text{sparse found, but dense clusters merge!}",
            font_size=26,
            color=CORAL,
        ).move_to(np.array([0.0, -2.15, 0.0]))

        with self.beat("s06_04_density_tradeoff") as b:
            # Regime 1: Small epsilon
            self.play(
                da_dots.animate.set_color(BLUE),
                db_dots.animate.set_color(TEAL),
                sc_dots.animate.set_color(GREY).set_opacity(0.38),
                Create(ring_a_sm),
                Create(ring_b_sm),
                FadeIn(small_lbl),
                run_time=b.frac(0.42),
            )
            self.wait(b.frac(0.10))
            # Regime 2: Large epsilon
            self.play(
                FadeOut(ring_a_sm, ring_b_sm, small_lbl),
                da_dots.animate.set_color(CORAL),
                db_dots.animate.set_color(CORAL),
                sc_dots.animate.set_color(PURPLE).set_opacity(0.95),
                Create(ring_merge),
                Create(ring_sp_lg),
                FadeIn(large_lbl),
                run_time=b.frac(0.42),
            )

        part2_all = VGroup(lim1_hdr, da_dots, db_dots, sc_dots, ring_merge, ring_sp_lg, large_lbl)

        # --- PART 3: Limitation 2 — High-Dimensional Distance Concentration ---
        lim2_hdr = body(
            "Limitation 2: High-Dimensional Distance Concentration",
            font_size=26,
            color=CORAL,
            weight="BOLD",
        )
        lim2_hdr.to_edge(UP, buff=0.88)

        # Measured relative distance contrast (Source/results/limitations/high_dimensional.csv)
        dims = [2, 8, 32, 128, 512]
        contrasts = [0.984, 0.749, 0.469, 0.269, 0.144]
        x_pos_vals = [0, 1, 2, 3, 4]

        hd_axes = clean_axes(
            x_range=(0, 4.4, 1),
            y_range=(0.0, 1.15, 0.25),
            x_length=8.2,
            y_length=3.6,
            include_numbers=False,
        ).move_to(ORIGIN + DOWN * 0.30)

        dim_ticks = VGroup()
        for xi, d_val in zip(x_pos_vals, dims, strict=True):
            t = body(f"d={d_val}", font_size=18, color=LIGHT_GREY).next_to(
                hd_axes.c2p(xi, 0), DOWN, buff=0.22
            )
            dim_ticks.add(t)

        y_hd_lbl = MathTex(
            r"\frac{d_{\max} - d_{\min}}{d_{\max}}", font_size=26, color=CORAL
        ).next_to(hd_axes.y_axis, LEFT, buff=0.25)

        hd_pts = [hd_axes.c2p(xi, c) for xi, c in zip(x_pos_vals, contrasts, strict=True)]
        hd_curve = VMobject(color=CORAL, stroke_width=3.8)
        hd_curve.set_points_as_corners(hd_pts)
        hd_dots = VGroup(*[glow_dot(pt, color=CORAL, radius=0.08) for pt in hd_pts])
        hd_vals = VGroup(
            *[
                body(f"{c:.2f}", font_size=18, color=YELLOW).next_to(pt, UP, buff=0.16)
                for pt, c in zip(hd_pts, contrasts, strict=True)
            ]
        )

        with self.beat("s06_05_highdim") as b:
            self.play(FadeOut(part2_all, cite_density), FadeIn(cite_highdim), run_time=0.5)
            self.play(
                FadeIn(lim2_hdr),
                Create(hd_axes),
                FadeIn(dim_ticks, y_hd_lbl),
                run_time=b.frac(0.30),
            )
            self.play(
                Create(hd_curve),
                LaggedStart(*[FadeIn(d, scale=1.3) for d in hd_dots], lag_ratio=0.15),
                LaggedStart(*[FadeIn(v, shift=UP * 0.08) for v in hd_vals], lag_ratio=0.15),
                run_time=b.frac(0.55),
                rate_func=smooth,
            )

        part3_all = VGroup(lim2_hdr, hd_axes, dim_ticks, y_hd_lbl, hd_curve, hd_dots, hd_vals)

        # --- PART 4: Modern Descendants — OPTICS & HDBSCAN ---
        opt_title = body("OPTICS", font_size=32, color=TEAL, weight="BOLD")
        opt_cite = body("Ankerst et al., SIGMOD 1999", font_size=18, color=GREY)
        opt_desc = body(
            "Orders points by reachability\nacross all ε scales at once", font_size=21, color=WHITE
        )
        # Mini reachability valley sparkline
        spark_x = np.linspace(-1.5, 1.5, 24)
        spark_y = (
            0.35 + 0.25 * np.cos(spark_x * 2.4) ** 2 - 0.15 * np.exp(-((spark_x - 0.5) ** 2) * 3)
        )
        opt_spark = VMobject(color=TEAL, stroke_width=3.0)
        opt_spark.set_points_as_corners(
            [np.array([x, y, 0.0]) for x, y in zip(spark_x, spark_y, strict=True)]
        )
        opt_inner = VGroup(opt_title, opt_cite, opt_spark, opt_desc).arrange(DOWN, buff=0.20)
        opt_inner.move_to(LEFT * 3.1 + UP * 0.1)
        opt_card = VGroup(glass_card(opt_inner, buff=0.34, stroke_color=TEAL), opt_inner)

        hd_title = body("HDBSCAN", font_size=32, color=PURPLE, weight="BOLD")
        hd_cite = body("Campello et al., PAKDD 2013", font_size=18, color=GREY)
        hd_desc = body(
            "Extracts stable clusters from\na full hierarchy of densities",
            font_size=21,
            color=WHITE,
        )
        # Mini hierarchy tree icon
        root_n = np.array([0.0, 0.45, 0.0])
        l_n = np.array([-0.8, 0.0, 0.0])
        r_n = np.array([0.8, 0.0, 0.0])
        ll_n = np.array([-1.2, -0.45, 0.0])
        lr_n = np.array([-0.4, -0.45, 0.0])
        tree_icon = VGroup(
            Line(root_n, l_n, color=PURPLE, stroke_width=2.6),
            Line(root_n, r_n, color=PURPLE, stroke_width=2.6),
            Line(l_n, ll_n, color=PURPLE, stroke_width=2.6),
            Line(l_n, lr_n, color=PURPLE, stroke_width=2.6),
            *[Dot(p, radius=0.075, color=PURPLE) for p in (root_n, l_n, r_n, ll_n, lr_n)],
        )
        hd_inner = VGroup(hd_title, hd_cite, tree_icon, hd_desc).arrange(DOWN, buff=0.20)
        hd_inner.move_to(RIGHT * 3.1 + UP * 0.1)
        hd_card = VGroup(glass_card(hd_inner, buff=0.34, stroke_color=PURPLE), hd_inner)

        with self.beat("s06_06_descendants") as b:
            self.play(FadeOut(part3_all, cite_highdim), FadeIn(cite_desc), run_time=0.5)
            self.play(
                FadeIn(opt_card, shift=UP * 0.2),
                FadeIn(hd_card, shift=UP * 0.2),
                run_time=b.frac(0.60),
            )

        # --- PART 5: Finale & References ---
        takeaway = body(
            "No fixed k  ·  Arbitrary shapes  ·  Explicit noise",
            font_size=28,
            color=BLUE,
            weight="BOLD",
        ).to_edge(UP, buff=0.95)

        refs = VGroup(
            body("References", font_size=24, color=YELLOW, weight="BOLD"),
            body(
                "• Ester, Kriegel, Sander & Xu (1996). DBSCAN. KDD-96, pp. 226–231.",
                font_size=18,
                color=LIGHT_GREY,
            ),
            body(
                "• Ng & Han (2002). CLARANS: Clustering Objects for Spatial Data Mining. "
                "IEEE TKDE.",
                font_size=18,
                color=LIGHT_GREY,
            ),
            body(
                "• Beckmann et al. (1990). The R*-tree. ACM SIGMOD, pp. 322–331.",
                font_size=18,
                color=LIGHT_GREY,
            ),
            body(
                "• Beyer et al. (1999). When Is Nearest Neighbor Meaningful? ICDT'99.",
                font_size=18,
                color=LIGHT_GREY,
            ),
            body(
                "• Ankerst et al. (1999). OPTICS. ACM SIGMOD, pp. 49–60.",
                font_size=18,
                color=LIGHT_GREY,
            ),
            body(
                "• Campello, Moulavi & Sander (2013). HDBSCAN. PAKDD 2013, pp. 160–172.",
                font_size=18,
                color=LIGHT_GREY,
            ),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.14)
        refs.move_to(ORIGIN + DOWN * 0.25)
        refs_box = glass_card(refs, buff=0.28, stroke_color=BORDER_SUBTLE)
        refs_card = VGroup(refs_box, refs)

        thanks = body("Thank you for watching!", font_size=26, color=TEAL, weight="BOLD")
        thanks.next_to(refs_card, DOWN, buff=0.28)

        with self.beat("s06_07_outro") as b:
            self.play(FadeOut(opt_card, hd_card, cite_desc), run_time=0.5)
            self.play(Write(takeaway), run_time=b.frac(0.28))
            self.play(FadeIn(refs_card, shift=UP * 0.14), run_time=b.frac(0.35))
            self.play(FadeIn(thanks, scale=1.1), run_time=b.frac(0.25))

        self.finish_scene()
