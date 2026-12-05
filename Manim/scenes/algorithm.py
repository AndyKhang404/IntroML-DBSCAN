"""Scene 04: Watching DBSCAN Run — RegionQuery, Seed Queue & Spatial Indexing.

Owner: M5 (Manim video).
"""

from __future__ import annotations

from collections import deque

import numpy as np
from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Circle,
    Create,
    Dot,
    FadeIn,
    FadeOut,
    LaggedStart,
    Line,
    MathTex,
    Rectangle,
    RoundedRectangle,
    VGroup,
    smooth,
)
from theme import (
    BLUE,
    BORDER_SUBTLE,
    CORAL,
    GOLD,
    GREY,
    LIGHT_GREY,
    SURFACE,
    TEAL,
    WHITE,
    YELLOW,
    BeatScene,
    body,
    chapter_badge,
    citation_tag,
    glow_dot,
    load_points,
    map_points,
    subtle_plane,
)


def _trace_dbscan(
    coords_2d: np.ndarray, eps: float, min_pts: int
) -> tuple[int, list[dict], list[dict]]:
    """Run deterministic DBSCAN on 2D coords and return structured animation events."""
    n = coords_2d.shape[0]
    dists = np.linalg.norm(coords_2d[:, None, :] - coords_2d[None, :, :], axis=2)
    neighbors = [np.where(dists[i] <= eps)[0].tolist() for i in range(n)]
    counts = [len(nb) for nb in neighbors]

    # Pick an isolated noise point first so Beat 2 shows tentative noise cleanly
    noise_candidates = [i for i in range(n) if counts[i] == 1]
    first_noise = noise_candidates[0] if noise_candidates else int(np.argmin(counts))

    # Start Cluster 1 at core point 17 (expands via +1, +2, +1 core pops and hits a real border pt)
    start_c1 = 17 if counts[17] >= min_pts else next(i for i in range(n) if counts[i] >= min_pts)

    state = [-2] * n  # -2 = unvisited, -1 = noise, >=0 = cluster id
    state[first_noise] = -1

    def expand(start_idx: int, cid: int) -> list[dict]:
        events: list[dict] = []
        state[start_idx] = cid
        seeds = [j for j in neighbors[start_idx] if j != start_idx]
        for j in seeds:
            if state[j] in (-2, -1):
                state[j] = cid
        q: deque[int] = deque(seeds)
        events.append(
            {
                "kind": "seed_core",
                "idx": start_idx,
                "cid": cid,
                "new_pts": [start_idx, *seeds],
                "queue_size": len(q),
            }
        )
        while q:
            cur = q.popleft()
            nb = neighbors[cur]
            if len(nb) >= min_pts:
                added = []
                for j in nb:
                    if state[j] == -2:
                        state[j] = cid
                        q.append(j)
                        added.append(j)
                    elif state[j] == -1:
                        state[j] = cid
                        added.append(j)
                events.append(
                    {
                        "kind": "core_pop",
                        "idx": cur,
                        "cid": cid,
                        "new_pts": added,
                        "queue_size": len(q),
                    }
                )
            else:
                events.append(
                    {
                        "kind": "border_pop",
                        "idx": cur,
                        "cid": cid,
                        "new_pts": [],
                        "queue_size": len(q),
                    }
                )
        return events

    c1_events = expand(start_c1, 0)

    # Start Cluster 2 from an unvisited core point
    rem_core = [i for i in range(n) if state[i] == -2 and counts[i] >= min_pts]
    c2_events = expand(rem_core[0], 1) if rem_core else []

    return first_noise, c1_events, c2_events


class AlgorithmScene(BeatScene):
    """Step through DBSCAN's RegionQuery + Seed Queue, then contrast spatial indexing."""

    SCENE_ID = "04"

    def construct(self) -> None:
        raw_pts, _ = load_points("algorithm_points.csv")
        coords = map_points(raw_pts, scale=5.6, center=LEFT * 1.9 + DOWN * 0.1)
        xy = coords[:, :2]

        # Scale eps consistently with map_points span so Cluster 1 grows over multiple pops
        span = max(float(np.max(raw_pts.max(axis=0) - raw_pts.min(axis=0))), 1e-6)
        eps_scene = 0.068 / span * 5.6
        min_pts = 4

        first_noise, c1_events, c2_events = _trace_dbscan(xy, eps_scene, min_pts)

        plane = subtle_plane(opacity=0.24)
        badge = chapter_badge("04", "The Algorithm", accent=BLUE)
        cite = citation_tag("Ester et al., KDD-96, §4.1")
        cite_idx = citation_tag("Ester et al., KDD-96 · Beckmann et al., 1990")

        dots = VGroup(
            *[
                Dot(p, radius=0.09, color=WHITE, fill_opacity=0.88, stroke_width=0).set_z_index(5)
                for p in coords
            ]
        )

        # Right-hand sleek Queue & Status panel
        panel_x = 4.25
        panel_bg = RoundedRectangle(
            corner_radius=0.18,
            width=3.6,
            height=4.5,
            fill_color=SURFACE,
            fill_opacity=0.86,
            stroke_color=BORDER_SUBTLE,
            stroke_width=1.5,
        ).move_to(np.array([panel_x, 0.0, 0.0]))
        panel_hdr = body("Seed Queue", font_size=24, color=BLUE, weight="BOLD").next_to(
            panel_bg.get_top(), DOWN, buff=0.25
        )
        rq_formula = MathTex(r"\mathrm{RegionQuery}(p, \varepsilon)", font_size=24, color=YELLOW)
        rq_formula.next_to(panel_hdr, DOWN, buff=0.22)

        def make_queue_bars(count: int, color: str) -> VGroup:
            shown = min(count, 5)
            bars = VGroup()
            for _k in range(shown):
                bar = RoundedRectangle(
                    corner_radius=0.08,
                    width=2.6,
                    height=0.28,
                    fill_color=color,
                    fill_opacity=0.28,
                    stroke_color=color,
                    stroke_width=1.6,
                )
                bars.add(bar)
            if shown > 0:
                bars.arrange(DOWN, buff=0.10)
                bars.next_to(rq_formula, DOWN, buff=0.35)
            return bars

        queue_bars = VGroup()
        status_lbl = body("Scanning points...", font_size=20, color=LIGHT_GREY)
        status_lbl.next_to(panel_bg.get_bottom(), UP, buff=0.28)
        panel_group = VGroup(panel_bg, panel_hdr, rq_formula, status_lbl)

        # Beat 1: Scan overview
        with self.beat("s04_01_scan") as b:
            self.play(FadeIn(plane, badge, cite), run_time=0.6)
            self.play(
                LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.025),
                FadeIn(panel_group, shift=LEFT * 0.2),
                run_time=b.frac(0.65),
            )

        # Beat 2: Inspect isolated noise point first
        scanner = Circle(
            radius=eps_scene, color=YELLOW, stroke_width=2.6, fill_color=YELLOW, fill_opacity=0.09
        ).move_to(coords[first_noise])
        focus_halo = glow_dot(coords[first_noise], color=YELLOW, radius=0.11).set_z_index(7)

        with self.beat("s04_02_noise_first") as b:
            self.play(Create(scanner), FadeIn(focus_halo), run_time=b.frac(0.32))
            new_status = body("|Nε| = 1 < 4 → Noise", font_size=20, color=CORAL).move_to(status_lbl)
            self.play(
                scanner.animate.set_stroke(CORAL).set_fill(CORAL, opacity=0.08),
                focus_halo.animate.set_color(CORAL),
                dots[first_noise].animate.set_color(GREY).set_opacity(0.45),
                FadeOut(status_lbl),
                FadeIn(new_status),
                run_time=b.frac(0.45),
            )
            status_lbl = new_status

        # Beat 3: Hit core point -> spark Cluster 1 + fill Seed Queue
        ev0 = c1_events[0]
        c1_start_pos = coords[ev0["idx"]]
        with self.beat("s04_03_seed_core") as b:
            self.play(
                scanner.animate.move_to(c1_start_pos).set_stroke(BLUE).set_fill(BLUE, opacity=0.12),
                focus_halo.animate.move_to(c1_start_pos).set_color(BLUE),
                run_time=b.frac(0.35),
                rate_func=smooth,
            )
            new_bars = make_queue_bars(ev0["queue_size"], BLUE)
            new_status = body(
                f"Core! Cluster 1 ({len(ev0['new_pts'])} pts)", font_size=19, color=BLUE
            ).move_to(status_lbl)
            self.play(
                *[dots[j].animate.set_color(BLUE) for j in ev0["new_pts"]],
                FadeIn(new_bars, shift=UP * 0.15),
                FadeOut(status_lbl),
                FadeIn(new_status),
                run_time=b.frac(0.45),
            )
            queue_bars = new_bars
            status_lbl = new_status

        # Beat 4: Drain core seeds & expand Cluster 1 (showcase pops that discover new points)
        core_pops = [e for e in c1_events[1:] if e["kind"] == "core_pop"]
        border_pops = [e for e in c1_events[1:] if e["kind"] == "border_pop"]
        discovering_pops = [e for e in core_pops if e["new_pts"]]
        shown_cores = discovering_pops[:4] if discovering_pops else core_pops[:4]

        with self.beat("s04_04_expand") as b:
            per_step = b.frac(0.82) / max(1, len(shown_cores))
            for ev in shown_cores:
                pos = coords[ev["idx"]]
                n_new = len(ev["new_pts"])
                unit = "pt" if n_new == 1 else "pts"
                new_bars = make_queue_bars(ev["queue_size"], BLUE)
                new_status = body(
                    f"Core seed → +{n_new} {unit}", font_size=19, color=BLUE
                ).move_to(status_lbl)
                anims = [
                    scanner.animate.move_to(pos).set_stroke(BLUE).set_fill(BLUE, opacity=0.11),
                    focus_halo.animate.move_to(pos).set_color(BLUE),
                    FadeOut(queue_bars),
                    FadeIn(new_bars),
                    FadeOut(status_lbl),
                    FadeIn(new_status),
                ]
                for j in ev["new_pts"]:
                    anims.append(dots[j].animate.set_color(BLUE))
                self.play(*anims, run_time=per_step, rate_func=smooth)
                queue_bars = new_bars
                status_lbl = new_status

        # Beat 5: Pop a border seed — wave stops at boundary
        if border_pops:
            bev = border_pops[0]
            bpos = coords[bev["idx"]]
            with self.beat("s04_05_border_stop") as b:
                new_bars = make_queue_bars(bev["queue_size"], GOLD)
                new_status = body("Border → stop expanding", font_size=19, color=GOLD).move_to(
                    status_lbl
                )
                self.play(
                    scanner.animate.move_to(bpos).set_stroke(GOLD).set_fill(GOLD, opacity=0.10),
                    focus_halo.animate.move_to(bpos).set_color(GOLD),
                    dots[bev["idx"]].animate.set_color(GOLD),
                    FadeOut(queue_bars),
                    FadeIn(new_bars),
                    FadeOut(status_lbl),
                    FadeIn(new_status),
                    run_time=b.frac(0.65),
                    rate_func=smooth,
                )
                queue_bars = new_bars
                status_lbl = new_status

        # Beat 6: Complete Cluster 1, ignite & flood Cluster 2, dim remaining noise
        c1_all = {j for e in c1_events for j in e["new_pts"]}
        c2_all = {j for e in c2_events for j in e["new_pts"]}
        noise_all = [i for i in range(len(dots)) if i not in c1_all and i not in c2_all]

        with self.beat("s04_06_finish_clusters") as b:
            # Finish remaining Cluster 1 points
            self.play(
                *[dots[j].animate.set_color(BLUE) for j in c1_all],
                FadeOut(queue_bars),
                run_time=b.frac(0.25),
            )
            if c2_events:
                c2_pos = coords[c2_events[0]["idx"]]
                new_status = body("Cluster 2 ignited!", font_size=19, color=TEAL).move_to(
                    status_lbl
                )
                self.play(
                    scanner.animate.move_to(c2_pos).set_stroke(TEAL).set_fill(TEAL, opacity=0.12),
                    focus_halo.animate.move_to(c2_pos).set_color(TEAL),
                    FadeOut(status_lbl),
                    FadeIn(new_status),
                    run_time=b.frac(0.22),
                )
                status_lbl = new_status
                c2_ordered = sorted(c2_all, key=lambda j: float(np.linalg.norm(coords[j] - c2_pos)))
                self.play(
                    LaggedStart(
                        *[dots[j].animate.set_color(TEAL) for j in c2_ordered],
                        lag_ratio=0.05,
                    ),
                    *[dots[j].animate.set_color(GREY).set_opacity(0.42) for j in noise_all],
                    run_time=b.frac(0.42),
                )

        # Beat 7: Complexity — Brute-force O(n^2) vs Spatial Index (R*-tree / KD-tree) O(n log n)
        sim_all = VGroup(dots, scanner, focus_halo, panel_bg, panel_hdr, rq_formula, status_lbl)

        rng = np.random.default_rng(11)
        n_pts = 28
        raw_box = rng.uniform(-1.7, 1.7, size=(n_pts, 2))
        left_c = LEFT * 3.35 + UP * 0.25
        right_c = RIGHT * 3.35 + UP * 0.25

        box_l = Rectangle(width=4.0, height=3.6, color=CORAL, stroke_width=2.0).move_to(left_c)
        box_r = Rectangle(width=4.0, height=3.6, color=TEAL, stroke_width=2.0).move_to(right_c)

        pts_l = [left_c + np.array([x, y * 0.85, 0.0]) for x, y in raw_box]
        pts_r = [right_c + np.array([x, y * 0.85, 0.0]) for x, y in raw_box]
        q_idx = 0

        dots_l = VGroup(*[Dot(p, radius=0.06, color=WHITE, fill_opacity=0.8) for p in pts_l])
        dots_r = VGroup(*[Dot(p, radius=0.06, color=WHITE, fill_opacity=0.8) for p in pts_r])

        # Brute-force: lines from query point to ALL other points
        brute_lines = VGroup(
            *[
                Line(pts_l[q_idx], pts_l[j], color=CORAL, stroke_width=1.2, stroke_opacity=0.45)
                for j in range(1, n_pts)
            ]
        )
        # KD-tree orthogonal splits in right box
        kd_lines = VGroup(
            Line(
                right_c + UP * 1.8,
                right_c + DOWN * 1.8,
                color=BLUE,
                stroke_width=1.8,
                stroke_opacity=0.7,
            ),
            Line(
                right_c + LEFT * 2.0 + UP * 0.1,
                right_c + UP * 0.1,
                color=BLUE,
                stroke_width=1.5,
                stroke_opacity=0.6,
            ),
            Line(
                right_c + DOWN * 0.2,
                right_c + RIGHT * 2.0 + DOWN * 0.2,
                color=BLUE,
                stroke_width=1.5,
                stroke_opacity=0.6,
            ),
            Line(
                right_c + LEFT * 1.0 + UP * 0.1,
                right_c + LEFT * 1.0 + UP * 1.8,
                color=BLUE,
                stroke_width=1.2,
                stroke_opacity=0.5,
            ),
            Line(
                right_c + RIGHT * 1.0 + DOWN * 1.8,
                right_c + RIGHT * 1.0 + DOWN * 0.2,
                color=BLUE,
                stroke_width=1.2,
                stroke_opacity=0.5,
            ),
        )
        q_circle_r = Circle(
            radius=0.65, color=TEAL, stroke_width=2.4, fill_color=TEAL, fill_opacity=0.14
        ).move_to(pts_r[q_idx])
        q_dot_l = glow_dot(pts_l[q_idx], color=YELLOW, radius=0.09)
        q_dot_r = glow_dot(pts_r[q_idx], color=YELLOW, radius=0.09)

        lbl_l = (
            VGroup(
                body("Brute-Force Scan", font_size=24, color=CORAL, weight="BOLD"),
                MathTex(r"O(n^2)\;\text{time}", font_size=30, color=CORAL),
            )
            .arrange(DOWN, buff=0.12)
            .next_to(box_l, DOWN, buff=0.22)
        )

        lbl_r = (
            VGroup(
                body("R*-tree / KD-tree Index", font_size=24, color=TEAL, weight="BOLD"),
                MathTex(
                    r"O(n \log n)\;\text{avg},\;\; O(n)\;\text{space}", font_size=28, color=TEAL
                ),
            )
            .arrange(DOWN, buff=0.12)
            .next_to(box_r, DOWN, buff=0.22)
        )

        with self.beat("s04_07_complexity") as b:
            self.play(FadeOut(sim_all, cite), FadeIn(cite_idx), run_time=0.55)
            self.play(
                Create(box_l),
                FadeIn(dots_l, q_dot_l, lbl_l),
                run_time=b.frac(0.22),
            )
            self.play(
                LaggedStart(*[Create(ln) for ln in brute_lines], lag_ratio=0.02),
                run_time=b.frac(0.25),
            )
            self.play(
                Create(box_r),
                FadeIn(dots_r, q_dot_r, lbl_r),
                LaggedStart(*[Create(ln) for ln in kd_lines], lag_ratio=0.10),
                Create(q_circle_r),
                run_time=b.frac(0.38),
            )

        self.finish_scene()
