import math
from typing import Any

import pyglet

from .geometry import Point, Polygon, Polyhedron

batch = pyglet.graphics.Batch()
_polygons = []
_graphics = []


def project(p: Point) -> tuple[float, float]:
    xangle, yangle, zangle = -math.pi/6, math.pi/6, math.pi/2
    x = p.x * math.cos(xangle) + p.y * math.cos(yangle) + p.z * math.cos(zangle)
    y = p.x * math.sin(xangle) + p.y * math.sin(yangle) + p.z * math.sin(zangle)
    x = x * 10 + 400
    y = y * 10 + 200
    return x, y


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


def _redraw(*polygons):
    _graphics.extend(
        pyglet.shapes.Polygon(
            *(project(p) for p in poly.points),
            color=poly.color,
            batch=batch,
            group=pyglet.graphics.Group(order=poly.zindex),
        )
        for poly in polygons
    )
