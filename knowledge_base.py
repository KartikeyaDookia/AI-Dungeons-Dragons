# knowledge_base.py - defines world data, enemies, spells, items

WORLD = {
    "locations": ["village", "forest", "dungeon", "castle"],
    "quests": [
        "Rescue the princess from the dragon",
        "Retrieve the magical sword from the forest",
        "Defeat the goblin chief and claim the treasure",
    ],
    "items": ["Health Potion", "Mana Potion", "Sword"]
}

ENEMIES = {
    "goblin": {"name": "Goblin", "hp": 40, "damage": 8, "loot": ["small gold pouch"]},
    "orc": {"name": "Orc", "hp": 60, "damage": 12, "loot": ["iron axe"]},
    "wyrmling": {"name": "Dragon Wyrmling", "hp": 80, "damage": 16, "loot": ["scale"]},
}

SPELLS = {
    "fireball": {"damage": 25, "mana_cost": 10, "desc": "A fiery explosion"},
    "heal": {"healing": 20, "mana_cost": 8, "desc": "Restore health"}
}

ITEMS = {
    "Health Potion": {"heal": 30, "count": 2},
    "Mana Potion": {"mana": 20, "count": 2}
}
