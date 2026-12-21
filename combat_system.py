
import random


def execute_player_action(action, player):
   if action == "normal":
       dmg = random.randint(player["min_dmg"], player["max_dmg"])
       return dmg, 0, f"⚔️ {player['name']} slashes the monster for {dmg} DMG!"
   elif action == "heavy":
       if random.random() < 0.65:
           dmg = int(random.randint(player["min_dmg"], player["max_dmg"]) * 1.5)
           return dmg, 0, f"💥 CRITICAL STRIKE! {player['name']} deals {dmg} MASSIVE DMG!"
       else:
           return 0, 0, f"💨 {player['name']} swung too wide and MISSED!"
   elif action == "heal":
       if player["potions"] > 0:
           player["potions"] -= 1
           heal = 30
           return 0, heal, f"🧪 {player['name']} drank a Blood Vial (+{heal} HP)!"
       else:
           return 0, 0, "❌ No potions left! Turn wasted!"
   return 0, 0, ""
