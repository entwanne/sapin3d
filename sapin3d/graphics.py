import math
from functools import cache
from typing import Any

import pyglet

from .geometry import Point, Polygon, Polyhedron

batch = pyglet.graphics.Batch()
pxangle = pyangle = 0
_polygons = []
_graphics = []


def project(p: Point) -> tuple[float, float]:
    p = p.rotate(zangle=pxangle)
    p = p.rotate_axis(Point(1, 1), -pyangle)
    xangle, yangle, zangle = -math.pi/6, math.pi/6, math.pi/2
    x = p.x * math.cos(xangle) + p.y * math.cos(yangle) + p.z * math.cos(zangle)
    y = p.x * math.sin(xangle) + p.y * math.sin(yangle) + p.z * math.sin(zangle)
    x = x * 10 + 400
    y = y * 10 + 200
    # zindex = produit scalaire entre p et le vecteur dirigé vers l'écran (1, -1, 1)
    zindex = p.x - p.y + p.z
    return x, y, zindex # <- zindex


def draw(*objects: Polygon | Polyhedron | Iterable[Polygon | Polyhedron]) -> None:
    for obj in objects:
        if isinstance(obj, Polygon):
            _polygons.append(obj)
            _redraw(obj)
        else:
            draw(*obj)


def redraw():
    _graphics.clear()
    _redraw(*_polygons)


@cache
def get_group(i):
    return pyglet.graphics.Group(order=i)


def _redraw(*polygons):
    for poly in polygons:
        coords = []
        zindexes = []
        for p in poly.points:
            x, y, z = project(p)
            coords.append((x, y))
            zindexes.append(z)
        _graphics.append(
            pyglet.shapes.Polygon(
                *coords,
                color=poly.color,
                batch=batch,
                group=get_group(int(sum(zindexes)/len(zindexes))),
            ),
        )
