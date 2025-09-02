#######################################
#
# Main Game File
# Runs the others classes
#
#
#######################################


from pgzero.builtins import keyboard, music
import pgzrun

from classes import entitys, scenes, sprites

# Constants declaration
TITLE = "LABIRINTO DO ARQUEIRO"
WIDTH = 800
HEIGHT = 600

sceneManager = scenes.SceneManager(width=WIDTH, height=HEIGHT)
music.play("falling.mp3")
sceneManager.changeScene("tutorial")


def update():
    """
    Updates the state of the active scene in each game loop.
    This function is called automatically by Pygame Zero.
    """
    sceneManager.getActiveScene().update()


def draw():
    """
    Clears the screen and draws the elements of the active scene.
    This function is called automatically by Pygame Zero.
    """
    screen.clear() #screen is normal to apper 'unidetified', pgzrun handle it
    screen.fill((0, 0, 0))
    sceneManager.getActiveScene().draw(screen)


def on_mouse_down(pos, button):
    """
    Handles mouse click events by passing the event data
    to the active scene.

    Args:
        pos: A tuple (x, y) representing the position of the mouse click.
        button: The mouse button pressed (e.g., mouse.LEFT, mouse.RIGHT).
    """
    sceneManager.getActiveScene().mouseevent({
        'pos': list(pos),
        "btn": button
    })


pgzrun.go()