import colorsys
import math
import random

import pyglet

from .app import run
from .geometry import Polyhedron
from .graphics import draw


def sapin(n, *, sort_func=lambda s: -s, angle_func=lambda i, s, x, past: past, color_func=lambda i, s, x, past: past):
    polyhedrons = []
    past_angle = 0
    past_color = (255, 255, 255)

    sizes = sorted([1 + i // 2 for i in range(n)], key=sort_func)

    for i, s in enumerate(sizes):
        x = i / n
        angle, color = angle_func(i, s, x, past_angle), color_func(i, s, x, past_color)

        poly = Polyhedron.make_cube(centered=True, color=color).scale(x=s, z=0.5).translate(z=i / 2)

        poly = poly.rotate(zangle=angle)
        polyhedrons.append(poly)

        past_angle, past_color = angle, color

    return Polyhedron.from_iterable(poly for ph in polyhedrons for poly in ph)


def map_color(r: float, g: float, b: float) -> tuple[int, int, int]:
    return int(r * 255), int(g * 255), int(b * 255)


draw(sapin(
    84,
    # Classique
    #angle_func=lambda i, s, x, p: p + math.pi / K,
    angle_func=lambda i, s, x, p: p + math.pi / 3,
    # Spirale
    #angle_func=lambda i, s, x, p: p + 0.1,
    #angle_func=lambda i, s, x, p: i / 10,
    # Double-spirale
    #angle_func=lambda i, s, x, p: i / 20 + (i % 2) * math.pi / 2,
    # Triple-spirale
    #angle_func=lambda i, s, x, p: i / 20 + (i % 3) * math.pi / 3,
    # Aléatoire
    #angle_func=lambda *_: random.uniform(0, 2*math.pi),
    color_func=lambda i, s, x, p: map_color(*colorsys.hsv_to_rgb(x, 1, 1)),
))
run()
