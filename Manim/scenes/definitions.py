"""Scene 02: Eps-neighborhood and the core, border, and noise roles.

Owner: M5 (Manim video).
"""

from __future__ import annotations

import numpy as np
from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Circle,
    Create,
    FadeIn,
    Indicate,
    Text,
    VGroup,
    Write,
)
from theme import (
    CORAL,
    GREY,
    ORANGE,
    TEAL,
    DBSCANScene,
    body,
    load_points,
    point_cloud,
    source,
    title,
)


class DefinitionsScene(DBSCANScene):
    """Visualise the definitions that drive DBSCAN's local density test."""

    def construct(self) -> None:
        points, labels = load_points("db1.csv")
        eps = 0.045
        min_pts = 4
        scale = 4.3

        distances = np.linalg.norm(points[:, None, :] - points[None, :, :], axis=2)
        core = (distances <= eps).sum(axis=1) >= min_pts
        has_core_neighbor = ((distances <= eps) & core[None, :]).any(axis=1)
        border = (~core) & has_core_neighbor & (labels >= 0)

        core_ids = np.where(core & (labels == 1))[0]
        core_id = int(core_ids[np.argmax((distances[core_ids] <= eps).sum(axis=1))])
        border_id = int(np.where(border)[0][0])
        noise_ids = np.where(labels == -1)[0]
        noise_candidates = [
            int(i)
            for i in noise_ids
            if points[i, 0] > 0.65 and 0.25 < points[i, 1] < 0.75
        ]
        noise_id = (
            max(noise_candidates, key=lambda i: points[i, 0])
            if noise_candidates
            else int(noise_ids[0])
        )
        core_count = int((distances[core_id] <= eps).sum())

        heading = title("Core, border, and noise points", 40)
        cloud = point_cloud(
            points,
            np.full(points.shape[0], -1, dtype=np.intp),
            scale=scale,
            center=np.array(LEFT * 2.8 + UP * 0.05),
            radius=0.030,
        )

        formula_one = body("Nε(p) = {q ∈ D | dist(p,q) ≤ ε}", 25, TEAL)
        formula_one.to_edge(UP, buff=1.08).shift(LEFT * 2.0)
        formula_two = body("p is core ⇔ |Nε(p)| ≥ MinPts", 25, ORANGE)
        formula_two.next_to(formula_one, DOWN, aligned_edge=LEFT, buff=0.18)

        self.play(Write(heading), run_time=1.0)
        self.play(FadeIn(cloud), run_time=1.2)
        self.play(Write(formula_one), run_time=0.9)
        self.play(Write(formula_two), run_time=0.9)

        core_dot = cloud[core_id]
        border_dot = cloud[border_id]
        noise_dot = cloud[noise_id]
        core_ring = Circle(
            radius=eps * scale, color=TEAL, stroke_width=3, stroke_opacity=0.9
        ).move_to(core_dot.get_center())
        core_halo = Circle(radius=0.13, color=TEAL, stroke_width=4).move_to(
            core_dot.get_center()
        )
        border_halo = Circle(radius=0.13, color=ORANGE, stroke_width=4).move_to(
            border_dot.get_center()
        )
        noise_halo = Circle(radius=0.13, color=GREY, stroke_width=4).move_to(
            noise_dot.get_center()
        )
        neighbors = VGroup(*[cloud[int(i)] for i in np.where(distances[core_id] <= eps)[0]])
        legend_core = VGroup(
            Text("●", font="Noto Sans", font_size=26, color=TEAL),
            body("core: enough neighbors", 22, TEAL),
        ).arrange(RIGHT, buff=0.12)
        legend_border = VGroup(
            Text("●", font="Noto Sans", font_size=26, color=ORANGE),
            body("border: joins a cluster", 22, ORANGE),
        ).arrange(RIGHT, buff=0.12)
        legend_noise = VGroup(
            Text("●", font="Noto Sans", font_size=26, color=GREY),
            body("noise: no cluster", 22, GREY),
        ).arrange(RIGHT, buff=0.12)
        legend = VGroup(legend_core, legend_border, legend_noise).arrange(
            DOWN, aligned_edge=LEFT, buff=0.28
        )
        legend.move_to(RIGHT * 3.9 + DOWN * 0.10)

        count_text = body(
            f"|Nε(p)| = {core_count} ≥ MinPts = {min_pts}", 19, TEAL
        )
        count_text.next_to(legend, UP, buff=0.35).align_to(legend, LEFT)
        note = body("p itself is included in Nε(p).", 19, CORAL)
        note.next_to(legend, DOWN, buff=0.30).align_to(legend, LEFT)

        # Core point first, then border, then noise, matching the narration.
        self.play(core_dot.animate.set_color(TEAL).scale(1.6), run_time=0.7)
        self.play(Create(core_ring), run_time=1.0)
        self.play(neighbors.animate.set_color(TEAL), run_time=1.0)
        self.play(Indicate(neighbors, color=TEAL, scale_factor=1.18), run_time=1.0)
        self.play(Create(core_halo), FadeIn(legend_core), run_time=0.7)
        self.play(FadeIn(count_text), run_time=0.5)
        self.wait(4.0)

        self.play(border_dot.animate.set_color(ORANGE).scale(1.6), run_time=0.7)
        self.play(Create(border_halo), FadeIn(legend_border), run_time=0.6)
        self.wait(3.5)

        self.play(noise_dot.animate.set_color(GREY).scale(1.6), run_time=0.7)
        self.play(Create(noise_halo), FadeIn(legend_noise), run_time=0.6)
        self.play(FadeIn(note), run_time=0.6)

        citation = source("Ester et al., KDD-96, Definitions 1–3")
        self.play(FadeIn(citation), run_time=0.5)
        self.wait(3.0)
        self.finish("02", 90.0)
