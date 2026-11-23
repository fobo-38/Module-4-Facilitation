import pygame

# ------------------------- Settings
WIDTH, HEIGHT = 800, 600
FPS = 60
BG_COLOR = (24, 26, 33)
TEXT_COLOR = (235, 235, 240)
BUTTON_COLOR = (58, 66, 92)
BUTTON_HOVER = (88, 102, 148)
MARGIN = 40


# ------------------------- Story
# A node with no choice is an ending
STORY = {
    "start": {
        "text": "test",
        "choices": [
            ("Choice 1", "option_1"),
            ("Choice 2", "option_2"),
        ],
    },
    "option_1": {
        "text": "test 2",
        "choices": [],
    },
    "option_2": {
        "text": "test 3",
        "choices": [],
    },
}
START_NODE = "start"


# ------------------------- Helpers
# Slits text into lines that fit within max_width pixels
def wrap_text(text, font, max_width):
    lines, current = [], ""
    for word in text.split():
        trial = f"{current} {word}".strip()
        if font.size(trial)[0] <= max_width:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines

# Button functionality
class Button:
    def __init__(self, label, target, rect):
        self.label = label
        self.target = target
        self.rect = rect

    def draw(self, surface, font, mouse_pos):
        color = BUTTON_HOVER if self.rect.collidepoint(mouse_pos) else BUTTON_COLOR
        pygame.draw.rect(surface, color, self.rect, border_radius = 10)
        label_surf = font.render(self.label, True, TEXT_COLOR)
        surface.blit(label_surf, label_surf.get_rect(center = self.rect.center))

    def clicked(self, pos):
        return self.rect.collidepoint(pos)

# Button creation, stacked at the bottom of the screen
def build_buttons(node_id):
    node = STORY[node_id]
    choices = node["choices"] or [("Play again", START_NODE)]
    button_h, gap = 56, 16
    total_h = len(choices) * button_h + (len(choices) - 1) * gap
    top = HEIGHT - MARGIN - total_h
    return [
        Button(label, target, pygame.Rect(MARGIN, top + i * (button_h + gap), WIDTH - 2 * MARGIN, button_h))
        for i, (label, target) in enumerate(choices)
    ]


# ------------------------- Main
def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Module 4 Facilitation")
    clock = pygame.time.Clock()
    story_font = pygame.font.SysFont(None, 34)
    button_front = pygame.font.SysFont(None, 30)

    current = START_NODE
    buttons = build_buttons(current)

    running = True
    while running:
        mouse_pos = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for button in buttons:
                    current = button.target
                    buttons = build_buttons(current)
                    break

        screen.fill(BG_COLOR)
        y = MARGIN
        for line in wrap_text(STORY[current]["text"], story_font, WIDTH - 2 * MARGIN):
            surf = story_font.render(line, True, TEXT_COLOR)
            screen.blit(surf, (MARGIN, y))
            y += surf.get_height() + 8
        for button in buttons:
            button.draw(screen, button_front, mouse_pos)

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()

if __name__ == "__main__":
    main()