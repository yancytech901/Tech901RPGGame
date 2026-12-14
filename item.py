"""Items the player can carry in their inventory."""


class Item:
    def __init__(self, name, description):
        self.name = name
        self.description = description

    def use(self, character):
        """Each kind of item writes its own version of this."""
        raise NotImplementedError


class HealthPotion(Item):
    def __init__(self, amount=30):
        super().__init__("Health Potion", f"Restores {amount} HP.")
        self.amount = amount

    def use(self, character):
        restored = character.heal(self.amount)
        return f"You drink a {self.name} and recover {restored} HP."

    def can_help(self, character):
        return character.hp < character.hpMax

    def limit(self, character):
        """How many of these the character can carry."""
        return character.max_health_potions


class ManaPotion(Item):
    def __init__(self, amount=20):
        super().__init__("Mana Potion", f"Restores {amount} MP.")
        self.amount = amount

    def use(self, character):
        restored = character.restore_mp(self.amount)
        return f"You drink a {self.name} and recover {restored} MP."

    def can_help(self, character):
        return character.mp < character.mpMax

    def limit(self, character):
        return character.max_mana_potions


ITEM_TYPES = [HealthPotion, ManaPotion]
