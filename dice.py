"""Dice rolling, so damage can be written like a tabletop game: 3d4, 1d12..."""

import random


def roll(count, sides):
    """Roll `count` dice with `sides` sides each and return the total."""
    return sum(random.randint(1, sides) for _ in range(count))
