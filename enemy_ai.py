import random


def spawn_enemy():
   enemies = [
       {"name": "Blade-Head Fiend", "hp": 55, "max_hp": 55, "min_dmg": 8, "max_dmg": 14},
       {"name": "Spider-Limb Stalker", "hp": 70, "max_hp": 70, "min_dmg": 12, "max_dmg": 18},
       {"name": "Protein Muscle Titan", "hp": 90, "max_hp": 90, "min_dmg": 15, "max_dmg": 22},
       {"name": "Abyssal Leviathan", "hp": 110, "max_hp": 110, "min_dmg": 18, "max_dmg": 26}
   ]
   return random.choice(enemies).copy()


def monster_turn(enemy):
   pattern = random.choice(["single", "double", "spread"])
   dmg = random.randint(enemy["min_dmg"], enemy["max_dmg"])
   if pattern == "spread":
       dmg += 5
       return dmg, f"🔥 {enemy['name'].upper()} unleashes CURSED BLOOD ORBS! DODGE WITH W/A/S/D!"
   return dmg, f"👹 {enemy['name'].upper()} fires SHADOW BOLTS! MOVE TO DODGE!"
