#Procedurally generated rooms whenever you leave one
import random

from enemy import Praxzus, random_enemy
from item import ITEM_TYPES


class Room:
    descriptions = ["A plain stone room."]

    def __init__(self):
        self.description = random.choice(self.descriptions)

    def enter(self, player):
        """Do whatever happens on entering. Returns a list of messages."""
        return []

    def pick_up(self, player):
        """Take anything lying in the room. Returns a list of messages."""
        return []


class StartRoom(Room):
    descriptions = [
        "You wake on the cold floor of a torch-lit chamber. Water drips from the "
        "ceiling, and somewhere deep in the dungeon, stone grinds against stone. "
        "The walls here do not stay where you leave them. A single door waits ahead."
    ]

#Empty Rooms are used when the player successfully flees combat; I used to have them just randomly show up but decided they were a bit pointless.
class EmptyRoom(Room):
    descriptions = [
        "A dusty hall lined with cracked pillars. Nothing stirs.",
        "A narrow chamber smelling of damp moss. It is quiet here.",
        "An old storeroom with rotted shelves, long since picked clean.",
        "A round room with a dry fountain at its center. You are alone.",
        "Faded murals cover the walls. The only footprints are your own.",
    ]


class ItemRoom(Room):
    descriptions = [
        "A small alcove where a candle still burns beside an old satchel.",
        "A collapsed study. Something glints among the broken furniture.",
        "A forgotten shrine with an offering left on the altar.",
    ]

    def __init__(self):
        super().__init__()
        self.item = random.choice(ITEM_TYPES)()

    def enter(self, player):
        return self.pick_up(player)

    def pick_up(self, player):
        if self.item is None:
            return []
        if player.count_items(type(self.item)) >= self.item.limit(player):
            # It stays here, so drinking one first makes space for it.
            return [f"There is a {self.item.name} here, but you can't carry any more."]
        player.inventory.append(self.item)
        message = f"You found a {self.item.name}!"
        self.item = None
        return [message]


class CombatRoom(Room):
    descriptions = [
        "Bones crunch underfoot as you step into a gloomy den.",
        "The door slams shut behind you in a cramped, foul-smelling cellar.",
        "Your torch flickers in a wide cavern. Something moves in the dark.",
        "You walk into a ransacked guard room, and you are not alone.",
    ]

    def __init__(self, player_level):
        super().__init__()
        self.enemy = random_enemy(player_level)

    def enter(self, player):
        return [f"A {self.enemy.name} attacks!"]


class BossDoorRoom(Room):
    """The door to the boss. The player chooses whether to open it."""

    descriptions = [
        "A towering door of black iron looms before you, carved with grasping hands. "
        "Frost creeps across the floor from beneath it, and a voice that is not quite "
        "a voice whispers your name. Praxzus waits on the other side."
    ]


class BossRoom(CombatRoom):
    descriptions = ["Green fire roars to life around a throne of bones."]

    def __init__(self):
        Room.__init__(self)  # skips picking a random enemy
        self.enemy = Praxzus()

    def enter(self, player):
        return ["Praxzus rises from the throne. There is no escape!"]


# Chances out of 100 for the next room.
COMBAT_CHANCE = 65
ITEM_CHANCE = 30
BOSS_DOOR_CHANCE = 5
# Each level past 1 moves this much from the combat chance to the boss door.
BOSS_DOOR_PER_LEVEL = 2


def random_room(player_level):
    extra = BOSS_DOOR_PER_LEVEL * (player_level - 1)
    kind = random.choices(
        ["combat", "item", "boss door"],
        weights=[COMBAT_CHANCE - extra, ITEM_CHANCE, BOSS_DOOR_CHANCE + extra],
    )[0]
    if kind == "combat":
        return CombatRoom(player_level)
    if kind == "item":
        return ItemRoom()
    return BossDoorRoom()
