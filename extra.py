import random
import pygame
from assets import load_sounds

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600

# button class used across all menu screens with a click animation
class Button:
    def __init__(self, image, pos, callback=None, border_img=None, game=None):
        self.image = image
        self.pos = pos
        self.callback = callback
        self.border_img = border_img
        self.game = game
        self.scale_factor = 1.0
        self.animating = False
        self.expanding = True
        self.scale_speed = 0.1

    # handles the expand and shrink animation, calls callback when finished
    def update(self):
        if self.animating:
            if self.expanding:
                self.scale_factor += self.scale_speed
                if self.scale_factor >= 1.35:
                    self.expanding = False
            else:
                self.scale_factor -= self.scale_speed
                if self.scale_factor <= 1.0:
                    self.scale_factor = 1.0
                    self.animating = False
                    self.expanding = True
                    if self.callback:
                        self.callback()

    # draws the button scaled to its current size centred on its position
    def render(self, screen):
        if self.border_img:
            scaled_border = pygame.transform.scale(
                self.border_img,
                (int(self.border_img.get_width() * self.scale_factor),
                 int(self.border_img.get_height() * self.scale_factor))
            )
            screen.blit(scaled_border, scaled_border.get_rect(center=self.pos))

        scaled_img = pygame.transform.scale(
            self.image,
            (int(self.image.get_width() * self.scale_factor),
             int(self.image.get_height() * self.scale_factor))
        )
        screen.blit(scaled_img, scaled_img.get_rect(center=self.pos))

    # returns true if the mouse position is within the button rect
    def check_click(self, mouse_pos):
        rect = self.image.get_rect(center=self.pos)
        return rect.collidepoint(mouse_pos)


# text input box used on the login screen for username and password
class TextInput:
    def __init__(self, x, y, w, h, font_size=38, text_color=(29, 73, 153), password=False):
        self.rect = pygame.Rect(x, y, w, h)
        self.text_color = text_color
        self.font = pygame.font.Font(None, font_size)
        self.text = ""
        self.active = False
        self.password = password
        self.caret_visible = True
        self.caret_timer = 0
        # maximum characters allowed in the input box
        self.max_length = 16

    def set_active(self, state: bool):
        self.active = state

    def handle_event(self, event):
        # clicking the box activates it
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.active = self.rect.collidepoint(event.pos)
        if event.type == pygame.KEYDOWN and self.active:
            if event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif event.key == pygame.K_RETURN:
                return
            elif event.key == pygame.K_TAB:
                return
            elif event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
                return
            if event.unicode and event.unicode.isprintable():
                self.text += event.unicode
            elif len(event.unicode) == 1:
                self.text += event.unicode

    def update(self):
        # blinks the caret every 25 frames when the box is active
        self.caret_timer += 1
        if self.caret_timer > 25:
            self.caret_visible = not self.caret_visible
            self.caret_timer = 0
        # trims text if it somehow exceeds the max length
        if len(self.text) > self.max_length:
            self.text = self.text[:self.max_length]

    def render(self, screen):
        # shows asterisks instead of characters if this is a password box
        display_text = "*" * len(self.text) if self.password else self.text
        text_surface = self.font.render(display_text, True, self.text_color)

        screen.blit(text_surface, (self.rect.x + 8, self.rect.y + 8))

        # draws a blinking caret at the end of the text when active
        if self.active and self.caret_visible:
            caret_x = self.rect.x + 8 + text_surface.get_width()
            caret_y = self.rect.y + 8
            pygame.draw.line(
                screen,
                self.text_color,
                (caret_x, caret_y),
                (caret_x, caret_y + text_surface.get_height()),
                2
            )


# base screen class that all game screens inherit from
class Screen:
    def __init__(self, game):
        self.game = game

    def handle_events(self, events):
        pass

    def update(self):
        self.game.cloud_layer.update()

    # draws the background and clouds which are shared across all screens
    def render(self):
        self.game.screen.blit(self.game.assets["background"], (0, 0))
        self.game.cloud_layer.render(self.game.screen)


# subscreen adds a border and escape to go back to menu
class SubScreen(Screen):
    def __init__(self, game):
        super().__init__(game)
        menu_border = self.game.assets.get("menu_border", None)
        if menu_border:
            self.border_img = pygame.transform.scale(
                self.game.assets.get("border", menu_border),
                (menu_border.get_width(), menu_border.get_height())
            )
        else:
            self.border_img = None

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()

            # escape returns to the main menu from any subscreen
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.game.sounds["Button"].play()
                self.back_to_menu()

    def back_to_menu(self):
        self.game.fade_transition()
        self.game.current_screen = self.game.menu_screen

    def render(self):
        super().render()
        if self.border_img:
            self.game.screen.blit(
                self.border_img,
                self.border_img.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 75))
            )


# base class for the pause game over and win overlay screens
class game_screens:
    def __init__(self, game):
        self.game = game

        # semi transparent white overlay that sits behind the buttons and title
        self.overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        self.overlay.fill((255, 255, 255, 100))

    def handle_events(self, events):
        mouse_pos = pygame.mouse.get_pos()

        # highlights the button the mouse is currently hovering over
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
                # arrow keys move the selection between buttons
                if event.key == pygame.K_DOWN:
                    self.selected_index = (self.selected_index + 1) % len(self.buttons)

                elif event.key == pygame.K_UP:
                    self.selected_index = (self.selected_index - 1) % len(self.buttons)

                elif event.key == pygame.K_RETURN:
                    selected_button = self.buttons[self.selected_index]
                    if not selected_button.animating:
                        selected_button.animating = True
                        selected_button.expanding = True
                        selected_button.scale_factor = 1.0

    def update(self, events):
        self.handle_events(events)
        for button in self.buttons:
            button.update()

    # renders the overlay title and all buttons with selection highlight
    def render_base(self, screen, title_img, title_y=60):
        screen.blit(self.overlay, (0, 0))

        screen.blit(
            title_img,
            (SCREEN_WIDTH // 2 - title_img.get_width() // 2, title_y)
        )

        for i, button in enumerate(self.buttons):
            if i == self.selected_index and not button.animating:
                rect = button.image.get_rect(center=button.pos).inflate(25, 15)
                pygame.draw.rect(screen, (29, 73, 153), rect, width=5, border_radius=10)
            button.render(screen)


# individual cloud with its own position speed and parallax depth
class Cloud:
    def __init__(self, pos, img, speed, depth):
        self.pos = list(pos)
        self.img = img
        self.speed = speed
        self.depth = depth

    # moves the cloud left to right and wraps it back around when off screen
    def update(self):
        self.pos[0] += self.speed
        if self.pos[0] > SCREEN_WIDTH + 50:
            self.pos[0] = -self.img.get_width() - 50

    def render(self, surf, offset=(0, 0)):
        x = self.pos[0] - offset[0] * self.depth
        y = self.pos[1] - offset[1] * self.depth
        surf.blit(self.img, (x, y))


# manages all clouds, sorted by depth for a parallax scrolling effect
class Clouds:
    def __init__(self, cloud_images, count=10):
        self.clouds = []
        for _ in range(count):
            self.clouds.append(Cloud(
                pos=(random.randint(0, SCREEN_WIDTH),
                     random.randint(0, SCREEN_HEIGHT // 2)),
                img=random.choice(cloud_images),
                speed=random.uniform(0.1, 0.3),
                depth=random.uniform(0.2, 0.8)
            ))
        # sorting by depth means closer clouds render on top of further ones
        self.clouds.sort(key=lambda c: c.depth)

    def update(self):
        for cloud in self.clouds:
            cloud.update()

    def render(self, surf, offset=(0, 0)):
        for cloud in self.clouds:
            cloud.render(surf, offset) 