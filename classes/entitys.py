import math
import random
from pgzero.builtins import Actor, animate, keyboard, sounds

from classes.sprites import PLAYERSPRITES, ARROWSPRITES, ORCSPRITES
from classes.utils import add, sub_tuple, normalize, screen_to_tilemap_coord, find_path_directions, rectcalc, checkifinnerColider


class Entity:
    """
    Base class for interactive objects and characters in the game.
    Manages common attributes like position, animation state, and collisions.
    
    Args:
        screen: The screen object for rendering.
        frames: A dictionary of image paths for different animation states.
        initialpos: The starting (x, y) position of the entity.
        makenoise: A boolean to enable or disable sound effects.
    """
    def __init__(self, screen, frames: dict, initialpos=(0, 0), makenoise=True):
        self.screen = screen
        self.frames = frames
        self.deadframes = 0
        self.tick = 1
        self.bowgauge = 0
        # Defines the current animation state of the entity.
        self.speed = 10
        self.state = 'idle_right'
        self.prev_state = 'idle_right'
        self.onscreen = False
        # Defines the current frame within the animation state.
        self.frameCount = 0
        self.sprite = Actor(frames[self.state][self.frameCount], initialpos)
        self.path_to_follow = []
        self.makenoise = makenoise
        # self.path_step_index = 0

    def wallcolision(self, futurecood, tilemap) -> bool:
        """
        Checks if the entity's future position will collide with a wall tile.
        
        Args:
            futurecood: A tuple representing the future (x, y) coordinates.
            tilemap: A 2D list representing the game's tilemap.
            
        Returns:
            True if a collision with a wall tile is detected, False otherwise.
        """
        futurecood[0] = 0 if futurecood[0] < 0 else futurecood[0]
        futurecood[1] = 0 if futurecood[0] < 0 else futurecood[1]
        x = 0
        try:
            x = tilemap[futurecood[1]][futurecood[0]]
        except Exception as e:
            print(" err  ", futurecood)
        finally:
            return x > 0
            
    def getpos(self) -> tuple[int, int]:
        """
        Returns the current position (x, y) of the entity's sprite.
        """
        return (self.sprite.x, self.sprite.y)
        
        
class Arrow(Entity):
    """
    A projectile shot by a player or enemy. Can be in the air or dropped on the ground.
    
    Args:
        origin: The entity that shot the arrow.
        direction: The direction of the arrow (1 for right, -1 for left).
        pickable: A boolean indicating if the arrow can be picked up.
        onscreen: A boolean indicating if the arrow is currently active in the game.
        makenoise: A boolean to enable or disable sound effects.
    """
    def __init__(
        self, origin, direction: int, pickable=False, onscreen=False, makenoise=True
    ):
        self.onscreen = onscreen
        self.speed = 20
        self.direction = direction
        self.pickable = True
        # False means the projectile is in the air.
        self.dropped = False
        self.sprite = Actor(ARROWSPRITES['dropped'][0], pos=(-1000, -1000))
        self.dmg = 5
        self.collected = []
        self.inertia = []
        self.makenoise = makenoise

    def render(self, screen, tilemap):
        """
        Updates the position and animation of the arrow.
        
        Args:
            screen: The screen object for rendering.
            tilemap: The game's tilemap to check for collisions.
        """
        if self.onscreen:
            if not self.dropped:
                move = [(self.direction, 0)]
                reduced = (0, 0)
                for vector in move:
                    reduced = add(reduced, vector)
                
                if reduced != (0, 0):
                    move_vector = [c * self.speed for c in normalize(reduced)]
                    # Check for map boundaries.
                    if self.sprite.x - 50 < 0:
                        self.sprite.x = 50
                        self.dropped = True
                    if self.sprite.x + 10 > screen[0]:
                        self.sprite.x = screen[0] - 50
                        self.dropped = True
                    
                    futurecoord = screen_to_tilemap_coord(
                        self.sprite.x + move_vector[0] * 2.5,
                        self.sprite.y + move_vector[1] * 2.5, 64, 64
                    )
                    if not self.wallcolision(
                        futurecood=futurecoord, tilemap=tilemap
                    ):
                        self.sprite.x += move_vector[0]
                        self.inertia = move_vector
                        self.sprite.image = ARROWSPRITES['right'][0] \
                            if self.direction == 1 else ARROWSPRITES['left'][0]
                    else:
                        match tilemap[futurecoord[1]][futurecoord[0]]:
                            case 9 | 10:  # door
                                sounds.door.play() if self.makenoise else ""
                                tilemap[futurecoord[1]][futurecoord[0]] = 0
                            case 11:
                                sounds.pickup.play() if self.makenoise else ""
                                tilemap[futurecoord[1]][futurecoord[0]] = 0
                                self.collected.append("goldenkey")
                                print("chave encontrada")
                        self.dropped = True
                        
            elif self.dropped:
                self.sprite.image = ARROWSPRITES['dropped'][0]
                
    def __str__(self):
        """
        Returns a string representation of the Arrow object.
        """
        return f"Arrow(onscreen = {self.onscreen}, " \
               f"direction : {self.direction}, " \
               f"dropped : {self.dropped})"


class Player(Entity):
    """
    The main player character.
    """
    def __init__(self, screen, initialpos, makenoise):
        self.move_map = {
            'w': (0, -1),
            's': (0, 1),
            'a': (-1, 0),
            'd': (1, 0)
        }
        self.inner_counter = 0
        # The number of invincibility frames remaining.
        self.invencible_frame = 0
        # A list representing the number of arrows: [current, max].
        self.arrow = [0, 3]
        # An array of launched projectiles.
        self.shoots = []
        self.deadframes = 0
        self.hp = {"max": 20, "act": 20}
        self.makenoise = makenoise
        self.inventory = {"key": 0}
        super().__init__(screen, PLAYERSPRITES, initialpos, makenoise)

        for i in range(1, 10):
            self.shoots.append(Arrow(None, direction=0, pickable=True,
                                     onscreen=False, makenoise=makenoise))

    def shoot(self, direct):
        """
        Launches an arrow projectile in the specified direction.
        
        Args:
            direct: The direction of the shot.
        """
        if self.arrow[0] < self.arrow[1]:
            offscreenarrow = list(filter(
                lambda x: x.onscreen is False, self.shoots
            ))
            flecha: Arrow = offscreenarrow[0]
            flecha.onscreen = True
            flecha.sprite.x = self.sprite.x
            flecha.sprite.y = self.sprite.y
            flecha.direction = direct
            flecha.dropped = False
            self.arrow[0] += 1
            sounds.arrow.play() if self.makenoise else ""
    
    def ___idle_stt___(self):
        """
        Sets the player's state to 'idle' based on the previous state.
        """
        if self.prev_state == 'walking_right' or self.prev_state == 'idle_right':
            self.state = 'idle_right'
        elif self.prev_state == 'walking_left' or self.prev_state == 'idle_left':
            self.state = 'idle_left'

    def getpos(self) -> tuple[int, int]:
        """
        Gets the position of the player's sprite, adjusted to its center.
        """
        return (self.sprite.x + 8, self.sprite.y + 11)

    def getfairpos(self, tilesize) -> tuple[int, int]:
        """
        Calculates a position slightly offset from the player to provide
        space for shooting.
        
        Args:
            tilesize: The size of a single tile in the game world.
            
        Returns:
            The calculated (x, y) coordinates.
        """
        dir = {
            "walking_right": 0.25,
            "walking_left": -1,
            "idle_right": 0.25,
            "idle2": -1,
            "shoot_right": 0.25,
            "shoot_left": -1
        }.get(self.prev_state, 1)

        return (self.sprite.x + (dir * tilesize / 2),
                self.sprite.y + self.sprite.height / 8)
            
    def render(self, tilemap):
        """
        Updates the player's state, position, and animation based on keyboard
        input and game logic.
        
        Args:
            tilemap: The game's tilemap object.
            
        Returns:
            True if the player is dead, False otherwise.
        """
        if self.hp['act'] <= 0:
            self.state = 'dead'

        if str(self.state).startswith("dmg"):
            self.state = f"idle_{self.state.split('_')[1]}"

        self.frameCount = (self.frameCount + 1 
                           if self.frameCount + 1 < len(self.frames[self.state])
                           else 0)
        self.sprite.image = self.frames[self.state][self.frameCount]

        if self.invencible_frame > 0:
            self.invencible_frame -= 1
        
        if self.state == 'dead':
            if self.deadframes >= 3:
                self.deadframes = 3
                return True
            else:
                self.deadframes += 1
                return False

        move = []
        if keyboard.d:
            move.append(self.move_map['d'])
        if keyboard.a:
            move.append(self.move_map['a'])
        if keyboard.w:
            move.append(self.move_map['w'])
        if keyboard.s:
            move.append(self.move_map['s'])
        
        reduced = (0, 0)
        for vector in move:
            reduced = add(reduced, vector)
        
        if reduced != (0, 0):
            self.prev_state = self.state
            move_vector = [c * self.speed for c in normalize(reduced)]
            # Check for map boundaries.
            if self.sprite.x - 50 < 0:
                self.sprite.x = 50
            if self.sprite.y - 50 < 0:
                self.sprite.y = 50
            if self.sprite.x + 10 > self.screen[0]:
                self.sprite.x = self.screen[0] - 10
            if self.sprite.y + 10 > self.screen[1]:
                self.sprite.y = self.screen[1] - 10

            # Calculate the future position and check for collisions.
            futurecoord = screen_to_tilemap_coord(
                self.sprite.x + move_vector[0] * 2.5,
                self.sprite.y + move_vector[1] * 2.5, 64, 64
            )
            if not self.wallcolision(futurecood=futurecoord, tilemap=tilemap.tilemap):
                # Switch animation direction.
                self.tick = random.randint(5, 7)
                if reduced[0] == 1:
                    self.state = 'walking_right'
                elif reduced[0] == -1:
                    self.state = 'walking_left'
                elif self.prev_state == 'idle_left':
                    self.state = 'walking_left'
                elif self.prev_state == 'idle_right':
                    self.state = 'walking_right'
                tilemap.screen_pos = list(tilemap.screen_pos)
                # Apply movement.
                self.sprite.x += move_vector[0]
                self.sprite.y += move_vector[1]
            else:
                self.___idle_stt___()
        else:
            self.___idle_stt___()

        gauge = 0.5
        gaugepow = 8
        if (keyboard.space and self.bowgauge < gaugepow and
                not str(self.state).startswith("walking") and
                self.arrow[0] < self.arrow[1]):
            
            self.bowgauge += gauge
            bowinstance = {
                "walking_right": "shoot_right",
                "walking_left": "shoot_left",
                "idle_right": "shoot_right",
                "idle2": "shoot_left",
                "shoot_right": "shoot_right",
                "shoot_left": "shoot_left"
            }.get(self.prev_state, "shoot_right")
            self.sprite.image = self.frames[bowinstance][int(self.bowgauge)]
            self.prev_state = bowinstance
            # Shot logic.
            if self.bowgauge == gaugepow:
                self.bowgauge = 0
                self.shoot(direct={"shoot_right": 1, "shoot_left": -1}
                           .get(bowinstance))

        elif not keyboard.space and self.bowgauge - gauge > 0 or \
                (str(self.state).startswith("walking") and self.bowgauge - gauge > 0):
            self.bowgauge -= gauge
        
        
class Enemy(Entity):
    """
    An enemy character that can follow a path and attack the player.
    """
    def __init__(self, screen, initialpos, makenoise=True):
        self.move_map = {
            'w': (0, -1),
            's': (0, 1),
            'a': (-1, 0),
            'd': (1, 0)
        }
        self.actualmove = ""
        self.tick = 1
        self.inner_counter = 0
        self.directions_to_follow = []
        self.hp = {"max": 20, "act": 20}
        
        super().__init__(screen, ORCSPRITES, initialpos, makenoise=makenoise)
        print("initialized orc")
    
    def ___idle_stt___(self):
        """
        Sets the enemy's state to 'idle' based on the previous state.
        """
        if self.prev_state == 'walking_right' or self.prev_state == 'idle_right':
            self.state = 'idle_right'
        elif self.prev_state == 'walking_left' or self.prev_state == 'idle_left':
            self.state = 'idle_left'

    def attack(self, player: Entity) -> bool:
        """
        Performs an attack animation if the enemy is close enough to the player.
        
        Args:
            player: The player entity to attack.
            
        Returns:
            True if an attack animation is triggered, False otherwise.
        """
        if self.hp['act'] > 0:
            distance = sub_tuple(self.getpos(), player.getpos())

            if abs(distance[0]) < 100 and abs(distance[1]) < 30:
                self.prev_state = self.state
                if self.sprite.x - player.sprite.x > 0:
                    self.state = 'slash_left'
                    return True
                self.state = 'slash_right'
                return True
        return False

    def pathfind(self, tilemap: list[list], target: Entity | Player):
        """
        Calculates a path from the enemy's current position to the target's position.
        
        Args:
            tilemap: The game's tilemap.
            target: The entity to pathfind towards.
        """
        x, y = target.getfairpos(64)
        self.directions_to_follow = find_path_directions(
            tilemap,
            tuple(screen_to_tilemap_coord(self.sprite.x, self.sprite.y, 64, 64)),
            tuple(screen_to_tilemap_coord(x, y, 64, 64))
        )
        
    def render(self, tilemap):
        """
        Updates the enemy's state, position, and animation.
        
        Args:
            tilemap: The game's tilemap object.
            
        Returns:
            True if the enemy is dead, False otherwise.
        """
        if self.hp['act'] <= 0:
            self.state = 'dead'

        self.frameCount = ((self.frameCount + 1 
                           if self.frameCount + 1 < len(self.frames[self.state]) 
                           else 0) if self.deadframes < 3 else False)
        if self.frameCount is not False and self.deadframes < 3:
            self.sprite.image = self.frames[self.state][self.frameCount]

        if self.state == 'dead':
            if self.deadframes >= 3:
                return True
            else:
                self.deadframes += 1
                return False
            
        if self.directions_to_follow and len(self.directions_to_follow) > 0:
            move = [self.directions_to_follow.pop()]
            self.actualmove = move[0]
            reduced = (0, 0)
            for vector in move:
                reduced = add(reduced, vector)

            if reduced != (0, 0):
                self.prev_state = self.state
                move_vector = [c * self.speed for c in normalize(reduced)]
                # Check for map boundaries.
                if self.sprite.x - 50 < 0:
                    self.sprite.x = 50
                if self.sprite.y - 50 < 0:
                    self.sprite.y = 50
                if self.sprite.x + 10 > self.screen[0]:
                    self.sprite.x = self.screen[0] - 10
                if self.sprite.y + 10 > self.screen[1]:
                    self.sprite.y = self.screen[1] - 10

                # Check for future position collision.
                futurecoord = screen_to_tilemap_coord(
                    self.sprite.x + move_vector[0] * 2.5,
                    self.sprite.y + move_vector[1] * 2.5, 64, 64
                )
                if not self.wallcolision(futurecood=futurecoord, tilemap=tilemap.tilemap):
                    # Switch animation direction.
                    if reduced[0] == 1:
                        self.state = 'walking_right'
                    elif reduced[0] == -1:
                        self.state = 'walking_left'
                    elif self.prev_state == 'idle_left':
                        self.state = 'walking_left'
                    elif self.prev_state == 'idle_right':
                        self.state = 'walking_right'
                    
                    # Apply movement.
                    self.sprite.x += move_vector[0]
                    self.sprite.y += move_vector[1]
                else:
                    self.___idle_stt___()
        else:
            self.___idle_stt___()
        
    def checkdmg(self, player):
        """
        Checks if any of the player's projectiles have hit the enemy.
        
        Args:
            player: The player entity.
            
        Returns:
            True if a hit is detected, False otherwise.
        """
        arrws_arr = player.shoots
        arr = list(filter(lambda a: a.dropped is False and a.onscreen, arrws_arr))
        if len(arr) < 1:
            return False
        
        for arrow in arr:
            if checkifinnerColider(
                rectcalc(
                    (self.sprite.x, self.sprite.y),
                    dimensions=(60, 60), w_padding=-30, h_padding=-30
                ),
                rectcalc((arrow.sprite.x, arrow.sprite.y))
            ):
                arrow.dropped = True
                self.hp['act'] -= arrow.dmg
                sounds.goblinhit.play() if self.makenoise else ""
                if self.hp['act'] < -1:
                    # Corpse destruct.
                    sounds.pickup.play() if self.makenoise else ""
                    player.hp['act'] += random.randint(5, 8)
                    player.hp['act'] = (player.hp['max'] 
                                        if player.hp['act'] > player.hp['max'] 
                                        else player.hp['act'])
                self.state = ("dmg_left" if str(self.prev_state).endswith("left") 
                             else "dmg_right")
                if arrow.inertia and len(arrow.inertia) > 0:
                    self.sprite.x += arrow.inertia[0]
                self.sprite.draw()

                return True
