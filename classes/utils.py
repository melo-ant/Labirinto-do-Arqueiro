import math
from pgzero.rect import Rect

from classes.sprites import UI


def sub_tuple(a, b):
    """
    Subtracts two tuples element-wise.
    
    Args:
        a: The first tuple.
        b: The second tuple.

    Returns:
        A new tuple with the subtracted values.
    """
    return (a[0] - b[0], a[1] - b[1])


def draw_invenci_hud(target, screen):
    """
    Draws the invincibility frames HUD for a character.
    
    Args:
        target: The character object (e.g., Player) with an invencible_frame attribute.
        screen: The Pygame Zero screen object.
    """
    # Calculate the number of invincibility bars to draw.
    quant = int(target.invencible_frame / 5)
    quant = 1 if 0 < quant < 1 else quant

    x, y = target.getpos()
    x += target.sprite.width / 4 - 22
    y -= target.sprite.height / 4 + 22
    for a in range(0, quant):
        screen.blit(image=UI["inve"],
                    pos=(x + (8 * a), y))


def draw_ammo_hud(target, screen):
    """
    Draws the arrow count HUD for a character.
    
    Args:
        target: The character object (e.g., Player) with an arrow attribute.
        screen: The Pygame Zero screen object.
    """
    # Calculate the number of arrows to display.
    quant = abs(target.arrow[0] - target.arrow[1])

    x, y = target.getpos()
    x += target.sprite.width / 4 - 22
    y -= target.sprite.height / 4
    for a in range(0, quant):
        screen.blit(image=UI["ammo"],
                    pos=(x + (8 * a), y))


def draw_gaugebow(target, screen):
    """
    Draws the bow charge gauge HUD.
    
    Args:
        target: The character object (e.g., Player) with a bowgauge attribute.
        screen: The Pygame Zero screen object.
    """
    # Calculate the frame index for the bow gauge.
    i = 0 if target.bowgauge == 0 else round((target.bowgauge / 8) * 5)
    i = 5 if i > 5 else i
    i = 1 if target.bowgauge != 0 and 0 < i < 1 else i

    if i > 0:
        x, y = target.getpos()
        x -= target.sprite.width / 4 - 22
        y += target.sprite.height / 4
        # Draw the health bar.
        screen.blit(image=UI["gaugebow"]['bar'][i], pos=(x, y))


def draw_healthbar(target, bartype, screen):
    """
    Draws the health bar for a character.
    
    Args:
        target: The character object (e.g., Player, Enemy) with an hp attribute.
        bartype: A string key to select the correct bar type from UI.
        screen: The Pygame Zero screen object.
    """
    # Calculate the health bar frame index.
    i = 0 if target.hp['act'] == 0 else round((target.hp['act'] / target.hp['max']) * 6)
    i = 5 if i > 5 else i
    i = 1 if target.hp['act'] != 0 and 0 < i < 1 else i

    if i > 0:
        x, y = target.getpos()
        x -= target.sprite.width / 4 - 22
        y -= target.sprite.height / 4
        # Draw the health bar itself.
        screen.blit(image=UI[bartype]['bar'][i], pos=(x, y))
        # Draw the health bar frame.
        screen.blit(image=UI[bartype]['frame'], pos=(x, y))


def find_path_directions(grid, start, end):
    """
    Finds the shortest path using the BFS algorithm and returns the directions.
    
    Args:
        grid: The map grid (list of lists).
        start: The starting position (tuple: x, y).
        end: The ending position (tuple: x, y).
        
    Returns:
        A list of tuples representing the directions, or None if no path exists.
    """
    # Validate start and end coordinates.
    if not (0 <= start[0] < len(grid[0]) and 0 <= start[1] < len(grid)):
        return None
    if not (0 <= end[0] < len(grid[0]) and 0 <= end[1] < len(grid)):
        return None

    # Queue for BFS (using a list). A fila armazena (posição, caminho de direções)
    queue = [(start, [])]
    
    # Set to track visited nodes.
    visited = {start}

    # Movement definitions and their corresponding direction vectors.
    movements = {
        (0, 1): (0, 1),
        (0, -1): (0, -1),
        (1, 0): (1, 0),
        (-1, 0): (-1, 0)
    }

    while queue:
        # Get current node and its path of directions.
        current, path = queue.pop(0)

        # If we've reached the destination, return the path.
        if current == end:
            return path

        # Explore neighbors.
        for move, direction in movements.items():
            dx, dy = move
            next_x, next_y = current[0] + dx, current[1] + dy
            next_node = (next_x, next_y)
            
            # Check if the neighbor is valid (within bounds, not a wall, not visited).
            if (0 <= next_x < len(grid[0]) and 
                    0 <= next_y < len(grid) and
                    grid[next_y][next_x] == 0 and 
                    next_node not in visited):
                
                # Add to visited set.
                visited.add(next_node)
                
                # Add the neighbor to the queue with the new path.
                new_path = path + [direction]
                queue.append((next_node, new_path))
                
    return None # Could not find a path


def to_pyzero_rect(coords: tuple[tuple[int, int], tuple[int, int]]) -> Rect:
    """
    Converts a custom rectangle coordinate tuple to a Pygame Zero Rect object.
    
    Args:
        coords: A tuple of tuples representing a rectangle: ((x1, y1), (x2, y2)).

    Returns:
        A Pygame Zero Rect object.
    """
    (x1, y1), (x2, y2) = coords
    width = x2 - x1
    height = y2 - y1
    
    return Rect((x1, y1), (width, height))


def rectcalc(orign: tuple[int, int],
             # spacing between the start o img, and the fist part of sprite
             h_padding=15,
             w_padding=15,
             # width & heigth
             dimensions=(16, 22)):
    """
    Calculates the coordinates of a rectangle for collision detection,
    offsetting from the origin.
    
    Args:
        orign: The top-left corner of the entity's sprite.
        h_padding: Horizontal offset from the origin.
        w_padding: Vertical offset from the origin.
        dimensions: A tuple with the width and height of the hitbox.

    Returns:
        A tuple of tuples representing the rectangle's top-left and
        bottom-right corners.
    """
    upleftY = orign[1] + h_padding
    upleftX = orign[0] + w_padding
    return ((upleftX, upleftY), (upleftX + dimensions[0], upleftY + dimensions[1]))


def checkifinnerColider(rectA, rectB) -> bool:
    """
    Checks if two rectangles are overlapping.
    
    Args:
        rectA: A tuple of tuples representing the first rectangle.
        rectB: A tuple of tuples representing the second rectangle.
        
    Returns:
        True if the rectangles are overlapping, False otherwise.
    """
    # Check for x-axis overlap.
    sobrep_x = (max(rectA[0][0], rectB[0][0]) < min(rectA[1][0], rectB[1][0]))

    # Check for y-axis overlap.
    sobrep_y = (max(rectA[0][1], rectB[0][1]) < min(rectA[1][1], rectB[1][1]))

    # Return True if both x and y axes have overlap.
    return sobrep_x and sobrep_y


def magnitude(v):
    """
    Calculates the magnitude (length) of a vector.
    """
    return math.sqrt(sum(v[i] * v[i] for i in range(len(v))))


def add(u, v):
    """
    Adds two vectors element-wise.
    """
    return [u[i] + v[i] for i in range(len(u))]


def normalize(v):
    """
    Normalizes a vector to a length of 1.
    """
    vmag = magnitude(v)
    vmag = vmag if vmag != 0 else 0.1
    return [v[i] / vmag for i in range(len(v))]


def tilemap_to_screen(tile_x, tile_y, t_w, t_h):
    """
    Converts tilemap coordinates to screen coordinates.
    """
    x = tile_x * t_w
    y = tile_y * t_h
    return [x, y]


def screen_to_tilemap_coord(x, y, t_w, t_h):
    """
    Converts screen coordinates to tilemap coordinates.
    """
    tile_x = int(x / t_w)
    tile_y = int(y / t_h)
    return [tile_x, tile_y]