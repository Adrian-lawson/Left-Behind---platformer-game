import pygame

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600

# loads an image, converts it for alpha transparency and optionally scales it
def load_image(path, size=None):
    img = pygame.image.load(path).convert_alpha()
    if size:
        img = pygame.transform.scale(img, size)
    return img

# loads all game images into a dictionary so they can be accessed by key
def load_assets():
    assets = {}

    # background and shared environment images
    assets["background"] = load_image("assets/images/background.png",(SCREEN_WIDTH, SCREEN_HEIGHT))
    assets["border"] = load_image("assets/text/border.png",(650, 550))
    assets["clouds"] = [load_image("assets/images/clouds/cloud_1.png"),load_image("assets/images/clouds/cloud_2.png")]

    # title screen assets
    assets["title"] = load_image("assets/text/Left behind TITLE.png",(700, 100))
    assets["enter_button"] = load_image("assets/text/Enter BUTTON.png",(220, 48))
    assets["enter_border"] = load_image("assets/text/enter img border BUTTON.png",(240, 70))
    assets["title_platform"] = load_image("assets/images/title platform.png",(SCREEN_WIDTH, 175))

    # scales menu buttons to 78% of their original size for consistency
    scale = 0.78
    def scaled(path):
        img = load_image(path)
        return pygame.transform.scale(
            img,
            (int(img.get_width() * scale), int(img.get_height() * scale))
        )

    # menu screen assets
    assets["menu_title"] = load_image("assets/text/menu BUTTON.png",(380, 80))
    assets["play"] = scaled("assets/text/play BUTTON.png")
    assets["login"] = scaled("assets/text/login BUTTON.png")
    assets["leaderboard"] = scaled("assets/text/leaderboard BUTTON.png")
    assets["controls"] = scaled("assets/text/controls BUTTON.png")
    assets["story"] = scaled("assets/text/story BUTTON.png")
    assets["user_log"] = load_image("assets/text/username_log.png", (220,40))
    assets["menu_border"] = load_image("assets/text/border.png",(600, 430))

    # login screen assets
    assets["login_title"] = load_image("assets/text/login TITLE.png",(260, 50))
    assets["username"] = load_image("assets/text/username.png",(570, 50))
    assets["password"] = load_image("assets/text/password.png",(570, 50))
    assets["login_button2"] = load_image("assets/text/login BUTTON 2.png",(200, 40))
    assets["signup_button"] = load_image("assets/text/sign up BUTTON.png",(200, 40))
    assets["login_border"] = load_image("assets/text/enter img border BUTTON.png",(220, 70))

    # leaderboard screen assets
    assets["leaderboard_title"] = load_image("assets/text/leaderboard.png",(460, 90))
    assets["leaderboard_text"] = load_image("assets/text/leaderboard text.png",(580, 380))

    # controls and story screen assets
    assets["controls_title"] = load_image("assets/text/Control.png",(320, 65))
    assets["controls_text"] = load_image("assets/text/control text.png",(570, 380))
    assets["story_title"] = load_image("assets/text/Story.png",(250, 50))
    assets["story_text"] = load_image("assets/text/story text.png",(580, 380))

    # grass tile assets
    assets["TLG"] = load_image("assets/images/tiles/grass/TLG.png",(64, 64))
    assets["TMG"] = load_image("assets/images/tiles/grass/TMG.png",(64, 64))
    assets["TRG"] = load_image("assets/images/tiles/grass/TRG.png",(64, 64))
    assets["MLG"] = load_image("assets/images/tiles/grass/MLG.png",(64, 64))
    assets["MMG"] = load_image("assets/images/tiles/grass/MMG.png",(64, 64))
    assets["MRG"] = load_image("assets/images/tiles/grass/MRG.png",(64, 64))
    assets["TSG"] = load_image("assets/images/tiles/grass/TSG.png",(64, 64))

    # stone tile assets
    assets["TLS"] = load_image("assets/images/tiles/stone/TLS.png",(64, 64))
    assets["TMS"] = load_image("assets/images/tiles/stone/TMS.png",(64, 64))
    assets["TRS"] = load_image("assets/images/tiles/stone/TRS.png",(64, 64))
    assets["BLS"] = load_image("assets/images/tiles/stone/BLS.png",(64, 64))
    assets["BMS"] = load_image("assets/images/tiles/stone/BMS.png",(64, 64))
    assets["BRS"] = load_image("assets/images/tiles/stone/BRS.png",(64, 64))
    assets["SLS"] = load_image("assets/images/tiles/stone/SLS.png",(64, 64))
    assets["SRS"] = load_image("assets/images/tiles/stone/SRS.png",(64, 64))
    assets["SS"] = load_image("assets/images/tiles/stone/SS.png",(64, 64))
    assets["SSS"] = load_image("assets/images/tiles/stone/SSS.png",(64, 64))

    # decorative tile assets (no collision)
    assets["box"] = load_image("assets/images/tiles/decor/box.png",(45, 45))
    assets["bush"] = load_image("assets/images/tiles/decor/Bush.png",(64, 32))
    assets["tree"] = load_image("assets/images/tiles/decor/tree.png",(74, 111))
    assets["stone"] = load_image("assets/images/tiles/decor/stone.png",(96, 32))
    assets["flower1"] = load_image("assets/images/tiles/decor/flower1.png",(64, 64))
    assets["flower2"] = load_image("assets/images/tiles/decor/flower2.png",(64, 64))
    assets["flower3"] = load_image("assets/images/tiles/decor/flower3.png",(64, 64))

    assets["Bunker"] = load_image("assets/images/Bunker.png",(256, 128))

    # HUD assets for lives and score display
    assets["lives"] = load_image("assets/text/Lives.png",(132, 35))
    assets["heart"] = load_image("assets/images/life_alive.svg",(50, 50))
    assets["score"] = load_image("assets/text/scores.png",(162, 35))

    # pause, game over and win screen assets
    assets["pause_title"] = load_image("assets/text/Paused.png",(420, 84))
    assets["pause"] = load_image("assets/images/Pause.png",(94, 94))
    assets["resume"] = load_image("assets/text/Resume.png",(280, 56))
    assets["restart"] = load_image("assets/text/Restart.png",(280, 56))
    assets["menu"] = load_image("assets/text/Menu.png",(168, 56))
    assets["control"] = load_image("assets/text/controls BUTTON.png",(322, 56))
    assets["gameover_title"] = load_image("assets/text/GameOver.png",(420, 84))
    assets["leaderboards"] = load_image("assets/text/leaderboard BUTTON.png", (320, 56))
    assets["win_title"] = load_image("assets/text/Winning.png",(546, 109))

    return assets

# loads all sound effects into a dictionary and sets their volume
def load_sounds():
    sounds = {}

    sounds["jump"] = pygame.mixer.Sound("assets/sfx/Jump.wav")
    sounds["slide"] = pygame.mixer.Sound("assets/sfx/Slide.wav")
    sounds["zombie_die"] = pygame.mixer.Sound("assets/sfx/Zombie_die.wav")
    sounds["Hit"] = pygame.mixer.Sound("assets/sfx/Hit.wav")
    sounds["Falling"] = pygame.mixer.Sound("assets/sfx/Falling.wav")
    sounds["footstep"] = pygame.mixer.Sound("assets/sfx/Footstep.wav")
    sounds["Button"] = pygame.mixer.Sound("assets/sfx/Button.wav")
    sounds["Gameover"] = pygame.mixer.Sound("assets/sfx/GameOver.wav")
    sounds["Winning"] = pygame.mixer.Sound("assets/sfx/Winning.wav")

    # sets all sounds to 20% volume so they dont overpower the music
    for sound in sounds.values():
        sound.set_volume(0.1)    # change this plaease

    return sounds