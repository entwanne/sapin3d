import pyglet

from . import graphics

window = pyglet.window.Window(800, 800)


@window.event
def on_draw():
    window.clear()
    graphics.batch.draw()


@window.event
def on_mouse_drag(x, y, dx, dy, buttons, modifiers):
    if buttons & pyglet.window.mouse.LEFT:
        graphics.pxangle += dx / 100
        graphics.pyangle += dy / 100
        graphics.redraw()


def run():
    pyglet.app.run()
