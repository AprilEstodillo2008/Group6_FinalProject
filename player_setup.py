#Player setup module
WEAPONS = {
   "Crimson Greatsword": {"bonus_dmg": 5, "bonus_hp": 0, "desc": "+5 Base DMG"},
   "Soul-Reaper Scythe": {"bonus_dmg": 8, "bonus_hp": -5, "desc": "+8 DMG | -5 HP"},
   "Twin Viper Blades":  {"bonus_dmg": 3, "bonus_hp": 15, "desc": "+3 DMG | +15 HP"}
}


def create_player(name, hero_class, weapon="Crimson Greatsword"):
   clean_name = name.strip() if name.strip() else "Hero"
   classes = {
       "Warrior": {"hp": 120, "max_hp": 120, "min_dmg": 12, "max_dmg": 20, "potions": 2},
       "Mage":    {"hp": 85,  "max_hp": 85,  "min_dmg": 18, "max_dmg": 30, "potions": 3},
       "Archer":  {"hp": 100, "max_hp": 100, "min_dmg": 15, "max_dmg": 24, "potions": 2}
   }
   stats = classes.get(hero_class, classes["Warrior"]).copy()
   w_bonus = WEAPONS.get(weapon, WEAPONS["Crimson Greatsword"])


   stats["hp"] += w_bonus["bonus_hp"]
   stats["max_hp"] += w_bonus["bonus_hp"]
   stats["min_dmg"] += w_bonus["bonus_dmg"]
   stats["max_dmg"] += w_bonus["bonus_dmg"]
   stats["name"] = clean_name
   stats["class"] = hero_class
   stats["weapon"] = weapon
   return stats
