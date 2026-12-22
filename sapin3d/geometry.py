import dataclasses
import itertools
import math
from collections.abc import Callable, Iterable, Iterator
from functools import cached_property
from typing import Any, NamedTuple, Self

type N = int | float

def matrixmul(matrix: Iterable[Iterable[N]], vec: Iterable[N]) -> tuple[N, ...]:
    return tuple(
        sum(a * b for a, b in zip(line, vec))
        for line in matrix
    )


def rot_matrix(axis: Point, angle: N) -> tuple[tuple[N, N, N], tuple[N, N, N], tuple[N, N, N]]:
    vx, vy, vz = axis
    norm = abs(axis)
    vx /= norm
    vy /= norm
    vz /= norm

    c = math.cos(angle)
    s = math.sin(angle)
    cc = 1 - c

    return (
        (vx**2 * cc + c, vx * vy * cc - vz * s, vx * vz * cc + vy * s),
        (vx * vy * cc + vz * s, vy**2 * cc + c, vy * vz * cc - vx * s),
        (vx * vz * cc - vy * s, vy * vz * cc + vx * s, vz**2 * cc + c),
    )


def rotx_matrix(angle: N) -> tuple[tuple[N, N, N], tuple[N, N, N], tuple[N, N, N]]:
    return (
        (1, 0, 0),
        (0, math.cos(angle), -math.sin(angle)),
        (0, math.sin(angle), math.cos(angle)),
    )


def roty_matrix(angle: N) -> tuple[tuple[N, N, N], tuple[N, N, N], tuple[N, N, N]]:
    return (
        (math.cos(angle), 0, math.sin(angle)),
        (0, 1, 0),
        (-math.sin(angle), 0, math.cos(angle)),
    )


def rotz_matrix(angle: N) -> tuple[tuple[N, N, N], tuple[N, N, N], tuple[N, N, N]]:
    return (
        (math.cos(angle), -math.sin(angle), 0),
        (math.sin(angle), math.cos(angle), 0),
        (0, 0, 1),
    )


@dataclasses.dataclass(frozen=True)
class Point:
    x: N = 0
    y: N = 0
    z: N = 0

    @classmethod
    def from_iterable(cls, it: Iterable[N]) -> Self:
        return cls(*it)

    def __iter__(self) -> Iterator[N]:
        return iter((self.x, self.y, self.z))

    def translate(self, x: N = 0, y: N = 0, z: N = 0) -> Self:
        return self.from_iterable(a + b for a, b in zip(self, (x, y, z)))

    def scale(self, k: N = 1, x: N | None = None, y: N | None = None, z: N | None = None, *, origin: Point | None = None) -> Self:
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

    def rotate(self, xangle: N = 0, yangle: N = 0, zangle: N = 0, *, origin: Point | None = None) -> Self:
        cls = type(self)
        if origin is None:
            origin = Point()

        xmatrix = rotx_matrix(xangle)
        ymatrix = roty_matrix(yangle)
        zmatrix = rotz_matrix(zangle)
        return self.from_iterable(
            matrixmul(zmatrix, matrixmul(ymatrix, matrixmul(xmatrix, self - origin))),
        ) + origin

    def rotate_axis(self, axis: Point, angle: N = 0, *, origin: Point | None = None) -> Self:
        if origin is None:
            origin = Point()
        matrix = rot_matrix(axis, angle)
        return self.from_iterable(matrixmul(matrix, self - origin)) + origin

    def __neg__(self) -> Self:
        return self.scale(-1)

    def __abs__(self) -> N:
        return (self.x ** 2 + self.y ** 2 + self.z ** 2) ** 0.5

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
    def __init__(self, *points: Point, color: tuple[int, int, int] = (0, 0, 0)):
        self.points = points
        self.color = color

    @classmethod
    def from_iterable(cls, points: Iterable[Point], **kwargs: Any) -> Self:
        return cls(*points, **kwargs)

    def __repr__(self) -> str:
        cls = type(self)
        args = ', '.join(repr(p) for p in self.points)
        return f'{cls.__qualname__}({args})'

    def __iter__(self) -> Iterator[Point]:
        return iter(self.points)

    @property
    def center(self) -> Point:
        return Point(
            sum(p.x for p in self.points) / len(self.points),
            sum(p.y for p in self.points) / len(self.points),
            sum(p.z for p in self.points) / len(self.points),
        )

    def transform(self, func: Callable[[Point], Point]) -> Self:
        return self.from_iterable(
            (func(point) for point in self.points),
            color=self.color,
        )

    def translate(self, *args: Any, **kwargs: Any) -> Self:
        return self.transform(lambda point: point.translate(*args, **kwargs))

    def scale(self, *args: Any, **kwargs: Any) -> Self:
        return self.transform(lambda point: point.scale(*args, **kwargs))

    def rotate(self, *args: Any, **kwargs: Any) -> Self:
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
            polygons.append(Polygon(p1, p2, p2 + vec, p1 + vec, color=polygon.color))

        return cls(*polygons)

    @classmethod
    def make_cube(cls, c: float = 1, *, origin: Point = Point(), centered: bool = False, **kwargs: Any) -> Self:
        cube = cls.make_prism(
            Polygon(origin, origin + Point(x=c), origin + Point(x=c, y=c), origin + Point(y=c), **kwargs),
            z=c,
        )
        if centered:
            cube -= Point(c/2, c/2, c/2)
        return cube

    def __repr__(self) -> str:
        cls = type(self)
        args = ', '.join(repr(p) for p in self.polygons)
        return f'{cls.__qualname__}({args})'

    def __iter__(self) -> Iterator[Polygon]:
        return iter(self.polygons)

    @cached_property
    def points(self) -> tuple[Point, ...]:
        def _gen() -> Iterator[Point]:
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

    def transform(self, func: Callable[[Polygon], Polygon]) -> Self:
        return self.from_iterable(func(poly) for poly in self.polygons)

    def translate(self, *args: Any, **kwargs: Any) -> Self:
        return self.transform(lambda poly: poly.translate(*args, **kwargs))

    def scale(self, *args: Any, **kwargs: Any) -> Self:
        return self.transform(lambda poly: poly.scale(*args, **kwargs))

    def rotate(self, *args: Any, **kwargs: Any) -> Self:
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
