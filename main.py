import colorsys
import itertools
import math
import random
from functools import cached_property
from typing import NamedTuple, Self

import pyglet


class Point(NamedTuple):
    x: float = 0
    y: float = 0
    z: float = 0

    @classmethod
    def from_iterable(cls, it) -> Self:
        return cls(*it)

    def translate(self, x: float = 0, y: float = 0, z: float = 0) -> Self:
        return self.from_iterable(a + b for a, b in zip(self, (x, y, z)))

    def scale(self, k: float = 1, x: float | None = None, y: float | None = None, z: float = None, *, origin: Point | None = None) -> Self:
        if x is None:
            x = k
        if y is None:
            y = k
        if z is None:
            z = k
        if origin is None:
            origin = Point()

        return self.from_iterable(
            o + (a - o) * b
            for a, b, o in zip(self, (x, y, z), origin)
        )

    def rotate(self, xangle: float = 0, yangle: float = 0, zangle: float = 0, *, origin: Point | None = None):
        cls = type(self)
        if origin is None:
            origin = Point()

        xmatrix = (
            (1, 0, 0),
            (0, math.cos(xangle), -math.sin(xangle)),
            (0, math.sin(xangle), math.cos(xangle)),
        )
        ymatrix = (
            (math.cos(yangle), 0, math.sin(yangle)),
            (0, 1, 0),
            (-math.sin(yangle), 0, math.cos(yangle)),
        )
        zmatrix = (
            (math.cos(zangle), -math.sin(zangle), 0),
            (math.sin(zangle), math.cos(zangle), 0),
            (0, 0, 1),
        )
        return self.from_iterable(matrixmul(zmatrix, matrixmul(ymatrix, matrixmul(xmatrix, self))))

    def __neg__(self) -> Self:
        return self.scale(-1)

    def __add__(self, p: Point) -> Self:
        return self.translate(*p)

    def __sub__(self, p: Point) -> Self:
        return self.translate(*(-p))

    def __mul__(self, k: float) -> Self:
        return self.scale(k)

    def __rmul__(self, k: float) -> Self:
        return self.scale(k)

    def __truediv__(self, k: float) -> Self:
        return self.scale(1 / k)


def matrixmul(matrix, vec):
    return tuple(
        sum(a * b for a, b in zip(line, vec))
        for line in matrix
    )


class Polygon:
    def __init__(self, *points: Point):
        self.points = points

    @classmethod
    def from_iterable(cls, points: Iterable[Point]) -> Self:
        return cls(*points)

    def __repr__(self):
        cls = type(self)
        args = ', '.join(repr(p) for p in self.points)
        return f'{cls.__qualname__}({args})'

    def __iter__(self):
        return iter(self.points)

    @property
    def center(self) -> Point:
        return Point(
            sum(p.x for p in self.points) / len(self.points),
            sum(p.y for p in self.points) / len(self.points),
            sum(p.z for p in self.points) / len(self.points),
        )

    def transform(self, func) -> Self:
        return self.from_iterable(func(point) for point in self.points)

    def translate(self, *args, **kwargs) -> Self:
        return self.transform(lambda point: point.translate(*args, **kwargs))

    def scale(self, *args, **kwargs) -> Self:
        return self.transform(lambda point: point.scale(*args, **kwargs))

    def rotate(self, *args, **kwargs) -> Self:
        return self.transform(lambda point: point.rotate(*args, **kwargs))

    def __neg__(self) -> Self:
        return self.transform(lambda point: -point)

    def __add__(self, p: Point) -> Self:
        return self.transform(lambda point: point + p)

    def __radd__(self, p: Point) -> Self:
        return self.transform(lambda point: p + point)

    def __sub__(self, p: Point) -> Self:
        return self.transform(lambda point: point - p)

    def __rsub__(self, p: Point) -> Self:
        return self.transform(lambda point: p - point)

    def __mul__(self, k: float) -> Self:
        return self.transform(lambda point: point * k)

    def __rmul__(self, k: float) -> Self:
        return self.transform(lambda point: k * point)

    def __truediv__(self, k: float) -> Self:
        return self.transform(lambda point: point / k)


class Polyhedron:
    def __init__(self, *polygons: Polygon):
        self.polygons = polygons

    @classmethod
    def from_iterable(cls, polygons: Iterable[Polygon]) -> Self:
        return cls(*polygons)

    @classmethod
    def make_prism(cls, polygon: Polygon, x: float = 0, y: float = 0, z: float = 0) -> Self:
        vec = Point(x, y, z)
        polygons = [polygon]
        polygons.append(polygon + vec)

        points = list(polygon)
        points.append(points[0])
        for p1, p2 in itertools.pairwise(points):
            polygons.append(Polygon(p1, p2, p2 + vec, p1 + vec))

        return cls(*polygons)

    @classmethod
    def make_cube(cls, c: float = 1, *, origin: Point = Point(), centered: bool = False) -> Self:
        cube = cls.make_prism(
            Polygon(origin, origin + Point(x=c), origin + Point(x=c, y=c), origin + Point(y=c)),
            z=c,
        )
        if centered:
            cube -= Point(c/2, c/2, c/2)
        return cube

    def __repr__(self):
        cls = type(self)
        args = ', '.join(repr(p) for p in self.polygons)
        return f'{cls.__qualname__}({args})'

    def __iter__(self):
        return iter(self.polygons)

    @cached_property
    def points(self):
        def _gen():
            for poly in self.polygons:
                yield from poly
        return tuple(_gen())

    @property
    def center(self) -> Point:
        return Point(
            sum(p.x for p in self.points) / len(self.points),
            sum(p.y for p in self.points) / len(self.points),
            sum(p.z for p in self.points) / len(self.points),
        )

    def transform(self, func) -> Self:
        return self.from_iterable(func(poly) for poly in self.polygons)

    def translate(self, *args, **kwargs) -> Self:
        return self.transform(lambda poly: poly.translate(*args, **kwargs))

    def scale(self, *args, **kwargs) -> Self:
        return self.transform(lambda poly: poly.scale(*args, **kwargs))

    def rotate(self, *args, **kwargs) -> Self:
        return self.transform(lambda poly: poly.rotate(*args, **kwargs))

    def __neg__(self) -> Self:
        return self.transform(lambda poly: -poly)

    def __add__(self, p: Point) -> Self:
        return self.transform(lambda poly: poly + p)

    def __radd__(self, p: Point) -> Self:
        return self.transform(lambda poly: p + poly)

    def __sub__(self, p: Point) -> Self:
        return self.transform(lambda poly: poly - p)

    def __rsub__(self, p: Point) -> Self:
        return self.transform(lambda poly: p - poly)

    def __mul__(self, k: float) -> Self:
        return self.transform(lambda poly: poly * k)

    def __rmul__(self, k: float) -> Self:
        return self.transform(lambda poly: k * poly)

    def __truediv__(self, k: float) -> Self:
        return self.transform(lambda poly: poly / k)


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


window = pyglet.window.Window(800, 800)
batch = pyglet.graphics.Batch()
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


@window.event
def on_draw():
    window.clear()
    batch.draw()


pyglet.app.run()
