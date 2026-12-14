from ability import Ability
from character import Character
from dice import roll

WARD_LENGTH = 3
WARD_DODGE_BONUS = 0.25
WARD_MP_RESTORE = 10
WARD_HEAL_DICE = (1, 8)


class Mage(Character):
    description = "A fragile spellcaster with a deep pool of mana."
    damage_die = 4
    hp_per_level = 10
    mp_per_level = 20
    max_health_potions = 4
    max_mana_potions = 5
    dodge_chance = 0.25
    buff_name = "Warding Stance"

    def __init__(self, name):
        super().__init__(name, "Mage", hpMax=60, mpMax=75)
        self.abilities = [
            Ability("Magic Missile", 5, 1, "Deal 3d4 damage.", self.magic_missile),
            Ability("Fireball", 20, 3, "Deal 6d6 damage.", self.fireball),
            Ability("Warding Stance", 10, 5, f"For the next {WARD_LENGTH} enemy turns, +{WARD_DODGE_BONUS:.0%} "
                    f"dodge chance. Each dodge heals {WARD_HEAL_DICE[0]}d{WARD_HEAL_DICE[1]} HP and restores {WARD_MP_RESTORE} MP.",
                    self.warding_stance),
        ]

    def magic_missile(self, target):
        damage = roll(3, 4)
        return self.strike(target, damage, f"Magic Missile hits {target.object_name} for {damage} damage.")

    def fireball(self, target):
        damage = roll(6, 6)
        return self.strike(target, damage, f"Fireball scorches {target.object_name} for {damage} damage!")

    def warding_stance(self, target):
        self.buff_turns = WARD_LENGTH
        return f"{self.name} weaves a ward of shimmering light."

    def current_dodge_chance(self):
        return self.dodge_chance + (WARD_DODGE_BONUS if self.buff_turns else 0)

    def on_dodge(self):
        if not self.buff_turns:
            return ""
        healed = self.heal(roll(*WARD_HEAL_DICE))
        restored = self.restore_mp(WARD_MP_RESTORE)
        return f"Your ward restores {healed} HP and {restored} MP."
