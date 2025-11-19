# utils.py
import random

def roll_dice(sides=20):
    return random.randint(1, sides)

def choose_random(lst):
    return random.choice(lst) if lst else None
