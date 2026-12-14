
#Used for the three abilities each class gets
class Ability:
    def __init__(self, name, cost, level_required, description, effect):
        self.name = name
        self.cost = cost  # MP
        self.level_required = level_required
        self.description = description
        self.effect = effect  # a method that takes the target and returns a message
