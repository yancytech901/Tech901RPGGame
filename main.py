"""Run this file to start the game."""

import pygame

import settings
from screens import MainMenu


def main():
    pygame.init()
    window = pygame.display.set_mode((settings.WIDTH, settings.HEIGHT))
    pygame.display.set_caption(settings.TITLE)
    clock = pygame.time.Clock()
    screen = MainMenu()
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                break

            result = screen.handle_event(event)
            if result == "quit":
                running = False
                break
            if result is not None:
                screen = result

        window.fill(settings.BACKGROUND)
        screen.draw(window)
        pygame.display.flip()
        clock.tick(settings.FPS)

    pygame.quit()


if __name__ == "__main__":
    main()
