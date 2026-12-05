"""Scene 01: Motivation — The Geometry of Density (3Blue1Brown style).

Owner: M5 (Manim video).
"""

from __future__ import annotations

import numpy as np
from manim import (
    DOWN,
    ORIGIN,
    UP,
    Circle,
    Create,
    Cross,
    DashedLine,
    Dot,
    FadeIn,
    FadeOut,
    LaggedStart,
    MathTex,
    Polygon,
    Text,
    VGroup,
    Write,
    smooth,
)
from theme import (
    BLUE,
    CORAL,
    FONT,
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
    glass_card,
    glow_dot,
    load_points,
    map_points,
    subtle_plane,
)


def _kmeans_2(pts: np.ndarray, iters: int = 12) -> tuple[np.ndarray, np.ndarray]:
    """Simple deterministic 2-means on 2D scene coordinates."""
    c0 = np.array([-1.6, 0.2])
    c1 = np.array([1.6, -0.2])
    centers = np.vstack([c0, c1])
    for _ in range(iters):
        d0 = np.linalg.norm(pts - centers[0], axis=1)
        d1 = np.linalg.norm(pts - centers[1], axis=1)
        assign = (d1 < d0).astype(int)
        for k in (0, 1):
            mask = assign == k
            if np.any(mask):
                centers[k] = pts[mask].mean(axis=0)
    d0 = np.linalg.norm(pts - centers[0], axis=1)
    d1 = np.linalg.norm(pts - centers[1], axis=1)
    return centers, (d1 < d0).astype(int)


class IntroScene(BeatScene):
    """Contrast convex Voronoi partitioning with density-based clustering."""

    SCENE_ID = "01"

    def construct(self) -> None:
        raw_pts, labels = load_points("db2.csv")
        # Subsample cleanly for crisp visual density without clutter
        raw_pts, labels = raw_pts[::2], labels[::2]
        coords = map_points(raw_pts, scale=5.4, center=UP * 0.2)

        plane = subtle_plane(opacity=0.25)
        badge = chapter_badge("01", "Motivation", accent=BLUE)
        cite_clarans = citation_tag("Ng & Han, 2002 (CLARANS)")
        cite_dbscan = citation_tag("Ester et al., KDD-96")

        dots = VGroup(
            *[Dot(p, radius=0.044, color=WHITE, fill_opacity=0.88, stroke_width=0) for p in coords]
        )

        # Beat 1: Hook — crystallize the two crescents + stray outliers
        with self.beat("s01_01_hook") as b:
            self.play(FadeIn(plane, run_time=0.8), FadeIn(badge, run_time=0.8))
            self.play(
                LaggedStart(
                    *[FadeIn(d, scale=0.4) for d in dots],
                    lag_ratio=0.008,
                    run_time=b.frac(0.65),
                )
            )

        # Compute actual 2-means centers on the 2D coords
        xy = coords[:, :2]
        centers_2d, km_assign = _kmeans_2(xy)
        c0_start = np.array([-2.8, 1.3, 0.0])
        c1_start = np.array([2.8, -1.0, 0.0])
        c0_end = np.array([centers_2d[0, 0], centers_2d[0, 1], 0.0])
        c1_end = np.array([centers_2d[1, 0], centers_2d[1, 1], 0.0])

        def make_centroid(pos: np.ndarray, col: str) -> VGroup:
            halo = glow_dot(pos, color=col, radius=0.10, glow_factor=2.8, glow_opacity=0.30)
            cross = Cross(scale_factor=0.14, stroke_width=3.5, color=WHITE).move_to(pos)
            return VGroup(halo, cross).set_z_index(10)

        cent0 = make_centroid(c0_start, CORAL)
        cent1 = make_centroid(c1_start, GOLD)
        km_tag = MathTex(r"\text{k-means / CLARANS}\quad (k = 2)", font_size=30, color=WHITE)
        km_tag.to_edge(UP, buff=0.34)
        km_card = glass_card(km_tag, buff=0.16, stroke_color=CORAL)
        km_header = VGroup(km_card, km_tag).set_z_index(12)

        # Beat 2: k-means / CLARANS setup — drop centroids and slide to convergence
        with self.beat("s01_02_kmeans_setup") as b:
            self.play(FadeIn(km_header, shift=DOWN * 0.15), FadeIn(cite_clarans), run_time=0.6)
            self.play(
                FadeIn(cent0, scale=1.6),
                FadeIn(cent1, scale=1.6),
                run_time=b.frac(0.28),
            )
            self.play(
                cent0.animate.move_to(c0_end),
                cent1.animate.move_to(c1_end),
                run_time=b.frac(0.45),
                rate_func=smooth,
            )

        # Beat 3: Voronoi perpendicular bisector slices both crescents & swallows outliers
        mid = 0.5 * (c0_end + c1_end)
        diff = c1_end - c0_end
        normal = np.array([-diff[1], diff[0], 0.0])
        normal = normal / (np.linalg.norm(normal) + 1e-9)
        unit_diff = diff / (np.linalg.norm(diff) + 1e-9)

        p_top = mid + normal * 2.35
        p_bot = mid - normal * 2.35
        bisector = DashedLine(
            p_bot, p_top, color=WHITE, stroke_width=3.0, dash_length=0.16
        ).set_z_index(8)

        # Subtle Voronoi half-plane tints
        poly_left = Polygon(
            p_bot,
            p_top,
            p_top - unit_diff * 5.0,
            p_bot - unit_diff * 5.0,
            fill_color=CORAL,
            fill_opacity=0.07,
            stroke_width=0,
        ).set_z_index(-1)
        poly_right = Polygon(
            p_bot,
            p_top,
            p_top + unit_diff * 5.0,
            p_bot + unit_diff * 5.0,
            fill_color=GOLD,
            fill_opacity=0.07,
            stroke_width=0,
        ).set_z_index(-1)

        noise_indices = np.where(labels < 0)[0]
        outlier_rings = VGroup()
        for idx in noise_indices[:6]:
            ring = Circle(radius=0.16, color=CORAL, stroke_width=2.2).move_to(coords[idx])
            outlier_rings.add(ring)

        with self.beat("s01_03_kmeans_fail") as b:
            self.play(
                Create(bisector, run_time=b.frac(0.25)),
                FadeIn(poly_left, poly_right, run_time=b.frac(0.25)),
            )
            self.play(
                LaggedStart(
                    *[
                        dots[i].animate.set_color(CORAL if km_assign[i] == 0 else GOLD)
                        for i in range(len(dots))
                    ],
                    lag_ratio=0.002,
                    run_time=b.frac(0.32),
                )
            )
            self.play(
                LaggedStart(*[Create(r) for r in outlier_rings], lag_ratio=0.08),
                run_time=b.frac(0.25),
            )

        # Beat 4: Perspective shift — clear Voronoi, pose the core question
        question = body("Where is the data locally dense?", font_size=34, color=YELLOW)
        question.to_edge(UP, buff=0.38)
        q_card = glass_card(question, buff=0.18, stroke_color=YELLOW)
        q_group = VGroup(q_card, question)

        with self.beat("s01_04_shift") as b:
            self.play(
                FadeOut(
                    bisector,
                    poly_left,
                    poly_right,
                    cent0,
                    cent1,
                    outlier_rings,
                    km_header,
                    cite_clarans,
                ),
                *[d.animate.set_color(WHITE).set_opacity(0.75) for d in dots],
                run_time=b.frac(0.45),
            )
            self.play(
                FadeIn(q_group, shift=DOWN * 0.12),
                FadeIn(cite_dbscan),
                run_time=b.frac(0.35),
            )

        # Beat 5: DBSCAN density wave floods along each crescent!
        c1_idx = np.where(labels == 0)[0]
        c2_idx = np.where(labels == 1)[0]
        # Order each crescent left-to-right so the wave visibly flows along the curve
        c1_idx = c1_idx[np.argsort(coords[c1_idx, 0])]
        c2_idx = c2_idx[np.argsort(-coords[c2_idx, 0])]

        with self.beat("s01_05_dbscan_wave") as b:
            self.play(
                LaggedStart(
                    *[dots[i].animate.set_color(BLUE).set_opacity(0.98) for i in c1_idx],
                    lag_ratio=0.010,
                    run_time=b.frac(0.38),
                ),
                LaggedStart(
                    *[dots[i].animate.set_color(TEAL).set_opacity(0.98) for i in c2_idx],
                    lag_ratio=0.010,
                    run_time=b.frac(0.38),
                ),
            )
            self.play(
                *[dots[i].animate.set_color(GREY).set_opacity(0.42) for i in noise_indices],
                run_time=b.frac(0.25),
            )

        # Beat 6: Iconic Title Card over dimmed atmospheric crescents
        title_main = Text("DBSCAN", font=FONT, font_size=82, color=WHITE, weight="BOLD")
        subtitle = body(
            "Density-Based Spatial Clustering of Applications with Noise",
            font_size=24,
            color=BLUE,
        )
        authors = body(
            "Ester, Kriegel, Sander & Xu  ·  KDD 1996",
            font_size=20,
            color=LIGHT_GREY,
        )
        title_block = VGroup(title_main, subtitle, authors).arrange(DOWN, buff=0.26)
        title_block.move_to(ORIGIN + UP * 0.25)
        backdrop = glass_card(title_block, buff=0.45, stroke_color=BLUE, fill_opacity=0.88)
        backdrop.set_z_index(11)
        title_block.set_z_index(12)

        with self.beat("s01_06_title") as b:
            self.play(
                FadeOut(q_group),
                dots.animate.set_opacity(0.22).scale(1.08),
                run_time=b.frac(0.28),
            )
            self.play(
                FadeIn(backdrop, scale=0.95),
                Write(title_main),
                run_time=b.frac(0.32),
            )
            self.play(
                FadeIn(subtitle, shift=UP * 0.12),
                FadeIn(authors, shift=UP * 0.12),
                run_time=b.frac(0.28),
            )

        self.finish_scene()
