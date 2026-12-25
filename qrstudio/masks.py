from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass
from functools import lru_cache

from PIL import Image, ImageDraw

from .shapes import (
    Point,
    _polygon,
    heart_points,
    star_points,
)

DrawFn = Callable[[ImageDraw.ImageDraw, int], None]


@dataclass(frozen=True)
class Shape:
    key: str
    name: str
    category: str
    draw: DrawFn
    clip_safe: bool = False


def _rect(d: ImageDraw.ImageDraw, box: tuple[float, float, float, float], color: int = 255) -> None:
    d.rectangle(box, fill=color)


def _ellipse(d: ImageDraw.ImageDraw, box: tuple[float, float, float, float], color: int = 255) -> None:
    d.ellipse(box, fill=color)


def _circle(d: ImageDraw.ImageDraw, cx: float, cy: float, r: float, color: int = 255) -> None:
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=color)


def _poly(d: ImageDraw.ImageDraw, points: list[Point], color: int = 255) -> None:
    d.polygon(_polygon(points), fill=color)


def _square(d: ImageDraw.ImageDraw, s: int) -> None:
    _rect(d, (s * 0.04, s * 0.04, s * 0.96, s * 0.96))


def _rounded(d: ImageDraw.ImageDraw, s: int) -> None:
    r = s * 0.13
    d.rounded_rectangle((s * 0.04, s * 0.04, s * 0.96, s * 0.96), radius=r, fill=255)


def _circle_shape(d: ImageDraw.ImageDraw, s: int) -> None:
    _ellipse(d, (s * 0.03, s * 0.03, s * 0.97, s * 0.97))


def _capsule(d: ImageDraw.ImageDraw, s: int) -> None:
    d.rounded_rectangle((s * 0.04, s * 0.18, s * 0.96, s * 0.82), radius=s * 0.32, fill=255)


def _diamond(d: ImageDraw.ImageDraw, s: int) -> None:
    _poly(d, [(s / 2, s * 0.02), (s * 0.98, s / 2), (s / 2, s * 0.98), (s * 0.02, s / 2)])


def _triangle(d: ImageDraw.ImageDraw, s: int) -> None:
    _poly(d, [(s / 2, s * 0.03), (s * 0.97, s * 0.95), (s * 0.03, s * 0.95)])


def _hexagon(d: ImageDraw.ImageDraw, s: int) -> None:
    _poly(d, [(s / 2 + math.cos(math.pi / 3 * i) * s * 0.48, s / 2 + math.sin(math.pi / 3 * i) * s * 0.48) for i in range(6)])


def _octagon(d: ImageDraw.ImageDraw, s: int) -> None:
    _poly(
        d,
        [
            (
                s / 2 + math.cos(math.pi / 8 + math.pi / 4 * i) * s * 0.48,
                s / 2 + math.sin(math.pi / 8 + math.pi / 4 * i) * s * 0.48,
            )
            for i in range(8)
        ],
    )


def _star5(d: ImageDraw.ImageDraw, s: int) -> None:
    _poly(d, star_points(s / 2, s / 2, s * 0.49, s * 0.2))


def _star8(d: ImageDraw.ImageDraw, s: int) -> None:
    _poly(d, star_points(s / 2, s / 2, s * 0.49, s * 0.28, points=8))


def _cross(d: ImageDraw.ImageDraw, s: int) -> None:
    a, b = s * 0.33, s * 0.67
    _poly(
        d,
        [
            (a, s * 0.05),
            (b, s * 0.05),
            (b, a),
            (s * 0.95, a),
            (s * 0.95, b),
            (b, b),
            (b, s * 0.95),
            (a, s * 0.95),
            (a, b),
            (s * 0.05, b),
            (s * 0.05, a),
            (a, a),
        ],
    )


def _shield(d: ImageDraw.ImageDraw, s: int) -> None:
    d.rounded_rectangle((s * 0.08, s * 0.06, s * 0.92, s * 0.5), radius=s * 0.1, fill=255)
    _poly(d, [(s * 0.08, s * 0.38), (s * 0.92, s * 0.38), (s * 0.5, s * 0.97)])


def _heart(d: ImageDraw.ImageDraw, s: int) -> None:
    _poly(d, heart_points(s / 2, s * 0.52, s * 0.47, steps=48))


def _leaf(d: ImageDraw.ImageDraw, s: int) -> None:
    base_x, base_y = s * 0.40, s * 0.86
    tip_x, tip_y = s * 0.60, s * 0.12
    axis_len = math.hypot(tip_x - base_x, tip_y - base_y)
    ux = (tip_x - base_x) / axis_len
    uy = (tip_y - base_y) / axis_len
    vx, vy = -uy, ux
    pts: list[Point] = []
    steps = 36
    for i in range(steps + 1):
        t = i / steps
        w = s * 0.30 * math.sin(math.pi * t**0.92) ** 0.72
        pts.append((base_x + ux * axis_len * t - vx * w, base_y + uy * axis_len * t - vy * w))
    for i in range(steps, -1, -1):
        t = i / steps
        w = s * 0.30 * 0.82 * math.sin(math.pi * t**0.92) ** 0.72
        pts.append((base_x + ux * axis_len * t + vx * w, base_y + uy * axis_len * t + vy * w))
    _poly(d, pts)
    stem_w = max(2, round(s * 0.045))
    stem_x = base_x - ux * s * 0.12
    stem_y = base_y - uy * s * 0.12
    d.line((base_x, base_y, stem_x, stem_y), fill=255, width=stem_w)
    _circle(d, stem_x, stem_y, stem_w / 2)
    _circle(d, base_x, base_y, stem_w / 2)


def _flower(d: ImageDraw.ImageDraw, s: int) -> None:
    cx, cy = s / 2, s / 2
    for k in range(6):
        angle = -math.pi / 2 + k * math.pi / 3
        dx, dy = math.cos(angle), math.sin(angle)
        px, py = -dy, dx
        petal_x = cx + dx * s * 0.27
        petal_y = cy + dy * s * 0.27
        pts: list[Point] = []
        for i in range(24):
            theta = 2 * math.pi * i / 24
            along = math.cos(theta) * s * 0.20
            across = math.sin(theta) * s * 0.11
            pts.append((petal_x + dx * along + px * across, petal_y + dy * along + py * across))
        _poly(d, pts)
    _circle(d, cx, cy, s * 0.155)
    _circle(d, cx, cy, s * 0.105, 0)
    _circle(d, cx, cy, s * 0.045)


def _cloud(d: ImageDraw.ImageDraw, s: int) -> None:
    _circle(d, s * 0.3, s * 0.58, s * 0.22)
    _circle(d, s * 0.5, s * 0.42, s * 0.27)
    _circle(d, s * 0.7, s * 0.58, s * 0.22)
    d.rounded_rectangle((s * 0.1, s * 0.52, s * 0.9, s * 0.82), radius=s * 0.14, fill=255)


def _sun(d: ImageDraw.ImageDraw, s: int) -> None:
    _circle(d, s / 2, s / 2, s * 0.27)
    for i in range(12):
        angle = i * math.pi / 6
        x1, y1 = s / 2 + math.cos(angle) * s * 0.34, s / 2 + math.sin(angle) * s * 0.34
        x2, y2 = s / 2 + math.cos(angle) * s * 0.48, s / 2 + math.sin(angle) * s * 0.48
        dx, dy = -math.sin(angle) * s * 0.045, math.cos(angle) * s * 0.045
        _poly(d, [(x1 + dx, y1 + dy), (x2, y2), (x1 - dx, y1 - dy)])


def _moon(d: ImageDraw.ImageDraw, s: int) -> None:
    _circle(d, s * 0.5, s * 0.52, s * 0.45)
    _circle(d, s * 0.68, s * 0.36, s * 0.38, 0)


def _snowflake(d: ImageDraw.ImageDraw, s: int) -> None:
    width = max(2, round(s * 0.045))
    for i in range(6):
        angle = i * math.pi / 3
        x2, y2 = s / 2 + math.cos(angle) * s * 0.47, s / 2 + math.sin(angle) * s * 0.47
        d.line((s / 2, s / 2, x2, y2), fill=255, width=width)
        for t in (0.55, 0.78):
            bx = s / 2 + math.cos(angle) * s * 0.47 * t
            by = s / 2 + math.sin(angle) * s * 0.47 * t
            for sign in (-1, 1):
                ba = angle + sign * math.pi / 4
                d.line((bx, by, bx + math.cos(ba) * s * 0.12, by + math.sin(ba) * s * 0.12), fill=255, width=width)
    _circle(d, s / 2, s / 2, s * 0.08)


def _wave(d: ImageDraw.ImageDraw, s: int) -> None:
    def band(spine: list[tuple[float, float, float]]) -> None:
        left: list[Point] = []
        right: list[Point] = []
        for i, (fx, fy, fw) in enumerate(spine):
            px, py, _ = spine[max(i - 1, 0)]
            nx, ny, _ = spine[min(i + 1, len(spine) - 1)]
            tx, ty = nx - px, ny - py
            norm = math.hypot(tx, ty) or 1.0
            ox, oy = -ty / norm * fw, tx / norm * fw
            left.append((s * (fx + ox), s * (fy + oy)))
            right.append((s * (fx - ox), s * (fy - oy)))
        _poly(d, left + list(reversed(right)))

    band(
        [
            (0.97, 0.76, 0.018),
            (0.80, 0.68, 0.06),
            (0.63, 0.58, 0.095),
            (0.49, 0.47, 0.115),
            (0.38, 0.35, 0.12),
            (0.29, 0.24, 0.105),
            (0.23, 0.16, 0.08),
            (0.16, 0.17, 0.055),
            (0.14, 0.26, 0.03),
        ]
    )
    band(
        [
            (0.16, 0.86, 0.012),
            (0.34, 0.90, 0.035),
            (0.56, 0.92, 0.04),
            (0.78, 0.93, 0.028),
            (0.94, 0.92, 0.01),
        ]
    )



def _drop(d: ImageDraw.ImageDraw, s: int) -> None:
    pts: list[Point] = []
    steps = 48
    for i in range(steps + 1):
        u = i / steps
        if u < 0.62:
            half = s * 0.35 * math.sin(math.pi / 2 * (u / 0.62) ** 1.2) ** 0.9
        else:
            v = (u - 0.62) / 0.38
            half = s * 0.35 * math.sqrt(max(0.0, 1 - v * v))
        cx = s * (0.5 + 0.05 * (1 - u) ** 3)
        pts.append((cx + half, s * (0.03 + 0.94 * u)))
    for i in range(steps, -1, -1):
        u = i / steps
        if u < 0.62:
            half = s * 0.35 * math.sin(math.pi / 2 * (u / 0.62) ** 1.2) ** 0.9
        else:
            v = (u - 0.62) / 0.38
            half = s * 0.35 * math.sqrt(max(0.0, 1 - v * v))
        cx = s * (0.5 + 0.05 * (1 - u) ** 3)
        pts.append((cx - half, s * (0.03 + 0.94 * u)))
    _poly(d, pts)


def _planet(d: ImageDraw.ImageDraw, s: int) -> None:
    _circle(d, s * 0.48, s * 0.46, s * 0.32)
    d.ellipse((s * 0.04, s * 0.47, s * 0.96, s * 0.93), outline=255, width=max(2, round(s * 0.07)))
    _circle(d, s * 0.76, s * 0.2, s * 0.045)


def _cat(d, s: int) -> None:
    _poly(d, [(s * 0.14, s * 0.34), (s * 0.13, s * 0.04), (s * 0.36, s * 0.18), (s * 0.34, s * 0.30)])
    _poly(d, [(s * 0.86, s * 0.34), (s * 0.87, s * 0.04), (s * 0.64, s * 0.18), (s * 0.66, s * 0.30)])
    _ellipse(d, (s * 0.11, s * 0.20, s * 0.89, s * 0.97))
    _poly(d, [(s * 0.19, s * 0.24), (s * 0.18, s * 0.10), (s * 0.29, s * 0.17)], 0)
    _poly(d, [(s * 0.81, s * 0.24), (s * 0.82, s * 0.10), (s * 0.71, s * 0.17)], 0)
    _circle(d, s * 0.35, s * 0.52, s * 0.038, 0)
    _circle(d, s * 0.65, s * 0.52, s * 0.038, 0)
    _poly(d, [(s * 0.46, s * 0.67), (s * 0.54, s * 0.67), (s * 0.50, s * 0.76)], 0)
    width = max(2, round(s * 0.025))
    d.line((s * 0.16, s * 0.65, s * 0.38, s * 0.69), fill=0, width=width)
    d.line((s * 0.19, s * 0.75, s * 0.38, s * 0.75), fill=0, width=width)
    d.line((s * 0.84, s * 0.65, s * 0.62, s * 0.69), fill=0, width=width)
    d.line((s * 0.81, s * 0.75, s * 0.62, s * 0.75), fill=0, width=width)


def _bear(d, s: int) -> None:
    _circle(d, s * 0.21, s * 0.20, s * 0.145)
    _circle(d, s * 0.79, s * 0.20, s * 0.145)
    _ellipse(d, (s * 0.12, s * 0.17, s * 0.88, s * 0.96))
    _circle(d, s * 0.19, s * 0.18, s * 0.06, 0)
    _circle(d, s * 0.81, s * 0.18, s * 0.06, 0)
    _circle(d, s * 0.36, s * 0.46, s * 0.038, 0)
    _circle(d, s * 0.64, s * 0.46, s * 0.038, 0)
    _ellipse(d, (s * 0.36, s * 0.66, s * 0.64, s * 0.84), 0)
    _ellipse(d, (s * 0.44, s * 0.67, s * 0.56, s * 0.75))
    d.arc((s * 0.44, s * 0.72, s * 0.56, s * 0.82), 20, 160, fill=0, width=max(2, round(s * 0.03)))
    d.arc((s * 0.44, s * 0.72, s * 0.56, s * 0.82), 20, 160, fill=255, width=max(2, round(s * 0.018)))


def _bunny(d: ImageDraw.ImageDraw, s: int) -> None:
    _ellipse(d, (s * 0.22, s * 0.01, s * 0.43, s * 0.5))
    _ellipse(d, (s * 0.57, s * 0.01, s * 0.78, s * 0.5))
    _ellipse(d, (s * 0.17, s * 0.32, s * 0.83, s * 0.98))


def _fox(d, s: int) -> None:
    _poly(d, [(s * 0.06, s * 0.34), (s * 0.18, s * 0.02), (s * 0.38, s * 0.22)])
    _poly(d, [(s * 0.94, s * 0.34), (s * 0.82, s * 0.02), (s * 0.62, s * 0.22)])
    _poly(
        d,
        [
            (s * 0.12, s * 0.30),
            (s * 0.30, s * 0.20),
            (s * 0.50, s * 0.14),
            (s * 0.70, s * 0.20),
            (s * 0.88, s * 0.30),
            (s * 0.82, s * 0.46),
            (s * 0.88, s * 0.58),
            (s * 0.80, s * 0.70),
            (s * 0.84, s * 0.80),
            (s * 0.66, s * 0.88),
            (s * 0.50, s * 0.98),
            (s * 0.34, s * 0.88),
            (s * 0.16, s * 0.80),
            (s * 0.20, s * 0.70),
            (s * 0.12, s * 0.58),
            (s * 0.18, s * 0.46),
        ],
    )
    _poly(d, [(s * 0.16, s * 0.20), (s * 0.19, s * 0.07), (s * 0.29, s * 0.16)], 0)
    _poly(d, [(s * 0.84, s * 0.20), (s * 0.81, s * 0.07), (s * 0.71, s * 0.16)], 0)
    _circle(d, s * 0.36, s * 0.46, s * 0.036, 0)
    _circle(d, s * 0.64, s * 0.46, s * 0.036, 0)
    _poly(
        d,
        [(s * 0.29, s * 0.66), (s * 0.50, s * 0.57), (s * 0.71, s * 0.66), (s * 0.63, s * 0.83), (s * 0.50, s * 0.94), (s * 0.37, s * 0.83)],
        0,
    )
    _poly(d, [(s * 0.42, s * 0.79), (s * 0.58, s * 0.79), (s * 0.50, s * 0.93)])


def _owl(d, s: int) -> None:
    _poly(d, [(s * 0.20, s * 0.26), (s * 0.26, s * 0.06), (s * 0.40, s * 0.18)])
    _poly(d, [(s * 0.80, s * 0.26), (s * 0.74, s * 0.06), (s * 0.60, s * 0.18)])
    _ellipse(d, (s * 0.16, s * 0.14, s * 0.84, s * 0.98))
    _circle(d, s * 0.36, s * 0.38, s * 0.13, 0)
    _circle(d, s * 0.64, s * 0.38, s * 0.13, 0)
    _circle(d, s * 0.36, s * 0.38, s * 0.055)
    _circle(d, s * 0.64, s * 0.38, s * 0.055)
    _poly(d, [(s * 0.44, s * 0.52), (s * 0.56, s * 0.52), (s * 0.50, s * 0.64)], 0)


def _panda(d, s: int) -> None:
    _circle(d, s * 0.18, s * 0.18, s * 0.14)
    _circle(d, s * 0.82, s * 0.18, s * 0.14)
    _ellipse(d, (s * 0.10, s * 0.16, s * 0.90, s * 0.97))
    _circle(d, s * 0.17, s * 0.17, s * 0.06, 0)
    _circle(d, s * 0.83, s * 0.17, s * 0.06, 0)
    for cx, tilt in ((0.335, -0.85), (0.665, 0.85)):
        pts = []
        for i in range(25):
            angle = 2 * math.pi * i / 24
            x = s * 0.125 * math.cos(angle)
            y = s * 0.068 * math.sin(angle)
            pts.append((s * cx + x * math.cos(tilt) - y * math.sin(tilt), s * 0.50 + x * math.sin(tilt) + y * math.cos(tilt)))
        _poly(d, pts, 0)
    _circle(d, s * 0.335, s * 0.50, s * 0.034)
    _circle(d, s * 0.665, s * 0.50, s * 0.034)
    _ellipse(d, (s * 0.435, s * 0.71, s * 0.565, s * 0.80), 0)


def _fish(d, s: int) -> None:
    pts = []
    for i in range(25):
        t = i / 24
        pts.append((s * (0.04 + 0.64 * t), s * (0.52 - 0.27 * math.sin(math.pi * t))))
    for i in range(24, -1, -1):
        t = i / 24
        pts.append((s * (0.04 + 0.64 * t), s * (0.52 + 0.26 * math.sin(math.pi * t))))
    _poly(d, pts)
    _poly(d, [(s * 0.66, s * 0.44), (s * 0.95, s * 0.30), (s * 0.93, s * 0.44), (s * 0.83, s * 0.52), (s * 0.93, s * 0.60), (s * 0.95, s * 0.74), (s * 0.66, s * 0.62)])
    _poly(d, [(s * 0.34, s * 0.33), (s * 0.45, s * 0.15), (s * 0.55, s * 0.31)])
    _circle(d, s * 0.18, s * 0.48, s * 0.033, 0)
    d.arc((s * 0.22, s * 0.36, s * 0.38, s * 0.68), 90, 270, fill=0, width=max(2, round(s * 0.025)))


def _butterfly(d: ImageDraw.ImageDraw, s: int) -> None:
    _ellipse(d, (s * 0.08, s * 0.1, s * 0.5, s * 0.55))
    _ellipse(d, (s * 0.5, s * 0.1, s * 0.92, s * 0.55))
    _ellipse(d, (s * 0.13, s * 0.48, s * 0.48, s * 0.9))
    _ellipse(d, (s * 0.52, s * 0.48, s * 0.87, s * 0.9))
    _ellipse(d, (s * 0.45, s * 0.16, s * 0.55, s * 0.88))
    d.line((s * 0.48, s * 0.16, s * 0.36, s * 0.02), fill=255, width=max(2, round(s * 0.03)))
    d.line((s * 0.52, s * 0.16, s * 0.64, s * 0.02), fill=255, width=max(2, round(s * 0.03)))


def _paw(d: ImageDraw.ImageDraw, s: int) -> None:
    _ellipse(d, (s * 0.24, s * 0.4, s * 0.76, s * 0.96))
    for cx, cy in ((0.12, 0.26), (0.36, 0.1), (0.64, 0.1), (0.88, 0.26)):
        _circle(d, s * cx, s * cy, s * 0.12)


def _ladybug(d: ImageDraw.ImageDraw, s: int) -> None:
    _ellipse(d, (s * 0.12, s * 0.2, s * 0.88, s * 0.96))
    _ellipse(d, (s * 0.3, s * 0.08, s * 0.7, s * 0.4))
    d.line((s * 0.5, s * 0.28, s * 0.5, s * 0.92), fill=0, width=max(2, round(s * 0.035)))
    for cx, cy, r in ((0.32, 0.5, 0.07), (0.68, 0.5, 0.07), (0.3, 0.72, 0.06), (0.7, 0.72, 0.06), (0.5, 0.38, 0.05)):
        _circle(d, s * cx, s * cy, s * r, 0)
    _circle(d, s * 0.5, s * 0.14, s * 0.045, 0)


def _turtle(d, s: int) -> None:
    _poly(d, [(s * 0.09, s * 0.65), (s * 0.03, s * 0.72), (s * 0.09, s * 0.76)])
    d.rounded_rectangle((s * 0.20, s * 0.68, s * 0.34, s * 0.92), radius=s * 0.05, fill=255)
    d.rounded_rectangle((s * 0.52, s * 0.68, s * 0.66, s * 0.92), radius=s * 0.05, fill=255)
    pts = []
    for i in range(25):
        angle = math.pi - i * math.pi / 24
        pts.append((s * (0.43 + 0.35 * math.cos(angle)), s * (0.72 - 0.44 * math.sin(angle))))
    pts.append((s * 0.43, s * 0.72))
    _poly(d, pts)
    _circle(d, s * 0.84, s * 0.66, s * 0.11)
    rim_w = max(2, round(s * 0.02))
    d.arc((s * 0.13, s * 0.33, s * 0.73, s * 1.01), 185, 355, fill=0, width=rim_w)
    _circle(d, s * 0.88, s * 0.62, s * 0.028, 0)


def _penguin(d, s: int) -> None:
    _ellipse(d, (s * 0.21, s * 0.12, s * 0.79, s * 0.94))
    _poly(d, [(s * 0.37, s * 0.28), (s * 0.50, s * 0.05), (s * 0.63, s * 0.28)])
    _poly(d, [(s * 0.25, s * 0.36), (s * 0.13, s * 0.50), (s * 0.11, s * 0.74), (s * 0.19, s * 0.83), (s * 0.26, s * 0.62)])
    _poly(d, [(s * 0.75, s * 0.36), (s * 0.87, s * 0.50), (s * 0.89, s * 0.74), (s * 0.81, s * 0.83), (s * 0.74, s * 0.62)])
    _ellipse(d, (s * 0.34, s * 0.46, s * 0.66, s * 0.88), 0)
    _poly(d, [(s * 0.36, s * 0.84), (s * 0.22, s * 0.98), (s * 0.41, s * 0.99)])
    _poly(d, [(s * 0.64, s * 0.84), (s * 0.78, s * 0.98), (s * 0.59, s * 0.99)])
    _circle(d, s * 0.42, s * 0.30, s * 0.04, 0)
    _circle(d, s * 0.58, s * 0.30, s * 0.04, 0)
    _poly(d, [(s * 0.44, s * 0.36), (s * 0.56, s * 0.36), (s * 0.50, s * 0.47)], 0)


def _crown(d: ImageDraw.ImageDraw, s: int) -> None:
    _poly(
        d,
        [
            (s * 0.08, s * 0.78),
            (s * 0.1, s * 0.2),
            (s * 0.3, s * 0.5),
            (s * 0.5, s * 0.08),
            (s * 0.7, s * 0.5),
            (s * 0.9, s * 0.2),
            (s * 0.92, s * 0.78),
        ],
    )
    d.rounded_rectangle((s * 0.08, s * 0.7, s * 0.92, s * 0.92), radius=s * 0.05, fill=255)
    for cx, cy in ((0.1, 0.18), (0.5, 0.06), (0.9, 0.18)):
        _circle(d, s * cx, s * cy, s * 0.045)


def _cup(d, s: int) -> None:
    width = max(2, round(s * 0.06))
    d.arc((s * 0.12, s * 0.25, s * 0.44, s * 0.57), 60, 300, fill=255, width=width)
    d.arc((s * 0.56, s * 0.25, s * 0.88, s * 0.57), -120, 120, fill=255, width=width)
    d.polygon(
        [
            (s * 0.27, s * 0.18),
            (s * 0.73, s * 0.18),
            (s * 0.64, s * 0.62),
            (s * 0.36, s * 0.62),
        ],
        fill=255,
    )
    d.rectangle((s * 0.23, s * 0.09, s * 0.77, s * 0.2), fill=255)
    d.polygon(
        [
            (s * 0.43, s * 0.62),
            (s * 0.57, s * 0.62),
            (s * 0.59, s * 0.78),
            (s * 0.41, s * 0.78),
        ],
        fill=255,
    )
    d.rectangle((s * 0.28, s * 0.78, s * 0.72, s * 0.92), fill=255)


def _mask(d: ImageDraw.ImageDraw, s: int) -> None:
    _ellipse(d, (s * 0.05, s * 0.18, s * 0.95, s * 0.92))
    _ellipse(d, (s * 0.2, s * 0.36, s * 0.42, s * 0.58), 0)
    _ellipse(d, (s * 0.58, s * 0.36, s * 0.8, s * 0.58), 0)
    d.arc((s * 0.32, s * 0.52, s * 0.68, s * 0.84), 20, 160, fill=0, width=max(2, round(s * 0.03)))


def _rocket(d: ImageDraw.ImageDraw, s: int) -> None:
    _poly(d, [(s * 0.5, s * 0.02), (s * 0.72, s * 0.32), (s * 0.72, s * 0.72), (s * 0.6, s * 0.9), (s * 0.4, s * 0.9), (s * 0.28, s * 0.72), (s * 0.28, s * 0.32)])
    _poly(d, [(s * 0.28, s * 0.52), (s * 0.08, s * 0.9), (s * 0.28, s * 0.82)])
    _poly(d, [(s * 0.72, s * 0.52), (s * 0.92, s * 0.9), (s * 0.72, s * 0.82)])
    _circle(d, s * 0.5, s * 0.38, s * 0.1, 0)
    _circle(d, s * 0.5, s * 0.38, s * 0.06)


def _guitar(d, s: int) -> None:
    d.ellipse((s * 0.2, s * 0.38, s * 0.8, s * 0.98), fill=255)
    d.ellipse((s * 0.29, s * 0.29, s * 0.71, s * 0.71), fill=255)
    d.rectangle((s * 0.44, s * 0.05, s * 0.56, s * 0.52), fill=255)
    d.rounded_rectangle(
        (s * 0.415, s * 0.01, s * 0.585, s * 0.09), radius=s * 0.025, fill=255
    )
    d.ellipse((s * 0.44, s * 0.50, s * 0.56, s * 0.62), fill=0)
    d.rectangle((s * 0.43, s * 0.78, s * 0.57, s * 0.83), fill=0)
    d.rectangle((s * 0.47, s * 0.025, s * 0.53, s * 0.065), fill=0)


def _speech_bubble(d: ImageDraw.ImageDraw, s: int) -> None:
    d.rounded_rectangle((s * 0.06, s * 0.1, s * 0.94, s * 0.76), radius=s * 0.16, fill=255)
    _poly(d, [(s * 0.24, s * 0.7), (s * 0.34, s * 0.97), (s * 0.46, s * 0.72)])
    _circle(d, s * 0.3, s * 0.42, s * 0.035, 0)
    _circle(d, s * 0.5, s * 0.42, s * 0.035, 0)
    _circle(d, s * 0.7, s * 0.42, s * 0.035, 0)


def _puzzle(d, s: int) -> None:
    d.rounded_rectangle(
        (s * 0.15, s * 0.24, s * 0.85, s * 0.92), radius=s * 0.07, fill=255
    )
    d.ellipse((s * 0.395, s * 0.135, s * 0.605, s * 0.345), fill=255)
    d.ellipse((s * 0.755, s * 0.485, s * 0.945, s * 0.675), fill=0)


def _gift(d, s: int) -> None:
    d.rectangle((s * 0.13, s * 0.42, s * 0.87, s * 0.95), fill=255)
    d.rounded_rectangle(
        (s * 0.07, s * 0.3, s * 0.93, s * 0.45), radius=s * 0.03, fill=255
    )
    d.rectangle((s * 0.44, s * 0.3, s * 0.56, s * 0.95), fill=0)
    d.ellipse((s * 0.15, s * 0.09, s * 0.47, s * 0.34), fill=255)
    d.ellipse((s * 0.53, s * 0.09, s * 0.85, s * 0.34), fill=255)
    d.ellipse((s * 0.44, s * 0.15, s * 0.56, s * 0.27), fill=255)
    d.ellipse((s * 0.24, s * 0.16, s * 0.4, s * 0.255), fill=0)
    d.ellipse((s * 0.6, s * 0.16, s * 0.76, s * 0.255), fill=0)


def _tree(d: ImageDraw.ImageDraw, s: int) -> None:
    _rect(d, (s * 0.44, s * 0.72, s * 0.56, s * 0.97))
    _poly(d, [(s * 0.5, s * 0.02), (s * 0.82, s * 0.44), (s * 0.18, s * 0.44)])
    _poly(d, [(s * 0.5, s * 0.22), (s * 0.9, s * 0.64), (s * 0.1, s * 0.64)])
    _poly(d, [(s * 0.5, s * 0.42), (s * 0.97, s * 0.82), (s * 0.03, s * 0.82)])


def _pumpkin(d: ImageDraw.ImageDraw, s: int) -> None:
    _ellipse(d, (s * 0.06, s * 0.16, s * 0.94, s * 0.92))
    d.rounded_rectangle((s * 0.45, s * 0.01, s * 0.55, s * 0.18), radius=s * 0.02, fill=255)
    for x in (0.32, 0.5, 0.68):
        d.arc((s * (x - 0.12), s * 0.2, s * (x + 0.12), s * 0.88), 90, 270, fill=0, width=max(2, round(s * 0.022)))
    _poly(d, [(s * 0.38, s * 0.6), (s * 0.62, s * 0.6), (s * 0.5, s * 0.7)], 0)
    _poly(d, [(s * 0.3, s * 0.48), (s * 0.42, s * 0.56), (s * 0.3, s * 0.58)], 0)
    _poly(d, [(s * 0.7, s * 0.48), (s * 0.58, s * 0.56), (s * 0.7, s * 0.58)], 0)


def _squircle(d: ImageDraw.ImageDraw, s: int) -> None:
    pts: list[Point] = []
    for i in range(96):
        angle = 2 * math.pi * i / 96
        c, sn = math.cos(angle), math.sin(angle)
        x = math.copysign(abs(c) ** 0.5, c)
        y = math.copysign(abs(sn) ** 0.5, sn)
        pts.append((s * (0.5 + 0.47 * x), s * (0.5 + 0.47 * y)))
    _poly(d, pts)


def _burst(d: ImageDraw.ImageDraw, s: int) -> None:
    _poly(d, star_points(s / 2, s / 2, s * 0.49, s * 0.3, points=12))


def _clover(d: ImageDraw.ImageDraw, s: int) -> None:
    stem_w = max(2, round(s * 0.055))
    d.line(
        [(s * 0.50, s * 0.42), (s * 0.52, s * 0.60), (s * 0.56, s * 0.78), (s * 0.61, s * 0.94)],
        fill=255,
        width=stem_w,
        joint="curve",
    )
    _circle(d, s * 0.61, s * 0.94, stem_w / 2)
    for cx, cy in ((0.35, 0.27), (0.65, 0.27), (0.35, 0.57), (0.65, 0.57)):
        _circle(d, s * cx, s * cy, s * 0.19)
    _circle(d, s * 0.5, s * 0.42, s * 0.13)


def _cactus(d: ImageDraw.ImageDraw, s: int) -> None:
    d.rounded_rectangle((s * 0.38, s * 0.12, s * 0.62, s * 0.94), radius=s * 0.12, fill=255)
    d.rounded_rectangle((s * 0.17, s * 0.4, s * 0.43, s * 0.53), radius=s * 0.06, fill=255)
    d.rounded_rectangle((s * 0.17, s * 0.4, s * 0.3, s * 0.72), radius=s * 0.06, fill=255)
    d.rounded_rectangle((s * 0.57, s * 0.3, s * 0.83, s * 0.43), radius=s * 0.06, fill=255)
    d.rounded_rectangle((s * 0.7, s * 0.3, s * 0.83, s * 0.64), radius=s * 0.06, fill=255)


def _frog(d: ImageDraw.ImageDraw, s: int) -> None:
    _circle(d, s * 0.25, s * 0.23, s * 0.15)
    _circle(d, s * 0.75, s * 0.23, s * 0.15)
    _ellipse(d, (s * 0.06, s * 0.26, s * 0.94, s * 0.92))
    _ellipse(d, (s * 0.38, s * 0.52, s * 0.62, s * 0.66), 0)
    _circle(d, s * 0.25, s * 0.23, s * 0.045, 0)
    _circle(d, s * 0.75, s * 0.23, s * 0.045, 0)
    d.arc((s * 0.32, s * 0.5, s * 0.68, s * 0.82), 20, 160, fill=0, width=max(2, round(s * 0.025)))


def _whale(d, s: int) -> None:
    _poly(
        d,
        [
            (s * 0.06, s * 0.64),
            (s * 0.04, s * 0.55),
            (s * 0.06, s * 0.44),
            (s * 0.10, s * 0.34),
            (s * 0.20, s * 0.27),
            (s * 0.38, s * 0.26),
            (s * 0.56, s * 0.34),
            (s * 0.70, s * 0.44),
            (s * 0.82, s * 0.52),
            (s * 0.82, s * 0.62),
            (s * 0.66, s * 0.72),
            (s * 0.48, s * 0.82),
            (s * 0.28, s * 0.84),
            (s * 0.12, s * 0.74),
        ],
    )
    _poly(d, [(s * 0.80, s * 0.51), (s * 0.97, s * 0.32), (s * 0.89, s * 0.57), (s * 0.97, s * 0.76), (s * 0.80, s * 0.63)])
    width = max(2, round(s * 0.024))
    d.arc((s * 0.07, s * 0.46, s * 0.32, s * 0.70), 20, 160, fill=0, width=width)
    d.arc((s * 0.30, s * 0.52, s * 0.72, s * 0.78), 20, 160, fill=0, width=width)
    _poly(d, [(s * 0.35, s * 0.70), (s * 0.28, s * 0.90), (s * 0.47, s * 0.79)])
    _circle(d, s * 0.20, s * 0.50, s * 0.032, 0)


def _anchor(d: ImageDraw.ImageDraw, s: int) -> None:
    width = max(3, round(s * 0.065))
    d.ellipse((s * 0.4, s * 0.03, s * 0.6, s * 0.23), outline=255, width=width)
    _rect(d, (s * 0.465, s * 0.22, s * 0.535, s * 0.9))
    _rect(d, (s * 0.28, s * 0.35, s * 0.72, s * 0.43))
    d.arc((s * 0.12, s * 0.38, s * 0.88, s * 0.98), 20, 160, fill=255, width=width)
    _poly(d, [(s * 0.12, s * 0.78), (s * 0.04, s * 0.66), (s * 0.18, s * 0.64)])
    _poly(d, [(s * 0.88, s * 0.78), (s * 0.96, s * 0.66), (s * 0.82, s * 0.64)])
    _circle(d, s * 0.5, s * 0.13, s * 0.035, 0)


def _music_note(d: ImageDraw.ImageDraw, s: int) -> None:
    _rect(d, (s * 0.55, s * 0.1, s * 0.64, s * 0.72))
    _ellipse(d, (s * 0.26, s * 0.62, s * 0.6, s * 0.83))
    _poly(d, [(s * 0.62, s * 0.1), (s * 0.82, s * 0.2), (s * 0.82, s * 0.34), (s * 0.62, s * 0.25)])
    _ellipse(d, (s * 0.3, s * 0.66, s * 0.42, s * 0.8), 0)


def _elephant(d, s: int) -> None:
    d.rounded_rectangle((s * 0.24, s * 0.60, s * 0.37, s * 0.97), radius=s * 0.04, fill=255)
    d.rounded_rectangle((s * 0.63, s * 0.60, s * 0.76, s * 0.97), radius=s * 0.04, fill=255)
    _ellipse(d, (s * 0.20, s * 0.26, s * 0.90, s * 0.72))
    _ellipse(d, (s * 0.04, s * 0.14, s * 0.48, s * 0.72))
    width = max(2, round(s * 0.11))
    trunk = [(s * 0.11, s * 0.48), (s * 0.07, s * 0.66), (s * 0.09, s * 0.84), (s * 0.19, s * 0.90), (s * 0.24, s * 0.82)]
    d.line(trunk, fill=255, width=width, joint="curve")
    for cx, cy in ((0.11, 0.48), (0.07, 0.66), (0.09, 0.84), (0.19, 0.90), (0.24, 0.82)):
        _circle(d, s * cx, s * cy, width / 2)
    _ellipse(d, (s * 0.325, s * 0.38, s * 0.455, s * 0.58), 0)
    _poly(d, [(s * 0.22, s * 0.55), (s * 0.29, s * 0.58), (s * 0.20, s * 0.68)], 0)
    _circle(d, s * 0.15, s * 0.33, s * 0.03, 0)


def _duck(d: ImageDraw.ImageDraw, s: int) -> None:
    _ellipse(d, (s * 0.14, s * 0.48, s * 0.88, s * 0.88))
    _poly(d, [(s * 0.78, s * 0.58), (s * 0.97, s * 0.38), (s * 0.94, s * 0.66)])
    _ellipse(d, (s * 0.16, s * 0.3, s * 0.44, s * 0.74))
    _circle(d, s * 0.28, s * 0.32, s * 0.2)
    _poly(d, [(s * 0.14, s * 0.26), (s * 0.0, s * 0.34), (s * 0.02, s * 0.46), (s * 0.16, s * 0.44)])
    _ellipse(d, (s * 0.4, s * 0.58, s * 0.7, s * 0.8), 0)
    _circle(d, s * 0.24, s * 0.28, s * 0.03, 0)


def _snail(d: ImageDraw.ImageDraw, s: int) -> None:
    d.rounded_rectangle((s * 0.04, s * 0.68, s * 0.96, s * 0.9), radius=s * 0.11, fill=255)
    _ellipse(d, (s * 0.6, s * 0.3, s * 0.84, s * 0.76))
    _circle(d, s * 0.72, s * 0.3, s * 0.14)
    _circle(d, s * 0.38, s * 0.46, s * 0.3)
    spiral: list[Point] = []
    for i in range(41):
        t = i / 40
        angle = t * math.pi * 4 + 0.6
        radius = s * (0.23 * (1 - t) + 0.02)
        spiral.append((s * 0.38 + math.cos(angle) * radius, s * 0.46 + math.sin(angle) * radius))
    d.line(spiral, fill=0, width=max(2, round(s * 0.028)))
    width = max(2, round(s * 0.035))
    d.line((s * 0.68, s * 0.2, s * 0.62, s * 0.09), fill=255, width=width)
    d.line((s * 0.76, s * 0.2, s * 0.82, s * 0.09), fill=255, width=width)
    _circle(d, s * 0.62, s * 0.08, s * 0.045)
    _circle(d, s * 0.82, s * 0.08, s * 0.045)


def _dog(d, s: int) -> None:
    _poly(d, [(s * 0.28, s * 0.14), (s * 0.10, s * 0.20), (s * 0.05, s * 0.48), (s * 0.10, s * 0.76), (s * 0.22, s * 0.82), (s * 0.29, s * 0.68), (s * 0.30, s * 0.38)])
    _poly(d, [(s * 0.72, s * 0.14), (s * 0.90, s * 0.20), (s * 0.95, s * 0.48), (s * 0.90, s * 0.76), (s * 0.78, s * 0.82), (s * 0.71, s * 0.68), (s * 0.70, s * 0.38)])
    _poly(d, [(s * 0.13, s * 0.34), (s * 0.09, s * 0.48), (s * 0.11, s * 0.64), (s * 0.16, s * 0.62), (s * 0.17, s * 0.42)], 0)
    _poly(d, [(s * 0.87, s * 0.34), (s * 0.91, s * 0.48), (s * 0.89, s * 0.64), (s * 0.84, s * 0.62), (s * 0.83, s * 0.42)], 0)
    _ellipse(d, (s * 0.18, s * 0.14, s * 0.82, s * 0.95))
    _circle(d, s * 0.36, s * 0.44, s * 0.038, 0)
    _circle(d, s * 0.64, s * 0.44, s * 0.038, 0)
    _ellipse(d, (s * 0.34, s * 0.60, s * 0.66, s * 0.86), 0)
    _ellipse(d, (s * 0.43, s * 0.62, s * 0.57, s * 0.74))
    d.arc((s * 0.44, s * 0.70, s * 0.56, s * 0.84), 20, 160, fill=255, width=max(2, round(s * 0.02)))


def _hedgehog(d, s: int) -> None:
    d.rounded_rectangle((s * 0.24, s * 0.86, s * 0.36, s * 0.98), radius=s * 0.04, fill=255)
    d.rounded_rectangle((s * 0.54, s * 0.86, s * 0.66, s * 0.98), radius=s * 0.04, fill=255)
    pts = []
    for i in range(21):
        angle = math.pi - i * math.pi * 0.82 / 20
        scale = 1.0 if i % 2 == 0 else 0.84
        pts.append((s * (0.40 + 0.36 * scale * math.cos(angle)), s * (0.80 - 0.52 * scale * math.sin(angle))))
    pts.extend([(s * 0.94, s * 0.62), (s * 0.80, s * 0.78), (s * 0.62, s * 0.88), (s * 0.38, s * 0.92), (s * 0.16, s * 0.88), (s * 0.04, s * 0.82)])
    _poly(d, pts)
    _circle(d, s * 0.73, s * 0.61, s * 0.032, 0)
    _poly(d, [(s * 0.85, s * 0.62), (s * 0.90, s * 0.645), (s * 0.85, s * 0.68)], 0)
    width = max(2, round(s * 0.02))
    d.line((s * 0.16, s * 0.60, s * 0.26, s * 0.47), fill=0, width=width)
    d.line((s * 0.30, s * 0.52, s * 0.34, s * 0.39), fill=0, width=width)
    d.line((s * 0.44, s * 0.48, s * 0.52, s * 0.40), fill=0, width=width)


def _deer(d: ImageDraw.ImageDraw, s: int) -> None:
    width = max(2, round(s * 0.035))
    d.line([(s * 0.36, s * 0.3), (s * 0.24, s * 0.16), (s * 0.14, s * 0.06)], fill=255, width=width)
    d.line([(s * 0.64, s * 0.3), (s * 0.76, s * 0.16), (s * 0.86, s * 0.06)], fill=255, width=width)
    d.line((s * 0.28, s * 0.2, s * 0.3, s * 0.05), fill=255, width=width)
    d.line((s * 0.72, s * 0.2, s * 0.7, s * 0.05), fill=255, width=width)
    d.line((s * 0.19, s * 0.11, s * 0.06, s * 0.1), fill=255, width=width)
    d.line((s * 0.81, s * 0.11, s * 0.94, s * 0.1), fill=255, width=width)
    _ellipse(d, (s * 0.08, s * 0.3, s * 0.34, s * 0.48))
    _ellipse(d, (s * 0.66, s * 0.3, s * 0.92, s * 0.48))
    _ellipse(d, (s * 0.28, s * 0.24, s * 0.72, s * 0.92))
    _circle(d, s * 0.4, s * 0.44, s * 0.035, 0)
    _circle(d, s * 0.6, s * 0.44, s * 0.035, 0)
    _ellipse(d, (s * 0.38, s * 0.64, s * 0.62, s * 0.86), 0)
    _ellipse(d, (s * 0.42, s * 0.66, s * 0.58, s * 0.76))


def _shark(d, s: int) -> None:
    _ellipse(d, (s * 0.12, s * 0.32, s * 0.76, s * 0.74))
    _poly(d, [(s * 0.34, s * 0.44), (s * 0.16, s * 0.53), (s * 0.34, s * 0.62)])
    _poly(d, [(s * 0.76, s * 0.44), (s * 0.98, s * 0.20), (s * 0.92, s * 0.48), (s * 0.86, s * 0.54), (s * 0.96, s * 0.74), (s * 0.76, s * 0.64)])
    _poly(d, [(s * 0.42, s * 0.38), (s * 0.52, s * 0.22), (s * 0.60, s * 0.40)])
    _poly(d, [(s * 0.34, s * 0.66), (s * 0.42, s * 0.88), (s * 0.54, s * 0.68)])
    _circle(d, s * 0.24, s * 0.48, s * 0.033, 0)
    d.arc((s * 0.38, s * 0.40, s * 0.49, s * 0.66), 90, 270, fill=0, width=max(2, round(s * 0.018)))


def _koala(d: ImageDraw.ImageDraw, s: int) -> None:
    _circle(d, s * 0.16, s * 0.28, s * 0.17)
    _circle(d, s * 0.84, s * 0.28, s * 0.17)
    _ellipse(d, (s * 0.16, s * 0.14, s * 0.84, s * 0.96))
    _circle(d, s * 0.16, s * 0.28, s * 0.09, 0)
    _circle(d, s * 0.84, s * 0.28, s * 0.09, 0)
    _circle(d, s * 0.32, s * 0.46, s * 0.04, 0)
    _circle(d, s * 0.68, s * 0.46, s * 0.04, 0)
    _ellipse(d, (s * 0.43, s * 0.38, s * 0.57, s * 0.68), 0)


def _mushroom(d: ImageDraw.ImageDraw, s: int) -> None:
    _poly(d, [(s * 0.415, s * 0.48), (s * 0.585, s * 0.48), (s * 0.62, s * 0.88), (s * 0.38, s * 0.88)])
    _ellipse(d, (s * 0.36, s * 0.80, s * 0.64, s * 0.97))
    cap: list[Point] = []
    for i in range(25):
        angle = math.pi - i * math.pi / 24
        cap.append((s * (0.5 + 0.46 * math.cos(angle)), s * (0.46 - 0.36 * math.sin(angle))))
    cap.extend([(s * 0.96, s * 0.52), (s * 0.04, s * 0.52)])
    _poly(d, cap)
    for cx, cy, r in ((0.30, 0.28, 0.065), (0.55, 0.20, 0.05), (0.72, 0.33, 0.055)):
        _circle(d, s * cx, s * cy, s * r, 0)
    skirt: list[Point] = []
    for i in range(13):
        t = -1 + i / 6
        skirt.append((s * (0.5 + 0.11 * t), s * (0.58 + 0.045 * (1 - t * t))))
    d.line(skirt, fill=0, width=max(2, round(s * 0.022)), joint="curve")


def _rainbow(d: ImageDraw.ImageDraw, s: int) -> None:
    outer: list[Point] = []
    inner: list[Point] = []
    for i in range(25):
        angle = math.pi - i * math.pi / 24
        outer.append((s * (0.5 + 0.46 * math.cos(angle)), s * (0.66 - 0.42 * math.sin(angle))))
        inner.append((s * (0.5 + 0.2 * math.cos(angle)), s * (0.66 - 0.18 * math.sin(angle))))
    _poly(d, outer + list(reversed(inner)))
    d.arc((s * 0.125, s * 0.315, s * 0.875, s * 1.005), 180, 360, fill=0, width=max(2, round(s * 0.025)))
    d.arc((s * 0.215, s * 0.405, s * 0.785, s * 0.915), 180, 360, fill=0, width=max(2, round(s * 0.025)))
    _circle(d, s * 0.12, s * 0.74, s * 0.13)
    _circle(d, s * 0.24, s * 0.78, s * 0.11)
    _circle(d, s * 0.88, s * 0.74, s * 0.13)
    _circle(d, s * 0.76, s * 0.78, s * 0.11)
    d.rounded_rectangle((s * 0.02, s * 0.68, s * 0.3, s * 0.88), radius=s * 0.09, fill=255)
    d.rounded_rectangle((s * 0.7, s * 0.68, s * 0.98, s * 0.88), radius=s * 0.09, fill=255)


def _acorn(d: ImageDraw.ImageDraw, s: int) -> None:
    _ellipse(d, (s * 0.22, s * 0.34, s * 0.78, s * 0.88))
    _poly(d, [(s * 0.34, s * 0.78), (s * 0.66, s * 0.78), (s * 0.5, s * 0.99)])
    _ellipse(d, (s * 0.14, s * 0.16, s * 0.86, s * 0.52))
    _rect(d, (s * 0.14, s * 0.4, s * 0.86, s * 0.46), 0)
    _poly(d, [(s * 0.46, s * 0.18), (s * 0.58, s * 0.03), (s * 0.66, s * 0.06), (s * 0.56, s * 0.2)])
    for cx, cy in ((0.32, 0.3), (0.5, 0.26), (0.68, 0.3)):
        _circle(d, s * cx, s * cy, s * 0.025, 0)


def _mountain(d: ImageDraw.ImageDraw, s: int) -> None:
    _poly(d, [(s * 0.42, s * 0.92), (s * 0.66, s * 0.34), (s * 0.92, s * 0.92)])
    _poly(d, [(s * 0.06, s * 0.92), (s * 0.38, s * 0.18), (s * 0.68, s * 0.92)])
    _poly(
        d,
        [(s * 0.34, s * 0.32), (s * 0.38, s * 0.18), (s * 0.43, s * 0.32), (s * 0.4, s * 0.28), (s * 0.38, s * 0.34), (s * 0.36, s * 0.28)],
        0,
    )


def _shell(d: ImageDraw.ImageDraw, s: int) -> None:
    pts: list[Point] = []
    for i in range(25):
        angle = math.pi - i * math.pi / 24
        pts.append((s * (0.5 + 0.40 * math.cos(angle)), s * (0.78 - 0.56 * math.sin(angle))))
    pts.extend([(s * 0.62, s * 0.84), (s * 0.5, s * 0.88), (s * 0.38, s * 0.84)])
    _poly(d, pts)
    for i in range(1, 10):
        angle = math.pi - i * math.pi / 10
        _circle(
            d,
            s * (0.5 + 0.40 * math.cos(angle)),
            s * (0.78 - 0.56 * math.sin(angle)),
            s * 0.06,
        )
    _poly(d, [(s * 0.41, s * 0.80), (s * 0.59, s * 0.80), (s * 0.57, s * 0.93), (s * 0.43, s * 0.93)])
    for deg in (30, 60, 90, 120, 150):
        angle = math.radians(deg)
        x1 = s * (0.5 + 0.07 * math.cos(angle))
        y1 = s * (0.78 - 0.07 * math.sin(angle))
        x2 = s * (0.5 + 0.33 * math.cos(angle))
        y2 = s * (0.78 - 0.46 * math.sin(angle))
        d.line((x1, y1, x2, y2), fill=0, width=max(2, round(s * 0.018)))


def _tulip(d: ImageDraw.ImageDraw, s: int) -> None:
    stem_w = max(2, round(s * 0.045))
    for bx, by, tx, ty, width in (
        (0.49, 0.90, 0.13, 0.47, 0.07),
        (0.51, 0.94, 0.87, 0.52, 0.07),
    ):
        axis_len = math.hypot(tx - bx, ty - by)
        ux, uy = (tx - bx) / axis_len, (ty - by) / axis_len
        vx, vy = -uy, ux
        pts: list[Point] = []
        for i in range(25):
            t = i / 24
            w = width * math.sin(math.pi * t) ** 0.8
            pts.append((s * (bx + (tx - bx) * t - vx * w), s * (by + (ty - by) * t - vy * w)))
        for i in range(24, -1, -1):
            t = i / 24
            w = width * math.sin(math.pi * t) ** 0.8
            pts.append((s * (bx + (tx - bx) * t + vx * w), s * (by + (ty - by) * t + vy * w)))
        _poly(d, pts)
    d.line((s * 0.5, s * 0.62, s * 0.5, s * 0.96), fill=255, width=stem_w)
    cup: list[Point] = []
    for pcx, top, base, hw in ((0.27, 0.20, 0.34, 0.11), (0.50, 0.10, 0.36, 0.13), (0.73, 0.20, 0.34, 0.11)):
        for i in range(9):
            angle = math.pi - i * math.pi / 8
            cup.append((s * (pcx + hw * math.cos(angle)), s * (base - (base - top) * math.sin(angle))))
    cup.extend(
        [
            (s * 0.80, s * 0.44),
            (s * 0.74, s * 0.56),
            (s * 0.62, s * 0.64),
            (s * 0.50, s * 0.66),
            (s * 0.38, s * 0.64),
            (s * 0.26, s * 0.56),
            (s * 0.20, s * 0.44),
        ]
    )
    _poly(d, cup)
    d.line(
        [(s * 0.375, s * 0.37), (s * 0.38, s * 0.46), (s * 0.39, s * 0.53)],
        fill=0,
        width=max(2, round(s * 0.018)),
        joint="curve",
    )
    d.line(
        [(s * 0.625, s * 0.37), (s * 0.62, s * 0.46), (s * 0.61, s * 0.53)],
        fill=0,
        width=max(2, round(s * 0.018)),
        joint="curve",
    )


def _sprout(d: ImageDraw.ImageDraw, s: int) -> None:
    mound: list[Point] = []
    for i in range(17):
        angle = math.pi - i * math.pi / 16
        mound.append((s * (0.5 + 0.34 * math.cos(angle)), s * (0.90 - 0.12 * math.sin(angle))))
    mound.extend([(s * 0.84, s * 0.94), (s * 0.16, s * 0.94)])
    _poly(d, mound)
    _poly(d, [(s * 0.24, s * 0.88), (s * 0.23, s * 0.72), (s * 0.31, s * 0.87)])
    _poly(d, [(s * 0.35, s * 0.87), (s * 0.34, s * 0.75), (s * 0.41, s * 0.86)])
    _poly(d, [(s * 0.65, s * 0.87), (s * 0.72, s * 0.72), (s * 0.76, s * 0.88)])
    stem_w = max(2, round(s * 0.045))
    d.line(
        [(s * 0.50, s * 0.88), (s * 0.48, s * 0.74), (s * 0.47, s * 0.60), (s * 0.50, s * 0.46)],
        fill=255,
        width=stem_w,
        joint="curve",
    )
    _circle(d, s * 0.50, s * 0.46, stem_w / 2)
    for bx, by, tx, ty in ((0.50, 0.46, 0.15, 0.23), (0.50, 0.46, 0.85, 0.23)):
        axis_len = math.hypot(tx - bx, ty - by)
        ux, uy = (tx - bx) / axis_len, (ty - by) / axis_len
        vx, vy = -uy, ux
        pts: list[Point] = []
        for i in range(25):
            t = i / 24
            w = 0.115 * math.sin(math.pi * t) ** 0.75
            pts.append((s * (bx + (tx - bx) * t - vx * w), s * (by + (ty - by) * t - vy * w)))
        for i in range(24, -1, -1):
            t = i / 24
            w = 0.115 * math.sin(math.pi * t) ** 0.75
            pts.append((s * (bx + (tx - bx) * t + vx * w), s * (by + (ty - by) * t + vy * w)))
        _poly(d, pts)
        d.line(
            (s * (bx + (tx - bx) * 0.18), s * (by + (ty - by) * 0.18), s * (bx + (tx - bx) * 0.82), s * (by + (ty - by) * 0.82)),
            fill=0,
            width=max(2, round(s * 0.016)),
        )


def _volcano(d: ImageDraw.ImageDraw, s: int) -> None:
    _poly(d, [(s * 0.04, s * 0.95), (s * 0.34, s * 0.32), (s * 0.66, s * 0.32), (s * 0.96, s * 0.95)])
    _ellipse(d, (s * 0.38, s * 0.26, s * 0.62, s * 0.39), 0)
    for cx, cy, r in ((0.44, 0.27, 0.055), (0.52, 0.22, 0.07), (0.60, 0.26, 0.055)):
        _circle(d, s * cx, s * cy, s * r)


SHAPES: dict[str, Shape] = {
    "square": Shape("square", "Квадрат", "Геометрия", _square, True),
    "rounded": Shape("rounded", "Скруглённый квадрат", "Геометрия", _rounded),
    "circle": Shape("circle", "Круг", "Геометрия", _circle_shape),
    "capsule": Shape("capsule", "Капсула", "Геометрия", _capsule),
    "diamond": Shape("diamond", "Ромб", "Геометрия", _diamond),
    "triangle": Shape("triangle", "Треугольник", "Геометрия", _triangle),
    "hexagon": Shape("hexagon", "Шестиугольник", "Геометрия", _hexagon),
    "octagon": Shape("octagon", "Восьмиугольник", "Геометрия", _octagon),
    "star5": Shape("star5", "Звезда 5", "Геометрия", _star5),
    "star8": Shape("star8", "Звезда 8", "Геометрия", _star8),
    "cross": Shape("cross", "Крест", "Геометрия", _cross),
    "shield": Shape("shield", "Щит", "Геометрия", _shield),
    "squircle": Shape("squircle", "Суперэллипс", "Геометрия", _squircle),
    "burst": Shape("burst", "Вспышка", "Геометрия", _burst),
    "heart": Shape("heart", "Сердце", "Природа", _heart),
    "leaf": Shape("leaf", "Лист", "Природа", _leaf),
    "flower": Shape("flower", "Цветок", "Природа", _flower),
    "cloud": Shape("cloud", "Облако", "Природа", _cloud),
    "sun": Shape("sun", "Солнце", "Природа", _sun),
    "moon": Shape("moon", "Луна", "Природа", _moon),
    "snowflake": Shape("snowflake", "Снежинка", "Природа", _snowflake),
    "wave": Shape("wave", "Волна", "Природа", _wave),
    "drop": Shape("drop", "Капля", "Природа", _drop),
    "planet": Shape("planet", "Планета", "Природа", _planet),
    "clover": Shape("clover", "Клевер", "Природа", _clover),
    "cactus": Shape("cactus", "Кактус", "Природа", _cactus),
    "mushroom": Shape("mushroom", "Гриб", "Природа", _mushroom),
    "rainbow": Shape("rainbow", "Радуга", "Природа", _rainbow),
    "acorn": Shape("acorn", "Жёлудь", "Природа", _acorn),
    "mountain": Shape("mountain", "Гора", "Природа", _mountain),
    "shell": Shape("shell", "Ракушка", "Природа", _shell),
    "tulip": Shape("tulip", "Тюльпан", "Природа", _tulip),
    "sprout": Shape("sprout", "Росток", "Природа", _sprout),
    "volcano": Shape("volcano", "Вулкан", "Природа", _volcano),
    "cat": Shape("cat", "Котик", "Животные", _cat),
    "bear": Shape("bear", "Медвежонок", "Животные", _bear),
    "bunny": Shape("bunny", "Зайчик", "Животные", _bunny),
    "fox": Shape("fox", "Лиса", "Животные", _fox),
    "owl": Shape("owl", "Сова", "Животные", _owl),
    "panda": Shape("panda", "Панда", "Животные", _panda),
    "fish": Shape("fish", "Рыбка", "Животные", _fish),
    "butterfly": Shape("butterfly", "Бабочка", "Животные", _butterfly),
    "paw": Shape("paw", "Лапка", "Животные", _paw),
    "ladybug": Shape("ladybug", "Божья коровка", "Животные", _ladybug),
    "turtle": Shape("turtle", "Черепаха", "Животные", _turtle),
    "penguin": Shape("penguin", "Пингвин", "Животные", _penguin),
    "frog": Shape("frog", "Лягушка", "Животные", _frog),
    "whale": Shape("whale", "Кит", "Животные", _whale),
    "elephant": Shape("elephant", "Слон", "Животные", _elephant),
    "duck": Shape("duck", "Утка", "Животные", _duck),
    "snail": Shape("snail", "Улитка", "Животные", _snail),
    "dog": Shape("dog", "Собака", "Животные", _dog),
    "hedgehog": Shape("hedgehog", "Ёж", "Животные", _hedgehog),
    "deer": Shape("deer", "Олень", "Животные", _deer),
    "shark": Shape("shark", "Акула", "Животные", _shark),
    "koala": Shape("koala", "Коала", "Животные", _koala),
    "crown": Shape("crown", "Корона", "Символы", _crown),
    "cup": Shape("cup", "Кубок", "Символы", _cup),
    "mask": Shape("mask", "Маска", "Символы", _mask),
    "rocket": Shape("rocket", "Ракета", "Символы", _rocket),
    "guitar": Shape("guitar", "Гитара", "Символы", _guitar),
    "speech_bubble": Shape("speech_bubble", "Пузырь чата", "Символы", _speech_bubble),
    "puzzle": Shape("puzzle", "Пазл", "Символы", _puzzle),
    "gift": Shape("gift", "Подарок", "Символы", _gift),
    "tree": Shape("tree", "Ёлка", "Символы", _tree),
    "pumpkin": Shape("pumpkin", "Тыква", "Символы", _pumpkin),
    "anchor": Shape("anchor", "Якорь", "Символы", _anchor),
    "music_note": Shape("music_note", "Нота", "Символы", _music_note),
}

SHAPE_CATEGORIES: dict[str, list[str]] = {}
for _key, _shape in SHAPES.items():
    SHAPE_CATEGORIES.setdefault(_shape.category, []).append(_key)


SHAPE_CENTERS: dict[str, tuple[float, float]] = {
    "triangle": (0.5, 0.62),
    "shield": (0.5, 0.42),
    "heart": (0.5, 0.48),
    "leaf": (0.5, 0.53),
    "cloud": (0.5, 0.62),
    "moon": (0.42, 0.55),
    "wave": (0.5, 0.55),
    "drop": (0.5, 0.54),
    "planet": (0.48, 0.46),
    "cat": (0.5, 0.55),
    "bear": (0.5, 0.54),
    "bunny": (0.5, 0.62),
    "fox": (0.5, 0.58),
    "owl": (0.5, 0.56),
    "panda": (0.5, 0.56),
    "fish": (0.42, 0.62),
    "butterfly": (0.5, 0.52),
    "paw": (0.5, 0.62),
    "ladybug": (0.5, 0.6),
    "turtle": (0.43, 0.55),
    "penguin": (0.5, 0.58),
    "crown": (0.5, 0.72),
    "mask": (0.5, 0.55),
    "rocket": (0.5, 0.55),
    "guitar": (0.36, 0.68),
    "speech_bubble": (0.5, 0.42),
    "puzzle": (0.5, 0.52),
    "gift": (0.5, 0.62),
    "tree": (0.5, 0.55),
    "pumpkin": (0.5, 0.58),
    "squircle": (0.5, 0.5),
    "burst": (0.5, 0.5),
    "clover": (0.5, 0.5),
    "cactus": (0.5, 0.55),
    "mushroom": (0.5, 0.6),
    "rainbow": (0.5, 0.62),
    "acorn": (0.5, 0.55),
    "mountain": (0.5, 0.65),
    "shell": (0.5, 0.58),
    "tulip": (0.5, 0.55),
    "sprout": (0.5, 0.6),
    "volcano": (0.5, 0.62),
    "frog": (0.5, 0.55),
    "whale": (0.45, 0.58),
    "elephant": (0.5, 0.55),
    "duck": (0.45, 0.6),
    "snail": (0.45, 0.6),
    "dog": (0.5, 0.55),
    "hedgehog": (0.5, 0.58),
    "deer": (0.5, 0.52),
    "shark": (0.45, 0.6),
    "koala": (0.5, 0.55),
    "anchor": (0.5, 0.5),
    "music_note": (0.5, 0.54),
}


@lru_cache(maxsize=256)
def shape_mask(key: str, size: int, ss: int = 2) -> Image.Image:
    shape = SHAPES[key]
    big = max(size * ss, 256)
    image = Image.new("L", (big, big), 0)
    draw = ImageDraw.Draw(image)
    shape.draw(draw, big)
    return image.resize((size, size), Image.Resampling.LANCZOS)


def shape_name(key: str) -> str:
    return SHAPES.get(key, SHAPES["square"]).name


def shape_keys() -> list[str]:
    return list(SHAPES)
