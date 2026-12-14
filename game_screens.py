"""The screens used while playing: rooms, battles and game over.

They work like the screens in screens.py: handle_event() returns the next
screen or None, and draw() draws it.
"""

import dialogue
import settings
from combat import Combat
from item import ITEM_TYPES
from room import BossDoorRoom, BossRoom, CombatRoom, EmptyRoom, random_room
from ui import Button, draw_bar, draw_text, draw_tooltip, draw_wrapped

CENTER_X = settings.WIDTH // 2

# Where the four battle buttons go (two rows of two).
GRID = [(CENTER_X - 190, 480), (CENTER_X + 190, 480), (CENTER_X - 190, 545), (CENTER_X + 190, 545)]


def main_menu():
    # Imported here because screens.py also imports this file.
    from screens import MainMenu

    return MainMenu()


def enter_room(player, room):
    """Return the right screen for a room the player just walked into."""
    messages = room.enter(player)
    if isinstance(room, CombatRoom):
        return BattleScreen(player, room, messages)
    if isinstance(room, BossDoorRoom):
        return BossDoorScreen(player, room, messages)
    return RoomScreen(player, room, messages)


class RoomScreen:
    """A room with nothing to fight."""

    def __init__(self, player, room, messages=()):
        self.player = player
        self.room = room
        self.messages = list(messages)
        self.leave_button = Button("Move Onward", (CENTER_X, 560), height=50)
        self.menu_button = Button("Main Menu", (710, 30), width=150, height=36)
        self.make_item_buttons()

    def make_item_buttons(self):
        """One button per kind of potion, side by side."""
        self.item_buttons = []
        for item_type, offset in zip(ITEM_TYPES, (-175, 175)):
            owned = [item for item in self.player.inventory if isinstance(item, item_type)]
            button = Button(
                f"Use {item_type().name} ({len(owned)}/{item_type().limit(self.player)})",
                (CENTER_X + offset, 505), width=330, height=44,
            )
            # Greyed out if you have none, or it would be wasted.
            button.enabled = bool(owned) and owned[0].can_help(self.player)
            self.item_buttons.append((button, owned))

    def use_item(self, item):
        self.player.inventory.remove(item)
        self.messages = [item.use(self.player)] + self.room.pick_up(self.player)
        self.make_item_buttons()

    def handle_event(self, event):
        for button, owned in self.item_buttons:
            if button.is_clicked(event):
                self.use_item(owned[0])
                return None
        if self.leave_button.is_clicked(event):
            return enter_room(self.player, random_room(self.player.level))
        if self.menu_button.is_clicked(event):
            return main_menu()
        return None

    def draw(self, surface):
        y = draw_wrapped(surface, self.room.description, 32, CENTER_X, 90, 640)

        y += 20
        for message in self.messages:
            y = draw_wrapped(surface, message, 28, CENTER_X, y, 700, settings.HIGHLIGHT)

        player = self.player
        draw_text(surface, f"{player.name} the {player.job}  -  Level {player.level}", 32, (CENTER_X, 350))
        draw_text(surface, "HP", 26, (245, 390))
        draw_bar(surface, (270, 378, 280, 24), player.hp, player.hpMax, settings.HP_COLOR)
        draw_text(surface, "MP", 26, (245, 422))
        draw_bar(surface, (270, 410, 280, 24), player.mp, player.mpMax, settings.MP_COLOR)
        draw_text(surface, player.xp_text(), 26, (CENTER_X, 460), settings.GRAY)

        for button, _ in self.item_buttons:
            button.draw(surface)
        self.leave_button.draw(surface)
        self.menu_button.draw(surface)


class BossDoorScreen(RoomScreen):
    """Like any quiet room, but with the choice to face the boss."""

    def __init__(self, player, room, messages=()):
        super().__init__(player, room, messages)
        self.open_button = Button("Open the Door", (CENTER_X - 130, 560), height=50)
        self.leave_button = Button("Move Onward", (CENTER_X + 130, 560), height=50)

    def handle_event(self, event):
        if self.open_button.is_clicked(event):
            player = self.player
            return DialogueScreen(
                player, dialogue.BOSS_INTRO, "Fight",
                lambda: enter_room(player, BossRoom()),
            )
        return super().handle_event(event)

    def draw(self, surface):
        super().draw(surface)
        self.open_button.draw(surface)


class BattleScreen:
    def __init__(self, player, room, messages=()):
        self.player = player
        self.room = room
        self.combat = Combat(player, room.enemy)
        self.combat.log.extend(messages)
        self.show_main_menu()

    # ----- the different sets of buttons -----
    # self.actions is a list of (button, function to run when clicked).

    def set_buttons(self, choices):
        """choices is a list of (text, function, enabled) or
        (text, function, enabled, tooltip)."""
        self.actions = []
        for (text, function, enabled, *tooltip), position in zip(choices, GRID):
            button = Button(text, position, width=360)
            button.enabled = enabled
            button.tooltip = tooltip[0] if tooltip else None
            self.actions.append((button, function))

    def show_main_menu(self):
        self.set_buttons([
            ("Attack", self.do_attack, True),
            ("Abilities", self.show_abilities, True),
            ("Items", self.show_items, True),
            (f"Flee ({self.combat.flee_chance():.0%})", self.do_flee, True)
            if self.combat.enemy.can_flee else ("Cannot Flee", None, False),
        ])

    def show_abilities(self):
        choices = []
        for ability in self.player.abilities:
            if self.player.level >= ability.level_required:
                choices.append((
                    f"{ability.name} ({ability.cost} MP)",
                    lambda chosen=ability: self.take_turn(self.combat.ability, chosen),
                    self.player.can_use(ability),
                    (f"{ability.name} - {ability.cost} MP", ability.description),
                ))
            else:
                choices.append((
                    f"Locked (level {ability.level_required})", None, False,
                    (f"{ability.name} - {ability.cost} MP", ability.description),
                ))
        choices.append(("Back", self.show_main_menu, True))
        self.set_buttons(choices)

    def show_items(self):
        choices = []
        for item_type in ITEM_TYPES:
            owned = [item for item in self.player.inventory if isinstance(item, item_type)]
            choices.append((
                f"{item_type().name} ({len(owned)}/{item_type().limit(self.player)})",
                lambda items=owned: self.take_turn(self.combat.use_item, items[0]),
                bool(owned),
            ))
        choices.append(("Back", self.show_main_menu, True))
        self.set_buttons(choices)

    # ----- turns -----

    def do_attack(self):
        self.take_turn(self.combat.attack)

    def do_flee(self):
        self.take_turn(self.combat.flee)

    def take_turn(self, action, *args):
        action(*args)
        if self.combat.is_over() and not self.combat.fled:
            self.set_buttons([("Continue", None, True)])
        else:
            self.show_main_menu()

    def handle_event(self, event):
        for button, function in self.actions:
            if not button.is_clicked(event):
                continue
            if self.combat.is_over():
                return self.after_battle()
            function()
            if self.combat.fled:
                return RoomScreen(self.player, EmptyRoom(), ["You escaped the fight."])
            return None
        return None

    def after_battle(self):
        if not self.player.is_alive():
            return GameOverScreen(self.player)
        if self.combat.enemy.is_boss:
            player = self.player
            return DialogueScreen(
                player, dialogue.BOSS_DEATH, "Continue",
                lambda: VictoryScreen(player),
            )
        # Stay in the same room, now that it is safe, and show what was earned.
        log = self.combat.log
        start = next(i for i, line in enumerate(log) if "is defeated!" in line)
        return RoomScreen(self.player, self.room, log[start:])

    # ----- drawing -----

    def draw(self, surface):
        player = self.player
        enemy = self.combat.enemy

        draw_text(surface, f"{player.name}  Lv {player.level}", 34, (200, 35))
        draw_bar(surface, (60, 58, 280, 24), player.hp, player.hpMax, settings.HP_COLOR)
        draw_bar(surface, (60, 88, 280, 24), player.mp, player.mpMax, settings.MP_COLOR)
        status = [f"Dodge {player.current_dodge_chance():.0%}"]
        if player.buff_turns:
            status.append(f"{player.buff_name}: {player.buff_turns}")
        if player.poison_turns:
            status.append(f"Poisoned: {player.poison_turns}")
        draw_text(surface, "   ".join(status), 24, (200, 130), settings.HIGHLIGHT)

        draw_text(surface, f"{enemy.name}  Lv {enemy.level}", 34, (600, 35), settings.HIGHLIGHT)
        draw_bar(surface, (460, 58, 280, 24), enemy.hp, enemy.hpMax, settings.HP_COLOR)
        if enemy.buff_turns:
            draw_text(surface, f"Hidden: {enemy.buff_turns}", 24, (600, 100), settings.HIGHLIGHT)

        draw_wrapped(surface, self.room.description, 26, CENTER_X, 165, 720, settings.GRAY)

        # The most recent things that happened, newest at the bottom.
        for i, line in enumerate(self.combat.log[-7:]):
            draw_text(surface, line, 26, (CENTER_X, 225 + i * 28))

        for button, _ in self.actions:
            button.draw(surface)

        # Drawn last so the popup sits on top of everything else.
        for button, _ in self.actions:
            if button.tooltip and button.is_hovered():
                draw_tooltip(surface, *button.tooltip, bottom=442)


class DialogueScreen:
    """A page of someone talking, with one button to move on."""

    def __init__(self, player, paragraphs, button_text, next_screen):
        # Lets the dialogue use {name} and {job}.
        self.paragraphs = [text.format(name=player.name, job=player.job) for text in paragraphs]
        self.next_screen = next_screen  # a function that makes the next screen
        self.button = Button(button_text, (CENTER_X, 545))

    def handle_event(self, event):
        if self.button.is_clicked(event):
            return self.next_screen()
        return None

    def draw(self, surface):
        draw_text(surface, "Lich Praxzus", 56, (CENTER_X, 60), settings.HIGHLIGHT)
        y = 130
        for paragraph in self.paragraphs:
            y = draw_wrapped(surface, paragraph, 30, CENTER_X, y, 680) + 18
        self.button.draw(surface)


class VictoryScreen:
    def __init__(self, player):
        self.player = player
        self.menu_button = Button("Main Menu", (CENTER_X, 530))

    def handle_event(self, event):
        if self.menu_button.is_clicked(event):
            return main_menu()
        return None

    def draw(self, surface):
        draw_text(surface, "Victory!", 90, (CENTER_X, 150), settings.HIGHLIGHT)
        summary = f"{self.player.name} the {self.player.job} destroyed Lich Praxzus at level {self.player.level}."
        draw_wrapped(surface, summary, 36, CENTER_X, 260, 700)
        draw_wrapped(surface, "The shifting walls fall still, and a way out opens before you.",
                     30, CENTER_X, 360, 700, settings.GRAY)
        self.menu_button.draw(surface)


class GameOverScreen:
    def __init__(self, player):
        self.player = player
        self.menu_button = Button("Main Menu", (CENTER_X, 530))

    def handle_event(self, event):
        if self.menu_button.is_clicked(event):
            return main_menu()
        return None

    def draw(self, surface):
        draw_text(surface, "Game Over", 90, (CENTER_X, 150), settings.HP_COLOR)
        summary = f"{self.player.name} the {self.player.job} fell at level {self.player.level}."
        draw_text(surface, summary, 36, (CENTER_X, 280))
        self.menu_button.draw(surface)
