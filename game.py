from fileinput import filename
import pygame
import os
from extra import Screen, Button, game_screens
from assets import load_image, load_sounds
from entity import Player, Idle_zombie, Run_zombie
from overlays import PauseScreen, GameOverScreen, WinScreen

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
ZOMBIE_ACTIVE_RANGE = 1000

# handles the main gameplay including tiles, zombies, player and scoring
class PlayScreen(Screen):
    def __init__(self, game):
        super().__init__(game)

        # frozen stops all updates when the player dies or wins
        self.frozen = False
        self.showing_death_anim = False
        self.death_timer = 0

        self.tile_size = 64

        # maps tile IDs from the world text files to their image assets
        self.tile_images = {
            1: self.game.assets["TLG"],
            2: self.game.assets["TMG"],
            3: self.game.assets["TRG"],
            4: self.game.assets["MLG"],
            5: self.game.assets["MMG"],
            6: self.game.assets["MRG"],
            7: self.game.assets["TLS"],
            8: self.game.assets["TMS"],
            9: self.game.assets["TRS"],
            10: self.game.assets["BLS"],
            11: self.game.assets["BMS"],
            12: self.game.assets["BRS"],
            13: self.game.assets["SSS"],
            14: self.game.assets["SLS"],
            15: self.game.assets["SRS"],
            16: self.game.assets["SS"],
            17: self.game.assets["TSG"],
            18: self.game.assets["bush"],
            19: self.game.assets["box"],
            22: self.game.assets["tree"],
            23: self.game.assets["stone"],
            24: self.game.assets["flower1"],
            25: self.game.assets["flower2"],
            26: self.game.assets["flower3"],
            27: self.game.assets["Bunker"]
        }

        # these tile IDs are solid and block player and zombie movement
        self.solid_tiles = {1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17}

        # world is built from multiple smaller text files combined in order
        level_files = [
            "assets/worlds/world1.txt",
            "assets/worlds/world2.txt",
            "assets/worlds/world3.txt",
            "assets/worlds/world1.txt",
            "assets/worlds/world4.txt",
            "assets/worlds/world5.txt",
            "assets/worlds/world2.txt",
            "assets/worlds/world6.txt"
        ]

        self.zombie_spawn_points = []
        self.world = self.combine_files_line_by_line(level_files)

        self.level_width = len(self.world[0]) * self.tile_size

        # loads all animation frame folders into a shared dictionary
        self.animations = {
            "idle": self.load_animation("assets/images/entities/player/idle"),
            "run": self.load_animation("assets/images/entities/player/run"),
            "jump": self.load_animation("assets/images/entities/player/jump"),
            "slide": self.load_animation("assets/images/entities/player/slide"),
            "zombie_idle": self.load_animation("assets/images/entities/enemy/idle"),
            "zombie_run": self.load_animation("assets/images/entities/enemy/run"),
            "dead": self.load_animation("assets/images/entities/dead")
        }

        self.player = Player(64, 375, self.animations, self.game)
        self.player.level_width = self.level_width

        # spawns each zombie at its position from the world file
        self.zombies = []
        for spawn in self.zombie_spawn_points:
            x, y, type = spawn
            if type == "idle":
                zombie = Idle_zombie(x, y, self.animations)
            elif type == "run":
                zombie = Run_zombie(x, y, self.animations)
            self.zombies.append(zombie)

        first_frame = self.player.get_current_frame()
        if first_frame:
            self.player.width = first_frame.get_width()
            self.player.height = first_frame.get_height()

        # if the player falls below this y position they lose a life
        self.fall_threshold = SCREEN_HEIGHT + 200
        self.lives_img = self.game.assets["lives"]
        self.heart_img = self.game.assets["heart"]

        self.score = 0

        self.font = pygame.font.Font(None, 52)
        self.font_color = (29, 73, 153)

        # lists to store floating score and damage popups
        self.floating_scores = []
        self.floating_damages = []

        self.score_img = self.game.assets["score"]

        # camera starts at 0 and smoothly follows the player
        self.camera_x = 0
        self.camera_y = 0
        self.target_camera_x = 0
        self.camera_speed = 0.05

        self.pause_button = Button(
            self.game.assets["pause"],
            (SCREEN_WIDTH - 60, SCREEN_HEIGHT - 60),
            callback=self.pause_pressed, game=self.game
        )
        self.paused = False
        self.pause_screen = PauseScreen(self.game, self)

    # saves the current score to the leaderboard file if logged in
    def save_score(self):
        if self.game.username:
            with open("assets/leaderboard.txt", "a") as f:
                f.write(f"{self.game.username},{self.score}\n")

    def load_animation(self, folder):
        frames = []
        if os.path.exists(folder):
            for file in sorted(os.listdir(folder)):
                if file.endswith(".png"):
                    img = pygame.image.load(os.path.join(folder, file)).convert_alpha()
                    img = pygame.transform.scale(img, (50, 70))
                    frames.append(img)
        return frames

    # reads a world text file and converts it into a 2D array of tile IDs
    def load_level(self, filename, col_offset=0):
        world = []
        with open(filename, "r") as f:
            for row_idx, line in enumerate(f):
                row = []
                for col_idx, val in enumerate(line.strip().split(",")):
                    num = int(val)
                    row.append(num)
                    # tile ID 20 spawns an idle zombie at this position
                    if num == 20:
                        x = (col_idx + col_offset) * self.tile_size
                        y = row_idx * self.tile_size
                        self.zombie_spawn_points.append((x, y, "idle"))
                    # tile ID 21 spawns a patrolling zombie at this position
                    elif num == 21:
                        x = (col_idx + col_offset) * self.tile_size
                        y = row_idx * self.tile_size
                        self.zombie_spawn_points.append((x, y, "run"))
                world.append(row)
        return world

    # combines multiple world files side by side row by row
    def combine_files_line_by_line(self, file_list):
        self.zombie_spawn_points = []
        all_lines = []
        col_offset = 0

        for f in file_list:
            world_data = self.load_level(f, col_offset)
            all_lines.append(world_data)
            if world_data:
                col_offset += len(world_data[0])

        num_lines = min(len(lines) for lines in all_lines)
        combined_rows = []
        for i in range(num_lines):
            combined_row = []
            for lines in all_lines:
                combined_row.extend(lines[i])
            combined_rows.append(combined_row)

        return combined_rows

    # only returns solid tiles visible on screen plus a small margin
    def get_solid_tiles(self):
        tiles = []
        margin = 3
        start_col = max(0, int(self.camera_x // self.tile_size) - margin)
        end_col = min(len(self.world[0]), int((self.camera_x + SCREEN_WIDTH) // self.tile_size) + margin + 1)
        start_row = max(0, int(self.camera_y // self.tile_size) - margin)
        end_row = min(len(self.world), int((self.camera_y + SCREEN_HEIGHT) // self.tile_size) + margin + 1)

        for row_i in range(start_row, end_row):
            for col_i in range(start_col, end_col):
                tile_id = self.world[row_i][col_i]
                if tile_id in self.solid_tiles:
                    tiles.append(pygame.Rect(
                        col_i * self.tile_size,
                        row_i * self.tile_size,
                        self.tile_size,
                        self.tile_size
                    ))
        return tiles

    def respawn_player(self):
        dead = self.player.respawn()
        if dead:
            # triggers game over sequence when all lives are gone
            self.game.sounds["Gameover"].play()
            self.player.vel_x = 0
            self.player.vel_y = 0
            self.frozen = True
            self.showing_death_anim = True
            self.death_timer = pygame.time.get_ticks()
            self.save_score()

    def pause_pressed(self):
        self.game.sounds["Button"].play()
        self.paused = True

    def update(self):
        self.game.cloud_layer.update()

        if self.frozen:
            # keeps zombie animations running during death sequence
            for zombie in self.zombies:
                zombie.update_animation()

            if self.showing_death_anim:
                anim_done = self.player.update_death_animation()
                elapsed = pygame.time.get_ticks() - self.death_timer
                # switches to game over screen once death animation finishes
                if anim_done or elapsed > 1500:
                    self.showing_death_anim = False
                    self.game.current_screen = GameOverScreen(self.game, self)
            return

        if self.paused:
            return

        self.pause_button.update()

        keys = pygame.key.get_pressed()
        solid_tiles = self.get_solid_tiles()
        event = self.player.update(keys, solid_tiles)

        # only updates zombies that are near the camera to save performance
        load_right = self.camera_x + SCREEN_WIDTH + 200
        unload_left = self.camera_x - 200

        active_zombies = [
            z for z in self.zombies
            if unload_left <= z.x <= load_right
        ]

        for zombie in active_zombies:
            zombie.update(solid_tiles)

        for zombie in active_zombies:
            collision_result = zombie.check_collision_with_player(self.player)

            if collision_result == "zombie_killed":
                # skill based scoring: more points for hitting the zombie sooner
                kill_points = max(1, 215 - self.player.slide_frames)
                self.player.slide_frames = 0
                self.score += kill_points
                self.game.sounds["zombie_die"].play()
                self.floating_scores.append({
                    "text": str(kill_points),
                    "x": zombie.x,
                    "y": zombie.y,
                    "time": pygame.time.get_ticks()
                })
            elif collision_result == "player_hit":
                damage_taken = self.player.take_damage()
                if damage_taken:
                    # deducts 200 points for taking damage from a zombie
                    self.score -= 200
                    if self.score < 0:
                        self.score = 0
                    self.game.sounds["Hit"].play()
                    self.floating_damages.append({
                        "text": "-200",
                        "x": self.player.x,
                        "y": self.player.y - 30,
                        "time": pygame.time.get_ticks()
                    })
                    if self.player.lives <= 0:
                        self.respawn_player()

        # removes dead zombies from the list after each frame
        self.zombies = [z for z in self.zombies if not z.is_dead]

        if self.player.y > self.fall_threshold:
            # deducts 250 points if the player falls off the map
            self.score -= 250
            if self.score < 0:
                self.score = 0
            self.game.sounds["Falling"].play()
            self.floating_damages.append({
                "text": "-250",
                "x": self.player.x,
                "y": 560,
                "time": pygame.time.get_ticks()
            })
            self.respawn_player()

        # checks if the player has reached tile ID 30 which is the win trigger
        player_rect = pygame.Rect(self.player.x, self.player.y, self.player.width, self.player.height)
        for row_i, row in enumerate(self.world):
            for col_i, tile_id in enumerate(row):
                if tile_id == 30:
                    tile_rect = pygame.Rect(col_i * self.tile_size, row_i * self.tile_size, self.tile_size, self.tile_size)
                    if player_rect.colliderect(tile_rect):
                        # awards completion bonus and saves score then shows win screen
                        self.score += 1000
                        self.save_score()
                        self.game.sounds["Winning"].play()
                        self.frozen = True
                        self.player.vel_x = 0
                        self.player.vel_y = 0
                        self.game.current_screen = WinScreen(self.game, self)
                        return

        # smoothly moves camera towards the player position
        self.target_camera_x = self.player.x - SCREEN_WIDTH // 2
        max_camera_x = self.level_width - SCREEN_WIDTH
        self.target_camera_x = max(0, min(self.target_camera_x, max_camera_x))
        self.camera_x += (self.target_camera_x - self.camera_x) * self.camera_speed

        return event

    def render(self):
        self.game.screen.blit(self.game.assets["background"], (0, 0))
        self.game.cloud_layer.render(self.game.screen)

        # only renders tiles visible within the current camera view
        start_col = max(0, int(self.camera_x // self.tile_size))
        end_col = min(len(self.world[0]), int((self.camera_x + SCREEN_WIDTH) // self.tile_size) + 2)
        start_row = max(0, int(self.camera_y // self.tile_size))
        end_row = min(len(self.world), int((self.camera_y + SCREEN_HEIGHT) // self.tile_size) + 2)

        for row_i in range(start_row, end_row):
            for col_i in range(start_col, end_col):
                tile_id = self.world[row_i][col_i]
                if tile_id != 0:
                    tile = self.tile_images.get(tile_id)
                    if tile:
                        y_offset = self.tile_size - tile.get_height()
                        self.game.screen.blit(
                            tile,
                            (col_i * self.tile_size - self.camera_x,
                             row_i * self.tile_size - self.camera_y + y_offset)
                        )

        # renders the death animation if the player is dead
        if self.player.is_dead:
            frame = self.player.get_current_frame()
            if frame:
                if not self.player.facing_right:
                    frame = pygame.transform.flip(frame, True, False)
                self.game.screen.blit(
                    frame,
                    (self.player.x - self.camera_x,
                     self.player.y - self.camera_y)
                )
        elif not self.player.invincible or (self.player.invincible_timer // 5) % 2 == 0:
            # flickers the player sprite while invincible after taking damage
            frame = self.player.get_current_frame()
            if frame:
                if not self.player.facing_right:
                    frame = pygame.transform.flip(frame, True, False)
                self.game.screen.blit(
                    frame,
                    (self.player.x - self.camera_x,
                     self.player.y - self.camera_y)
                )

        # renders all zombies that are within the visible screen area
        for zombie in self.zombies:
            if not zombie.is_dead:
                screen_x = zombie.x - self.camera_x
                if -64 <= screen_x <= SCREEN_WIDTH + 64:
                    frame = zombie.get_current_frame()
                    if frame:
                        if not zombie.facing_right:
                            frame = pygame.transform.flip(frame, True, False)
                        self.game.screen.blit(
                            frame,
                            (screen_x, zombie.y - self.camera_y - 22)
                        )

        current_time = pygame.time.get_ticks()

        # renders green score popups for one second then removes them
        for popup in self.floating_scores[:]:
            if current_time - popup["time"] < 1000:
                text_surface = self.font.render(popup["text"], True, (0, 128, 0))
                self.game.screen.blit(
                    text_surface,
                    (popup["x"] - self.camera_x,
                     popup["y"] - self.camera_y)
                )
            else:
                self.floating_scores.remove(popup)

        # renders red damage popups for one second then removes them
        for popup in self.floating_damages[:]:
            if current_time - popup["time"] < 1000:
                text_surface = self.font.render(popup["text"], True, (255, 0, 0))
                self.game.screen.blit(
                    text_surface,
                    (popup["x"] - self.camera_x,
                     popup["y"] - self.camera_y)
                )
            else:
                self.floating_damages.remove(popup)

        self.pause_button.render(self.game.screen)

        # renders lives icons and score in the HUD
        self.game.screen.blit(self.lives_img, (500, 10))
        for i in range(self.player.lives):
            self.game.screen.blit(self.heart_img, (640 + i * 50, 5))
        self.game.screen.blit(self.score_img, (10, 10))
        score_text = self.font.render(str(self.score), True, self.font_color)
        self.game.screen.blit(score_text, (190, 10))

        if self.paused:
            self.pause_screen.render(self.game.screen)

    def handle_events(self, events):
        if self.paused:
            self.pause_screen.update(events)
            for event in events:
                if event.type == pygame.QUIT:
                    pygame.quit()
                    exit()
            return

        for event in events:
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.pause_button.check_click(event.pos):
                    if not self.pause_button.animating:
                        self.pause_button.animating = True
                        self.pause_button.expanding = True
                        self.pause_button.scale_factor = 1.0

            # P key also triggers the pause screen
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_p:
                    self.game.sounds["Button"].play()
                    self.paused = True

    def return_score(self):
        return self.score

    def back_to_menu(self):
        self.game.fade_transition()
        self.game.current_screen = self.game.menu_screen