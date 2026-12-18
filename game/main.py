import asyncio
import math
import os
import random
import pygame

# ------------------------- Settings
WIDTH, HEIGHT = 1280, 720
FPS = 60
MARGIN = 40
BOTTOM_MARGIN = 28
BUTTON_PAD = 14
TEXT_COLOR = (240, 246, 242)
DARK_TEXT = (22, 36, 32)
PANEL_COLOR = (12, 28, 30, 225)
TYPE_SPEED = 90          # typewriter speed, characters per second
HORIZON = 200
TITLE = "__title__"      # special screen shown before the story starts

BASE_DIR = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else ""


# ------------------------------------ Story
# A node with no choice is an ending
STORY = {
    "intro": {
        "text": "You are a tour guide, facilitating your way through the forest on a hike. "
                "Your job is to help the tourists find their own way back to base camp after getting lost.",
        "next": "start",
    },

    # ------------------------------------
    # Opens with campers waking up after spending their first night in their tents, destroyed after a storm came through in the middle of the night.
    "start": {
        "text": "Good morning, everyone. I hope you all had a good night’s rest. "
                "Unfortunately, our only working compass has stopped working, so we will have to work together to find a way home. "
                "There are storms approaching, so we need to get prepped.",
        "choices": [
            ("I will assign tasks to each group member and delegate the necessary actions for getting back to base camp safely", "option_A1"),
            ("Let’s discuss what needs to be done and decide as a group who can be in charge of what tasks", "option_B1"),
        ],
    },
    # Clumsy camper falls and twists ankle after being assigned to hike down the steep hill to the fruit bushes.
    "option_A1": {
        "text": "I knew I wasn’t cut out for this job! I’m too clumsy. "
                "I’m a lousy hiker but can concoct a makeshift tent like a wizard! "
                "If only someone had asked me what I’m good at.",
        "image": "ant_meme.jpg",
        "try_again": "start",
    },
    # Campers identify what needs to be done and delegate some of the tasks amongst one another, as you offer support for those that need a hand.
    "option_B1": {
        "text": "We have made a makeshift compass using Michael’s expertise! Let’s keep heading North!",
        "next": "takeaway_1",
    },
    "takeaway_1": {
        "text": "It is important to take into account the strengths and weaknesses of community members you are working with. "
                "As the facilitator, you should empower those you are leading to identify the problems themselves and encourage them to "
                "use their individual strengths to conquer those struggles.",
        "next": "second_choice",
    },

    # ------------------------------------
    "second_choice": {
        "text": "The group treks on and a few hours in, an older gentleman faints from heat exhaustion.",
        "choices": [
            ("You, the facilitator, step in and take action yourself, giving the gentleman Aspirin to ease the pain from his fall.", "option_A2"),
            ("“Does anyone in the group have medical experience? This man needs assistance!”", "option_B2"),
        ],
    },
    "option_A2": {
        "text": "The man was having a heatstroke and administering Aspirin worsened the severity of his conditions!",
        "try_again": "second_choice",
    },
    "option_B2": {
        "text": "A kind woman in the back of the group raises her hand and says she is a nurse. "
                "She identifies the symptoms as a heat stroke and uses a cold compress on the man’s forehead and offers small sips of water.",
        "next": "takeaway_2",
    },
    "takeaway_2": {
        "text": "It is important to consult the expertise of your community. "
                "Though you might be the “guide” or the facilitator, it’s impossible to know it all. "
                "Welcome collaboration and new ideas. Diverse thought is essential to growth and understanding.",
        "next": "third_choice",
    },

    # ------------------------------------
    "third_choice": {
        "text": "As hours pass and the group grows hungry, tensions begin to arise. "
                "A conflict ensues between two men in the group regarding the ownership "
                "of a walking stick found on the side of the trail.",
        "choices": [
            ("“Guys, there’s no need to fight. Whoever found the stick first is the sole owner. Now it’s settled.”", "option_A3"),
            ("“Listen guys, this is between the two of you. Please try to find a respectful solution to this matter. Is there anything I can do to help make this trip more bearable for you?”", "option_B3"),
        ],
    },
    "option_A3": {
        "text": "The arguing continues over who found the stick first. The problem persists after the group treks on.",
        "try_again": "third_choice",
    },
    "option_B3": {
        "text": "One of the men arguing asks if the group cam take a rest. He hurt his back last week, which is why he wanted the walking stick. "
                "He asks if they can set up camp for the night and try again tomorrow. You listen to his request and have the group stop for the night",
        "next": "takeaway_3",
    },
    "takeaway_3": {
        "text": "You listened to the needs of your group! Sometimes diffusing a situation means allowing them to work it out while being present in case of need for support. "
                "Today, you offered support and your campers are resting happily.",
        "next": "fourth_choice",
    },

    # ------------------------------------
    "fourth_choice": {
        "text": "The next day, the group begins their journey once again. They seem to be making good time and morale is at an all-time high. "
                "The group had been eating berries since beginning their journey and they needed something to fill them up and provide better sustenance. "
                "You encounter a deer at some point and suggest to the group that they hunt and eat it, but the group is all vegetarian.",
        "choices": [
            ("You make the executive decision to kill the deer and offer its meat to the campers. They might be vegetarian, but they’ve never been out in the wild like this. Now, they need to listen to you and eat the meat.", "option_A4"),
            ("You respect the values and traditions of the group and persist on until you run into an enormous black walnut tree. You collaborate with one of the campers who loves to cook and create a protein-rich meal together.", "option_B4"),
        ],
    },
    "option_A4": {
        "text": "The group eats meat for the first time in years. It upsets their stomachs and ensues a day of violent diarrhea and vomiting. "
                "You have to set up camp and add an additional day to your trip home.",
        "try_again": "fourth_choice",
    },
    "option_B4": {
        "text": "The group gets full bellies and smiles on their faces. There were able to honor their cultural traditions while eating a meal of substance for the first time in a couple days. "
                "Because of your dedication to their values and optimism that it would all work out provided the hope and trust they needed to finish out your journey strong.",
        "next": "takeaway_4",
    },
    "takeaway_4": {
        "text": "As the facilitator or guide, it is your job to ensure your community members feel safe, welcome, and empowered to speak up. "
                "If you devalue their experiences or their culture when it doesn’t make sense to you, you become untrustworthy and your training becomes moot.",
        "choices": [],
    },
}
START_NODE = "intro"

CHAPTER_NAMES = ["The Compass Breaks", "Heat of the Day", "Tempers Flare", "Empty Stomachs"]

# One look per chapter: dawn, midday, dusk, next morning
PALETTES = [
    {"top": (64, 86, 140), "bottom": (255, 178, 122), "sun": (980, 170, 44, (255, 228, 165)),
     "mountain": (104, 110, 156), "mid": (36, 90, 88), "near": (18, 56, 56),
     "ground": ((34, 92, 72), (16, 52, 46)), "stars": False, "cloud": (255, 214, 190)},
    {"top": (74, 150, 222), "bottom": (190, 230, 244), "sun": (640, 70, 40, (255, 248, 200)),
     "mountain": (112, 160, 190), "mid": (40, 120, 86), "near": (24, 84, 62),
     "ground": ((58, 140, 84), (30, 90, 60)), "stars": False, "cloud": (255, 255, 255)},
    {"top": (28, 24, 70), "bottom": (226, 100, 100), "sun": (1020, 90, 34, (240, 240, 225)),
     "mountain": (70, 52, 100), "mid": (30, 50, 70), "near": (14, 28, 44),
     "ground": ((30, 64, 64), (12, 32, 38)), "stars": True, "cloud": (150, 100, 140)},
    {"top": (96, 176, 206), "bottom": (252, 228, 170), "sun": (300, 120, 42, (255, 240, 180)),
     "mountain": (120, 170, 170), "mid": (44, 128, 92), "near": (26, 88, 64),
     "ground": ((70, 150, 92), (34, 96, 62)), "stars": False, "cloud": (255, 255, 250)},
]

GUIDE = {"shirt": (238, 120, 40), "hair": (70, 46, 30), "skin": (236, 190, 150), "hat": True}
CAMPERS = [
    {"shirt": (214, 86, 76), "hair": (58, 40, 30), "skin": (242, 198, 160)},
    {"shirt": (86, 140, 214), "hair": (230, 190, 80), "skin": (252, 214, 180)},
    {"shirt": (150, 110, 200), "hair": (30, 30, 40), "skin": (150, 100, 70)},
    {"shirt": (236, 160, 70), "hair": (200, 200, 205), "skin": (236, 190, 150)},
    {"shirt": (90, 180, 130), "hair": (120, 60, 40), "skin": (200, 140, 100)},
]
GUIDE_X = 250
CAMPER_XS = [380, 500, 770, 890, 1010]
CENTER_X = 635   # gap in the middle of the group holds a prop (tent, log, fire, sign)


# ------------------------------------ Helpers
def lerp(a, b, t):
    return a + (b - a) * t


def lerp_color(c1, c2, t):
    return tuple(int(lerp(c1[i], c2[i], t)) for i in range(3))


def R(x, y, w, h):
    return pygame.Rect(int(x), int(y), int(w), int(h))


def chapter_of(node_id):
    if node_id in ("intro", "start") or node_id.endswith("1"):
        return 0
    if node_id == "second_choice" or node_id.endswith("2"):
        return 1
    if node_id == "third_choice" or node_id.endswith("3"):
        return 2
    return 3


# Splits text into lines that fit within max_width pixels
def wrap_text(text, font, max_width):
    lines = []
    for paragraph in text.split("\n"):
        current = ""
        for word in paragraph.split():
            trial = f"{current} {word}".strip()
            if font.size(trial)[0] <= max_width:
                current = trial
            else:
                lines.append(current)
                current = word
        lines.append(current)  # an empty paragraph becomes a blank line
    return lines


# Load an image once, scaled to fit inside max_w x max_h (keeps proportions)
_image_cache = {}

def get_image(name, max_w, max_h):
    key = (name, max_w, max_h)
    if key not in _image_cache:
        try:
            img = pygame.image.load(os.path.join(BASE_DIR, "images", name)).convert_alpha()
            scale = min(max_w / img.get_width(), max_h / img.get_height(), 1)
            size = (max(1, int(img.get_width() * scale)), max(1, int(img.get_height() * scale)))
            _image_cache[key] = pygame.transform.smoothscale(img, size)
        except (pygame.error, FileNotFoundError):
            print(f"Could not load image: {name}")
            _image_cache[key] = None
    return _image_cache[key]


# Translucent rounded panel (cached so we don't rebuild it every frame)
_panel_cache = {}

def draw_panel(surface, rect, color, radius=18, border=None, border_w=3):
    key = (rect.w, rect.h, color, radius, border, border_w)
    panel = _panel_cache.get(key)
    if panel is None:
        panel = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.rect(panel, color, panel.get_rect(), border_radius=radius)
        if border:
            pygame.draw.rect(panel, border, panel.get_rect(), width=border_w, border_radius=radius)
        _panel_cache[key] = panel
    surface.blit(panel, rect.topleft)


def draw_text(surface, font, text, color, pos, anchor="topleft", shadow=None):
    surf = font.render(text, True, color)
    rect = surf.get_rect(**{anchor: pos})
    if shadow:
        surface.blit(font.render(text, True, shadow), rect.move(3, 3))
    surface.blit(surf, rect)
    return rect


def draw_heart(surface, cx, cy, size, color):
    r = max(2, int(size * 0.55))
    pygame.draw.circle(surface, color, (int(cx - size * 0.5), int(cy - size * 0.2)), r)
    pygame.draw.circle(surface, color, (int(cx + size * 0.5), int(cy - size * 0.2)), r)
    pygame.draw.polygon(surface, color, [(cx - size * 1.02, cy), (cx + size * 1.02, cy), (cx, cy + size * 1.15)])


def draw_pine(surf, x, base_y, h, color):
    pygame.draw.rect(surf, (70, 48, 34), R(x - h * 0.04, base_y - h * 0.12, h * 0.08, h * 0.12))
    w = h * 0.55
    for i in range(4):
        apex = base_y - h + i * h * 0.19
        bottom = apex + h * 0.38
        half = w * 0.5 * (0.45 + 0.55 * (i + 1) / 4)
        shade = lerp_color(color, (255, 255, 255), 0.05 * i)
        pygame.draw.polygon(surf, shade, [(x, apex), (x - half, bottom), (x + half, bottom)])


# ------------------------------------ Scenery
def build_scene(ch):
    p = PALETTES[ch]
    surf = pygame.Surface((WIDTH, HEIGHT))
    rng = random.Random(ch * 31 + 7)

    for y in range(HORIZON + 1):
        pygame.draw.line(surf, lerp_color(p["top"], p["bottom"], y / HORIZON), (0, y), (WIDTH, y))

    if p["stars"]:
        for _ in range(80):
            pygame.draw.circle(surf, (250, 250, 235), (rng.randrange(WIDTH), rng.randrange(0, 150)), rng.choice((1, 1, 2)))

    # sun / moon with a soft glow
    sx, sy, sr, sc = p["sun"]
    glow = pygame.Surface((sr * 8, sr * 8), pygame.SRCALPHA)
    for k in range(5, 0, -1):
        pygame.draw.circle(glow, (*sc, (6 - k) * 12), (sr * 4, sr * 4), sr + k * 14)
    surf.blit(glow, (sx - sr * 4, sy - sr * 4))
    pygame.draw.circle(surf, sc, (sx, sy), sr)

    # distant mountains
    pts = [(0, HORIZON + 40)]
    x, up = 0, True
    while x < WIDTH + 200:
        pts.append((x, HORIZON - rng.randrange(60, 140) if up else HORIZON - rng.randrange(0, 40)))
        x += rng.randrange(80, 170)
        up = not up
    pts.append((WIDTH + 200, HORIZON + 40))
    pygame.draw.polygon(surf, p["mountain"], pts)

    # ground
    g1, g2 = p["ground"]
    for y in range(HORIZON, HEIGHT):
        pygame.draw.line(surf, lerp_color(g1, g2, (y - HORIZON) / (HEIGHT - HORIZON)), (0, y), (WIDTH, y))
    tuft = lerp_color(g1, (255, 255, 255), 0.12)
    for _ in range(160):
        gx, gy = rng.randrange(WIDTH), rng.randrange(HORIZON + 30, HEIGHT)
        pygame.draw.line(surf, tuft, (gx, gy), (gx + rng.randrange(-3, 4), gy - rng.randrange(4, 9)), 2)

    # tree line, then big framing trees on each side
    for x in range(-20, WIDTH + 40, 46):
        draw_pine(surf, x + rng.randrange(-12, 12), HORIZON + 36 + rng.randrange(0, 14), rng.randrange(80, 125), p["mid"])
    for x, h in ((40, 330), (150, 260), (250, 210), (WIDTH - 40, 340), (WIDTH - 150, 270), (WIDTH - 250, 220)):
        draw_pine(surf, x, 430, h, p["near"])
    return surf


def make_cloud(color):
    s = pygame.Surface((240, 80), pygame.SRCALPHA)
    c = (*color, 190)
    for cx, cy, w, h in ((60, 48, 100, 40), (120, 36, 110, 50), (180, 48, 90, 38), (120, 54, 190, 30)):
        pygame.draw.ellipse(s, c, (cx - w // 2, cy - h // 2, w, h))
    return s


# ------------------------------------ Buttons
class Button:
    def __init__(self, lines, target, rect, color, badge=None, arrow=False):
        self.lines = lines
        self.target = target
        self.rect = rect
        self.color = color
        self.badge = badge
        self.arrow = arrow

    def draw(self, surface, font, mouse_pos, enabled, offset_y=0):
        rect = self.rect.move(0, offset_y)
        hover = enabled and rect.collidepoint(mouse_pos)
        face = rect.move(0, -4) if hover else rect
        base = lerp_color(self.color, (255, 255, 255), 0.55) if hover else self.color
        txt = DARK_TEXT if hover else TEXT_COLOR

        pygame.draw.rect(surface, lerp_color(self.color, (0, 0, 0), 0.45), rect.move(0, 4), border_radius=14)
        pygame.draw.rect(surface, base, face, border_radius=14)
        pygame.draw.rect(surface, lerp_color(self.color, (255, 255, 255), 0.75), face, width=3, border_radius=14)

        line_h = font.get_linesize()
        y = face.centery - (len(self.lines) * line_h) // 2
        if self.badge:
            pygame.draw.circle(surface, (255, 255, 255), (face.x + 34, face.centery), 17)
            num = font.render(str(self.badge), True, DARK_TEXT)
            surface.blit(num, num.get_rect(center=(face.x + 34, face.centery)))
            for line in self.lines:
                surface.blit(font.render(line, True, txt), (face.x + 66, y))
                y += line_h
        else:
            cx = face.centerx - (12 if self.arrow else 0)
            for line in self.lines:
                surf = font.render(line, True, txt)
                surface.blit(surf, surf.get_rect(midtop=(cx, y)))
                y += line_h
            if self.arrow:
                ax, ay = face.right - 38, face.centery
                pygame.draw.polygon(surface, txt, [(ax, ay - 9), (ax, ay + 9), (ax + 16, ay)])

    def clicked(self, pos):
        return self.rect.collidepoint(pos)


# Button creation, stacked at the bottom of the screen
def build_buttons(node_id, font):
    if node_id == TITLE:
        choices = [("Start Adventure", START_NODE)]
    else:
        node = STORY[node_id]
        if node.get("choices"):
            choices = node["choices"]
        elif node.get("next"):
            choices = [("Next", node["next"])]
        elif node.get("try_again"):
            choices = [("Try Again", node["try_again"])]
        else:
            choices = [("Play Again", TITLE)]

    line_h = font.get_linesize()
    buttons = []

    if len(choices) > 1:
        gap = 14
        w = WIDTH - 2 * MARGIN
        max_w = w - 2 * BUTTON_PAD - 66 - 10
        wrapped = [wrap_text(label, font, max_w) for label, _ in choices]
        heights = [len(lines) * line_h + 2 * BUTTON_PAD + 4 for lines in wrapped]
        y = HEIGHT - BOTTOM_MARGIN - sum(heights) - gap * (len(choices) - 1)
        for i, ((label, target), lines, h) in enumerate(zip(choices, wrapped, heights)):
            buttons.append(Button(lines, target, pygame.Rect(MARGIN, y, w, h), (46, 112, 150), badge=i + 1))
            y += h + gap
    else:
        label, target = choices[0]
        color = {"Try Again": (176, 74, 74), "Play Again": (200, 146, 40), "Start Adventure": (200, 146, 40)}.get(label, (44, 122, 106))
        w = 420 if node_id == TITLE else 300
        h = line_h + 2 * BUTTON_PAD + 6
        x = (WIDTH - w) // 2 if node_id == TITLE else WIDTH - MARGIN - w
        rect = pygame.Rect(x, HEIGHT - BOTTOM_MARGIN - h, w, h)
        buttons.append(Button([label], target, rect, color, arrow=label in ("Next", "Try Again")))
    return buttons


# ------------------------------------ Game
class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Trail Guide - Module 4 Facilitation")
        self.clock = pygame.time.Clock()
        self.fonts = {
            "story": pygame.font.Font(None, 32),
            "button": pygame.font.Font(None, 28),
            "tag": pygame.font.Font(None, 22),
            "hud": pygame.font.Font(None, 24),
            "title": pygame.font.Font(None, 130),
            "banner": pygame.font.Font(None, 76),
            "sub": pygame.font.Font(None, 44),
            "small": pygame.font.Font(None, 20),
            "popup": pygame.font.Font(None, 30),
        }
        self.scenes = [build_scene(i) for i in range(4)]
        self.clouds = [make_cloud(p["cloud"]) for p in PALETTES]
        self.cloud_x = [100.0, 520.0, 900.0]
        self.cloud_y = [34, 92, 56]
        self.cloud_v = [14, 9, 18]

        self.shadow = pygame.Surface((70, 18), pygame.SRCALPHA)
        pygame.draw.ellipse(self.shadow, (0, 0, 0, 70), self.shadow.get_rect())

        self.ff_glow = pygame.Surface((24, 24), pygame.SRCALPHA)
        pygame.draw.circle(self.ff_glow, (255, 240, 130, 30), (12, 12), 12)
        pygame.draw.circle(self.ff_glow, (255, 240, 130, 70), (12, 12), 7)
        pygame.draw.circle(self.ff_glow, (255, 250, 170, 255), (12, 12), 3)

        self.fire_glow = pygame.Surface((300, 300), pygame.SRCALPHA)
        for k in range(6, 0, -1):
            pygame.draw.circle(self.fire_glow, (255, 150, 60, (7 - k) * 10), (150, 150), 25 * k)

        self.fade_surf = pygame.Surface((WIDTH, HEIGHT))
        self.fade_surf.fill((0, 0, 0))

        rng = random.Random(5)
        self.motes = [[rng.uniform(0, WIDTH), rng.uniform(130, 560), rng.uniform(-14, 14),
                       rng.uniform(-8, 8), rng.uniform(0, 6.28)] for _ in range(28)]

        self.t = 0.0
        self.trust = 50
        self.trust_disp = 50.0
        self.mistakes = 0
        self.popups = []
        self.confetti = []
        self.enter(TITLE)

    # ---- state changes
    def enter(self, node_id):
        self.current = node_id
        self.fade = 255.0
        self.reveal = 0.0
        self.btn_anim = 0.0
        self.buttons = build_buttons(node_id, self.fonts["button"])
        self.image_surf = None
        self.confetti = []
        self.is_end = False

        if node_id == TITLE:
            self.chapter = 0
            self.scene_idx = 2
            self.lines, self.box, self.total = [], None, 0
            self.tag, self.kind = None, "title"
            return

        node = STORY[node_id]
        self.chapter = chapter_of(node_id)
        self.scene_idx = self.chapter
        self.is_end = not (node.get("choices") or node.get("next") or node.get("try_again"))

        if node_id == "intro":
            self.tag, self.kind = ("YOUR MISSION", (110, 165, 230)), "mission"
        elif node_id.startswith("takeaway"):
            self.tag, self.kind = ("FACILITATOR TIP", (240, 190, 70)), "tip"
        elif node.get("try_again"):
            self.tag, self.kind = ("OH NO...", (224, 96, 96)), "bad"
        elif node_id.startswith("option_"):
            self.tag, self.kind = ("GOOD CALL", (96, 196, 132)), "good"
        else:
            self.tag, self.kind = ("WHAT DO YOU DO?", (110, 165, 230)), "choice"

        font = self.fonts["story"]
        self.lh = font.get_linesize() + 4
        self.lines = wrap_text(node["text"], font, WIDTH - 2 * MARGIN - 52)
        self.total = sum(len(line) + 1 for line in self.lines)
        box_h = len(self.lines) * self.lh + 34 + 24
        bottom = self.buttons[0].rect.top - 18
        self.box = pygame.Rect(MARGIN, bottom - box_h, WIDTH - 2 * MARGIN, box_h)

        if node.get("image"):
            area_top = 70
            area_h = self.box.top - 30 - area_top
            if area_h > 120:
                img = get_image(node["image"], WIDTH - 2 * MARGIN - 40, area_h - 50)
                if img:
                    frame = pygame.Surface((img.get_width() + 28, img.get_height() + 58), pygame.SRCALPHA)
                    frame.fill((250, 248, 240))
                    frame.blit(img, (14, 14))
                    self.image_surf = pygame.transform.rotate(frame, -3)
                    self.image_pos = self.image_surf.get_rect(center=(WIDTH // 2, area_top + area_h // 2))

        if self.is_end:
            rng = random.Random(9)
            colors = [(255, 120, 120), (255, 210, 90), (120, 220, 160), (120, 180, 255), (230, 140, 240)]
            self.confetti = [[rng.uniform(0, WIDTH), rng.uniform(-HEIGHT, 0), rng.uniform(70, 150),
                              rng.choice(colors), rng.uniform(0, 6.28)] for _ in range(90)]

    def change_trust(self, delta):
        self.trust = max(0, min(100, self.trust + delta))
        color = (120, 235, 150) if delta > 0 else (255, 120, 120)
        self.popups.append([f"{delta:+d} Trust", color, 0.0])

    def go(self, target):
        if self.current == TITLE:
            self.trust, self.trust_disp, self.mistakes = 50, 50.0, 0
        elif target != TITLE and STORY[target].get("try_again"):
            self.change_trust(-15)
            self.mistakes += 1
        elif target.startswith("option_B"):
            self.change_trust(20)
        self.enter(target)

    @property
    def done(self):
        return self.reveal >= self.total

    # ---- input
    def handle(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if not self.done:
                self.reveal = self.total
                return
            for button in self.buttons:
                if button.clicked(event.pos):
                    self.go(button.target)
                    return
        elif event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_KP_ENTER):
                if not self.done:
                    self.reveal = self.total
                elif len(self.buttons) == 1:
                    self.go(self.buttons[0].target)
            elif pygame.K_1 <= event.key <= pygame.K_9:
                idx = event.key - pygame.K_1
                if self.done and idx < len(self.buttons):
                    self.go(self.buttons[idx].target)

    # ---- per-frame update
    def update(self, dt):
        self.t += dt
        if self.reveal < self.total:
            self.reveal += TYPE_SPEED * dt
        if self.done:
            self.btn_anim = min(1.0, self.btn_anim + dt * 4)
        self.fade = max(0.0, self.fade - 800 * dt)
        self.trust_disp += (self.trust - self.trust_disp) * min(1.0, dt * 6)

        for i in range(len(self.cloud_x)):
            self.cloud_x[i] += self.cloud_v[i] * dt
            if self.cloud_x[i] > WIDTH:
                self.cloud_x[i] = -260
        for m in self.motes:
            m[0] = (m[0] + m[2] * dt) % WIDTH
            m[1] += m[3] * dt
            if m[1] < 130 or m[1] > 560:
                m[3] = -m[3]
        for p in self.popups:
            p[2] += dt
        self.popups = [p for p in self.popups if p[2] < 1.6]
        for c in self.confetti:
            c[1] += c[2] * dt
            if c[1] > HEIGHT:
                c[1] = -10

    # ---- drawing
    def draw(self):
        s = self.screen
        ch = self.scene_idx
        title = self.current == TITLE
        s.blit(self.scenes[ch], (0, 0))
        for i, cx in enumerate(self.cloud_x):
            s.blit(self.clouds[ch], (int(cx), self.cloud_y[i]))

        self.draw_ambient(ch)

        feet_y = 470 if title else max(205, min(self.box.top - 12, 390))
        self.draw_props(ch, feet_y)
        self.draw_group(feet_y)

        if self.image_surf:
            draw_panel(s, self.image_pos.move(8, 10), (0, 0, 0, 80), radius=10)
            s.blit(self.image_surf, self.image_pos)

        if title:
            self.draw_title()
        else:
            self.draw_box()
            self.draw_hud()
            if self.is_end:
                self.draw_ending()

        enabled = self.done
        if enabled:
            offset = int((1 - self.btn_anim) * 40)
            mouse = pygame.mouse.get_pos()
            for b in self.buttons:
                b.draw(s, self.fonts["button"], mouse, True, offset)

        self.draw_popups()
        if self.fade > 0:
            self.fade_surf.set_alpha(int(self.fade))
            s.blit(self.fade_surf, (0, 0))

    def draw_ambient(self, ch):
        s = self.screen
        night = PALETTES[ch]["stars"]
        for x, y, _, _, phase in self.motes:
            px = x + math.sin(self.t * 1.3 + phase) * 12
            py = y + math.cos(self.t * 0.9 + phase) * 6
            if night:
                self.ff_glow.set_alpha(int(140 + 115 * math.sin(self.t * 2.5 + phase)))
                s.blit(self.ff_glow, (int(px) - 12, int(py) - 12))
            else:
                pygame.draw.circle(s, (255, 252, 225), (int(px), int(py)), 2)

    def draw_props(self, ch, fy):
        s, t, cx = self.screen, self.t, CENTER_X
        if ch == 0:      # storm-wrecked tent
            pygame.draw.polygon(s, (200, 90, 70), [(cx - 55, fy), (cx - 5, fy - 34), (cx + 55, fy - 10), (cx + 65, fy)])
            pygame.draw.polygon(s, (150, 62, 52), [(cx - 5, fy - 34), (cx + 55, fy - 10), (cx + 10, fy)])
            pygame.draw.line(s, (110, 70, 40), (cx - 5, fy - 34), (cx - 32, fy - 74), 4)
            pygame.draw.line(s, (110, 70, 40), (cx + 40, fy - 8), (cx + 78, fy - 40), 4)
        elif ch == 1:    # fallen log
            pygame.draw.rect(s, (110, 70, 40), R(cx - 60, fy - 24, 120, 24), border_radius=10)
            pygame.draw.circle(s, (160, 112, 66), (cx - 56, fy - 12), 12)
            pygame.draw.circle(s, (110, 70, 40), (cx - 56, fy - 12), 6, 2)
        elif ch == 2:    # campfire
            flick = 210 + 40 * math.sin(t * 9)
            self.fire_glow.set_alpha(int(flick))
            s.blit(self.fire_glow, (cx - 150, fy - 20 - 150))
            pygame.draw.line(s, (100, 66, 38), (cx - 26, fy), (cx + 26, fy - 12), 8)
            pygame.draw.line(s, (100, 66, 38), (cx + 26, fy), (cx - 26, fy - 12), 8)
            for k, (dx, h, col) in enumerate(((-10, 44, (240, 90, 30)), (0, 62, (255, 160, 40)), (10, 40, (255, 214, 90)))):
                hh = h + math.sin(t * 12 + k * 2) * 7
                pygame.draw.polygon(s, col, [(cx + dx - 13, fy - 8), (cx + dx, fy - 8 - hh), (cx + dx + 13, fy - 8)])
        else:            # sign pointing home
            pygame.draw.rect(s, (110, 70, 40), R(cx - 4, fy - 92, 8, 92))
            pygame.draw.rect(s, (176, 126, 70), R(cx - 62, fy - 106, 124, 34), border_radius=5)
            pygame.draw.polygon(s, (176, 126, 70), [(cx + 62, fy - 106), (cx + 62, fy - 72), (cx + 84, fy - 89)])
            draw_text(s, self.fonts["small"], "BASE CAMP", (60, 36, 20), (cx, fy - 89), "center")

    def draw_group(self, fy):
        mood = {"good": "good", "tip": "good", "bad": "bad"}.get(self.kind, "neutral")
        if self.is_end:
            mood = "good"
        self.draw_camper(GUIDE_X, fy, GUIDE, 9, mood, 1.15, you=True)
        for i, (x, spec) in enumerate(zip(CAMPER_XS, CAMPERS)):
            self.draw_camper(x, fy, spec, i, mood)
            top = fy - 100
            if mood == "bad" and i == 1:
                draw_text(self.screen, self.fonts["banner"], "!", (255, 90, 90), (x, top), "midbottom", shadow=(0, 0, 0))
            if mood == "good" and i in (0, 2, 4):
                rise = (self.t * 40 + i * 30) % 60
                draw_heart(self.screen, x + 6, top + 20 - rise, 7, (255, 120, 150))

    def draw_camper(self, x, feet_y, spec, i, mood, k=1.0, you=False):
        s, t = self.screen, self.t
        if mood == "good":
            hop = abs(math.sin(t * 5 + i)) * 10
        elif mood == "bad":
            hop = 0
            x += math.sin(t * 28 + i) * 1.5
        else:
            hop = abs(math.sin(t * 2.2 + i * 1.7)) * 3
        y = feet_y - hop

        s.blit(self.shadow, self.shadow.get_rect(center=(int(x), int(feet_y))))

        leg = (52, 62, 98)
        pygame.draw.rect(s, leg, (x - 14 * k, y - 26 * k, 11 * k, 26 * k), border_radius=4)
        pygame.draw.rect(s, leg, (x + 3 * k, y - 26 * k, 11 * k, 26 * k), border_radius=4)

        shoulder = y - 52 * k
        if mood == "good":
            wave = math.sin(t * 9 + i) * 6 * k
            l_end, r_end = (x - 26 * k, y - 80 * k + wave), (x + 26 * k, y - 80 * k - wave)
        elif mood == "bad":
            l_end, r_end = (x - 14 * k, y - 64 * k), (x + 14 * k, y - 64 * k)
        else:
            l_end, r_end = (x - 24 * k, y - 30 * k), (x + 24 * k, y - 30 * k)
        width = max(3, int(6 * k))
        pygame.draw.line(s, spec["skin"], (x - 17 * k, shoulder), l_end, width)
        pygame.draw.line(s, spec["skin"], (x + 17 * k, shoulder), r_end, width)

        pygame.draw.rect(s, spec["shirt"], (x - 19 * k, y - 58 * k, 38 * k, 34 * k), border_radius=int(10 * k))

        hx, hy, r = int(x), int(y - 74 * k), int(16 * k)
        pygame.draw.circle(s, spec["skin"], (hx, hy), r)
        pygame.draw.circle(s, spec["hair"], (hx, hy), r + 1, draw_top_left=True, draw_top_right=True)
        eye = max(2, int(2 * k))
        pygame.draw.circle(s, (30, 30, 40), (int(hx - 6 * k), int(hy + 3 * k)), eye)
        pygame.draw.circle(s, (30, 30, 40), (int(hx + 6 * k), int(hy + 3 * k)), eye)
        if mood == "good":
            pygame.draw.arc(s, (60, 30, 30), R(hx - 6 * k, hy + 4 * k, 12 * k, 8 * k), math.pi, 2 * math.pi, 2)
        elif mood == "bad":
            pygame.draw.arc(s, (60, 30, 30), R(hx - 6 * k, hy + 9 * k, 12 * k, 8 * k), 0, math.pi, 2)
        else:
            pygame.draw.line(s, (60, 30, 30), (hx - 4 * k, hy + 9 * k), (hx + 4 * k, hy + 9 * k), 2)

        if spec.get("hat"):
            pygame.draw.rect(s, (140, 92, 48), R(hx - 11 * k, hy - 22 * k, 22 * k, 18 * k), border_radius=int(5 * k))
            pygame.draw.ellipse(s, (120, 78, 40), R(hx - r - 8 * k, hy - 8 * k, 2 * r + 16 * k, 11 * k))
            pygame.draw.rect(s, (80, 50, 26), R(hx - 11 * k, hy - 11 * k, 22 * k, 4 * k))
        if you:
            bob = math.sin(t * 4) * 3
            draw_text(s, self.fonts["hud"], "YOU", (255, 240, 160), (hx, hy - 30 * k + bob), "midbottom", shadow=(0, 0, 0))

    def draw_title(self):
        s = self.screen
        bob = math.sin(self.t * 1.8) * 5
        draw_text(s, self.fonts["title"], "TRAIL GUIDE", (255, 226, 150), (WIDTH // 2, 120 + bob), "center", shadow=(40, 20, 10))
        draw_text(s, self.fonts["sub"], "A Facilitation Adventure", TEXT_COLOR, (WIDTH // 2, 198), "center", shadow=(0, 0, 0))

    def draw_box(self):
        s, box, font = self.screen, self.box, self.fonts["story"]
        color = self.tag[1]
        draw_panel(s, box, PANEL_COLOR, radius=20, border=color, border_w=4)

        tag_surf = self.fonts["tag"].render(self.tag[0], True, DARK_TEXT)
        pill = pygame.Rect(box.x + 24, box.y - 17, tag_surf.get_width() + 32, 34)
        pygame.draw.rect(s, color, pill, border_radius=17)
        s.blit(tag_surf, tag_surf.get_rect(center=pill.center))

        remaining = int(self.reveal)
        y = box.y + 34
        for line in self.lines:
            if remaining <= 0:
                break
            s.blit(font.render(line[:remaining], True, TEXT_COLOR), (box.x + 26, y))
            remaining -= len(line) + 1
            y += self.lh

    def draw_hud(self):
        s = self.screen
        label = self.fonts["hud"].render(f"CHAPTER {self.chapter + 1} / 4   {CHAPTER_NAMES[self.chapter]}", True, TEXT_COLOR)
        rect = pygame.Rect(20, 16, label.get_width() + 36, 38)
        draw_panel(s, rect, (12, 28, 30, 190), radius=19)
        s.blit(label, label.get_rect(midleft=(rect.x + 18, rect.centery)))

        bar_w = 240
        panel = pygame.Rect(WIDTH - 20 - bar_w - 130, 16, bar_w + 130, 38)
        draw_panel(s, panel, (12, 28, 30, 190), radius=19)
        draw_heart(s, panel.x + 28, panel.centery - 5, 9, (255, 110, 140))
        draw_text(s, self.fonts["hud"], "TRUST", TEXT_COLOR, (panel.x + 48, panel.centery), "midleft")
        bar = pygame.Rect(panel.x + 120, panel.centery - 9, bar_w, 18)
        pygame.draw.rect(s, (30, 44, 46), bar, border_radius=9)
        fill_w = int(bar_w * self.trust_disp / 100)
        if fill_w > 6:
            pygame.draw.rect(s, lerp_color((220, 80, 80), (90, 210, 130), self.trust_disp / 100),
                             (bar.x, bar.y, fill_w, bar.h), border_radius=9)
        pygame.draw.rect(s, (230, 240, 235), bar, 2, border_radius=9)

    def draw_ending(self):
        s = self.screen
        for x, y, _, color, phase in self.confetti:
            w = 8 + 4 * math.sin(self.t * 6 + phase)
            pygame.draw.rect(s, color, (x + math.sin(self.t * 2 + phase) * 20, y, abs(w) + 3, 10))
        draw_text(s, self.fonts["banner"], "YOU GUIDED THEM HOME!", (255, 226, 150), (WIDTH // 2, 100), "center", shadow=(40, 20, 10))
        if self.mistakes == 0:
            msg = "Flawless facilitation!"
        else:
            msg = f"You learned from {self.mistakes} misstep{'s' if self.mistakes != 1 else ''} along the way."
        draw_text(s, self.fonts["sub"], msg, TEXT_COLOR, (WIDTH // 2, 150), "center", shadow=(0, 0, 0))

    def draw_popups(self):
        if self.current == TITLE:
            return
        for text, color, age in self.popups:
            surf = self.fonts["popup"].render(text, True, color)
            surf.set_alpha(int(max(0, 255 * (1 - age / 1.6))))
            self.screen.blit(surf, surf.get_rect(center=(WIDTH - 20 - 185, 74 + age * 28)))


# ------------------------------------ Main
async def main():
    game = Game()
    running = True
    while running:
        dt = min(game.clock.tick(FPS) / 1000, 0.05)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            else:
                game.handle(event)
        game.update(dt)
        game.draw()
        pygame.display.flip()
        await asyncio.sleep(0)

    pygame.quit()

if __name__ == "__main__":
    asyncio.run(main())