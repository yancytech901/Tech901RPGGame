"""Base class shared by every playable job."""

import random

from dice import roll

MAX_LEVEL = 8

class Character:
    # Each job overrides these with its own values.
    description = ""
    damage_die = 6      # basic attack is 1d(damage_die)
    hp_per_level = 10
    mp_per_level = 10
    flee_bonus = 0.0    # added to the chance of running away
    dodge_chance = 0.0  # chance to avoid an enemy attack completely
    buff_name = ""      # shown in battle while buff_turns is above 0
    max_health_potions = 5
    max_mana_potions = 5

    def __init__(self, name, job, level=1, xp=0, hpMax=100, mpMax=50):
        self.name = name
        self.job = job
        self.level = level
        self.xp = xp
        self.hp = hpMax
        self.hpMax = hpMax
        self.mp = mpMax
        self.mpMax = mpMax
        self.inventory = []
        self.abilities = []     # filled in by each job
        self.reset_status()

    # ----- stats -----

    def xp_needed(self):
        return 50 * self.level

    def is_max_level(self):
        return self.level >= MAX_LEVEL

    def xp_text(self):
        if self.is_max_level():
            return "XP: MAX LEVEL"
        return f"XP: {self.xp}/{self.xp_needed()}"

    def get_stats(self):
        """Return the stats as a list of lines, for printing or drawing on screen."""
        return [
            f"Name: {self.name}",
            f"Class: {self.job}",
            f"Level: {self.level}",
            self.xp_text(),
            f"HP: {self.hp}/{self.hpMax}",
            f"MP: {self.mp}/{self.mpMax}",
        ]

    def display_stats(self):
        for line in self.get_stats():
            print(line)

    # ----- inventory -----

    def count_items(self, item_type):
        return sum(isinstance(item, item_type) for item in self.inventory)

    # ----- leveling -----

    def gain_xp(self, amount):
        """Add XP and level up as often as it allows. Returns messages."""
        if self.is_max_level():
            return []
        self.xp += amount
        messages = []
        while not self.is_max_level() and self.xp >= self.xp_needed():
            self.xp -= self.xp_needed()
            messages.extend(self.level_up())
        if self.is_max_level():
            self.xp = 0
            messages.append(f"You have reached level {MAX_LEVEL}, the maximum level!")
        return messages

    def level_up(self):
        self.level += 1
        self.hpMax += self.hp_per_level
        self.mpMax += self.mp_per_level
        # Leveling up also fully restores you.
        self.hp = self.hpMax
        self.mp = self.mpMax
        messages = [
            f"Level up! You are now level {self.level} "
            f"(+{self.hp_per_level} HP, +{self.mp_per_level} MP, fully restored)."
        ]
        for ability in self.abilities:
            if ability.level_required == self.level:
                messages.append(f"You learned {ability.name}!")
        return messages

    # ----- health and mana -----

    def is_alive(self):
        return self.hp > 0

    def take_damage(self, damage):
        self.hp -= damage
        if self.hp < 0:
            self.hp = 0
        if self.hp == 0:
            self.death()

    def death(self):
        pass

    def heal(self, amount):
        """Restore HP up to the maximum. Returns how much was restored."""
        restored = min(amount, self.hpMax - self.hp)
        self.hp += restored
        return restored

    def restore_mp(self, amount):
        restored = min(amount, self.mpMax - self.mp)
        self.mp += restored
        return restored

    def spend_mp(self, cost):
        """Spend MP if there is enough. Returns True on success."""
        if self.mp < cost:
            return False
        self.mp -= cost
        return True

    # ----- status effects (they only last for one fight) -----

    def reset_status(self):
        self.buff_turns = 0      # enemy turns left on your job's defensive buff
        self.poison_turns = 0    # enemy turns left taking poison damage
        self.stunned_turns = 0   # turns of yours that will be skipped
        self.stun_immune = False
        self.last_attack = None  # "hit" or "dodged", for counterattacks

    # Each job changes these three to make its own buff work.

    def current_dodge_chance(self):
        return self.dodge_chance

    def reduce_damage(self, damage):
        return damage

    def on_dodge(self):
        """Called after dodging. Returns a message, or an empty string."""
        return ""

    def react(self, enemy):
        """Called after the enemy's turn, if you can move. Returns a message
        if you strike back, or an empty string."""
        return ""

    # ----- fighting -----

    def strike(self, target, damage, message):
        """Try to damage an enemy. Returns `message`, unless it dodged."""
        if target.receive_attack(damage):
            return message
        return f"{target.subject_name} dodges your attack!"

    def attack(self, target):
        """Basic attack. Returns a message describing what happened."""
        damage = roll(1, self.damage_die)
        return self.strike(target, damage, f"{self.name} attacks {target.object_name} for {damage} damage.")

    def can_use(self, ability):
        return self.level >= ability.level_required and self.mp >= ability.cost

    def use_ability(self, ability, target):
        if not self.can_use(ability):
            return f"{self.name} can't use {ability.name} right now."
        self.spend_mp(ability.cost)
        return ability.effect(target)

    def receive_attack(self, damage):
        """An enemy attacks. Returns the HP lost, or None if it was dodged."""
        if random.random() < self.current_dodge_chance():
            self.last_attack = "dodged"
            return None
        self.last_attack = "hit"
        lost = min(self.reduce_damage(damage), self.hp)
        self.take_damage(lost)
        return lost
