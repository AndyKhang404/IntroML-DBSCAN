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
    BackgroundRectangle,
    Circle,
    Dot,
    FadeIn,
    FadeOut,
    Text,
    VGroup,
    Write,
)
from theme import (
    BACKGROUND,
    GREY,
    ORANGE,
    TEAL,
    WHITE,
    DBSCANScene,
    body,
    load_points,
    point_cloud,
    source,
    title,
)


class DefinitionsScene(DBSCANScene):
    """Show one zoomed epsilon-neighborhood for core, border, and noise."""

    def _zoom_panel(
        self,
        center_index: int,
        role: str,
        color: str,
        points: np.ndarray,
        core: np.ndarray,
        distances: np.ndarray,
        eps: float,
        zoom_center: np.ndarray,
        radius: float,
    ) -> tuple[VGroup, int]:
        center_point = points[center_index]
        scale = radius / eps
        inside_ids = np.where(distances[center_index] <= eps)[0]
        ordered = inside_ids[np.argsort(distances[center_index, inside_ids])]
        if role == "core":
            ordered = ordered[distances[center_index, ordered] <= 0.82 * eps]
            if ordered.size > 8:
                picks = np.unique(np.linspace(0, ordered.size - 1, 8).astype(int))
                shown_inside = ordered[picks]
            else:
                shown_inside = ordered
            count = int(inside_ids.size)
        else:
            shown_inside = inside_ids
            count = int(inside_ids.size)

        outside_ids = []
        for i in range(points.shape[0]):
            distance = distances[center_index, i]
            if not (eps + 0.15 / scale < distance <= 2.0 * eps):
                continue
            rel_y = (points[i, 1] - center_point[1]) * scale
            if abs(rel_y) > radius + 0.10:
                continue
            outside_ids.append(int(i))
            if len(outside_ids) == 9:
                break

        circle = Circle(radius=radius, color=color, stroke_width=3).move_to(zoom_center)
        dots: list[Dot] = []
        shown_inside_set = set(int(i) for i in shown_inside)
        for index in outside_ids:
            delta = (points[index] - center_point) * scale
            position = zoom_center + np.array([delta[0], delta[1], 0.0])
            dots.append(
                Dot(
                    position,
                    radius=0.055,
                    color=GREY,
                    fill_opacity=0.35,
                    stroke_width=0,
                )
            )
        for index in shown_inside:
            index = int(index)
            if index == center_index:
                continue
            delta = (points[index] - center_point) * scale
            position = zoom_center + np.array([delta[0], delta[1], 0.0])
            if role == "border" and core[index]:
                dots.append(Dot(position, radius=0.075, color=TEAL))
            else:
                dots.append(
                    Dot(
                        position,
                        radius=0.075,
                        color=color,
                        fill_opacity=1.0,
                        stroke_width=0,
                    )
                )
        center_dot = Dot(zoom_center, radius=0.12, color=WHITE).set_z_index(5)

        title_label = body(role.capitalize(), 26, color).next_to(circle, UP, buff=0.24)
        title_bg = BackgroundRectangle(
            title_label, color=BACKGROUND, fill_opacity=0.95, buff=0.08
        )
        title_bg.set_z_index(3)
        title_label.set_z_index(4)
        if role == "core":
            count_lines = VGroup(
                body(f"core: {len(shown_inside_set)} shown", 22, color),
                body(f"({count} actual, ≥ MinPts = 4)", 18, color),
            )
        elif role == "border":
            count_lines = VGroup(
                body(f"border: |Nε| = {count} < MinPts = 4", 21, color),
                body("one core point inside", 18, TEAL),
            )
        else:
            count_lines = VGroup(
                body(f"noise: |Nε| = {count}", 22, color),
                body("only p; no core nearby", 18, color),
            )
        count_lines.arrange(DOWN, aligned_edge=LEFT, buff=0.04)
        count_lines.next_to(circle, DOWN, buff=0.18).align_to(circle, LEFT)

        return VGroup(*dots, circle, center_dot, title_bg, title_label, count_lines), count

    def construct(self) -> None:
        points, labels = load_points("db1.csv")
        eps = 0.045
        min_pts = 4
        distances = np.linalg.norm(points[:, None, :] - points[None, :, :], axis=2)
        core = (distances <= eps).sum(axis=1) >= min_pts
        has_core_neighbor = ((distances <= eps) & core[None, :]).any(axis=1)
        border = (~core) & has_core_neighbor & (labels >= 0)

        core_ids = np.where(core & (labels == 1))[0]
        core_id = int(core_ids[np.argmax((distances[core_ids] <= eps).sum(axis=1))])
        border_ids = [int(i) for i in np.where(border)[0] if (distances[i] <= eps).sum() == 3]
        border_id = next(
            int(i) for i in border_ids if any(core[j] for j in np.where(distances[i] <= eps)[0])
        )
        noise_id = 152

        heading = title("Core, border, and noise points", 40)
        formula_one = body("Nε(p) = {q ∈ D | dist(p,q) ≤ ε}", 25, TEAL)
        formula_one.to_edge(UP, buff=1.05).shift(LEFT * 2.2)
        formula_two = body("p is core ⇔ |Nε(p)| ≥ MinPts", 25, ORANGE)
        formula_two.next_to(formula_one, DOWN, aligned_edge=LEFT, buff=0.16)

        overview_center = np.array(LEFT * 4.7 + DOWN * 0.15)
        overview_scale = 2.8
        cloud = point_cloud(
            points,
            np.full(points.shape[0], -1, dtype=np.intp),
            scale=overview_scale,
            center=overview_center,
            radius=0.020,
        )
        overview_label = body("DB1 overview", 20, GREY).next_to(cloud, UP, buff=0.12)

        def overview_position(index: int) -> np.ndarray:
            delta = (points[index] - np.array([0.5, 0.5])) * overview_scale
            return overview_center + np.array([delta[0], delta[1], 0.0])

        marker_core = Dot(overview_position(core_id), radius=0.11, color=TEAL)
        marker_border = Dot(overview_position(border_id), radius=0.11, color=ORANGE)
        marker_noise = Dot(overview_position(noise_id), radius=0.11, color=GREY)

        legend = VGroup(
            VGroup(
                Text("●", font="Noto Sans", font_size=24, color=TEAL),
                body("core: enough neighbors", 21, TEAL),
            ).arrange(RIGHT, buff=0.10),
            VGroup(
                Text("●", font="Noto Sans", font_size=24, color=ORANGE),
                body("border: joins a cluster", 21, ORANGE),
            ).arrange(RIGHT, buff=0.10),
            VGroup(
                Text("●", font="Noto Sans", font_size=24, color=GREY),
                body("noise: no cluster", 21, GREY),
            ).arrange(RIGHT, buff=0.10),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.24)
        legend.move_to(RIGHT * 4.35 + UP * 1.15)
        legend_note = body("white dot = selected point p", 18, GREY)
        legend_note.next_to(legend, DOWN, buff=0.22).align_to(legend, LEFT)

        zoom_center = np.array(LEFT * 0.35 + DOWN * 0.15)
        zoom_radius = 0.95
        core_zoom, _ = self._zoom_panel(
            core_id, "core", TEAL, points, core, distances, eps, zoom_center, zoom_radius
        )
        border_zoom, _ = self._zoom_panel(
            border_id,
            "border",
            ORANGE,
            points,
            core,
            distances,
            eps,
            zoom_center,
            zoom_radius,
        )
        noise_zoom, _ = self._zoom_panel(
            noise_id, "noise", GREY, points, core, distances, eps, zoom_center, zoom_radius
        )

        self.play(Write(heading), run_time=1.0)
        self.play(FadeIn(cloud), FadeIn(overview_label), run_time=1.0)
        self.play(Write(formula_one), Write(formula_two), run_time=0.9)
        self.play(FadeIn(legend), FadeIn(legend_note), run_time=0.8)

        self.wait(9.0)
        self.play(FadeIn(core_zoom, shift=DOWN * 0.2), FadeIn(marker_core), run_time=0.9)
        self.wait(12.0)
        self.play(FadeOut(core_zoom), FadeOut(marker_core), run_time=0.5)

        self.play(FadeIn(border_zoom, shift=DOWN * 0.2), FadeIn(marker_border), run_time=0.9)
        self.wait(9.0)
        self.play(FadeOut(border_zoom), FadeOut(marker_border), run_time=0.5)

        self.play(FadeIn(noise_zoom, shift=DOWN * 0.2), FadeIn(marker_noise), run_time=0.9)
        self.wait(4.0)

        citation = source("Ester et al., KDD-96, Definitions 1–3")
        self.play(FadeIn(citation), run_time=0.5)
        self.wait(3.0)
        self.finish("02", 90.0)
