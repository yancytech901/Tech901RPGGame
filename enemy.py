"""Monsters the player can fight."""

import random

from dice import roll

POISON_LENGTH = 3       # turns a rat's poison lasts
HIDE_LENGTH = 2         # turns of yours a goblin stays hidden
HIDE_DODGE_CHANCE = 0.40
CRITICAL_CHANCE = 0.5   # bandit backstab


class Enemy:
    can_flee = True  # whether the player may run from this enemy
    is_boss = False

    def __init__(self, name, level, hpMax, damage_dice, xp_reward):
        self.name = name
        self.level = level
        self.hp = hpMax
        self.hpMax = hpMax
        self.damage_dice = damage_dice  # (count, sides), e.g. (1, 6) is 1d6
        self.xp_reward = xp_reward
        self.buff_turns = 0  # turns of yours that this enemy stays hard to hit
        # Each special attack is a method that takes the player and returns a message.
        self.special_attacks = []
        self.special_chance = 0.3

    # How battle messages refer to this enemy, in the middle of a sentence
    # and at the start of one.
    @property
    def object_name(self):
        return f"the {self.name}"

    @property
    def subject_name(self):
        return f"The {self.name}"

    def is_alive(self):
        return self.hp > 0

    def take_damage(self, damage):
        self.hp = max(self.hp - damage, 0)

    def receive_attack(self, damage):
        """The player attacks. Returns False if the enemy dodged."""
        if self.buff_turns and random.random() < HIDE_DODGE_CHANCE:
            return False
        self.take_damage(damage)
        return True

    def take_turn(self, player):
        """Choose what to do this turn and return a message."""
        if self.special_attacks and random.random() < self.special_chance:
            special = random.choice(self.special_attacks)
            return special(player)
        return self.attack(player)

    def dodged(self, player, attack_name):
        """The message for when the player dodges something."""
        return f"You dodge {self.object_name}'s {attack_name}! {player.on_dodge()}".strip()

    def attack(self, player):
        lost = player.receive_attack(roll(*self.damage_dice))
        if lost is None:
            return self.dodged(player, "attack")
        return f"{self.subject_name} hits you for {lost} damage."

    # ----- moves that more than one enemy can use -----

    def leech(self, player, attack_name, dice):
        """Damage the player and heal by the same amount."""
        lost = player.receive_attack(roll(*dice))
        if lost is None:
            return self.dodged(player, attack_name)
        self.hp = min(self.hp + lost, self.hpMax)
        return f"{self.subject_name}'s {attack_name} drains {lost} HP from you!"

    def stun(self, player, attack_name, dice, turns):
        """Damage the player and make them lose turns."""
        # You can't be stunned twice in a row, so you never get stuck forever.
        if player.stun_immune:
            return self.attack(player)
        lost = player.receive_attack(roll(*dice))
        if lost is None:
            return self.dodged(player, attack_name)
        player.stunned_turns = turns
        return f"{self.subject_name}'s {attack_name} hits for {lost} and holds you fast!"


class Rat(Enemy):
    def __init__(self):
        super().__init__("Rat", level=1, hpMax=8, damage_dice=(1, 3), xp_reward=15)
        self.special_attacks = [self.poison_bite]

    def poison_bite(self, player):
        lost = player.receive_attack(roll(*self.damage_dice))
        if lost is None:
            return self.dodged(player, "poisonous bite")
        player.poison_turns = POISON_LENGTH
        return f"The Rat's poisonous bite deals {lost} damage. You are poisoned!"


class Slime(Enemy):
    def __init__(self):
        super().__init__("Slime", level=2, hpMax=16, damage_dice=(1, 4), xp_reward=25)
        self.special_chance = 0.25
        self.special_attacks = [self.engulf]

    def engulf(self, player):
        return self.stun(player, "engulf", self.damage_dice, turns=1)


class Goblin(Enemy):
    def __init__(self):
        super().__init__("Goblin", level=3, hpMax=24, damage_dice=(1, 6), xp_reward=35)
        self.special_attacks = [self.hide]

    def hide(self, player):
        if self.buff_turns:  # already hidden
            return self.attack(player)
        self.buff_turns = HIDE_LENGTH
        return "The Goblin slinks into the shadows and is harder to hit."


class Zombie(Enemy):
    def __init__(self):
        super().__init__("Zombie", level=5, hpMax=40, damage_dice=(2, 6), xp_reward=75)
        self.special_attacks = [self.leeching_bite]

    def leeching_bite(self, player):
        return self.leech(player, "leeching bite", self.damage_dice)


class Bandit(Enemy):
    def __init__(self):
        super().__init__("Bandit", level=4, hpMax=34, damage_dice=(2, 4), xp_reward=50)
        self.special_attacks = [self.backstab]

    def backstab(self, player):
        damage = roll(1, 6)
        note = ""
        if random.random() < CRITICAL_CHANCE:
            damage *= 3
            note = " Critical hit!"
        lost = player.receive_attack(damage)
        if lost is None:
            return self.dodged(player, "backstab")
        return f"The Bandit backstabs you for {lost} damage.{note}"


class Praxzus(Enemy):
    """The boss of the dungeon."""

    can_flee = False
    is_boss = True

    def __init__(self):
        super().__init__("Praxzus", level=10, hpMax=180, damage_dice=(2, 6), xp_reward=500)
        self.special_chance = 0.5
        self.special_attacks = [self.necrotic_leech, self.paralyzing_touch, self.lightning_bolt]

    # He has a name, so no "the".
    @property
    def object_name(self):
        return self.name

    @property
    def subject_name(self):
        return self.name

    def necrotic_leech(self, player):
        return self.leech(player, "necrotic leech", (3, 6))

    def paralyzing_touch(self, player):
        return self.stun(player, "paralyzing touch", (1, 8), turns=2)

    def lightning_bolt(self, player):
        lost = player.receive_attack(roll(6, 8))
        if lost is None:
            return self.dodged(player, "lightning bolt")
        return f"{self.subject_name} blasts you with lightning for {lost} damage!"


# How likely each enemy is at each player level. The last row is used
# for every level above it.
ENEMY_TYPES = [Rat, Slime, Goblin, Zombie, Bandit]
SPAWN_WEIGHTS = {
    1: [60, 30, 8, 1, 1],
    2: [45, 35, 15, 2, 3],
    3: [28, 30, 27, 5, 10],
    4: [18, 22, 30, 12, 18],
    5: [8, 14, 25, 25, 28],
}


def random_enemy(player_level):
    weights = SPAWN_WEIGHTS[min(player_level, max(SPAWN_WEIGHTS))]
    enemy_type = random.choices(ENEMY_TYPES, weights=weights)[0]
    return enemy_type()
