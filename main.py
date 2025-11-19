# main.py - final GUI: colorful chat, Next button, help, interactive combat, enemy bar
import tkinter as tk
from tkinter import messagebox
import threading
from game_state import GameState
from story_engine import generate_story
from combat import CombatSystem
from csp_fuzzy_logic import attack_success_label
from knowledge_base import ENEMIES, SPELLS, ITEMS, WORLD
from utils import choose_random

# Colors for chat tags
TAG_NARRATION = "narration"
TAG_PLAYER = "player"
TAG_ENEMY = "enemy"
TAG_SYSTEM = "system"

class GameGUI:
    def __init__(self, root):
        self.root = root
        root.title("AI Dungeon & Dragons Chat Game")
        root.geometry("1100x650")

        # Game state & combat
        self.state = GameState()
        self.combat = CombatSystem(self.state)

        # Layout frames
        self.left_frame = tk.Frame(root, width=260, bg="#1b1b2f")
        self.left_frame.pack(side="left", fill="y")

        self.right_frame = tk.Frame(root, width=260, bg="#151515")
        self.right_frame.pack(side="right", fill="y")

        self.center_frame = tk.Frame(root, bg="#0f1722")
        self.center_frame.pack(expand=True, fill="both")

        # Chat / story Text (center)
        self.chat = tk.Text(self.center_frame, bg="#0b1220", fg="#e6eef8", wrap="word", font=("Consolas", 12))
        self.chat.pack(expand=True, fill="both", padx=10, pady=10)
        # tags
        self.chat.tag_configure(TAG_NARRATION, foreground="#c6b0ff")  # purple
        self.chat.tag_configure(TAG_PLAYER, foreground="#7efc6a")     # green
        self.chat.tag_configure(TAG_ENEMY, foreground="#ff6b6b")      # red
        self.chat.tag_configure(TAG_SYSTEM, foreground="#9fd0ff")     # light blue

        # Bottom entry & buttons
        bottom = tk.Frame(self.center_frame, bg="#0f1722")
        bottom.pack(fill="x", pady=(0,10))

        self.entry = tk.Entry(bottom, width=60, font=("Consolas", 11))
        self.entry.pack(side="left", padx=(10,6), pady=6)
        self.entry.bind("<Return>", lambda e: self.on_send())

        send_btn = tk.Button(bottom, text="Send", command=self.on_send, width=10)
        send_btn.pack(side="left", padx=6)

        next_btn = tk.Button(bottom, text="Next", command=self.on_next, width=10)
        next_btn.pack(side="left", padx=6)

        help_btn = tk.Button(bottom, text="Help", command=self.show_help, width=10)
        help_btn.pack(side="left", padx=6)

        # LEFT: Spells + HP/Mana bars
        tk.Label(self.left_frame, text="Stats", bg="#1b1b2f", fg="white", font=("Arial", 14)).pack(pady=8)
        self.hp_canvas = tk.Canvas(self.left_frame, width=180, height=18, bg="#111")
        self.hp_canvas.pack(pady=6)
        self.mana_canvas = tk.Canvas(self.left_frame, width=180, height=18, bg="#111")
        self.mana_canvas.pack(pady=6)

        tk.Label(self.left_frame, text="Spells (mana cost)", bg="#1b1b2f", fg="white", font=("Arial", 12)).pack(pady=(8,2))
        self.spell_box = tk.Frame(self.left_frame, bg="#1b1b2f")
        self.spell_box.pack()
        for sname, sdef in SPELLS.items():
            lbl = tk.Label(self.spell_box, text=f"{sname} — {sdef.get('mana_cost',0)}", bg="#1b1b2f", fg="#bfe3ff")
            lbl.pack(anchor="w", padx=6)

        # RIGHT: Inventory + Enemy bar (combat side)
        tk.Label(self.right_frame, text="Inventory", bg="#151515", fg="white", font=("Arial", 14)).pack(pady=8)
        self.inv_box = tk.Frame(self.right_frame, bg="#151515")
        self.inv_box.pack()
        self.inv_labels = {}
        self.update_inventory_display()

        tk.Label(self.right_frame, text="Enemy (combat)", bg="#151515", fg="white", font=("Arial", 12)).pack(pady=(14,4))
        self.enemy_name_lbl = tk.Label(self.right_frame, text="No enemy", bg="#151515", fg="#ffb3b3", font=("Arial", 11))
        self.enemy_name_lbl.pack()
        self.enemy_hp_canvas = tk.Canvas(self.right_frame, width=200, height=14, bg="#111")
        self.enemy_hp_canvas.pack(pady=6)

        # Combat action buttons (center right)
        action_frame = tk.Frame(self.center_frame, bg="#0f1722")
        action_frame.pack(pady=(0,10))
        self.btn_attack = tk.Button(action_frame, text="Attack", command=self.cmd_attack, width=12, state="disabled")
        self.btn_attack.grid(row=0, column=0, padx=6)
        self.btn_spell = tk.Button(action_frame, text="Spell (fireball)", command=lambda: self.cmd_spell("fireball"), width=14, state="disabled")
        self.btn_spell.grid(row=0, column=1, padx=6)
        self.btn_item = tk.Button(action_frame, text="Use Item (hp pot)", command=lambda: self.cmd_item("Health Potion"), width=14, state="disabled")
        self.btn_item.grid(row=0, column=2, padx=6)
        self.btn_flee = tk.Button(action_frame, text="Flee", command=self.cmd_flee, width=10, state="disabled")
        self.btn_flee.grid(row=0, column=3, padx=6)

        # initialize UI with welcome
        self.print_narration("Welcome, Hero! Your journey begins.\nPress Next to progress the story.")
        self.update_bars()

    # -------------------------
    # UI helpers
    # -------------------------
    def print_narration(self, text):
        self.chat.insert("end", text + "\n", TAG_NARRATION)
        self.chat.see("end")

    def print_player(self, text):
        self.chat.insert("end", "You: " + text + "\n", TAG_PLAYER)
        self.chat.see("end")

    def print_enemy(self, text):
        self.chat.insert("end", text + "\n", TAG_ENEMY)
        self.chat.see("end")

    def print_system(self, text):
        self.chat.insert("end", text + "\n", TAG_SYSTEM)
        self.chat.see("end")

    def update_bars(self):
        # player HP
        hp = max(self.state.player_hp, 0)
        hp_ratio = hp / 100.0
        self.hp_canvas.delete("all")
        self.hp_canvas.create_rectangle(0,0,180*hp_ratio,18, fill="red")
        self.hp_canvas.create_text(90,9, text=f"HP: {hp}/100", fill="white")

        # player mana
        mana = max(self.state.player_mana,0)
        mana_ratio = mana / 50.0
        self.mana_canvas.delete("all")
        self.mana_canvas.create_rectangle(0,0,180*mana_ratio,18, fill="blue")
        self.mana_canvas.create_text(90,9, text=f"Mana: {mana}/50", fill="white")

        # enemy bar update handled separately
        if self.combat.in_combat and self.combat.current_enemy:
            self.update_enemy_bar()
        else:
            self.enemy_name_lbl.config(text="No enemy")
            self.enemy_hp_canvas.delete("all")
            self.enemy_hp_canvas.create_text(100,7, text="--", fill="#777")

        # attack readiness (fuzzy)
        label, mems = attack_success_label(self.state.player_hp)
        self.print_system(f"Attack readiness: {label} { {k:round(v,2) for k,v in mems.items()} }")

    def update_inventory_display(self):
        # ensure keys exist
        inv = self.state.inventory
        for child in self.inv_box.winfo_children():
            child.destroy()
        for item, count in inv.items():
            lbl = tk.Label(self.inv_box, text=f"{item}: {count}", bg="#151515", fg="#dbe9ff")
            lbl.pack(anchor="w", padx=6)
            self.inv_labels[item] = lbl

    def update_enemy_bar(self):
        e = self.combat.current_enemy
        if not e:
            return
        name = e["name"]
        hp = max(e["hp"], 0)
        ratio = hp / e["max_hp"] if e["max_hp"]>0 else 0
        self.enemy_name_lbl.config(text=f"{name}")
        self.enemy_hp_canvas.delete("all")
        self.enemy_hp_canvas.create_rectangle(0,0,200*ratio,14, fill="#ff6b6b")
        self.enemy_hp_canvas.create_text(100,7, text=f"{hp} / {e['max_hp']}", fill="white")

    # -------------------------
    # Story & Next
    # -------------------------
    def on_next(self):
        # call story generation in background thread
        def worker():
            text = generate_story(self.state)
            self.root.after(0, lambda: self.print_narration(text))
        threading.Thread(target=worker, daemon=True).start()
        # small chance to spawn random enemy
        if choose_random([True, False, False]):  # ~33% chance
            # choose random enemy key
            key = choose_random(list(ENEMIES.keys()))
            self.start_combat(key)

    def on_send(self):
        txt = self.entry.get().strip()
        if not txt:
            return
        self.print_player(txt)
        self.entry.delete(0, "end")
        # simple parsing: if in combat, treat as turn action text; otherwise forward to story
        if self.combat.in_combat:
            # map some textual commands
            if txt.lower() in ("attack","a","1"):
                self.cmd_attack()
            elif txt.lower().startswith("spell"):
                parts = txt.split()
                if len(parts)>=2:
                    self.cmd_spell(parts[1].lower())
                else:
                    self.print_system("Usage: spell <name>")
            elif txt.lower().startswith("use"):
                parts = txt.split()
                if len(parts)>=2:
                    self.cmd_item(" ".join(parts[1:]).title())
                else:
                    self.print_system("Usage: use <item>")
            elif txt.lower() in ("flee","run"):
                self.cmd_flee()
            else:
                self.print_system("Unknown combat command.")
        else:
            # not in combat: allow movement/quest/general chat
            self.print_system("You wander onward... (or press Next for story)")

    # -------------------------
    # Combat flow & commands
    # -------------------------
    def start_combat(self, enemy_key):
        enemy = self.combat.start_combat(enemy_key)
        self.print_system(f"Combat started! Enemy: {enemy['name']} (HP {enemy['hp']})")
        # enable action buttons
        self.set_action_state("normal")
        self.update_bars()

    def set_action_state(self, state):
        for btn in (self.btn_attack, self.btn_spell, self.btn_item, self.btn_flee):
            btn.config(state=state)

    def cmd_attack(self):
        if not self.combat.in_combat or self.combat.turn != "player":
            self.print_system("It's not your turn!")
            return
        dmg = self.combat.player_attack()
        self.print_player(f"You attack and deal {dmg} damage.")
        if self.combat.check_enemy_dead():
            self.print_system(f"You defeated {self.combat.current_enemy['name']}!")
            loot = self.combat.end_combat()
            for it in loot: self.state.inventory.setdefault(it,0); self.state.inventory[it]+=1
            self.set_action_state("disabled")
            self.update_inventory_display()
            self.update_bars()
            return
        # switch to enemy turn
        self.combat.turn = "enemy"
        self.root.after(700, self.enemy_turn)

    def cmd_spell(self, spell_name):
        if not self.combat.in_combat or self.combat.turn != "player":
            self.print_system("It's not your turn!")
            return
        res = self.combat.player_cast(spell_name)
        if isinstance(res, dict) and res.get("error"):
            if res["error"] == "unknown_spell":
                self.print_system("Unknown spell.")
            elif res["error"] == "no_mana":
                self.print_system("Not enough mana.")
            return
        if isinstance(res, dict) and res.get("type") == "damage":
            amt = res["amount"]
            self.print_player(f"You cast {res['spell']} and deal {amt} damage!")
        elif isinstance(res, dict) and res.get("type") == "heal":
            amt = res["amount"]
            self.print_player(f"You cast {res['spell']} and heal {amt} HP!")
        else:
            # fallback simple message
            self.print_player("You cast a spell.")
        if self.combat.check_enemy_dead():
            self.print_system(f"You defeated {self.combat.current_enemy['name']}!")
            loot = self.combat.end_combat()
            for it in loot: self.state.inventory.setdefault(it,0); self.state.inventory[it]+=1
            self.set_action_state("disabled")
            self.update_inventory_display()
            self.update_bars()
            return
        self.combat.turn = "enemy"
        self.root.after(700, self.enemy_turn)
        self.update_bars()

    def cmd_item(self, item_name):
        if not self.combat.in_combat or self.combat.turn != "player":
            self.print_system("It's not your turn!")
            return
        res = self.combat.use_item(item_name)
        if isinstance(res, dict) and res.get("error") == "no_item":
            self.print_system("You don't have that item.")
            return
        if res.get("type") == "heal":
            self.print_player(f"You use {item_name} and heal {res['amount']} HP.")
        elif res.get("type") == "mana":
            self.print_player(f"You use {item_name} and restore {res['amount']} Mana.")
        self.update_inventory_display()
        self.combat.turn = "enemy"
        self.root.after(700, self.enemy_turn)
        self.update_bars()

    def cmd_flee(self):
        if not self.combat.in_combat or self.combat.turn != "player":
            self.print_system("It's not your turn!")
            return
        # simple flee chance
        import random
        if random.random() < 0.5:
            self.print_system("You successfully fled.")
            self.combat.end_combat()
            self.set_action_state("disabled")
            self.update_bars()
        else:
            self.print_system("Flee failed! Enemy gets a free attack.")
            self.combat.turn = "enemy"
            self.root.after(400, self.enemy_turn)

    def enemy_turn(self):
        if not self.combat.in_combat:
            return
        dmg = self.combat.enemy_action()
        self.print_enemy(f"{self.combat.current_enemy['name']} hits you for {dmg} damage.")
        if self.state.player_hp <= 0:
            self.print_system("You have fallen... Game Over.")
            messagebox.showerror("Game Over", "You died.")
            self.root.destroy()
            return
        # back to player
        self.combat.turn = "player"
        self.update_bars()

    # -------------------------
    # Help
    # -------------------------
    def show_help(self):
        txt = (
            "Commands:\n"
            "- Press Next to get a story event.\n"
            "- If combat appears you can use Attack, Spell, Use Item, Flee.\n"
            "- Or type commands in the input: attack | spell fireball | use Health Potion | flee\n"
            "\nColors: narration=purple, player=green, enemy=red, system=blue."
        )
        messagebox.showinfo("Help", txt)

def main():
    root = tk.Tk()
    gui = GameGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
