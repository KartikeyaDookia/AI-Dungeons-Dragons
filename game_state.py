# game_state.py
from config import MAX_PLAYER_HP, MAX_PLAYER_MANA

class GameState:
    def __init__(self, player_name="Hero"):
        self.player_name = player_name
        self.player_hp = MAX_PLAYER_HP
        self.player_mana = MAX_PLAYER_MANA
        self.inventory = {"Health Potion": 2, "Mana Potion": 2}
        self.location = "village"
        self.active_quests = []
        self.completed_quests = []
        self.history = []
