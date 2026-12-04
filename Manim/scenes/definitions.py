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
        scale = 4.5

        distances = np.linalg.norm(points[:, None, :] - points[None, :, :], axis=2)
        core = (distances <= eps).sum(axis=1) >= min_pts
        has_core_neighbor = ((distances <= eps) & core[None, :]).any(axis=1)
        border = (~core) & has_core_neighbor & (labels >= 0)

        core_ids = np.where(core & (labels == 1))[0]
        core_id = int(core_ids[np.argmax((distances[core_ids] <= eps).sum(axis=1))])
        border_id = int(np.where(border)[0][0])
        noise_id = int(np.where(labels == -1)[0][0])

        heading = title("Core, border, and noise points")
        cloud = point_cloud(
            points,
            np.full(points.shape[0], -1, dtype=np.intp),
            scale=scale,
            center=np.array(LEFT * 2.60 + DOWN * 0.30),
            radius=0.030,
        )

        formula_one = body("Nε(p) = {q ∈ D | dist(p,q) ≤ ε}", 26, TEAL)
        formula_one.to_edge(UP, buff=1.05).shift(LEFT * 2.0)
        formula_two = body("p is core ⇔ |Nε(p)| ≥ MinPts", 26, ORANGE)
        formula_two.next_to(formula_one, DOWN, aligned_edge=LEFT, buff=0.18)

        self.play(Write(heading), run_time=1.0)
        self.play(FadeIn(cloud), run_time=1.2)
        self.play(Write(formula_one), Write(formula_two), run_time=1.4)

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

        self.play(core_dot.animate.set_color(TEAL).scale(1.7), run_time=0.8)
        self.play(Create(core_ring), run_time=1.2)
        neighbors = VGroup(*[cloud[int(i)] for i in np.where(distances[core_id] <= eps)[0]])
        self.play(Indicate(neighbors, color=TEAL, scale_factor=1.25), run_time=1.2)
        self.play(Create(core_halo), run_time=0.5)

        self.play(border_dot.animate.set_color(ORANGE).scale(1.7), run_time=0.8)
        self.play(Create(border_halo), run_time=0.5)
        self.play(noise_dot.animate.set_color(GREY).scale(1.7), run_time=0.8)
        self.play(Create(noise_halo), run_time=0.5)

        legend = VGroup(
            VGroup(
                Text("●", font="DejaVu Sans", font_size=28, color=TEAL),
                body("core: enough neighbors", 23, TEAL),
            ).arrange(RIGHT, buff=0.12),
            VGroup(
                Text("●", font="DejaVu Sans", font_size=28, color=ORANGE),
                body("border: joins a cluster", 23, ORANGE),
            ).arrange(RIGHT, buff=0.12),
            VGroup(
                Text("●", font="DejaVu Sans", font_size=28, color=GREY),
                body("noise: no cluster", 23, GREY),
            ).arrange(RIGHT, buff=0.12),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.30)
        legend.move_to(RIGHT * 4.0 + DOWN * 0.35)

        note = body("The point itself is included in Nε(p).", 20, CORAL)
        note.next_to(legend, DOWN, buff=0.35).align_to(legend, LEFT)

        self.play(FadeIn(legend, shift=LEFT * 0.2), run_time=1.0)
        self.play(FadeIn(note), run_time=0.6)
        citation = source("Ester et al., KDD-96, Definitions 1–3")
        self.play(FadeIn(citation), run_time=0.5)
        self.wait(2.0)
        self.finish("02", 90.0)
