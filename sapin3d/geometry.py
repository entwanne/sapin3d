import itertools
import math
from functools import cached_property
from typing import NamedTuple, Self

def matrixmul(matrix: tuple[tuple[float]], vec: tuple[float]) -> tuple[float]:
    return tuple(
        sum(a * b for a, b in zip(line, vec))
        for line in matrix
    )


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
