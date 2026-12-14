"""Small reusable pieces for drawing the screens."""

from functools import lru_cache

import pygame

import settings


@lru_cache
def get_font(size):
    """Load each font size once and reuse it."""
    return pygame.font.Font(None, size)


def draw_text(surface, text, size, center, color=settings.WHITE):
    font = get_font(size)
    image = font.render(text, True, color)
    surface.blit(image, image.get_rect(center=center))


def draw_wrapped(surface, text, size, center_x, top, max_width, color=settings.WHITE):
    """Draw text over several centered lines. Returns the y below the last one."""
    font = get_font(size)
    lines = [""]
    for word in text.split():
        candidate = f"{lines[-1]} {word}".strip()
        if font.size(candidate)[0] <= max_width or not lines[-1]:
            lines[-1] = candidate
        else:
            lines.append(word)
    for line in lines:
        draw_text(surface, line, size, (center_x, top), color)
        top += font.get_linesize() + 4
    return top


def draw_bar(surface, rect, value, maximum, color):
    """A health or mana bar with the numbers written on it."""
    pygame.draw.rect(surface, settings.BUTTON, rect, border_radius=4)
    filled = pygame.Rect(rect)
    filled.width = int(filled.width * value / maximum)
    if filled.width > 0:
        pygame.draw.rect(surface, color, filled, border_radius=4)
    draw_text(surface, f"{value}/{maximum}", 24, pygame.Rect(rect).center)


def draw_tooltip(surface, title, text, bottom):
    """A popup box centered on the screen, ending at height `bottom`."""
    width = 700
    # Draw once off screen to find out how tall the text is.
    text_height = draw_wrapped(pygame.Surface((1, 1)), text, 28, 0, 0, width - 40)
    box = pygame.Rect(0, 0, width, text_height + 55)
    box.midbottom = (settings.WIDTH // 2, bottom)
    pygame.draw.rect(surface, settings.BACKGROUND, box, border_radius=8)
    pygame.draw.rect(surface, settings.HIGHLIGHT, box, 2, border_radius=8)
    draw_text(surface, title, 32, (box.centerx, box.top + 25), settings.HIGHLIGHT)
    draw_wrapped(surface, text, 28, box.centerx, box.top + 58, width - 40)


class Button:
    def __init__(self, text, center, width=220, height=55):
        self.text = text
        self.rect = pygame.Rect(0, 0, width, height)
        self.rect.center = center
        self.selected = False
        self.enabled = True
        self.tooltip = None  # (title, text) shown on mouse over

    def is_hovered(self):
        return self.rect.collidepoint(pygame.mouse.get_pos())

    def is_clicked(self, event):
        return (
            self.enabled
            and event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and self.rect.collidepoint(event.pos)
        )

    def draw(self, surface):
        hovered = self.enabled and self.is_hovered()
        color = settings.BUTTON_HOVER if hovered else settings.BUTTON
        pygame.draw.rect(surface, color, self.rect, border_radius=8)
        if self.selected:
            pygame.draw.rect(surface, settings.HIGHLIGHT, self.rect, 3, border_radius=8)
        text_color = settings.WHITE if self.enabled else settings.GRAY
        draw_text(surface, self.text, 36, self.rect.center, text_color)


class TextBox:
    def __init__(self, center, width=320, height=50, max_length=16):
        self.rect = pygame.Rect(0, 0, width, height)
        self.rect.center = center
        self.max_length = max_length
        self.text = ""

    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:
            return
        if event.key == pygame.K_BACKSPACE:
            self.text = self.text[:-1]
        elif event.unicode.isprintable() and len(self.text) < self.max_length:
            self.text += event.unicode

    def draw(self, surface):
        pygame.draw.rect(surface, settings.BUTTON, self.rect, border_radius=8)
        pygame.draw.rect(surface, settings.GRAY, self.rect, 2, border_radius=8)
        draw_text(surface, self.text + "_", 36, self.rect.center)
