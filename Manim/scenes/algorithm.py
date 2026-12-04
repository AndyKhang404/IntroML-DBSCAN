"""Scene 04: RegionQuery and breadth-first cluster expansion.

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
    FadeOut,
    Text,
    VGroup,
    Write,
)
from theme import (
    BLUE,
    CORAL,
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


class AlgorithmScene(DBSCANScene):
    """Animate the sequential scan and ExpandCluster loop of DBSCAN."""

    def construct(self) -> None:
        points, labels = load_points("algorithm_points.csv")
        eps = 0.17
        min_pts = 4
        scale = 5.0
        distances = np.linalg.norm(points[:, None, :] - points[None, :, :], axis=2)
        neighbors = [np.where(distances[i] <= eps)[0] for i in range(points.shape[0])]
        core = np.array([len(n) >= min_pts for n in neighbors])

        heading = title("RegionQuery and cluster expansion")
        cloud = point_cloud(
            points,
            np.full(points.shape[0], -1, dtype=np.intp),
            scale=scale,
            center=np.array(LEFT * 2.8 + DOWN * 0.15),
            radius=0.105,
        )

        steps = VGroup(
            body("1. scan for an unclassified point", 22, WHITE),
            body("2. RegionQuery(p): collect Nε(p)", 22, TEAL),
            body("3. if |Nε(p)| < MinPts → noise", 22, GREY),
            body("4. else ExpandCluster from p", 22, ORANGE),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.28)
        steps.to_edge(RIGHT, buff=0.65).shift(UP * 0.65)

        queue_text = body("queue: 0", 24, BLUE).next_to(steps, DOWN, aligned_edge=LEFT, buff=0.55)

        self.play(Write(heading), run_time=1.0)
        self.play(FadeIn(cloud), run_time=1.0)
        self.play(FadeIn(steps), FadeIn(queue_text), run_time=1.0)

        for cluster_id, color in ((0, TEAL), (1, ORANGE)):
            seeds = np.where(core & (labels == cluster_id))[0]
            if seeds.size == 0:
                continue
            seed = int(seeds[0])
            queue = [seed]
            visited: set[int] = set()
            order: list[int] = []
            while queue:
                current = queue.pop(0)
                if current in visited:
                    continue
                visited.add(current)
                order.append(current)
                if core[current]:
                    queue.extend(int(n) for n in neighbors[current] if int(n) not in visited)

            for step_index, index in enumerate(order):
                current_dot = cloud[index]
                ring = Circle(
                    radius=eps * scale,
                    color=color,
                    stroke_width=3,
                    stroke_opacity=0.8,
                ).move_to(current_dot.get_center())
                remaining = len(order) - step_index - 1
                new_queue = body(f"queue: {remaining}", 24, BLUE)
                new_queue.move_to(queue_text, aligned_edge=LEFT)
                self.play(
                    current_dot.animate.set_color(color),
                    Create(ring),
                    run_time=0.55,
                )
                self.play(FadeOut(ring), run_time=0.20)
                if step_index % 2 == 0 or remaining == 0:
                    self.play(FadeOut(queue_text), FadeIn(new_queue), run_time=0.18)
                    queue_text = new_queue
                self.wait(0.35)

        final_labels = Text(
            "Repeat until every point\nis classified",
            font="Noto Sans",
            font_size=20,
            color=CORAL,
            line_spacing=1.3,
        )
        final_labels.next_to(queue_text, DOWN, aligned_edge=LEFT, buff=0.35)
        self.play(Write(final_labels), run_time=0.8)

        # Let the queue story finish before replacing the right-hand panel.
        self.wait(12.0)
        self.play(FadeOut(steps), FadeOut(queue_text), FadeOut(final_labels), run_time=0.8)

        complexity = VGroup(
            body("Brute force: O(n²)", 30, CORAL),
            body("Spatial index: O(n log n)", 30, TEAL),
            body("Space: O(n)", 30, BLUE),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.30)
        complexity.to_edge(RIGHT, buff=0.65).set_y(0.55)
        self.play(FadeIn(complexity), run_time=0.8)

        citation = source("Ester et al., KDD-96, Section 4.1")
        self.play(FadeIn(citation), run_time=0.5)
        self.wait(4.0)
        self.finish("04", 90.0)
