import math

import pyglet

from .geometry import Point


def project(p: Point) -> tuple[float, float]:
    xangle, yangle, zangle = -math.pi/6, math.pi/6, math.pi/2
    x = p.x * math.cos(xangle) + p.y * math.cos(yangle) + p.z * math.cos(zangle)
    y = p.x * math.sin(xangle) + p.y * math.sin(yangle) + p.z * math.sin(zangle)
    x = x * 10 + 400
    y = y * 10 + 200
    return x, y


def draw_polygon(poly: Polygon, **kwargs):
    return pyglet.shapes.Polygon(*(project(p) for p in poly.points), **kwargs)


def draw_polyhedron(poly: Polyhedron, **kwargs):
    output = []
    for polygon in poly:
        output.append(draw_polygon(polygon, **kwargs))
    return output
