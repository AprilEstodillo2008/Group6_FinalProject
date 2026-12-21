import random



THEME = {

    "bg": "#06060a",

    "arena_bg": "#0a0812",

    "panel": "#11101d",

    "card_hover": "#1f0e16",

    "accent": "#d90429",

    "accent_glow": "#ff2a4b",

    "gold": "#ffb703",

    "text": "#f1f1f6",

    "muted": "#8d99ae",

    "hp_green": "#2ec4b6",

    "hp_red": "#e71d36"

}



CLASS_LORE = {

    "Warrior": {

         "badge": "[ 3D PLATE ARMOR ]",

         "title": "BLOOD KNIGHT",

         "tagline": "Heavy obsidian plate armor built to withstand hellfire.",

         "stats": "HP: 120  |  DMG: 12–20  |  POTIONS: 2",

         "color": "#3a86ff"

    },

    "Mage": {

         "badge": "[ ABYSSAL SORCERY ]",

         "title": "HELLFIRE WARLOCK",

         "tagline": "Channels cursed crimson lightning & soul-fire.",

         "stats": "HP: 85   |  DMG: 18–30  |  POTIONS: 3",

         "color": "#9b5de5"

    },

    "Archer": {

         "badge": "[ PHANTOM HUNTER ]",

         "title": "SHADOW STALKER",

         "tagline": "Swift demon-slayer with deadly agility.",

         "stats": "HP: 100  |  DMG: 15–24  |  POTIONS: 2",

         "color": "#00bbf9"

    }

}



def create_animated_bg(canvas, w=880, h=370):

    bg_items = {"clouds": [], "embers": [], "flames": []}



    sky_colors = ["#07050c", "#0e0814", "#180a18", "#240b1c", "#330d20"]

    band_h = int((h * 0.62) / len(sky_colors))

    for i, col in enumerate(sky_colors):

         canvas.create_rectangle(0, i * band_h, w, (i + 1) * band_h + 2, fill=col, outline="")



    canvas.create_oval(w // 2 - 95, 18, w // 2 + 95, 208, fill="#2b0610", outline="")

    canvas.create_oval(w // 2 - 72, 40, w // 2 + 72, 184, fill="#6a040f", outline="#9d0208", width=2)

    canvas.create_oval(w // 2 - 58, 54, w // 2 + 58, 170, fill="#9d0208", outline="")



    for _ in range(7):

         cx = random.randint(0, w)

         cy = random.randint(35, 165)

         cw = random.randint(140, 240)

         cloud = canvas.create_oval(cx, cy, cx + cw, cy + 28, fill="#130c1a", outline="")

         bg_items["clouds"].append((cloud, random.uniform(0.3, 0.8)))



    ruin_pts = [0, 225, 60, 160, 95, 160, 110, 195, 180, 130, 210, 130, 230, 210,

                    640, 210, 670, 120, 705, 120, 725, 190, 790, 150, 835, 150, w, 225]

    canvas.create_polygon(ruin_pts, fill="#09070f", outline="#24111d")



    canvas.create_polygon(0, h, 140, 220, w - 140, 220, w, h, fill="#100d17", outline="#3d0c18", width=2)

    for ratio in [0.15, 0.32, 0.5, 0.68, 0.85]:

         xt = int(140 + (w - 280) * ratio)

         xb = int(w * ratio)

         canvas.create_line(xt, 220, xb, h, fill="#211426", width=2)

    for y_line in range(245, h, 30):

         canvas.create_line(0, y_line, w, y_line, fill="#211426", width=1)



    for tx in [75, w - 75]:

         canvas.create_rectangle(tx - 12, 120, tx + 12, 245, fill="#181524", outline="#2d263d", width=2)

         canvas.create_polygon(tx - 6, 155, tx + 6, 155, tx + 3, 180, tx - 3, 180, fill="#5c3a21", outline="")

         outer_f = canvas.create_oval(tx - 14, 125, tx + 14, 158, fill="#e85d04", outline="")

         inner_f = canvas.create_oval(tx - 7, 134, tx + 7, 156, fill="#ffba08", outline="")

         bg_items["flames"].append((outer_f, inner_f, tx))



    for _ in range(22):

         ex = random.randint(20, w - 20)

         ey = random.randint(40, h - 10)

         dot = canvas.create_oval(ex, ey, ex + 4, ey + 4, fill=random.choice(["#ff5400", "#ffba08", "#d90429"]), outline="")

         bg_items["embers"].append((dot, random.uniform(0.8, 2.0)))



    return bg_items



def update_animated_bg(canvas, bg_items, w=880, h=370):

    for cloud, spd in bg_items["clouds"]:

         canvas.move(cloud, spd, 0)

         c = canvas.coords(cloud)

         if c and c[0] > w:

              cw = c[2] - c[0]

              canvas.coords(cloud, -cw, c[1], 0, c[3])



    for outer_f, inner_f, tx in bg_items["flames"]:

         flicker = random.randint(-3, 3)

         canvas.coords(outer_f, tx - 14 - flicker, 124 + flicker, tx + 14 + flicker, 158)

         canvas.coords(inner_f, tx - 7, 134 + flicker, tx + 7, 156)



    for dot, spd in bg_items["embers"]:

         canvas.move(dot, random.uniform(-0.7, 0.7), -spd)

         c = canvas.coords(dot)

         if c and c[3] < 20:

              nx = random.randint(20, w - 20)

              canvas.coords(dot, nx, h - 5, nx + 4, h - 1)



def draw_hero_sprite(canvas, x, y, hero_class, weapon="Crimson Greatsword"):

    """Draw a hero sprite and return the canvas item IDs."""
    parts = []
    parts.append(canvas.create_oval(x - 34, y + 38, x + 34, y + 54, fill="#040308", outline="#1d1124"))



    # Flowing 3D Cape

    cape_dark = "#590d22" if hero_class == "Warrior" else "#240046" if hero_class == "Mage" else "#081c15"

    cape_mid = "#a4133c" if hero_class == "Warrior" else "#5a189a" if hero_class == "Mage" else "#2d6a4f"

    parts.append(canvas.create_polygon(x - 10, y - 24, x - 42, y + 36, x - 14, y + 40, fill=cape_dark, outline=""))

    parts.append(canvas.create_polygon(x - 10, y - 24, x - 28, y + 38, x - 4, y + 38, fill=cape_mid, outline=""))



    # Armored Legs

    for lx in [x - 14, x + 4]:

         parts.append(canvas.create_rectangle(lx, y + 14, lx + 11, y + 44, fill="#1f242d", outline="#6c757d"))

         parts.append(canvas.create_rectangle(lx + 2, y + 15, lx + 5, y + 43, fill="#adb5bd", outline=""))



    # 3D Torso Breastplate

    c_dark, c_mid, c_hi = (

         ("#1d3557", "#457b9d", "#a8dadc") if hero_class == "Warrior" else

         ("#3c096c", "#7b2cbf", "#e0aaff") if hero_class == "Mage" else

         ("#1b4332", "#40916c", "#95d5b2")

    )

    parts.append(canvas.create_polygon(x - 22, y - 24, x + 22, y - 24, x + 16, y + 20, x - 16, y + 20,

                                                  fill=c_dark, outline="#e9ecef", width=2))

    parts.append(canvas.create_polygon(x - 16, y - 21, x + 12, y - 21, x + 8, y + 17, x - 12, y + 17,

                                                  fill=c_mid, outline=""))

    parts.append(canvas.create_polygon(x - 10, y - 18, x - 2, y - 18, x - 4, y + 14, x - 9, y + 14,

                                                  fill=c_hi, outline=""))



    # Shoulder Pauldrons

    for sx in [x - 22, x + 22]:

         parts.append(canvas.create_oval(sx - 11, y - 27, sx + 11, y - 9, fill="#343a40", outline="#dee2e6", width=2))

         parts.append(canvas.create_oval(sx - 6, y - 24, sx + 4, y - 15, fill="#ced4da", outline=""))



    # === HERO HEAD WITH VISIBLE FIERCE FACE ===

    # Open-face Helmet Crown & Cheek Guards

    parts.append(canvas.create_oval(x - 17, y - 56, x + 17, y - 20, fill="#2b2d42", outline="#f8f9fa", width=2))

    parts.append(canvas.create_polygon(x - 13, y - 48, x - 24, y - 66, x - 6, y - 52, fill="#9d0208", outline="#ffba08"))

    parts.append(canvas.create_polygon(x + 13, y - 48, x + 24, y - 66, x + 6, y - 52, fill="#9d0208", outline="#ffba08"))

    # Human Face Skin (3D shaded)

    parts.append(canvas.create_oval(x - 12, y - 46, x + 13, y - 21, fill="#e0a986", outline="#8d5524", width=1))

    parts.append(canvas.create_oval(x - 8, y - 44, x + 4, y - 24, fill="#f1c29b", outline=""))

    # Fierce Eyebrows

    parts.append(canvas.create_line(x - 6, y - 39, x + 1, y - 37, fill="#1a1a1a", width=2))

    parts.append(canvas.create_line(x + 3, y - 37, x + 10, y - 39, fill="#1a1a1a", width=2))

    # Eyes (White sclera + determined iris)

    parts.append(canvas.create_oval(x - 6, y - 36, x, y - 32, fill="white", outline=""))

    parts.append(canvas.create_oval(x - 4, y - 35, x - 1, y - 32, fill="#1d3557", outline=""))

    parts.append(canvas.create_oval(x + 4, y - 36, x + 10, y - 32, fill="white", outline=""))

    parts.append(canvas.create_oval(x + 6, y - 35, x + 9, y - 32, fill="#1d3557", outline=""))

    # Nose & Determined Mouth

    parts.append(canvas.create_line(x + 2, y - 34, x + 4, y - 29, x + 1, y - 29, fill="#8d5524", width=1))

    parts.append(canvas.create_line(x - 3, y - 25, x + 6, y - 25, fill="#6f1d1b", width=2))



    # Left Shield

    parts.append(canvas.create_polygon(x - 30, y - 14, x - 12, y - 14, x - 12, y + 22, x - 21, y + 32, x - 30, y + 22,

                                                  fill="#495057", outline="#ffffff", width=2))



    # === SELECTABLE 3D WEAPONS ===

    if weapon == "Soul-Reaper Scythe":

         # Long dark shaft + curved glowing crimson scythe blade

         parts.append(canvas.create_rectangle(x + 24, y - 68, x + 29, y + 36, fill="#3d2c2e", outline="#8d99ae", tags="weapon"))

         parts.append(canvas.create_polygon(x + 26, y - 68, x - 14, y - 76, x - 28, y - 55, x + 26, y - 56,

                                                        fill="#ff2a4b", outline="#ffffff", width=2, tags="weapon"))

    elif weapon == "Twin Viper Blades":

         # Dual glowing emerald-cyan daggers

         parts.append(canvas.create_polygon(x + 22, y - 48, x + 27, y - 58, x + 31, y - 48, x + 31, y + 8, x + 22, y + 8,

                                                        fill="#00f5d4", outline="#ffffff", tags="weapon"))

         parts.append(canvas.create_polygon(x + 33, y - 38, x + 38, y - 48, x + 42, y - 38, x + 42, y + 14, x + 33, y + 14,

                                                        fill="#2ec4b6", outline="#ffffff", tags="weapon"))

    else:

         # Default: Crimson Greatsword

         parts.append(canvas.create_polygon(x + 24, y - 68, x + 29, y - 78, x + 29, y + 12, x + 24, y + 12,

                                                        fill="#ffffff", outline="", tags="weapon"))

         parts.append(canvas.create_polygon(x + 29, y - 78, x + 34, y - 68, x + 34, y + 12, x + 29, y + 12,

                                                        fill="#ff2a4b", outline="#ffb703", tags="weapon"))

         parts.append(canvas.create_rectangle(x + 16, y + 10, x + 40, y + 15, fill="#ffb703", outline="#000000", tags="weapon"))



    return parts



def draw_enemy_sprite(canvas, x, y, enemy_name):

    """Draw an enemy sprite and return the canvas item IDs."""
    parts = []
    parts.append(canvas.create_oval(x - 60, y + 36, x + 60, y + 58, fill="#030205", outline="#4a0404"))



    if enemy_name == "Protein Muscle Titan":

         parts.append(canvas.create_oval(x - 58, y - 65, x + 55, y + 45, fill="#4a151b", outline="#a4133c", width=3))

         parts.append(canvas.create_oval(x - 50, y - 58, x + 15, y + 15, fill="#78242d", outline=""))

         parts.append(canvas.create_line(x - 42, y - 35, x - 12, y - 10, x - 35, y + 25, fill="#ff4d6d", width=3))

         parts.append(canvas.create_line(x + 35, y - 30, x + 10, y + 5, x + 32, y + 30, fill="#ff4d6d", width=3))

    elif enemy_name == "Spider-Limb Stalker":

         limbs = [

              (x - 20, y - 15, x - 68, y - 55, x - 82, y + 45),

              (x - 15, y - 5, x - 58, y - 30, x - 65, y + 48),

              (x + 20, y - 15, x + 68, y - 55, x + 82, y + 45),

              (x + 15, y - 5, x + 58, y - 30, x + 65, y + 48),

         ]

         for x1, y1, x2, y2, x3, y3 in limbs:

              parts.append(canvas.create_line(x1, y1, x2, y2, x3, y3, fill="#1a1621", width=7, capstyle="round"))

              parts.append(canvas.create_line(x1, y1, x2, y2, x3, y3, fill="#e5383b", width=2))

         parts.append(canvas.create_oval(x - 32, y - 42, x + 32, y + 34, fill="#18121e", outline="#ba181b", width=2))

    elif enemy_name == "Abyssal Leviathan":

         parts.append(

              canvas.create_polygon(x, y - 15, x - 85, y - 85, x - 55, y - 5, fill="#370617", outline="#dc2f02", width=2))

         parts.append(

              canvas.create_polygon(x, y - 15, x + 85, y - 85, x + 55, y - 5, fill="#370617", outline="#dc2f02", width=2))

         parts.append(canvas.create_polygon(x - 36, y - 46, x + 36, y - 46, x + 46, y + 42, x - 46, y + 42,

                                                        fill="#6a040f", outline="#ffba08", width=2))

         parts.append(

              canvas.create_polygon(x - 22, y - 45, x - 48, y - 82, x - 10, y - 48, fill="#0b090a", outline="#f48c06"))

         parts.append(

              canvas.create_polygon(x + 22, y - 45, x + 48, y - 82, x + 10, y - 48, fill="#0b090a", outline="#f48c06"))

    else:

         parts.append(canvas.create_polygon(x - 34, y - 44, x + 34, y - 44, x + 40, y + 42, x - 40, y + 42,

                                                        fill="#2b302c", outline="#80ed99", width=2))

         parts.append(canvas.create_polygon(x - 32, y - 10, x - 88, y + 18, x - 34, y + 22,

                                                        fill="#adb5bd", outline="#d90429", width=2))



         # === TERRIFYING GROTESQUE MONSTER FACE ===

         # Sunken dark eye sockets + glowing pupils + angry brow ridges

    parts.append(canvas.create_oval(x - 26, y - 28, x - 5, y - 8, fill="#080204", outline="#ff2a4b", width=2))

    parts.append(canvas.create_oval(x + 5, y - 28, x + 26, y - 8, fill="#080204", outline="#ff2a4b", width=2))

    parts.append(canvas.create_oval(x - 19, y - 22, x - 11, y - 14, fill="#ffbe0b", outline=""))

    parts.append(canvas.create_oval(x + 11, y - 22, x + 19, y - 14, fill="#ffbe0b", outline=""))

    # Deep angry brow wrinkles

    parts.append(canvas.create_line(x - 28, y - 32, x - 4, y - 22, fill="#ff4d6d", width=3))

    parts.append(canvas.create_line(x + 28, y - 32, x + 4, y - 22, fill="#ff4d6d", width=3))

    # Hollow skeletal nose slits

    parts.append(canvas.create_polygon(x - 4, y - 6, x - 1, y - 12, x - 1, y - 4, fill="#000000", outline=""))

    parts.append(canvas.create_polygon(x + 4, y - 6, x + 1, y - 12, x + 1, y - 4, fill="#000000", outline=""))

    # Gaping Blood-Stained Maw with Top & Bottom Razor Fangs

    parts.append(canvas.create_polygon(x - 24, y + 4, x + 24, y + 4, x + 20, y + 30, x - 20, y + 30,

                                                  fill="#1a0005", outline="#ff2a4b", width=2))

    for fx in range(-20, 17, 7):

         parts.append(

              canvas.create_polygon(x + fx, y + 4, x + fx + 3, y + 17, x + fx + 6, y + 4, fill="#f8f9fa", outline=""))

         parts.append(canvas.create_polygon(x + fx + 1, y + 30, x + fx + 4, y + 18, x + fx + 7, y + 30, fill="#e9ecef",

                                                        outline=""))



    return parts





def format_hp_bar(current_hp, max_hp, length=18):

    current_hp = max(0, current_hp)

    if max_hp <= 0:
        raise ValueError("max_hp must be greater than zero")
    filled = int((current_hp / max_hp) * length)

    bar = "█" * filled + "░" * (length - filled)

    return f"[{bar}] {current_hp}/{max_hp} HP"
