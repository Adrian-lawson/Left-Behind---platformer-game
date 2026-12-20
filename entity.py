import pygame
import os
import assets
import random

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600

# base class for all moving entities in the game
class Entity:
    def __init__(self, x, y, width, height, animations, facing_right=True):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.animations = animations
        self.frame_index = 0
        self.anim_timer = 0
        self.anim_speed = 0.12
        self.facing_right = facing_right

    # returns the current frame from the active animation
    def get_current_frame(self):
        frames = self.animations.get(self.current_anim, [])
        if frames:
            return frames[self.frame_index % len(frames)]
        return None

    # advances the animation timer and moves to the next frame when ready
    def update_animation(self):
        frames = self.animations.get(self.current_anim, [])
        if frames:
            self.anim_timer += self.anim_speed
            if self.anim_timer >= 1:
                self.anim_timer = 0
                self.frame_index = (self.frame_index + 1) % len(frames)

    # returns a slightly narrower bounding rect for tighter collision
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width // 2 + 5, self.height)


# player class handles all movement, jumping, sliding and damage
class Player(Entity):
    def __init__(self, x, y, animations, game):
        super().__init__(x, y, 35, 50, animations)
        self.game = game

        self.level_width = 8000

        self.vel_x = 0
        self.vel_y = 0

        self.current_anim = "idle"

        self.acceleration = 1
        self.player_speed = 6
        self.slide_speed = 20
        # tracks how many frames the player has been sliding for scoring
        self.slide_frames = 0
        self.friction = 0.85
        self.gravity = 1
        self.jump_strength = -18
        self.on_ground = False

        self.attack = False
        self.space_down = False
        self.slide_timer = 0
        self.slide_duration = 4

        self.respawn_x = x
        self.respawn_y = y
        self.lives = 3

        # invincibility prevents multiple hits in quick succession
        self.invincible = False
        self.invincible_timer = 0
        self.invincible_duration = 50

        self.is_moving = False

        self.is_dead = False
        self.dead_anim_done = False

    def respawn(self):
        self.lives -= 1
        if self.lives <= 0:
            # triggers death animation when all lives are gone
            self.is_dead = True
            self.current_anim = "dead"
            self.frame_index = 0
            self.anim_timer = 0
            return True
        else:
            # respawns at last safe position with temporary invincibility
            self.x = self.respawn_x
            self.y = self.respawn_y
            self.invincible = True
            self.invincible_timer = self.invincible_duration
            return False

    def take_damage(self):
        # does nothing if currently invincible
        if self.invincible:
            return False

        self.lives -= 1
        self.invincible = True
        self.invincible_timer = self.invincible_duration

        # knocks the player back in the opposite direction they are facing
        if self.facing_right:
            self.vel_x = -8
        else:
            self.vel_x = 8
        self.vel_y = -6
        return True

    # steps through the death animation frame by frame
    def update_death_animation(self):
        frames = self.animations.get("dead", [])
        if not frames:
            return True

        self.anim_timer += self.anim_speed
        if self.anim_timer >= 1:
            self.anim_timer = 0
            if self.frame_index < len(frames) - 1:
                self.frame_index += 1
            else:
                self.dead_anim_done = True

        return self.dead_anim_done

    def update(self, keys, solid_tiles):

        # updates the respawn checkpoint while running on the ground
        if self.on_ground and self.current_anim == "run":
            if self.facing_right:
                self.respawn_x = self.x - 25
                self.respawn_y = self.y
            else:
                self.respawn_x = self.x + 20
                self.respawn_y = self.y

        # counts down the invincibility timer after taking damage
        if self.invincible:
            self.invincible_timer -= 1
            if self.invincible_timer <= 0:
                self.invincible = False

        if self.slide_timer > 0:
            self.slide_timer -= 1
            self.attack = True
            # increments slide_frames randomly to vary the scoring penalty
            one_two_three_four = random.randint(1, 4)
            if one_two_three_four == 1:
                self.slide_frames += 5
            elif one_two_three_four == 2:
                self.slide_frames += 10
            elif one_two_three_four == 3:
                self.slide_frames += 15
            elif one_two_three_four == 4:
                self.slide_frames += 20
        else:
            self.attack = False
            self.slide_frames = 0

        # horizontal movement only applies when not sliding
        if not self.attack:
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                self.vel_x += self.acceleration
            elif keys[pygame.K_LEFT] or keys[pygame.K_a]:
                self.vel_x -= self.acceleration

            self.vel_x = max(-self.player_speed, min(self.vel_x, self.player_speed))

        # slide triggers on a single fresh key press while on the ground
        space_down = keys[pygame.K_SPACE] or keys[pygame.K_z] or keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]
        if space_down and not self.space_down and self.on_ground and self.slide_timer == 0:
            self.slide_timer = self.slide_duration
            self.attack = True
            self.game.sounds["slide"].play()
        self.space_down = space_down

        # moves player horizontally then resolves tile collisions on x axis
        self.x += self.vel_x
        player_rect = pygame.Rect(self.x, self.y, self.width, self.height)

        for tile in solid_tiles:
            if player_rect.colliderect(tile):
                if self.vel_x > 0:
                    self.x = tile.left - self.width
                elif self.vel_x < 0:
                    self.x = tile.right
                self.vel_x = 0
                player_rect.x = self.x

        # applies gravity and moves player vertically then resolves y collisions
        self.vel_y += self.gravity
        self.y += self.vel_y
        player_rect.y = self.y
        self.on_ground = False

        for tile in solid_tiles:
            if player_rect.colliderect(tile):
                if self.vel_y > 0:
                    # snaps player to top of tile when landing
                    self.y = tile.top - self.height
                    self.vel_y = 0
                    self.on_ground = True
                elif self.vel_y < 0:
                    self.y = tile.bottom
                    self.vel_y = 0
                player_rect.y = self.y

        # jump only works when on the ground and not sliding
        if (keys[pygame.K_UP] or keys[pygame.K_w]) and self.on_ground and not self.attack:
            self.vel_y = self.jump_strength
            self.game.sounds["jump"].play()

        if self.vel_x > 0:
            self.facing_right = True
        elif self.vel_x < 0:
            self.facing_right = False

        if self.on_ground:
            self.respawn_x = self.x
            self.respawn_y = self.y

        # chooses the correct animation based on current movement state
        previous_anim = self.current_anim
        if self.attack and self.on_ground:
            self.current_anim = "slide"
            self.vel_x = self.slide_speed if self.facing_right else -self.slide_speed
        elif not self.on_ground:
            self.current_anim = "jump"
        elif self.vel_x != 0:
            self.current_anim = "run"
        else:
            self.current_anim = "idle"

        # resets frame index when animation state changes to avoid glitching
        if self.current_anim != previous_anim:
            self.frame_index = 0
            self.anim_timer = 0

        # applies friction to slow the player when no keys are held
        if not (keys[pygame.K_RIGHT] or keys[pygame.K_LEFT]) or keys[pygame.K_a] or keys[pygame.K_d] and self.current_anim != "slide":
            self.vel_x *= self.friction
            if abs(self.vel_x) < 0.1:
                self.vel_x = 0

        self.update_animation()

        # clamps player position within the level boundaries
        self.x = max(0, min(self.x, self.level_width - self.width))

        # plays and stops footstep sound based on whether the player is moving
        if self.on_ground and abs(self.vel_x) > 0.5:
            if not self.is_moving:
                if self.game.sounds.get("footstep"):
                    self.game.sounds["footstep"].play()
                self.is_moving = True
        else:
            self.is_moving = False
            if self.game.sounds.get("footstep"):
                self.game.sounds["footstep"].stop()
        return


# base zombie class with shared gravity and tile collision logic
class Zombie(Entity):
    def __init__(self, x, y, animations):
        super().__init__(x, y, 32, 47, animations)

        self.current_anim = "zombie_idle"

        self.vel_x = 0
        self.vel_y = 0
        self.gravity = 1

        self.on_ground = False
        self.is_dead = False

    def update(self, solid_tiles):
        if self.is_dead:
            return

        zombie_rect = pygame.Rect(self.x, self.y, self.width // 2 + 5, self.height)

        # reverses direction if the zombie hits a wall
        for tile in solid_tiles:
            if zombie_rect.colliderect(tile):
                if self.vel_x > 0:
                    self.x = tile.left - self.width
                else:
                    self.x = tile.right
                self.vel_x *= -1
                self.facing_right = not self.facing_right
                break

        # applies gravity and resolves vertical tile collisions
        self.vel_y += self.gravity
        self.y += self.vel_y
        zombie_rect.y = self.y
        self.on_ground = False

        for tile in solid_tiles:
            if zombie_rect.colliderect(tile):
                if self.vel_y > 0:
                    self.y = tile.top - self.height
                    self.vel_y = 0
                    self.on_ground = True
                elif self.vel_y < 0:
                    self.y = tile.bottom
                    self.vel_y = 0
                zombie_rect.y = self.y

    # checks if this zombie is touching the player and returns the result
    def check_collision_with_player(self, player):
        if self.is_dead:
            return False

        zombie_rect = self.get_rect()
        player_rect = player.get_rect()

        if zombie_rect.colliderect(player_rect):
            if player.attack:
                # player was sliding so the zombie dies
                self.is_dead = True
                return "zombie_killed"
            else:
                # player was not attacking so they take damage
                return "player_hit"
        return False


# patrolling zombie that moves left and right and turns at edges
class Run_zombie(Zombie):
    def __init__(self, x, y, animations):
        super().__init__(x, y, animations)

        self.facing_right = True
        self.vel_x = 1.5

    def update(self, solid_tiles):
        if self.is_dead:
            return

        super().update(solid_tiles)
        self.x += self.vel_x

        # checks if the ground is about to end in front of the zombie
        foot_x = self.x + (self.width if self.facing_right else 0)
        foot_y = self.y + self.height + 1
        on_platform = False
        for tile in solid_tiles:
            if tile.collidepoint(foot_x, foot_y):
                on_platform = True
                break

        # reverses direction at platform edges to stop it walking off
        if not on_platform and self.on_ground:
            self.vel_x *= -1
            self.facing_right = not self.facing_right

        self.current_anim = "zombie_run"
        self.update_animation()


# idle zombie that stays still and only animates
class Idle_zombie(Zombie):
    def __init__(self, x, y, animations):
        super().__init__(x, y, animations)

        self.facing_right = False

    def update(self, solid_tiles):
        if self.is_dead:
            return

        super().update(solid_tiles)

        self.current_anim = "zombie_idle"
        self.update_animation()