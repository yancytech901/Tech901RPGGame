"""Turn-based fight between the player and one enemy.

Each of attack / ability / use_item / flee is one full turn: the player
acts, then the enemy acts if the fight is still going.
"""

import random

from dice import roll


class Combat:
    def __init__(self, player, enemy):
        self.player = player
        self.enemy = enemy
        self.log = []
        self.fled = False
        player.reset_status()

    def is_over(self):
        return self.fled or not self.player.is_alive() or not self.enemy.is_alive()

    def attack(self):
        if self.is_over():
            return
        self.log.append(self.player.attack(self.enemy))
        self.end_turn()

    def ability(self, ability):
        # Not being able to use it does not cost a turn.
        if self.is_over() or not self.player.can_use(ability):
            return
        self.log.append(self.player.use_ability(ability, self.enemy))
        self.end_turn()

    def use_item(self, item):
        if self.is_over() or item not in self.player.inventory:
            return
        self.player.inventory.remove(item)
        self.log.append(item.use(self.player))
        self.end_turn()

    def flee_chance(self):
        level_difference = self.player.level - self.enemy.level
        chance = 0.5 + self.player.flee_bonus + 0.1 * level_difference
        return min(max(chance, 0.1), 0.95)

    def flee(self):
        if self.is_over() or not self.enemy.can_flee:
            return
        if random.random() < self.flee_chance():
            self.fled = True
            self.player.reset_status()
            self.log.append("You got away!")
            return
        self.log.append("You fail to escape!")
        self.end_turn()

    def victory(self):
        player = self.player
        player.reset_status()
        reward = "" if player.is_max_level() else f" +{self.enemy.xp_reward} XP"
        self.log.append(f"{self.enemy.subject_name} is defeated!{reward}")
        self.log.extend(player.gain_xp(self.enemy.xp_reward))

    def end_turn(self):
        player = self.player
        if not self.enemy.is_alive():
            self.victory()
            return

        if self.enemy.buff_turns:
            self.enemy.buff_turns -= 1
        self.enemy_turn()

        # While stunned your turns are skipped and the enemy keeps going.
        lost_turn = False
        while player.is_alive() and self.enemy.is_alive() and player.stunned_turns:
            player.stunned_turns -= 1
            player.stun_immune = True
            lost_turn = True
            self.log.append("You can't move and lose your turn!")
            self.enemy_turn(can_react=False)
        player.stun_immune = lost_turn

        # A counterattack can finish the enemy off.
        if player.is_alive() and not self.enemy.is_alive():
            self.victory()

    def enemy_turn(self, can_react=True):
        player = self.player
        if player.poison_turns:
            player.poison_turns -= 1
            damage = roll(1, 4)
            player.take_damage(damage)
            self.log.append(f"Poison burns you for {damage} damage.")

        if player.is_alive():
            player.last_attack = None
            self.log.append(self.enemy.take_turn(player))
            if can_react and player.is_alive() and not player.stunned_turns:
                reaction = player.react(self.enemy)
                if reaction:
                    self.log.append(reaction)
            if player.buff_turns:
                player.buff_turns -= 1

        if not player.is_alive():
            self.log.append("You have fallen...")
