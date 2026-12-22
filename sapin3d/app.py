import pyglet

from . import graphics

window = pyglet.window.Window(800, 800)


@window.event
def on_draw():
    window.clear()
    graphics.batch.draw()


def run():
    pyglet.app.run()
