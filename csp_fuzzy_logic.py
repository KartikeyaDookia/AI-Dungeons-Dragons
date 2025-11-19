# csp_fuzzy_logic.py
import numpy as np
import skfuzzy as fuzz

def attack_success_label(player_hp):
    x = np.arange(0, 101, 1)
    low = fuzz.trimf(x, [0, 0, 40])
    med = fuzz.trimf(x, [30, 50, 75])
    high = fuzz.trimf(x, [60, 85, 100])

    lv = float(fuzz.interp_membership(x, low, player_hp))
    mv = float(fuzz.interp_membership(x, med, player_hp))
    hv = float(fuzz.interp_membership(x, high, player_hp))

    memberships = {"low": lv, "medium": mv, "high": hv}
    label = max(memberships, key=memberships.get)
    return label, memberships
