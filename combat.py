# combat.py - interactive turn-based combat logic

from knowledge_base import ENEMIES, SPELLS
from utils import roll_dice

class CombatSystem:
    def __init__(self, state):
        self.state = state
        self.current_enemy = None
        self.turn = "player"  # 'player' or 'enemy'
        self.in_combat = False

    def start_combat(self, enemy_key):
        if enemy_key not in ENEMIES:
            enemy_key = list(ENEMIES.keys())[0]
        proto = ENEMIES[enemy_key]
        self.current_enemy = {
            "key": enemy_key,
            "name": proto["name"],
            "hp": proto["hp"],
            "max_hp": proto["hp"],
            "damage": proto["damage"],
            "loot": proto.get("loot", []),
        }
        self.turn = "player"
        self.in_combat = True
        return self.current_enemy

    def player_attack(self):
        # basic attack: dice + small bonus based on HP
        dmg = roll_dice(8) + max(0, (self.state.player_hp // 25))
        self.current_enemy["hp"] -= dmg
        return dmg

    def player_cast(self, spell_name):
        spell_name = spell_name.lower()
        if spell_name not in SPELLS:
            return {"error": "unknown_spell"}
        spell = SPELLS[spell_name]
        if self.state.player_mana < spell["mana_cost"]:
            return {"error": "no_mana"}
        self.state.player_mana -= spell["mana_cost"]
        if "damage" in spell:
            self.current_enemy["hp"] -= spell["damage"]
            return {"type": "damage", "amount": spell["damage"], "spell": spell_name}
        else:
            heal = spell.get("healing", 0)
            self.state.player_hp = min(self.state.player_hp + heal, self.state.player_hp + heal)
            # clamp in GUI side
            return {"type": "heal", "amount": heal, "spell": spell_name}

    def use_item(self, item_name):
        inv = self.state.inventory
        if item_name not in inv or inv[item_name] <= 0:
            return {"error": "no_item"}
        # health potion
        if item_name.lower().startswith("health"):
            heal = 30
            self.state.player_hp = min(self.state.player_hp + heal, self.state.player_hp + heal)
            inv[item_name] -= 1
            return {"type": "heal", "amount": heal}
        elif item_name.lower().startswith("mana"):
            mana = 20
            self.state.player_mana = min(self.state.player_mana + mana, self.state.player_mana + mana)
            inv[item_name] -= 1
            return {"type": "mana", "amount": mana}
        else:
            inv[item_name] -= 1
            return {"type": "item", "name": item_name}

    def enemy_action(self):
        dmg = roll_dice(6) + (self.current_enemy["damage"] // 2)
        self.state.player_hp -= dmg
        return dmg

    def check_enemy_dead(self):
        return self.current_enemy and self.current_enemy["hp"] <= 0

    def end_combat(self):
        # return loot and reset flags
        loot = self.current_enemy.get("loot", []) if self.current_enemy else []
        self.current_enemy = None
        self.in_combat = False
        self.turn = "player"
        return loot
