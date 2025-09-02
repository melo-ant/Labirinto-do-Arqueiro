import math
import random
import pgzrun
from pgzero.builtins import keyboard, Actor, music, sounds
from pgzero.screen import Screen

from classes.entitys import Entity, Player, Enemy
from classes.sprites import UI, TILESPRITES
from classes.utils import add, sub_tuple, normalize, to_pyzero_rect, \
    checkifinnerColider, rectcalc, tilemap_to_screen, draw_healthbar, \
    draw_gaugebow, draw_ammo_hud, draw_invenci_hud


class Scenes:
    """
    Base class for defining all game scenes.
    Manages scene dimensions and general properties.
    """
    def __init__(self, width, height, x, y, scene_manager, tilemap=False):
        self.w = width
        self.h = height
        self.x = x
        self.y = y
        self.tilemap = tilemap
        self.mouseobj = {}
        self.makenoise = scene_manager.game_variables['sound']
        self.scene_manag = scene_manager

    def draw(self, screen) -> None:
        """Draws the elements of the scene onto the screen."""
        pass

    def update(self) -> None:
        """Updates the state of objects within the scene."""
        pass

    def mouseevent(self, event={"pos": None, "btn": None}):
        """
        Handles mouse events for the scene.

        Args:
            event: A dictionary containing mouse position and button.
        """
        self.mouseobj = event


class GameMenu(Scenes):
    """
    Represents the main menu of the game.
    """
    def __init__(self, prop={"w": 300, "h": 300}, scene_manager=None):
        super().__init__(prop["w"], prop["h"], x=None, y=None,
                         scene_manager=scene_manager)

        horiz = 100
        bttn_w = -150

        self.bg = Actor(UI['game_menu']['bg'], (600, 400))
        self.bttn_start = Actor(UI['game_menu']['start'],
                                (self.h / 2 - horiz, 200))
        self.bttn_start_rect = rectcalc(
            (self.h / 2 - horiz, 200),
            -50,
            bttn_w,
            (300, 100))

        self.bttn_exit = Actor(UI['game_menu']['exit'],
                               (self.h / 2 - horiz, 400))
        self.bttn_exit_rect = rectcalc(
            (self.h / 2 - horiz, 400),
            -50,
            bttn_w,
            (300, 100))

        self.bttn_sound = Actor(UI['game_menu']['soundconfig'],
                                (self.h / 2 - horiz, 300))
        self.bttn_sound_rect = rectcalc(
            (self.h / 2 - horiz, 300),
            -50,
            bttn_w,
            (300, 100))

    def draw(self, screen):
        """Draws the menu background and buttons."""
        self.bg.draw()
        self.bttn_start.draw()
        self.bttn_exit.draw()
        self.bttn_sound.draw()
        
        screen.draw.text(
            f"Som : {'ON' if self.scene_manag.game_variables['sound'] else 'OFF'}",
            (50, 100),
            fontsize=40,
            color="white",
            shadow=(1, 1),
            scolor="black",
            align="left",
        )

    def update(self):
        """Updates the menu state (currently does nothing)."""
        pass

    def mouseevent(self, event={"pos": None, "btn": None}):
        """
        Handles mouse clicks on the menu buttons.

        Args:
            event: A dictionary with the mouse position and button.
        """
        def switch(key: int):
            match key:
                case 0:
                    self.scene_manag.changeScene("word")
                case 1:
                    if self.scene_manag.game_variables['sound']:
                        self.scene_manag.game_variables['sound'] = False
                        music.stop()
                    else:
                        self.scene_manag.game_variables['sound'] = True
                        music.play("falling.mp3")
                case 2:
                    pgzrun.sys.exit()
                case _:
                    pass

        bttns = [
            self.bttn_start_rect,
            self.bttn_sound_rect,
            self.bttn_exit_rect,
        ]
        
        for bttn in bttns:
            if checkifinnerColider(bttn, rectcalc(event['pos'], 1, 1, (1, 1))):
                i = bttns.index(bttn)
                switch(i)


class Word(Scenes):
    """
    Represents the main game world scene.
    """
    def __init__(self, prop={"w": 300, "h": 300}, scene_manager=None):
        super().__init__(prop["w"], prop["h"], x=None, y=None,
                         scene_manager=scene_manager)

        self.player = Player((prop["w"], prop["h"]),
                             initialpos=(prop["w"] / 2, prop["h"] / 2),
                             makenoise=self.makenoise)
        self.player.state = "walking_right"

        if scene_manager.game_variables['sound']:
            music.play('evilmusic.mp3')

        class TileMap():
            "tilemap[column][row]"
            def __init__(self, name, tilemap=[[0, 0, 0], [0, 0, 0], [0, 0, 0]],
                         screen_pos: list=[0, 0], tiledic={}, tilesize=64,
                         enemyspos: list[tuple]=[], makenoise=True):
                self.name = name  # the map name
                self.tilemap = tilemap  # the matrix
                self.screen_pos = screen_pos  # view point
                self.tiledict = tiledic  # define which file will be used in the index
                self.tilesize = tilesize  # width and height
                self.enemys = []
                self.makenoise = makenoise

                for i in enemyspos:
                    self.enemys.append(Enemy(
                        (prop["w"], prop["h"]),
                        initialpos=(i[0], i[1]),
                        makenoise=self.makenoise))

            def change(coord=tuple[int, int], indexToChange=0):
                "Change a coordanate"
                self.tilemap[coord[1]][coord[0]] = indexToChange

            def getEnemys(self):
                """Returns the list of enemies in the tilemap."""
                return self.enemys

        def __str__(self):
            print(self.name)
            for y in self.tilemap:
                for x in y:
                    print(f"{y}")

        self.activeMapId = 0
        self.tilemaps = [
            TileMap(
                "AreaA",
                tilemap=[
                    [7, 1, 2, 2, 1, 1, 1, 1, 3, 1, 7],
                    [4, 0, 0, 0, 0, 0, 0, 0, 0, 0, 5],
                    [4, 11, 0, 0, 0, 0, 0, 0, 0, 0, 5],
                    [4, 1, 1, 1, 0, 0, 0, 0, 0, 0, 5],
                    [4, 0, 0, 0, 0, 0, 0, 0, 0, 0, 5],
                    [4, 0, 0, 1, 0, 0, 0, 0, 0, 0, 5],
                    [4, 0, 0, 0, 1, 1, 0, 0, 0, 0, 5],
                    [4, 0, 11, 0, 0, 1, 1, 1, 1, 1, 5],
                    [4, 0, 0, 0, 0, 0, 0, 0, 11, 8, 5],
                    [7, 6, 6, 6, 6, 6, 6, 6, 6, 6, 7],
                ],
                screen_pos=(0, 0),
                tilesize=64,
                tiledic={
                    0: TILESPRITES["groundA"],
                    1: TILESPRITES["wallA"],
                    2: TILESPRITES['wallB'],
                    3: TILESPRITES['wallC'],
                    4: TILESPRITES['wallRight'],
                    5: TILESPRITES['wallLeft'],
                    6: TILESPRITES["wallUpA"],
                    7: TILESPRITES['void'],
                    8: TILESPRITES['ladder'],
                    9: TILESPRITES['door'],
                    10: TILESPRITES['door1'],
                    11: TILESPRITES['goldenkey']
                },
                enemyspos=[
                    tilemap_to_screen(1, 1, 64, 64),
                    tilemap_to_screen(4, 1, 64, 64),
                    tilemap_to_screen(1, 4, 64, 64),
                    tilemap_to_screen(5, 4, 64, 64)
                ],
                makenoise=self.makenoise
            ),
        ]
        
        self.enemys = self.getActiveMap().getEnemys()

    def getActiveMap(self):
        """Returns the currently active tilemap."""
        return self.tilemaps[self.activeMapId]
    
    def draw(self, screen: Screen):
        """
        Draws the tilemap, enemies, player, and UI elements.

        Args:
            screen: The Pygame Zero screen object.
        """
        maze = self.getActiveMap()

        # TILEMAP RENDERIZE
        for row in range(len(maze.tilemap)):
            for column in range(len(maze.tilemap[row])):
                x = column * maze.tilesize - maze.screen_pos[0]  # offset
                y = row * maze.tilesize - maze.screen_pos[1]  # offset
                tile = maze.tiledict[maze.tilemap[row][column]]
                screen.blit(tile, (x, y))
        
        for enemy in list(filter(lambda e: e.hp['act'] > -1, self.enemys)):
            if enemy.attack(self.player):
                if self.player.invencible_frame < 1:
                    self.player.hp['act'] -= random.randint(1, 3)
                    sounds.slash.play() if self.makenoise else ""
                    self.player.state = ("dmg_left" 
                                         if (enemy.sprite.x - self.player.sprite.x > 0) 
                                         else "dmg_right")
                    self.player.invencible_frame += 20
            enemy.sprite.draw()
            draw_healthbar(enemy, "enemybar", screen)
        
        onscreenprojectiles = list(filter(lambda x: x.onscreen,
                                          self.player.shoots))
        if len(onscreenprojectiles) > 0:
            for shoot in onscreenprojectiles:
                shoot.render((self.w, self.h), self.getActiveMap().tilemap)
                shoot.sprite.draw()

                # Render the dropped shots on ground from the player
                if (shoot.pickable
                        and shoot.dropped 
                        and checkifinnerColider(
                            rectcalc((shoot.sprite.x, shoot.sprite.y),
                                     dimensions=(80, 80)),
                            rectcalc((self.player.sprite.x,
                                      self.player.sprite.y)))):
                    # animation coming near of player
                    if len(shoot.collected) > 0:
                        print("chave coletada")
                        self.player.inventory['key'] += 1
                        print(self.player.inventory)
                    self.player.arrow[0] -= 1
                    shoot.onscreen = False
                    shoot.dropped = False
                    shoot.sprite.y -= 50
                    shoot.sprite.x -= shoot.sprite.x - self.player.sprite.x
                    shoot.collected = []
    
        # UI PLAYER
        self.player.sprite.draw()
        # player UI
        draw_healthbar(self.player, "friend", screen)
        draw_gaugebow(self.player, screen)
        draw_ammo_hud(self.player, screen)
        draw_invenci_hud(self.player, screen)
                        

    def update(self):
        """
        Updates the player and enemy states.
        """
        self.player.inner_counter += 1
        if self.player.inner_counter == 3:
            self.player.render(self.getActiveMap())
            self.player.inner_counter = 0
        
        for enemy in list(filter(lambda e: e.hp['act'] > -1, self.enemys)):
            enemy.checkdmg(self.player)
            enemy.inner_counter += 1
            if enemy.inner_counter == 10:
                if enemy.hp['act'] > 0:
                    enemy.pathfind(
                        tilemap=self.getActiveMap().tilemap,
                        target=self.player
                    )
                enemy.render(self.getActiveMap())
                enemy.sprite.draw()
                enemy.inner_counter = 0

        if self.player.hp['act'] <= 0:
            self.scene_manag.changeScene('game_over')
        
        if self.player.inventory['key'] >= 3:
            self.scene_manag.changeScene('end')


class GameOver(Scenes):
    """
    Represents the 'Game Over' scene.
    """
    def __init__(self, prop={"w": 300, "h": 300}, scene_manager=None):
        super().__init__(prop['w'], prop['h'], 0, 0,
                         scene_manager=scene_manager, tilemap=False)

    def draw(self, screen: Screen):
        """Draws the game over text."""
        screen.draw.text(
            "FIM DE JOGO",
            (0, screen.height / 2),
            fontsize=40,
            color="white",
            shadow=(1, 1),
            scolor="black",
            align="left",
        )
        screen.draw.text(
            "Aperte ENTER para voltar a tela de título",
            (0, screen.height / 2 + 70),
            fontsize=40,
            color="white",
            shadow=(1, 1),
            scolor="black",
            align="left",
        )
        music.stop()

    def update(self):
        """Checks for the RETURN key to go back to the main menu."""
        if keyboard.RETURN:
            self.scene_manag.changeScene("game_menu")


class Tutorial(Scenes):
    """
    Represents the tutorial scene.
    """
    def __init__(self, prop={"w": 300, "h": 300}, scene_manager=None):
        super().__init__(prop['w'], prop['h'], 0, 0,
                         scene_manager=scene_manager, tilemap=False)

    def draw(self, screen: Screen):
        """Draws the tutorial text."""
        screen.draw.text(
            "Você é um jovem aprendiz de arqueiro\n"
            "que caiu em uma masmorra\n"
            "após se separar do seu grupo\n"
            "Seu objetivo agora é encontrar \n"
            "três chaves douradas para sair daqui\n"
            "Você só sabe atirar para os lados...\n"
            "SEGURE ESPAÇO para carregar seu arco, e BOA SORTE!",
            (0, 0),
            fontsize=40,
            color="yellow",
            shadow=(1, 1),
            scolor="black",
            align="left",
        )
        screen.draw.text(
            "Aperte ENTER para ir a tela de título",
            (0, 400),
            fontsize=40,
            color="white",
            shadow=(1, 1),
            scolor="black",
            align="left",
        )

    def update(self):
        """Checks for the RETURN key to go back to the main menu."""
        if keyboard.RETURN:
            self.scene_manag.changeScene("game_menu")


class End(Scenes):
    """
    Represents the 'end of game' scene after winning.
    """
    def __init__(self, prop={"w": 300, "h": 300}, scene_manager=None):
        super().__init__(prop['w'], prop['h'], 0, 0,
                         scene_manager=scene_manager, tilemap=False)

    def draw(self, screen: Screen):
        """Draws the end game text."""
        screen.draw.text(
            "Você escapou, obrigado por jogar",
            (0, 0),
            fontsize=40,
            color="yellow",
            shadow=(1, 1),
            scolor="black",
            align="left",
        )
        screen.draw.text(
            "Aperte ENTER para ir a tela de título",
            (0, 400),
            fontsize=40,
            color="white",
            shadow=(1, 1),
            scolor="black",
            align="left",
        )

    def update(self):
        """Checks for the RETURN key to go back to the main menu."""
        if keyboard.RETURN:
            self.scene_manag.changeScene("game_menu")


class SceneManager:
    """
    Manages the loading and transitioning between game scenes.
    """
    def __init__(self, width, height, scenes: list[Scenes]=[]):
        # A list to store active scenes.
        self.__scenes__ = scenes
        # A list to cache previously visited scenes.
        self.__cacheScenes__ = []
        self.width = width
        self.height = height
        self.game_variables = {
            "sound": True
        }

    def changeScene(self, scenekey: str | int, saveLast=False, prop={}):
        """
        Changes the current active scene.

        Args:
            scenekey: The key or index of the scene to change to.
            saveLast: A boolean indicating whether to save the current scene.
            prop: A dictionary of properties for the new scene.
        """
        if "w" not in prop:
            prop['w'] = self.width
        if "h" not in prop:
            prop['h'] = self.height

        self.__scenes__.append(SceneManager.dictScenes(scenekey)(prop, self))
        
    def prevScene(self):
        """
        Returns to the previous scene in the stack.
        """
        poped_scene = self.__scenes__.pop()

    def getActiveScene(self) -> Scenes | bool:
        """
        Gets the active scene (the top one in the stack).

        Returns:
            The active scene object, or False if no scenes are active.
        """
        if len(self.__scenes__) > 0:
            return self.__scenes__[-1]
        return False
    
    @staticmethod
    def dictScenes(key: str | int):
        """
        Maps a scene key to its corresponding class.

        Args:
            key: The string key or integer index for the scene.

        Returns:
            The scene class.
        """
        scenes = {
            "game_menu": GameMenu,
            "word": Word,
            "game_over": GameOver,
            "tutorial": Tutorial,
            "end": End
        }
        if isinstance(key, str):
            return scenes[key]
        elif isinstance(key, int):
            return list(scenes.values())[key]
        else:
            return False
