import asyncio
import pygame
import os

# ------------------------- Settings
WIDTH, HEIGHT = 1280, 720
FPS = 60
BG_COLOR = (18, 59, 54)
TEXT_COLOR = (228, 238, 234)
BUTTON_COLOR = (62, 142, 126)
BUTTON_HOVER = (169, 205, 184)
BUTTON_PAD = 14
MARGIN = 40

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


# ------------------------------------ Helpers
# Slits text into lines that fit within max_width pixels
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

# Button functionality
class Button:
    def __init__(self, lines, target, rect):
        self.lines = lines
        self.target = target
        self.rect = rect

    def draw(self, surface, font, mouse_pos):
        color = BUTTON_HOVER if self.rect.collidepoint(mouse_pos) else BUTTON_COLOR
        pygame.draw.rect(surface, color, self.rect, border_radius = 10)
        line_h = font.get_linesize()
        y = self.rect.centery - (len(self.lines) * line_h) // 2
        for line in self.lines:
            surf = font.render(line, True, TEXT_COLOR)
            surface.blit(surf, surf.get_rect(midtop=(self.rect.centerx, y)))
            y += line_h

    def clicked(self, pos):
        return self.rect.collidepoint(pos)

# Button creation, stacked at the bottom of the screen
def build_buttons(node_id, font):
    node = STORY[node_id]
    if node.get("choices"):
        choices = node["choices"]
    elif node.get("next"):
        choices = [("Next", node["next"])]
    elif node.get("try_again"):
        choices = [("Try Again", node["try_again"])]
    else:
        choices = [("Play Again", START_NODE)]

    gap = 16
    line_h = font.get_linesize()
    max_w = WIDTH - 2 * MARGIN - 2 * BUTTON_PAD

    wrapped = [wrap_text(label, font, max_w) for label, _ in choices]
    heights = [len(lines) * line_h + 2 * BUTTON_PAD for lines in wrapped]
    total_h = sum(heights) + gap * (len(choices) - 1)

    y = HEIGHT - MARGIN - total_h
    buttons = []
    for (label, target), lines, h in zip(choices, wrapped, heights):
        rect = pygame.Rect(MARGIN, y, WIDTH - 2 * MARGIN, h)
        buttons.append(Button(lines, target, rect))
        y += h + gap
    return buttons


# ------------------------------------ Main
async def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Module 4 Facilitation")
    clock = pygame.time.Clock()
    story_font = pygame.font.Font(None, 34)
    button_front = pygame.font.Font(None, 30)

    current = START_NODE
    buttons = build_buttons(current, button_front)

    running = True
    while running:
        mouse_pos = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for button in buttons:
                    if button.clicked(event.pos):
                        current = button.target
                        buttons = build_buttons(current, button_front)
                        break

        screen.fill(BG_COLOR)

        y = MARGIN
        for line in wrap_text(STORY[current]["text"], story_font, WIDTH - 2 * MARGIN):
            surf = story_font.render(line, True, TEXT_COLOR)
            screen.blit(surf, (MARGIN, y))
            y += surf.get_height() + 8

        image_name = STORY[current].get("image")
        if image_name and buttons:
            top = y + 20
            area = pygame.Rect(MARGIN, top, WIDTH - 2 * MARGIN, buttons[0].rect.top - 20 - top)
            if area.height > 50:
                img = get_image(image_name, area.width, area.height)
                if img:
                    screen.blit(img, img.get_rect(center=area.center))

        for button in buttons:
            button.draw(screen, button_front, mouse_pos)

        pygame.display.flip()
        clock.tick(FPS)
        await asyncio.sleep(0)

    pygame.quit()

if __name__ == "__main__":
    asyncio.run(main())