"""The game's screens.

Every screen has two methods:
    handle_event(event) - returns the next screen, "quit", or None to stay here
    draw(surface)       - draws the screen
"""

import settings
from game_screens import RoomScreen
from mage import Mage
from room import StartRoom
from thief import Thief
from ui import Button, TextBox, draw_text
from warrior import Warrior

CENTER_X = settings.WIDTH // 2

JOBS = {
    "Warrior": Warrior,
    "Mage": Mage,
    "Thief": Thief,
}


class MainMenu:
    def __init__(self):
        self.play_button = Button("Play", (CENTER_X, 300))
        self.quit_button = Button("Quit", (CENTER_X, 380))

    def handle_event(self, event):
        if self.play_button.is_clicked(event):
            return CharacterCreation()
        if self.quit_button.is_clicked(event):
            return "quit"
        return None

    def draw(self, surface):
        draw_text(surface, settings.TITLE, 72, (CENTER_X, 150), settings.HIGHLIGHT)
        self.play_button.draw(surface)
        self.quit_button.draw(surface)


class CharacterCreation:
    def __init__(self):
        self.name_box = TextBox((CENTER_X, 150))
        self.job_buttons = [
            Button(job, (CENTER_X + offset, 270), width=200)
            for job, offset in zip(JOBS, (-220, 0, 220))
        ]
        self.selected_job = None
        self.back_button = Button("Back", (CENTER_X - 130, 530))
        self.create_button = Button("Create", (CENTER_X + 130, 530))
        self.create_button.enabled = False

    def handle_event(self, event):
        self.name_box.handle_event(event)

        for button in self.job_buttons:
            if button.is_clicked(event):
                self.selected_job = button.text
                for other in self.job_buttons:
                    other.selected = other is button

        name = self.name_box.text.strip()
        self.create_button.enabled = bool(name) and self.selected_job is not None

        if self.back_button.is_clicked(event):
            return MainMenu()
        if self.create_button.is_clicked(event):
            player = JOBS[self.selected_job](name)
            return RoomScreen(player, StartRoom())
        return None

    def draw(self, surface):
        draw_text(surface, "Create Your Character", 60, (CENTER_X, 60))
        draw_text(surface, "Type your name:", 30, (CENTER_X, 110), settings.GRAY)
        self.name_box.draw(surface)
        draw_text(surface, "Choose a job:", 30, (CENTER_X, 220), settings.GRAY)
        for button in self.job_buttons:
            button.draw(surface)

        if self.selected_job:
            # Build a throwaway character so the preview always matches the class.
            preview = JOBS[self.selected_job]("preview")
            first = preview.abilities[0]
            lines = [
                preview.description,
                f"HP: {preview.hpMax}    MP: {preview.mpMax}    Attack: 1d{preview.damage_die}    "
                f"Dodge: {preview.dodge_chance:.0%}",
                f"First ability: {first.name} ({first.cost} MP)",
                f"Potion limit: {preview.max_health_potions} health, {preview.max_mana_potions} mana",
            ]
            for i, line in enumerate(lines):
                draw_text(surface, line, 30, (CENTER_X, 345 + i * 40))

        self.back_button.draw(surface)
        self.create_button.draw(surface)
