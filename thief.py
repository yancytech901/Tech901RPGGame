import random

from ability import Ability
from character import Character
from dice import roll

CRITICAL_CHANCE = 0.50
STEALTH_LENGTH = 3
STEALTH_DODGE_BONUS = 0.35
RIPOSTE_DICE = (1, 8)  # damage dealt after dodging while hidden


class Thief(Character):
    description = "A quick rogue who dodges, escapes and strikes weak spots."
    damage_die = 8
    hp_per_level = 15
    mp_per_level = 15
    max_health_potions = 6
    max_mana_potions = 6
    flee_bonus = 0.10
    dodge_chance = 0.30
    buff_name = "Stealth"

    def __init__(self, name):
        super().__init__(name, "Thief")
        self.abilities = [
            Ability("Backstab", 5, 1, f"Deal 1d8 damage, with a {CRITICAL_CHANCE:.0%} chance to do triple damage.",
                    self.backstab),
            Ability("Stealth", 10, 3, f"For the next {STEALTH_LENGTH} enemy turns, +{STEALTH_DODGE_BONUS:.0%} dodge chance. "
                    f"Each dodge lets you strike back for {RIPOSTE_DICE[0]}d{RIPOSTE_DICE[1]}.",
                    self.stealth),
            Ability("Assassinate", 20, 5, "Deal 2d8 damage, multiplied by up to 3x. The more HP the enemy "
                    "has lost, the bigger the multiplier.", self.assassinate),
        ]

    def backstab(self, target):
        damage = roll(1, 8)
        note = ""
        if random.random() < CRITICAL_CHANCE:
            damage *= 3
            note = " Critical hit!"
        return self.strike(target, damage, f"Backstab hits {target.object_name} for {damage} damage.{note}")

    def stealth(self, target):
        self.buff_turns = STEALTH_LENGTH
        return f"{self.name} slips into the shadows."

    def current_dodge_chance(self):
        return self.dodge_chance + (STEALTH_DODGE_BONUS if self.buff_turns else 0)

    def react(self, enemy):
        if not self.buff_turns or self.last_attack != "dodged":
            return ""
        damage = roll(*RIPOSTE_DICE)
        enemy.take_damage(damage)
        return f"You strike {enemy.object_name} from the shadows for {damage} damage!"

    def assassinate(self, target):
        # The more HP the target has lost, the bigger the multiplier (1x to 3x).
        missing = 1 - target.hp / target.hpMax
        damage = round(roll(2, 8) * (1 + 2 * missing))
        return self.strike(target, damage, f"Assassinate strikes {target.object_name} for {damage} damage!")
