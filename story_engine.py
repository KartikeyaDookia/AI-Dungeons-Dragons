# story_engine.py - uses OpenAI client if available; fallback if not
import os
from utils import choose_random
from knowledge_base import WORLD

# Try to import OpenAI
try:
    from openai import OpenAI
    _has_openai = True
except Exception:
    OpenAI = None
    _has_openai = False

_api_key = os.getenv("OPENAI_API_KEY")
client = None
if _has_openai and _api_key:
    try:
        client = OpenAI(api_key=_api_key)
    except Exception:
        client = None

def _fallback_story(player_state):
    loc = player_state.location
    q = choose_random(WORLD["quests"])
    templates = [
        f"In the {loc} you notice a strange light. {q}.",
        f"A traveler warns you about danger ahead in the {loc}. {q}.",
        f"You find a torn map in the {loc}. It hints: {q}.",
    ]
    return choose_random(templates)

def generate_story(player_state):
    prompt = f"""
You are a concise D&D Dungeon Master. Player: {player_state.player_name},
HP: {player_state.player_hp}, Mana: {player_state.player_mana}, Location: {player_state.location},
Inventory: {player_state.inventory}. Provide a 1-3 sentence immersive event or encounter.
"""
    if client:
        try:
            resp = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are an expert Dungeon Master creating safe, interesting encounters."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=120
            )
            # defensive parsing
            if getattr(resp, "choices", None):
                c0 = resp.choices[0]
                msg = getattr(c0, "message", None)
                if msg and getattr(msg, "content", None):
                    return msg.content.strip()
                return getattr(c0, "text", "").strip() or _fallback_story(player_state)
        except Exception as e:
            print("OpenAI error:", e)
            return _fallback_story(player_state)
    return _fallback_story(player_state)
