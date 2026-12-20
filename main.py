from asyncio import events
import pygame
import assets
import bcrypt
import os
from extra import Button, Screen, SubScreen, Clouds, TextInput
from game import PlayScreen
from assets import load_assets, load_sounds

# starts the background music and loops it
def start_background_music():
    pygame.mixer.music.load("assets/Background.mp3")
    pygame.mixer.music.set_volume(0.1)
    pygame.mixer.music.play(-1)

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

username = None

# title screen shown when the game first loads
class TitleScreen(Screen):
    def __init__(self, game):
        super().__init__(game)
        self.title_img = self.game.assets["title"]
        self.title_platform = self.game.assets["title_platform"]

        self.button_center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50)
        # creates the enter button in the centre of the screen
        self.enter_button = Button(
            image=self.game.assets["enter_button"],
            pos=self.button_center,
            callback=self.enter_callback,
            border_img=self.game.assets["enter_border"],
            game=self.game
        )

    # called when enter button animation finishes, moves to menu
    def enter_callback(self):
        self.game.sounds["Button"].play()
        self.game.fade_transition()
        self.game.current_screen = self.game.menu_screen

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()

            # triggers enter button animation on keyboard press
            if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                if not self.enter_button.animating:
                    self.enter_button.animating = True
                    self.enter_button.expanding = True
                    self.enter_button.scale_factor = 1.0

            # triggers enter button animation on mouse click
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.enter_button.check_click(event.pos):
                    if not self.enter_button.animating:
                        self.enter_button.animating = True
                        self.enter_button.expanding = True
                        self.enter_button.scale_factor = 1.0

    def update(self):
        super().update()
        self.enter_button.update()

    def render(self):
        super().render()
        # draws title image in upper centre of screen
        self.game.screen.blit(
            self.title_img,
            (SCREEN_WIDTH // 2 - self.title_img.get_width() // 2, SCREEN_HEIGHT // 4)
        )
        # draws platform image at the bottom of the title screen
        self.game.screen.blit(
            self.title_platform,
            (0, SCREEN_HEIGHT - 170)
        )
        self.enter_button.render(self.game.screen)

# main menu with five navigation buttons
class MenuScreen(Screen):
    def __init__(self, game):
        super().__init__(game)
        self.menu_title = self.game.assets["menu_title"]
        self.border_img = self.game.assets["menu_border"]

        # creates all five menu buttons with their screen callbacks
        self.buttons = [
            Button(self.game.assets["play"], (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 100), self.play_screen, game=self.game),
            Button(self.game.assets["login"], (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 14), self.login_screen, game=self.game),
            Button(self.game.assets["leaderboard"], (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 72), self.leaderboard_screen, game=self.game),
            Button(self.game.assets["controls"], (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 158), self.controls_screen, game=self.game),
            Button(self.game.assets["story"], (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 244), self.story_screen, game=self.game),
        ]
        self.selected_index = 0

        self.logged_user = self.game.assets["user_log"]

        self.font = pygame.font.Font(None, 54)
        self.font_color = (29, 73, 153)

    def handle_events(self, events):
        mouse_pos = pygame.mouse.get_pos()
        # checks if mouse is hovering over a button to highlight it
        for i, button in enumerate(self.buttons):
            rect = button.image.get_rect(center=button.pos)
            if rect.collidepoint(mouse_pos):
                self.selected_index = i
            if button.check_click(mouse_pos) and pygame.mouse.get_pressed()[0]:
                if not button.animating:
                    button.animating = True
                    button.expanding = True
                    button.scale_factor = 1.0

        for event in events:
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()

            if event.type == pygame.KEYDOWN:
                # escape goes back to title screen
                if event.key == pygame.K_ESCAPE:
                    self.game.sounds["Button"].play()
                    self.game.fade_transition()
                    self.game.current_screen = TitleScreen(self.game)

                # arrow keys move the selection highlight up and down
                if event.key == pygame.K_DOWN:
                    self.selected_index = (self.selected_index + 1) % len(self.buttons)

                if event.key == pygame.K_UP:
                    self.selected_index = (self.selected_index - 1) % len(self.buttons)

                # enter triggers the currently selected button
                if event.key == pygame.K_RETURN:
                    selected_button = self.buttons[self.selected_index]
                    if not selected_button.animating:
                        selected_button.animating = True
                        selected_button.expanding = True
                        selected_button.scale_factor = 1.0

    def update(self):
        super().update()
        for button in self.buttons:
            button.update()

    def render(self):
        super().render()
        self.game.screen.blit(self.border_img, self.border_img.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 75)))
        self.game.screen.blit(self.menu_title, self.menu_title.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 190)))
        # shows the logged in username in the top left if one is set
        self.game.screen.blit(self.logged_user,(10, 10))

        if self.game.username:
            user_text = self.font.render(str(self.game.username), True, self.font_color)
            self.game.screen.blit(user_text, (247,12))

        # draws highlight box around selected button
        for i, button in enumerate(self.buttons):
            if i == self.selected_index and not button.animating:
                rect = button.image.get_rect(center=button.pos).inflate(25, 15)
                pygame.draw.rect(self.game.screen, (29, 73, 153), rect, width=5, border_radius=10)
            button.render(self.game.screen)

    # callback functions for each menu button
    def play_screen(self): self.game.sounds["Button"].play(); self.game.fade_transition(); self.game.current_screen = PlayScreen(self.game)
    def login_screen(self): self.game.sounds["Button"].play(); self.game.fade_transition(); self.game.current_screen = LoginScreen(self.game)
    def leaderboard_screen(self): self.game.sounds["Button"].play(); self.game.fade_transition(); self.game.current_screen = LeaderboardScreen(self.game)
    def controls_screen(self): self.game.sounds["Button"].play(); self.game.fade_transition(); self.game.current_screen = ControlsScreen(self.game)
    def story_screen(self): self.game.sounds["Button"].play(); self.game.fade_transition(); self.game.current_screen = StoryScreen(self.game)


# handles login and signup with password hashing
class LoginScreen(SubScreen):
    def __init__(self, game):
        super().__init__(game)

        self.login_title = self.game.assets["login_title"]
        self.username_label = self.game.assets["username"]
        self.password_label = self.game.assets["password"]
        self.username = ""

        # creates text input boxes for username and password
        self.username_box = TextInput(SCREEN_WIDTH//2 + 28, SCREEN_HEIGHT//2 - 95, 250, 40)
        self.password_box = TextInput(SCREEN_WIDTH//2 + 28, SCREEN_HEIGHT//2 + 15, 250, 40, password=True)
        self.input_boxes = [self.username_box, self.password_box]

        self.login_button = Button(
            self.game.assets["login_button2"],
            (SCREEN_WIDTH//2 - 130, SCREEN_HEIGHT//2 + 175),
            callback=self.login_pressed, game=self.game
        )

        self.signup_button = Button(
            self.game.assets["signup_button"],
            (SCREEN_WIDTH//2 + 130, SCREEN_HEIGHT//2 + 175),
            callback=self.signup_pressed, game=self.game
        )

        # list of all selectable items for keyboard navigation
        self.selectables = [
            self.username_box,
            self.password_box,
            self.login_button,
            self.signup_button
        ]

        self.selected_index = 0
        self.username_box.active = True

    def login_pressed(self):
        # rejects login if either field is empty
        if not self.username_box.text.strip() or not self.password_box.text.strip():
            return
        # reads users file and checks username and hashed password
        with open("assets/users.txt", "r") as users:
            for user in users.readlines():
                username, stored_hashed_password = user.split(",")
                username = username.strip()
                stored_hashed_password = stored_hashed_password.strip()
                if self.username_box.text == username:
                    stored_hashed_password_bytes = stored_hashed_password.encode('utf-8')
                    entered_password_bytes = self.password_box.text.encode('utf-8')
                    # uses bcrypt to verify the entered password against the stored hash
                    if bcrypt.checkpw(entered_password_bytes, stored_hashed_password_bytes):
                        self.game.username = username
                        self.back_to_menu()
                        return
                    else:
                        return

    def signup_pressed(self):
        # rejects signup if either field is empty
        if not self.username_box.text.strip() or not self.password_box.text.strip():
            return
        # checks if the username already exists to prevent duplicates
        with open("assets/users.txt", "r") as users:
            for user in users.readlines():
                username, _ = user.split(",")
                if self.username_box.text == username.strip():
                    return
        # hashes the password with bcrypt before saving
        uncompleted_hashed_password = self.password_box.text.encode('utf-8')
        salt = bcrypt.gensalt()
        hashed_password_bytes = bcrypt.hashpw(uncompleted_hashed_password, salt)
        hashed_password_str = hashed_password_bytes.decode('utf-8')
        username_password = self.username_box.text + "," + hashed_password_str + "\n"
        self.game.username = self.username_box.text
        # appends new user to the users file
        with open("assets/users.txt", "a") as users:
            users.write(username_password)
        self.game.sounds["Button"].play()
        self.back_to_menu()
        return

    # moves the keyboard selection between input boxes and buttons
    def move_selection(self, direction):
        if direction == "UP":
            self.selected_index = max(0, self.selected_index - 1)
        elif direction == "DOWN":
            self.selected_index = min(len(self.selectables) - 1, self.selected_index + 1)
        elif direction == "LEFT" and self.selected_index >= 2:
            self.selected_index = 2
        elif direction == "RIGHT" and self.selected_index >= 2:
            self.selected_index = 3

        for i, box in enumerate(self.input_boxes):
            box.active = (i == self.selected_index)

    def handle_events(self, events):
        super().handle_events(events)

        mouse_pos = pygame.mouse.get_pos()

        # updates selected index based on mouse position
        for i, item in enumerate(self.selectables):
            if isinstance(item, TextInput):
                if item.rect.collidepoint(mouse_pos):
                    self.selected_index = i
            elif isinstance(item, Button):
                rect = item.image.get_rect(center=item.pos)
                if rect.collidepoint(mouse_pos):
                    self.selected_index = i

        for i, box in enumerate(self.input_boxes):
            box.active = (i == self.selected_index)

        for event in events:
            for box in self.input_boxes:
                box.handle_event(event)

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    self.move_selection("UP")
                if event.key == pygame.K_DOWN:
                    self.move_selection("DOWN")
                if event.key == pygame.K_LEFT:
                    self.move_selection("LEFT")
                if event.key == pygame.K_RIGHT:
                    self.move_selection("RIGHT")

                if event.key == pygame.K_BACKSPACE:
                    selected = self.selectables[self.selected_index]
                    if isinstance(selected, TextInput):
                        selected.text = selected.text[:-1]

                # tab moves down to the next field
                if event.key == pygame.K_TAB:
                    self.move_selection("DOWN")

                if event.key == pygame.K_RETURN:
                    selected = self.selectables[self.selected_index]
                    if isinstance(selected, TextInput):
                        self.move_selection("DOWN")
                    elif isinstance(selected, Button):
                        selected.animating = True
                        selected.expanding = True
                        selected.scale_factor = 1.0

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                selected = self.selectables[self.selected_index]
                if isinstance(selected, Button):
                    selected.animating = True

    def update(self):
        super().update()
        for box in self.input_boxes:
            box.update()
        for button in (self.login_button, self.signup_button):
            button.update()

    def render(self):
        super().render()
        self.game.screen.blit(self.login_title, self.login_title.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 190)))
        self.game.screen.blit(self.username_label, self.username_label.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 80)))
        self.game.screen.blit(self.password_label, self.password_label.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 30)))

        selected = self.selectables[self.selected_index]

        # draws highlight box around whichever item is currently selected
        if isinstance(selected, TextInput):
            pygame.draw.rect(self.game.screen, (29,73,153), selected.rect.inflate(10,10), width=5, border_radius=10)
        else:
            rect = selected.image.get_rect(center=selected.pos).inflate(25,15)
            pygame.draw.rect(self.game.screen, (29,73,153), rect, width=5, border_radius=10)

        for box in self.input_boxes:
            box.render(self.game.screen)

        self.login_button.render(self.game.screen)
        self.signup_button.render(self.game.screen)


# shows the top 5 scores sorted using merge sort
class LeaderboardScreen(SubScreen):
    def __init__(self, game):
        super().__init__(game)

        self.leaderboard_title = self.game.assets["leaderboard_title"]
        self.leaderboard_text = self.game.assets["leaderboard_text"]

        self.font = pygame.font.Font(None, 50)
        self.font_color = (29, 73, 153)

        self.top5 = self.read_sort_leaderboard()

    # merge sort recursively splits the list in half then merges in order
    def merge_sort_leaderboard(self, arr):
        if len(arr) <= 1:
            return arr
        mid = len(arr) // 2
        left = self.merge_sort_leaderboard(arr[:mid])
        right = self.merge_sort_leaderboard(arr[mid:])
        return self.merge(left, right)

    # merges two sorted halves into one descending list by score
    def merge(self, left, right):
        result = []
        i = j = 0
        while i < len(left) and j < len(right):
            if left[i][1] > right[j][1]:
                result.append(left[i])
                i += 1
            else:
                result.append(right[j])
                j += 1
        result.extend(left[i:])
        result.extend(right[j:])
        return result

    def read_sort_leaderboard(self):
        leaderboard = []

        # creates the file if it doesnt exist yet to avoid a crash
        if not os.path.exists("assets/leaderboard.txt"):
            open("assets/leaderboard.txt", "w").close()

        with open("assets/leaderboard.txt", "r") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    username, score = line.split(",")
                    leaderboard.append((username, int(score)))
                except ValueError:
                    # skips any malformed lines rather than crashing
                    print(f"Invalid line in leaderboard file: {line}")

        sorted_leaderboard = self.merge_sort_leaderboard(leaderboard)
        # only returns the top 5 entries
        return sorted_leaderboard[:5]

    def update(self):
        return super().update()

    def render(self):
        super().render()
        self.game.screen.blit(self.leaderboard_title, self.leaderboard_title.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 190)))

        # fixed screen positions for each of the five leaderboard rows
        positions = [
            {"username": (155, 250), "score": (450, 250)},
            {"username": (155, 317), "score": (450, 317)},
            {"username": (155, 382), "score": (450, 382)},
            {"username": (155, 442), "score": (450, 442)},
            {"username": (155, 504), "score": (450, 504)},
        ]

        # renders each username and score at the correct position
        for i, (username, score) in enumerate(self.top5):
            user_text = self.font.render(username, True, self.font_color)
            score_text = self.font.render(str(score), True, self.font_color)
            self.game.screen.blit(user_text, positions[i]["username"])
            self.game.screen.blit(score_text, positions[i]["score"])

        self.game.screen.blit(self.leaderboard_text, self.leaderboard_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 80)))


# displays the controls image asset
class ControlsScreen(SubScreen):
    def __init__(self, game):
        super().__init__(game)
        self.controls_title = self.game.assets["controls_title"]
        self.controls_text = self.game.assets["controls_text"]

    def render(self):
        super().render()
        self.game.screen.blit(self.controls_title, self.controls_title.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 190)))
        self.game.screen.blit(self.controls_text, self.controls_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 80)))


# displays the story image asset
class StoryScreen(SubScreen):
    def __init__(self, game):
        super().__init__(game)
        self.story_title = self.game.assets["story_title"]
        self.story_text = self.game.assets["story_text"]

    def render(self):
        super().render()
        self.game.screen.blit(self.story_title, self.story_title.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 190)))
        self.game.screen.blit(self.story_text, self.story_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 80)))


# main game class that sets everything up and runs the game loop
class Game:
    def __init__(self):
        pygame.init()
        pygame.mixer.init()
        start_background_music()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("LEFT BEHIND")

        self.assets = load_assets()
        self.sounds = load_sounds()

        self.clock = pygame.time.Clock()
        self.assets = load_assets()
        self.cloud_layer = Clouds(self.assets["clouds"], count=10)

        self.menu_screen = MenuScreen(self)
        self.current_screen = TitleScreen(self)

        # stores the currently 
        #  in username, none if not logged in
        self.username = None

    # fades the screen to black between screen transitions
    def fade_transition(self, speed=5):
        fade_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        fade_surface.fill((0, 0, 0))
        for alpha in range(0, 255, speed):
            fade_surface.set_alpha(alpha)
            self.screen.blit(self.assets["background"], (0, 0))
            self.cloud_layer.render(self.screen)
            self.screen.blit(fade_surface, (0, 0))
            pygame.display.update()
            self.clock.tick(FPS)

    # main game loop that handles events, updates and renders every frame
    def run(self):
        while True:
            events = pygame.event.get()
            self.current_screen.handle_events(events)
            self.current_screen.update()
            self.current_screen.render()
            pygame.display.flip()
            self.clock.tick(FPS)

if __name__ == "__main__":
    game = Game()
    game.run()