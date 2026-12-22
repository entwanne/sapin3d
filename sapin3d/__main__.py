import colorsys
import math
import random

import pyglet

from .app import batch, run
from .geometry import Polyhedron
from .graphics import draw_polyhedron


def sapin(n, *, angle_func=lambda i, x, past: past, color_func=lambda i, x, past: past, **kwargs):
    graphics = []
    past_angle = 0
    past_color = (255, 255, 255)

    for i in range(n):
        x = i / n
        poly = Polyhedron.make_cube(centered=True).scale(x=(n - i) // 2, z=0.5).translate(z=i / 2)
        angle, color = angle_func(i, x, past_angle), color_func(i, x, past_color)

        poly = poly.rotate(zangle=angle)
        graphics.extend(draw_polyhedron(poly, color=color, group=pyglet.graphics.Group(order=i), **kwargs))

        past_angle, past_color = angle, color

    return graphics


def map_color(r: float, g: float, b: float) -> tuple[int, int, int]:
    return int(r * 255), int(g * 255), int(b * 255)


graphics = sapin(
    84,
    # Classique
    #angle_func=lambda i, x, p: p + math.pi / K,
    angle_func=lambda i, x, p: p + math.pi / 7,
    # Spirale
    #angle_func=lambda i, x, p: p + 0.1,
    #angle_func=lambda i, x, p: i / 10,
    # Double-spirale
    #angle_func=lambda i, x, p: i / 20 + (i % 2) * math.pi / 2,
    # Triple-spirale
    #angle_func=lambda i, x, p: i / 20 + (i % 3) * math.pi / 3,
    # Aléatoire
    #angle_func=lambda *_: random.uniform(0, 2*math.pi),
    color_func=lambda i, x, p: map_color(*colorsys.hsv_to_rgb(x, 1, 1)),
    batch=batch,
)

run()
