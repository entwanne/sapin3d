import time

import pyglet

from . import graphics

window = pyglet.window.Window(800, 800)


@window.event
def on_draw():
    window.clear()
    graphics.batch.draw()


drags = []

class Clock:
    time_func = time.perf_counter

    def __init__(self):
        self.reset()

    def get(self):
        return self.time_func() - self._tick

    def reset(self):
        self._tick = self.time_func()


drag_clock = Clock()


@window.event
def on_mouse_press(x, y, buttons, modifiers):
    if buttons & pyglet.window.mouse.LEFT:
        drags.append((x, y))


@window.event
def on_mouse_release(x, y, buttons, modifiers):
    if buttons & pyglet.window.mouse.LEFT:
        _on_drag(x, y, force=True)
        drags.pop()


@window.event
def on_mouse_drag(x, y, dx, dy, buttons, modifiers):
    if buttons & pyglet.window.mouse.LEFT:
        _on_drag(x, y)


def _on_drag(x, y, *, force=False):
    if not force and drag_clock.get() < 0.1:
        return
    ox, oy = drags[-1]
    dx, dy = x - ox, y - oy
    graphics.pxangle = dx / 100
    graphics.pyangle = dy / 100
    graphics.redraw()
    drag_clock.reset()


def run():
    pyglet.app.run()
