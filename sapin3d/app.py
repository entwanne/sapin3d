import pyglet

window = pyglet.window.Window(800, 800)
batch = pyglet.graphics.Batch()


@window.event
def on_draw():
    window.clear()
    batch.draw()


def run():
    pyglet.app.run()
