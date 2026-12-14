import random

from ability import Ability
from character import Character
from dice import roll

STANCE_LENGTH = 4
COUNTER_CHANCE = 0.5


class Warrior(Character):
    description = "A tough fighter with lots of health."
    damage_die = 12
    hp_per_level = 20
    mp_per_level = 10
    max_health_potions = 5
    max_mana_potions = 4
    dodge_chance = 0.20
    buff_name = "Defensive Stance"

    def __init__(self, name):
        super().__init__(name, "Warrior", hpMax=150, mpMax=25)
        self.abilities = [
            Ability("Focused Strike", 5, 1, "Deal 2d6 damage. Focus your attack to make damage more consistent.",
                    self.focused_strike),
            Ability("Defensive Stance", 8, 3, f"No damage. For the next {STANCE_LENGTH} enemy turns, take "
                    "half damage from attacks, but your dodge chance drops to 0%. "
                    f"Each hit you take has a {COUNTER_CHANCE:.0%} chance to trigger a 1d12 counter.",
                    self.defensive_stance),
            Ability("Reckless Strike", 12, 5, "Deal 3d12 damage, but take half of it as recoil. The recoil "
                    "can't drop you below 1 HP.", self.reckless_strike),
        ]

    def focused_strike(self, target):
        damage = roll(2, 6)
        return self.strike(target, damage, f"Focused Strike hits {target.object_name} for {damage} damage.")

    def defensive_stance(self, target):
        self.buff_turns = STANCE_LENGTH
        return f"{self.name} raises their guard."

    def current_dodge_chance(self):
        return 0.0 if self.buff_turns else self.dodge_chance

    def reduce_damage(self, damage):
        return max(damage // 2, 1) if self.buff_turns else damage

    def react(self, enemy):
        if not self.buff_turns or self.last_attack != "hit" or random.random() >= COUNTER_CHANCE:
            return ""
        damage = roll(1, self.damage_die)
        enemy.take_damage(damage)
        return f"You counter {enemy.object_name} for {damage} damage!"

    def reckless_strike(self, target):
        damage = roll(3, 12)
        if not target.receive_attack(damage):
            return f"{target.subject_name} dodges your attack!"
        # The recoil hurts, but never knocks you out by itself.
        recoil = min(damage // 2, self.hp - 1)
        self.take_damage(recoil)
        return f"Reckless Strike deals {damage} damage! You take {recoil} recoil."
