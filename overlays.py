import random
import pygame
from extra import Button, game_screens
from assets import load_sounds, load_image

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600

# pause overlay shown over the live game when P is pressed
class PauseScreen(game_screens):
    def __init__(self, game, play_screen):
        super().__init__(game)
        self.play_screen = play_screen
        self.pause_title_img = self.game.assets["pause_title"]

        menu_border = self.game.assets.get("menu_border", None)
        if menu_border:
            self.border_img = pygame.transform.scale(
                self.game.assets.get("border", menu_border),
                (menu_border.get_width() - 50, menu_border.get_height() - 50)
            )
        else:
            self.border_img = None

        # four buttons for resume restart menu and controls
        self.buttons = [
            Button(self.game.assets["resume"],  (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 60),  self._resume,   game=self.game),
            Button(self.game.assets["restart"], (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 26),  self._restart,  game=self.game),
            Button(self.game.assets["menu"],    (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 112), self._menu,     game=self.game),
            Button(self.game.assets["control"], (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 198), self._controls, game=self.game),
        ]
        self.selected_index = 0

    # sets paused to false to resume gameplay
    def _resume(self):
        self.game.sounds["Button"].play()
        self.play_screen.paused = False

    # creates a new play screen which resets all game variables
    def _restart(self):
        self.game.sounds["Button"].play()
        from game import PlayScreen
        self.game.fade_transition()
        self.game.current_screen = PlayScreen(self.game)

    def _menu(self):
        self.game.sounds["Button"].play()
        self.game.fade_transition()
        self.game.current_screen = self.game.menu_screen

    def _controls(self):
        self.game.sounds["Button"].play()
        from main import ControlsScreen
        self.game.fade_transition()
        self.game.current_screen = ControlsScreen(self.game)

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN:
                # P or escape both resume the game from the pause screen
                if event.key == pygame.K_p or event.key == pygame.K_ESCAPE:
                    self._resume()
                    return
        super().handle_events(events)

    def render(self, screen):
        self.render_base(screen, self.pause_title_img, title_y=60)
        if self.border_img:
            screen.blit(
                self.border_img,
                self.border_img.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 75))
            )


# shown after the death animation when the player loses all lives
class GameOverScreen(game_screens):
    def __init__(self, game, play_screen):
        super().__init__(game)
        self.play_screen = play_screen
        self.pause_title_img = self.game.assets["gameover_title"]

        menu_border = self.game.assets.get("menu_border", None)
        if menu_border:
            self.border_img = pygame.transform.scale(
                self.game.assets.get("border", menu_border),
                (menu_border.get_width() - 50, menu_border.get_height() - 160)
            )
        else:
            self.border_img = None

        # three buttons for restart menu and leaderboard
        self.buttons = [
            Button(self.game.assets["restart"],      (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 36),  self._restart,     game=self.game),
            Button(self.game.assets["menu"],          (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 122), self._menu,        game=self.game),
            Button(self.game.assets["leaderboards"],  (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 218), self._leaderboard, game=self.game),
        ]
        self.selected_index = 0

        self.font = pygame.font.Font(None, 150)
        self.font_color = (29, 73, 153)
        # captures the final score from the play screen when game over triggers
        self.final_score = self.play_screen.return_score()

    def _menu(self):
        self.game.sounds["Button"].play()
        self.game.fade_transition()
        self.game.current_screen = self.game.menu_screen

    def _restart(self):
        self.game.sounds["Button"].play()
        from game import PlayScreen
        self.game.fade_transition()
        self.game.current_screen = PlayScreen(self.game)

    def _leaderboard(self):
        self.game.sounds["Button"].play()
        from main import LeaderboardScreen
        self.game.fade_transition()
        self.game.current_screen = LeaderboardScreen(self.game)

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self._menu()
                    return
        super().handle_events(events)

    def update(self):
        # keeps the play screen updating in the background behind the overlay
        self.play_screen.update()
        for button in self.buttons:
            button.update()

    def render(self):
        self.play_screen.render()
        self.render_base(self.game.screen, self.pause_title_img, title_y=60)
        if self.border_img:
            self.game.screen.blit(
                self.border_img,
                self.border_img.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 127))
            )
        # displays the final score in large text in the centre of the screen
        score_text = self.font.render(str(self.final_score), True, self.font_color)
        self.game.screen.blit(score_text, (SCREEN_WIDTH // 2 - score_text.get_width() // 2, 175))


# shown when the player reaches the bunker and completes the level
class WinScreen(game_screens):
    def __init__(self, game, play_screen):
        super().__init__(game)
        self.play_screen = play_screen
        self.pause_title_img = self.game.assets["win_title"]

        menu_border = self.game.assets.get("menu_border", None)
        if menu_border:
            self.border_img = pygame.transform.scale(
                self.game.assets.get("border", menu_border),
                (menu_border.get_width() - 50, menu_border.get_height() - 160)
            )
        else:
            self.border_img = None

        # same three buttons as game over screen
        self.buttons = [
            Button(self.game.assets["restart"],      (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 36),  self._restart,     game=self.game),
            Button(self.game.assets["menu"],          (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 122), self._menu,        game=self.game),
            Button(self.game.assets["leaderboards"],  (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 218), self._leaderboard, game=self.game),
        ]
        self.selected_index = 0

        self.font = pygame.font.Font(None, 150)
        # gold colour for the winning score to feel more special than game over
        self.font_color = (210, 149, 0)
        self.final_score = self.play_screen.return_score()

    def _menu(self):
        self.game.sounds["Button"].play()
        self.game.fade_transition()
        self.game.current_screen = self.game.menu_screen

    def _restart(self):
        self.game.sounds["Button"].play()
        from game import PlayScreen
        self.game.fade_transition()
        self.game.current_screen = PlayScreen(self.game)

    def _leaderboard(self):
        self.game.sounds["Button"].play()
        from main import LeaderboardScreen
        self.game.fade_transition()
        self.game.current_screen = LeaderboardScreen(self.game)

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self._menu()
                    return
        super().handle_events(events)

    def update(self):
        self.play_screen.update()
        for button in self.buttons:
            button.update()

    def render(self):
        self.play_screen.render()
        self.render_base(self.game.screen, self.pause_title_img, title_y=60)
        if self.border_img:
            self.game.screen.blit(
                self.border_img,
                self.border_img.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 127))
            )
        score_text = self.font.render(str(self.final_score), True, self.font_color)
        self.game.screen.blit(score_text, (SCREEN_WIDTH // 2 - score_text.get_width() // 2, 175))