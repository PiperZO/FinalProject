import pygame
import random
import math
import sys
import os

pygame.init()

WIDTH = 800
HEIGHT = 600
GROUND_Y = HEIGHT - 50
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Supremedoll Falling Items")
clock = pygame.time.Clock()

IMAGE_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images")

PLAYER_SIZE = (90, 130)     # the character is scaled to this HEIGHT; the width follows the drawing
ITEM_SIZE = (60, 60)        # falling items are shrunk to FIT inside this box (not stretched)
BASKET_SIZE = (90, 30)
BASKET_OFFSET_Y = 55
PORTRAIT_BOX = (164, 149)       # portraits on the menu are shrunk to fit inside this box

missing_images = []             # file names the game could not find (printed once at startup)


def find_file(filename):
    """Find a file in the images folder. Capital letters don't matter,
    so Paishi.png and paishi.png both work."""
    path = os.path.join(IMAGE_FOLDER, filename)

    if os.path.exists(path):
        return path

    if os.path.isdir(IMAGE_FOLDER):
        for name in os.listdir(IMAGE_FOLDER):
            if name.lower() == filename.lower():
                return os.path.join(IMAGE_FOLDER, name)

    return None


FONT_SCALE = 1.3     # pygame's built-in font looks smaller than most fonts, so sizes are boosted


def make_font(size):
    """Make a font. If you put a font file named font.ttf in the images folder,
    the game uses it. Otherwise it uses pygame's built-in bold font, which looks
    the same on every computer."""
    custom = find_file("font.ttf")

    if custom is not None:
        return pygame.font.Font(custom, size)

    return pygame.font.Font(None, int(size * FONT_SCALE))


font = make_font(36)
big_font = make_font(72)


def load_image(filename, size, optional=False):
    """Load a picture and resize it. Returns None if the file isn't there."""
    path = find_file(filename)

    if path is None:
        if not optional:
            missing_images.append(filename)
        return None

    image = pygame.image.load(path).convert_alpha()
    return pygame.transform.scale(image, size)


def load_image_height(filename, height):
    """Load a picture and scale it to a given height. The width follows
    automatically so the drawing is never stretched."""
    path = find_file(filename)

    if path is None:
        missing_images.append(filename)
        return None

    image = pygame.image.load(path).convert_alpha()
    width, original_height = image.get_size()
    factor = height / original_height

    return pygame.transform.smoothscale(
        image,
        (max(1, int(width * factor)), height)
    )


def load_image_cover(filename, size, optional=False):
    """Load a background picture and scale it to FILL the screen without
    stretching. Anything that sticks out is cropped from the middle."""
    path = find_file(filename)

    if path is None:
        if not optional:
            missing_images.append(filename)
        return None

    image = pygame.image.load(path).convert_alpha()
    width, height = image.get_size()
    factor = max(size[0] / width, size[1] / height)
    new_size = (max(size[0], int(width * factor)), max(size[1], int(height * factor)))
    image = pygame.transform.smoothscale(image, new_size)

    left = (new_size[0] - size[0]) // 2
    top = (new_size[1] - size[1]) // 2

    return image.subsurface((left, top, size[0], size[1])).copy()


def load_image_fit(filename, box, optional=False):
    """Load a picture and shrink it to fit inside a box WITHOUT stretching it."""
    path = find_file(filename)

    if path is None:
        if not optional:
            missing_images.append(filename)
        return None

    image = pygame.image.load(path).convert_alpha()
    width, height = image.get_size()
    factor = min(box[0] / width, box[1] / height)

    return pygame.transform.smoothscale(
        image,
        (max(1, int(width * factor)), max(1, int(height * factor)))
    )


def heart_points(cx, cy, radius, rng=None, steps=48):
    """Create the outline points of a heart."""
    scale = radius / 16
    wobble = []

    if rng is not None:
        wobble = [rng.uniform(0.9, 1.1) for i in range(steps)]
        wobble = [
            (wobble[i - 1] + wobble[i] + wobble[(i + 1) % steps]) / 3
            for i in range(steps)
        ]

    points = []

    for i in range(steps):
        t = 2 * math.pi * i / steps
        hx = 16 * math.sin(t) ** 3
        hy = (
            13 * math.cos(t)
            - 5 * math.cos(2 * t)
            - 2 * math.cos(3 * t)
            - math.cos(4 * t)
        )

        k = wobble[i] if rng is not None else 1
        points.append(
            (cx + hx * scale * k, cy - (hy + 2.5) * scale * k)
        )

    return points


def draw_splatter(surface, color, shine, cx, cy, radius, seed):
    """Draw a heart-shaped paint splatter."""
    rng = random.Random(seed)

    outline = heart_points(cx, cy, radius, rng)
    pygame.draw.polygon(surface, color, outline)

    for i in range(9):
        px, py = outline[rng.randrange(len(outline))]
        dx, dy = px - cx, py - cy
        length = math.hypot(dx, dy) or 1
        dx, dy = dx / length, dy / length

        far = radius * rng.uniform(0.3, 0.75)
        stop = (px + dx * far, py + dy * far)
        size = max(4, int(radius * rng.uniform(0.09, 0.2)))

        pygame.draw.line(surface, color, (px, py), stop, size + 2)
        pygame.draw.circle(surface, color, stop, size)

    for i in range(4):
        angle = rng.uniform(0, 2 * math.pi)
        distance = radius * rng.uniform(1.25, 1.7)

        pygame.draw.polygon(
            surface,
            color,
            heart_points(
                cx + math.cos(angle) * distance,
                cy + math.sin(angle) * distance,
                max(5, int(radius * rng.uniform(0.12, 0.2)))
            )
        )

    for i in range(3):
        drip_x = cx + rng.randint(
            -int(radius * 0.55),
            int(radius * 0.55)
        )

        drip_len = rng.randint(
            int(radius * 0.9),
            int(radius * 1.8)
        )

        width = rng.randint(4, 7)

        pygame.draw.polygon(
            surface,
            color,
            [
                (drip_x - width, cy),
                (drip_x + width, cy),
                (drip_x + width // 2, cy + drip_len),
                (drip_x - width // 2, cy + drip_len)
            ]
        )

        pygame.draw.circle(
            surface,
            color,
            (drip_x, cy + drip_len),
            width // 2 + 2
        )

    pygame.draw.ellipse(
        surface,
        shine,
        (
            int(cx - radius * 0.65),
            int(cy - radius * 0.7),
            int(radius * 0.35),
            int(radius * 0.2)
        )
    )


def make_gradient(top_color, bottom_color):
    """Create a smooth background gradient."""
    small = pygame.Surface((1, 32))

    for y in range(32):
        t = y / 31

        color = tuple(
            int(top_color[i] + (bottom_color[i] - top_color[i]) * t)
            for i in range(3)
        )

        small.set_at((0, y), color)

    return pygame.transform.smoothscale(small, (WIDTH, HEIGHT))


def make_vignette(color, max_alpha):
    """Darken the corners of the screen."""
    small = pygame.Surface((32, 24), pygame.SRCALPHA)

    for y in range(24):
        for x in range(32):
            dx = (x / 31 - 0.5) * 2
            dy = (y / 23 - 0.5) * 2
            distance = math.sqrt(dx * dx + dy * dy) / 1.414

            small.set_at(
                (x, y),
                (
                    color[0],
                    color[1],
                    color[2],
                    int(max_alpha * distance ** 2.2)
                )
            )

    return pygame.transform.smoothscale(small, (WIDTH, HEIGHT))


SPIN_SPEED = 0.006
WEDGES = 28
RAY_CENTER = (WIDTH // 2, int(GROUND_Y * 0.5))
ray_layer = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)


def draw_rays(color, angle):
    """Draw the rotating sunburst."""
    ray_layer.fill((0, 0, 0, 0))

    for i in range(0, WEDGES, 2):
        a1 = angle + 2 * math.pi * i / WEDGES
        a2 = angle + 2 * math.pi * (i + 1) / WEDGES

        pygame.draw.polygon(
            ray_layer,
            color,
            [
                RAY_CENTER,
                (
                    RAY_CENTER[0] + math.cos(a1) * 1200,
                    RAY_CENTER[1] + math.sin(a1) * 1200
                ),
                (
                    RAY_CENTER[0] + math.cos(a2) * 1200,
                    RAY_CENTER[1] + math.sin(a2) * 1200
                )
            ]
        )

    screen.blit(ray_layer, (0, 0))


def make_background(theme):

    if theme == "pink":
        top, bottom = (255, 120, 185), (255, 180, 218)
        rays = (255, 255, 255, 34)
        dots = (235, 70, 140)
        splat, shadow, shine = (
            (232, 30, 112),
            (135, 0, 60),
            (255, 150, 195)
        )
        zigzag, zigzag_back = (20, 20, 20), (150, 0, 70)
        floor_a, floor_b = (20, 20, 20), (245, 245, 245)
        vignette = ((110, 0, 55), 120)

    else:
        top, bottom = (14, 10, 20), (40, 28, 52)
        rays = (255, 60, 150, 26)
        dots = (75, 55, 95)
        splat, shadow, shine = (
            (255, 50, 150),
            (140, 10, 80),
            (255, 170, 215)
        )
        zigzag, zigzag_back = (255, 50, 150), (140, 10, 80)
        floor_a, floor_b = (15, 10, 20), (255, 50, 150)
        vignette = ((0, 0, 0), 150)

    backdrop = make_gradient(top, bottom)
    foreground = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)

    max_distance = math.hypot(WIDTH / 2, GROUND_Y / 2)

    for row, y in enumerate(range(12, GROUND_Y, 24)):
        for x in range(12 + (row % 2) * 12, WIDTH, 24):
            distance = math.hypot(
                x - WIDTH / 2,
                y - GROUND_Y / 2
            ) / max_distance

            dot_radius = int((distance - 0.45) * 9)

            if dot_radius > 0:
                pygame.draw.circle(
                    foreground,
                    dots,
                    (x, y),
                    dot_radius
                )

    spots = [
        (95, 120, 62, 1),
        (690, 105, 76, 2),
        (28, 410, 44, 3),
        (775, 430, 50, 4),
        (420, 28, 34, 5)
    ]

    for cx, cy, radius, seed in spots:
        draw_splatter(
            foreground, shadow, shadow,
            cx + 7, cy + 7, radius, seed
        )

        draw_splatter(
            foreground, splat, shine,
            cx, cy, radius, seed
        )

    vignette_color, vignette_alpha = vignette

    foreground.blit(
        make_vignette(vignette_color, vignette_alpha),
        (0, 0)
    )

    for offset, color in [(8, zigzag_back), (0, zigzag)]:
        points = [(0, offset)]

        for x in range(0, WIDTH + 40, 40):
            points.append((x, offset))
            points.append((x + 20, offset + 22))

        points.append((WIDTH + 40, offset))
        pygame.draw.polygon(foreground, color, points)


    for row in range(2):
        for col in range(WIDTH // 25):
            color = (
                floor_a
                if (row + col) % 2 == 0
                else floor_b
            )

            pygame.draw.rect(
                foreground,
                color,
                (col * 25, GROUND_Y + row * 25, 25, 25)
            )

    pygame.draw.rect(
        foreground,
        zigzag if theme == "black" else (230, 30, 110),
        (0, GROUND_Y, WIDTH, 4)
    )

    return backdrop, foreground, rays



CHARACTERS = [
    {
        "name": "Paishi Ichigo",
        "color": (255, 150, 200),
        "theme": "pink",
        "bg_file": "bg1.png",
        "portrait_file": "paishi.png",          # picture on the character select menu
        "stand_file": "Paishi_stand.png",
        "run_file": "Paishi_run.png",
        "item_files": [
            "Paishi_item1.png",
            "Paishi_item2.png",
            "Paishi_item3.png"
        ],
        "item_colors": [(255, 0, 0), (255, 165, 0), (0, 200, 0)],   # used if no item pictures
    },
    {
        "name": "Kokichi Oma",
        "color": (170, 120, 255),
        "theme": "black",
        "bg_file": "bg2.png",
        "portrait_file": "kokichi.png",         # picture on the character select menu
        "stand_file": "Kokichi_stand.png",
        "run_file": "Kokichi_run.png",
        "item_files": [
            "Kokichi_item1.png",
            "Kokichi_item2.png",
            "Kokichi_item3.png"
        ],
        "item_colors": [(255, 255, 0), (200, 100, 255), (0, 255, 255)],
    }
]


for character in CHARACTERS:
    character["portrait_img"] = load_image_fit(
        character["portrait_file"], PORTRAIT_BOX
    )

    character["stand_img"] = load_image_height(
        character["stand_file"], PLAYER_SIZE[1]
    )

    character["run_img"] = load_image_height(
        character["run_file"], PLAYER_SIZE[1]
    )

    # how wide the character really is (used to keep them on the screen)
    if character["stand_img"] is not None:
        character["player_w"] = character["stand_img"].get_width()
    else:
        character["player_w"] = PLAYER_SIZE[0]

    custom_bg = load_image_cover(
        character["bg_file"], (WIDTH, HEIGHT), optional=True
    )

    if custom_bg is not None:
        character["backdrop"] = custom_bg
        character["foreground"] = None
        character["rays"] = None

    else:
        (
            character["backdrop"],
            character["foreground"],
            character["rays"]
        ) = make_background(character["theme"])

    character["item_imgs"] = []

    for filename in character["item_files"]:
        img = load_image_fit(filename, ITEM_SIZE)

        if img is not None:
            character["item_imgs"].append(img)

bad_img = load_image_fit("negative_item.png", ITEM_SIZE, optional=True)

# Optional mascot: save a drawing as images/mascot.png to show it in the corner.
MASCOT_SIZE = (130, 130)
MASCOT_POS = (WIDTH - 150, 40)
mascot_img = load_image_fit("mascot.png", MASCOT_SIZE, optional=True)

if len(missing_images) > 0:
    print("These pictures were not found in the images folder")
    print("(placeholders will be used instead):")

    for name in missing_images:
        print("  -", name)


GAMEOVER_BACKDROP = make_gradient(
    (20, 0, 8),
    (85, 0, 30)
)

GAMEOVER_BACKDROP.blit(
    make_vignette((0, 0, 0), 170),
    (0, 0)
)

BLOOD = (225, 15, 65)
BLOOD_SHADOW = (95, 0, 28)
BLOOD_SHINE = (255, 120, 150)

GAMEOVER_SPLATS = [
    (400, 290, 175, 21),
    (115, 140, 90, 22),
    (690, 150, 105, 23),
    (110, 480, 75, 24),
    (705, 470, 90, 25)
]

title_font = make_font(112)
small_font = make_font(40)


def make_title_card(text):
    """Create a dramatic title with an outline and pink shadow."""
    main = title_font.render(text, True, (255, 255, 255))
    outline = title_font.render(text, True, (15, 0, 5))
    shadow = title_font.render(text, True, (255, 40, 110))

    width, height = main.get_size()

    card = pygame.Surface(
        (width + 40, height + 40),
        pygame.SRCALPHA
    )

    card.blit(shadow, (28, 28))

    for dx in (-4, 0, 4):
        for dy in (-4, 0, 4):
            if dx != 0 or dy != 0:
                card.blit(outline, (20 + dx, 20 + dy))

    card.blit(main, (20, 20))

    if card.get_width() > 700:
        factor = 700 / card.get_width()

        card = pygame.transform.smoothscale(
            card,
            (
                700,
                int(card.get_height() * factor)
            )
        )

    return card


GAMEOVER_TITLE = make_title_card("GAME OVER")

gameover_timer = 0
gameover_drips = []
high_score = 0


def start_gameover():
    global gameover_timer, gameover_drips, high_score

    gameover_timer = 0
    gameover_drips = []

    for i in range(16):
        gameover_drips.append(
            (
                random.randint(0, WIDTH),
                random.randint(8, 18),
                random.randint(90, 380),
                random.uniform(2.5, 6)
            )
        )

    if score > high_score:
        high_score = score


def draw_text_center_shadow(text, text_font, y):
    img = text_font.render(text, True, (255, 255, 255))
    shadow = text_font.render(text, True, (10, 0, 5))

    x = WIDTH // 2 - img.get_width() // 2

    screen.blit(shadow, (x + 3, y + 3))
    screen.blit(img, (x, y))


def draw_game_over():
    t = gameover_timer

    screen.blit(GAMEOVER_BACKDROP, (0, 0))
    draw_rays((255, 30, 80, 34), spin_angle)

    # Screen shake
    shake = max(0, 14 - t // 2)

    ox = random.randint(-shake, shake)
    oy = random.randint(-shake, shake)

    # Heart splatters
    pop = min(1.0, t / 18)
    grow = 1 - (1 - pop) ** 3

    for cx, cy, radius, seed in GAMEOVER_SPLATS:
        r = radius * grow

        if r >= 3:
            draw_splatter(
                screen,
                BLOOD_SHADOW,
                BLOOD_SHADOW,
                cx + ox + 7,
                cy + oy + 7,
                r,
                seed
            )

            draw_splatter(
                screen,
                BLOOD,
                BLOOD_SHINE,
                cx + ox,
                cy + oy,
                r,
                seed
            )

    for x, width, max_length, speed in gameover_drips:
        length = int(min(max_length, t * speed))

        if length > 0:
            pygame.draw.rect(
                screen,
                BLOOD_SHADOW,
                (x - width // 2 + 3, 0, width, length + 3)
            )

            pygame.draw.circle(
                screen,
                BLOOD_SHADOW,
                (x + 3, length + 3),
                width // 2 + 3
            )

            pygame.draw.rect(
                screen,
                BLOOD,
                (x - width // 2, 0, width, length)
            )

            pygame.draw.circle(
                screen,
                BLOOD,
                (x, length),
                width // 2 + 3
            )

    scale = 1 + 1.2 * (1 - min(1.0, t / 14)) ** 2

    card_w, card_h = GAMEOVER_TITLE.get_size()
    title = GAMEOVER_TITLE

    if scale > 1.01:
        title = pygame.transform.smoothscale(
            GAMEOVER_TITLE,
            (
                int(card_w * scale),
                int(card_h * scale)
            )
        )

    title.set_alpha(min(255, t * 40))

    screen.blit(
        title,
        title.get_rect(
            center=(WIDTH // 2 + ox, 150 + oy)
        )
    )

    if t > 22:
        draw_text_center_shadow(
            "Despair has arrived...",
            small_font,
            250
        )

    if t > 30:
        draw_text_center_shadow(
            "Final Score: " + str(score),
            big_font,
            305
        )

    if t > 38:
        draw_text_center_shadow(
            "Best: " + str(high_score),
            font,
            385
        )

    if t > 46:
        draw_text_center_shadow(
            "Press R to restart",
            font,
            455
        )

        draw_text_center_shadow(
            "Press M for character select",
            font,
            495
        )


state = "select"
chosen = 0

player_x = WIDTH // 2
player_speed = 7
walk_timer = 0
facing_right = True

items = []
spawn_timer = 0
score = 0
misses = 0

MAX_MISSES = 3
BAD_ITEM_CHANCE = 0.15

hit_flash = 0
fall_speed = 4
spin_angle = 0


def reset_game():
    global player_x, items, spawn_timer
    global score, misses, fall_speed, hit_flash

    player_x = WIDTH // 2
    items = []
    spawn_timer = 0
    score = 0
    misses = 0
    fall_speed = 4
    hit_flash = 0


def get_basket():
    top = GROUND_Y - PLAYER_SIZE[1] + BASKET_OFFSET_Y

    return pygame.Rect(
        player_x - BASKET_SIZE[0] // 2,
        top,
        BASKET_SIZE[0],
        BASKET_SIZE[1]
    )


def draw_player():
    character = CHARACTERS[chosen]

    picture = character["stand_img"]

    if (
        character["run_img"] is not None
        and (walk_timer // 10) % 2 == 1
    ):
        picture = character["run_img"]

    if picture is not None:
        if not facing_right:
            picture = pygame.transform.flip(
                picture,
                True,
                False
            )

        rect = picture.get_rect(
            midbottom=(player_x, GROUND_Y)
        )

        screen.blit(picture, rect)

    else:
        # No picture found: draw a simple placeholder character with a basket
        pygame.draw.rect(
            screen,
            character["color"],
            (player_x - 20, GROUND_Y - 80, 40, 80)
        )

        pygame.draw.circle(
            screen,
            character["color"],
            (player_x, GROUND_Y - 95),
            20
        )

        basket = get_basket()
        pygame.draw.rect(screen, (139, 90, 43), basket)
        pygame.draw.rect(screen, (90, 55, 20), basket, 3)


def draw_item(item):
    """Draw one falling item (your picture if it has one)."""
    if item["image"] is not None:
        screen.blit(item["image"], item["rect"])

    elif item["bad"]:
        draw_bomb(item["rect"])

    else:
        pygame.draw.ellipse(screen, item["color"], item["rect"])


def draw_bomb(rect):
    """The bad item when there is no negative_item.png: a dark bomb with an X."""
    cx, cy = rect.center

    pygame.draw.line(
        screen, (200, 170, 120),
        (cx + 6, rect.top + 6), (cx + 12, rect.top - 4), 3
    )

    pygame.draw.circle(
        screen, (255, 220, 80),
        (cx + 13, rect.top - 5), 4
    )

    pygame.draw.circle(
        screen, (30, 20, 38),
        rect.center, rect.width // 2
    )

    pygame.draw.circle(
        screen, (255, 50, 120),
        rect.center, rect.width // 2, 3
    )

    pygame.draw.line(
        screen, (255, 255, 255),
        (cx - 8, cy - 8), (cx + 8, cy + 8), 3
    )

    pygame.draw.line(
        screen, (255, 255, 255),
        (cx + 8, cy - 8), (cx - 8, cy + 8), 3
    )


def draw_hearts():
    lives = MAX_MISSES - misses

    for i in range(MAX_MISSES):
        points = heart_points(
            26 + i * 40,
            82,
            16
        )

        if i < lives:
            pygame.draw.polygon(
                screen,
                (225, 15, 65),
                points
            )

        else:
            pygame.draw.polygon(
                screen,
                (70, 35, 50),
                points
            )

        pygame.draw.polygon(
            screen,
            (20, 0, 10),
            points,
            3
        )


def draw_background(character):
    screen.blit(
        character["backdrop"],
        (0, 0)
    )

    if character["rays"] is not None:
        draw_rays(
            character["rays"],
            spin_angle
        )

    if character["foreground"] is not None:
        screen.blit(
            character["foreground"],
            (0, 0)
        )


def draw_text_center(text, text_font, y, color=(255, 255, 255)):
    img = text_font.render(text, True, color)

    screen.blit(
        img,
        (WIDTH // 2 - img.get_width() // 2, y)
    )


def draw_text_shadow(text, x, y):
    screen.blit(
        font.render(text, True, (0, 0, 0)),
        (x + 2, y + 2)
    )

    screen.blit(
        font.render(text, True, (255, 255, 255)),
        (x, y)
    )


def draw_select_preview(index, center_x, center_y=400):
    """Show the character's portrait (paishi.png / kokichi.png).
    If that file is missing, use the standing picture, then a placeholder."""
    character = CHARACTERS[index]

    picture = character["portrait_img"]

    if picture is None:
        picture = character["stand_img"]

    if picture is not None:
        rect = picture.get_rect(
            center=(center_x, center_y)
        )
        screen.blit(picture, rect)

    else:
        # Placeholder portrait: replace it by adding the matching PNG file.
        placeholder = pygame.Rect(
            center_x - 76, center_y - 69, 152, 138
        )
        pygame.draw.rect(screen, (35, 20, 42), placeholder)
        pygame.draw.rect(screen, character["color"], placeholder, 4)

        # Simple stylized bust silhouette.
        pygame.draw.circle(
            screen, character["color"],
            (center_x, center_y - 24), 27
        )
        pygame.draw.ellipse(
            screen, character["color"],
            (center_x - 43, center_y + 8, 86, 65)
        )
        pygame.draw.circle(
            screen, MENU_BLACK,
            (center_x, center_y - 24), 19
        )
        pygame.draw.ellipse(
            screen, MENU_BLACK,
            (center_x - 34, center_y + 16, 68, 53)
        )

        placeholder_text = menu_small_font.render(
            "ADD PORTRAIT", True, MENU_WHITE
        )
        text_rect = placeholder_text.get_rect(
            center=(center_x, center_y + 57)
        )
        screen.blit(placeholder_text, text_rect)


#Menu
MENU_BLACK = (18, 12, 24)
MENU_PINK = (245, 35, 115)
MENU_WHITE = (250, 245, 250)
MENU_GREY = (95, 82, 100)
MENU_DARK_PINK = (105, 15, 55)

menu_title_font = make_font(64)

menu_label_font = make_font(25)

menu_small_font = make_font(18)

menu_tiny_font = make_font(14)


def draw_menu_text(text, text_font, color, center):
    image = text_font.render(
        text,
        True,
        color
    )

    screen.blit(
        image,
        image.get_rect(center=center)
    )


def draw_menu_heart(x, y, size, color):
    pygame.draw.polygon(
        screen,
        color,
        heart_points(x, y, size)
    )


def draw_character_menu():
    t = pygame.time.get_ticks() / 1000.0
    screen.fill(MENU_BLACK)

    draw_rays((245, 35, 115, 24), t * 0.18)

    stripe_shift = int((t * 38) % 48)

    for x in range(-80 - stripe_shift, WIDTH + 80, 48):
        pygame.draw.polygon(
            screen,
            MENU_PINK,
            [
                (x, 0),
                (x + 22, 0),
                (x - 8, 18),
                (x - 30, 18)
            ]
        )

        pygame.draw.polygon(
            screen,
            MENU_PINK,
            [
                (x, HEIGHT - 18),
                (x + 22, HEIGHT - 18),
                (x - 8, HEIGHT),
                (x - 30, HEIGHT)
            ]
        )

    for row, y in enumerate(range(45, HEIGHT - 25, 22)):
        pulse = 1 + 0.35 * math.sin(t * 2.4 + row * 0.35)

        for x in (
            list(range(15, 150, 22))
            + list(range(650, 790, 22))
        ):
            radius = max(
                1,
                int(2 * pulse)
            )

            pygame.draw.circle(
                screen,
                (75, 35, 60),
                (x, y),
                radius
            )

    for i in range(9):
        x = 55 + (i * 91) % 700
        base_y = 215 + (i * 67) % 290
        y = base_y + math.sin(t * 1.7 + i) * 12
        size = 5 + (i % 3) * 2
        color = MENU_PINK if i % 2 == 0 else (255, 125, 185)
        draw_menu_heart(x, y, size, color)

        sparkle_x = (x + int(math.sin(t + i) * 8)) % WIDTH
        sparkle_y = y - 18

        pygame.draw.line(
            screen,
            MENU_WHITE,
            (sparkle_x - 3, sparkle_y),
            (sparkle_x + 3, sparkle_y),
            1
        )

        pygame.draw.line(
            screen,
            MENU_WHITE,
            (sparkle_x, sparkle_y - 3),
            (sparkle_x, sparkle_y + 3),
            1
        )

    pulse = 1 + 0.018 * math.sin(t * 2.5)
    header_w = int((WIDTH - 70) * pulse)
    header_h = int(92 * pulse)
    header_rect = pygame.Rect(
        WIDTH // 2 - header_w // 2,
        84 - header_h // 2,
        header_w,
        header_h
    )

    pygame.draw.rect(
        screen,
        MENU_DARK_PINK,
        header_rect.move(5, 6)
    )

    pygame.draw.rect(
        screen,
        MENU_PINK,
        header_rect
    )

    pygame.draw.rect(
        screen,
        MENU_WHITE,
        header_rect,
        3
    )

    draw_menu_text(
        "SUPREMEDOLL",
        menu_title_font,
        MENU_WHITE,
        (WIDTH // 2, 78)
    )

    draw_menu_text(
        "Paishi and Kokichi edition",
        menu_small_font,
        MENU_BLACK,
        (WIDTH // 2, 112)
    )

    draw_menu_text(
        "CHOOSE YOUR CHARACTER",
        menu_label_font,
        MENU_WHITE,
        (WIDTH // 2, 165)
    )

    prompt_color = (
        MENU_PINK
        if int(t * 2) % 2 == 0
        else (255, 160, 200)
    )

    draw_menu_text(
        "SELECT 01 OR 02 TO BEGIN",
        menu_small_font,
        prompt_color,
        (WIDTH // 2, 192)
    )

    card_w = 300
    card_h = 285
    card_positions = [85, 415]

    for index, card_x in enumerate(card_positions):
        character = CHARACTERS[index]
        accent = character["color"]
        bob = int(math.sin(t * 2.1 + index * math.pi) * 5)
        card_y = 225 + bob

        pygame.draw.rect(
            screen,
            MENU_DARK_PINK,
            (card_x + 7, card_y + 8, card_w, card_h)
        )

        pygame.draw.rect(
            screen,
            MENU_WHITE,
            (card_x - 5, card_y - 5, card_w + 10, card_h + 10)
        )

        pygame.draw.rect(
            screen,
            accent,
            (card_x, card_y, card_w, card_h)
        )

        pygame.draw.rect(
            screen,
            MENU_BLACK,
            (card_x + 7, card_y + 7, card_w - 14, card_h - 14),
            3
        )

        pygame.draw.rect(
            screen,
            MENU_BLACK,
            (card_x + 12, card_y + 12, 58, 38)
        )

        draw_menu_text(
            "0" + str(index + 1),
            menu_label_font,
            MENU_WHITE,
            (card_x + 41, card_y + 31)
        )

        draw_menu_text(
            character["name"],
            menu_small_font,
            MENU_BLACK,
            (card_x + 185, card_y + 31)
        )

        portrait_y = card_y + 135 + int(
            math.sin(t * 2.8 + index * 1.4) * 4
        )

        draw_select_preview(
            index,
            card_x + card_w // 2,
            portrait_y
        )

        portrait_frame = pygame.Rect(
            card_x + 65,
            card_y + 55,
            170,
            155
        )

        pygame.draw.rect(
            screen,
            MENU_BLACK,
            portrait_frame,
            3
        )

        highlight_x = portrait_frame.left + int(
            (t * 45 + index * 70) % portrait_frame.width
        )

        pygame.draw.line(
            screen,
            (255, 255, 255),
            (highlight_x, portrait_frame.top + 4),
            (highlight_x, portrait_frame.bottom - 4),
            2
        )

        strip_color = (
            MENU_BLACK
            if int(t * 2 + index) % 2 == 0
            else (45, 20, 45)
        )

        pygame.draw.rect(
            screen,
            strip_color,
            (card_x + 12, card_y + 225, card_w - 24, 42)
        )

        draw_menu_text(
            "PRESS " + str(index + 1) + " TO SELECT",
            menu_label_font,
            MENU_WHITE,
            (card_x + card_w // 2, card_y + 246)
        )

        marker_y = card_y + 280 + int(
            math.sin(t * 3 + index) * 2
        )

        pygame.draw.circle(
            screen,
            MENU_WHITE,
            (card_x + card_w - 20, marker_y),
            3
        )

    pygame.draw.line(
        screen,
        MENU_PINK,
        (75, 535),
        (WIDTH - 75, 535),
        2
    )

    underline_x = 75 + int((t * 90) % (WIDTH - 150))

    pygame.draw.circle(
        screen,
        MENU_WHITE,
        (underline_x, 535),
        4
    )

    draw_menu_text(
        "Catch the items before it's too late!",
        menu_small_font,
        MENU_WHITE,
        (WIDTH // 2, 555)
    )

    draw_menu_text(
        "ARROW KEYS TO MOVE DURING THE GAME",
        menu_small_font,
        MENU_PINK,
        (WIDTH // 2, 580)
    )


while True:


    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN:

            if state == "select":

                if event.key == pygame.K_1:
                    chosen = 0
                    reset_game()
                    state = "play"

                if event.key == pygame.K_2:
                    chosen = 1
                    reset_game()
                    state = "play"

            elif state == "gameover":

                if event.key == pygame.K_r:
                    reset_game()
                    state = "play"

                if event.key == pygame.K_m:
                    state = "select"


    if state == "select":
        draw_character_menu()


    elif state == "play":

        keys = pygame.key.get_pressed()
        moving = False

        if keys[pygame.K_LEFT]:
            player_x -= player_speed
            facing_right = False
            moving = True

        if keys[pygame.K_RIGHT]:
            player_x += player_speed
            facing_right = True
            moving = True

        if moving:
            walk_timer += 1
        else:
            walk_timer = 0


        half = CHARACTERS[chosen]["player_w"] // 2

        if player_x < half:
            player_x = half

        if player_x > WIDTH - half:
            player_x = WIDTH - half

        spawn_timer += 1

        if spawn_timer >= 45:
            spawn_timer = 0

            character = CHARACTERS[chosen]
            is_bad = random.random() < BAD_ITEM_CHANCE

            if is_bad:
                image = bad_img
                color = None

            elif len(character["item_imgs"]) > 0:
                image = random.choice(character["item_imgs"])
                color = None

            else:
                image = None
                color = random.choice(character["item_colors"])

            if image is not None:
                item_w, item_h = image.get_size()
            else:
                item_w, item_h = 40, 40

            new_item = {
                "rect": pygame.Rect(
                    random.randint(20, WIDTH - item_w - 20),
                    -item_h,
                    item_w,
                    item_h
                ),
                "image": image,
                "color": color,
                "bad": is_bad
            }

            items.append(new_item)


        basket = get_basket()

        for item in items[:]:
            item["rect"].y += fall_speed

            if item["rect"].colliderect(basket):
                items.remove(item)

                if item["bad"]:
                    misses += 1
                    hit_flash = 15

                else:
                    score += 1
                    fall_speed = 4 + score // 5

            elif item["rect"].top > HEIGHT:
                items.remove(item)

                if not item["bad"]:
                    misses += 1

        if misses >= MAX_MISSES:
            state = "gameover"
            start_gameover()

        spin_angle += SPIN_SPEED

        draw_background(CHARACTERS[chosen])

        if mascot_img is not None:
            screen.blit(mascot_img, MASCOT_POS)

        for item in items:
            draw_item(item)

        draw_player()

        draw_text_shadow(
            "Score: " + str(score),
            10,
            10
        )

        draw_hearts()

        if hit_flash > 0:
            flash = pygame.Surface(
                (WIDTH, HEIGHT),
                pygame.SRCALPHA
            )

            flash.fill(
                (255, 0, 40, hit_flash * 10)
            )

            screen.blit(flash, (0, 0))
            hit_flash -= 1


    elif state == "gameover":
        spin_angle += SPIN_SPEED * 1.5
        gameover_timer += 1
        draw_game_over()

    pygame.display.flip()
    clock.tick(60)