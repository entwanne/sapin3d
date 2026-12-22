import math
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
    #return x, y, p.x+p.y+p.z # <- zindex
    return x, y, p.z # <- zindex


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
    for poly in polygons:
        coords = []
        zindex = 0
        for p in poly.points:
            x, y, z = project(p)
            coords.append((x, y))
            zindex = max(zindex, int(z))
        _graphics.append(
            pyglet.shapes.Polygon(
                *coords,
                color=poly.color,
                batch=batch,
                group=pyglet.graphics.Group(order=zindex),
            ),
        )
