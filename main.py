import tkinter as tk
import random
from game_design import (THEME, CLASS_LORE, create_animated_bg, update_animated_bg,
                        draw_hero_sprite, draw_enemy_sprite, format_hp_bar)
from sound_effect import play_sound, start_bgm, toggle_sound, is_sound_on
from player_setup import create_player
from combat_system import execute_player_action
from enemy_ai import spawn_enemy, monster_turn


class AnimatedDungeonRPG:
   def __init__(self, root):
       self.root = root
       self.root.title("DUNGEON ABYSS: SWEET HOME HORROR EDITION")
       self.root.geometry("1180x800")
       self.root.configure(bg=THEME["bg"])
       self.root.resizable(True, True)
       self.root.state("zoomed")


       self.player = None
       self.enemy = None
       self.hero_name = ""
       self.name_confirmed = False
       self.selected_class = "Warrior"


       # Ground-locked platformer physics
       self.ground_y = 265
       self.hero_pos = [190, self.ground_y]
       self.vel_y = 0
       self.is_jumping = False
       self.is_ducking = False
       self.sway_tick = 0


       self.keys_pressed = set()
       self.projectiles = []
       self.dodging_phase = False
       self.pending_enemy_dmg = 0
       self.hit_taken_this_turn = False
       self.animating = False
       self.bg_items = None


       self.root.bind("<KeyPress>", self.on_key_press)
       self.root.bind("<KeyRelease>", self.on_key_release)


       self.embers = []
       start_bgm()
       self.show_setup_screen()


   def clear_screen(self):
       for widget in self.root.winfo_children():
           widget.destroy()


   def create_sound_toggle_button(self, parent):
       label = "🔊 SOUND: ON" if is_sound_on() else "🔇 SOUND: OFF"
       color = "#1b4332" if is_sound_on() else "#3d0c18"
       btn = tk.Button(parent, text=label, font=("Consolas", 11, "bold"),
                       bg=color, fg="white", padx=14, pady=6, relief="flat", cursor="hand2")
       btn.config(command=lambda: self.on_toggle_sound(btn))
       return btn


   def on_toggle_sound(self, btn):
       state = toggle_sound()
       btn.config(text="🔊 SOUND: ON" if state else "🔇 SOUND: OFF",
                  bg="#1b4332" if state else "#3d0c18")


   def on_key_press(self, event):
       self.keys_pressed.add(event.keysym.lower())


   def on_key_release(self, event):
       self.keys_pressed.discard(event.keysym.lower())


   def show_setup_screen(self):
       self.clear_screen()
       self.dodging_phase = False
       self.name_confirmed = False
       play_sound("start")


       self.bg_canvas = tk.Canvas(self.root, bg=THEME["bg"], highlightthickness=0)
       self.bg_canvas.place(relx=0, rely=0, relwidth=1, relheight=1)
       self.init_embers()


       snd_btn = self.create_sound_toggle_button(self.root)
       snd_btn.place(relx=0.97, rely=0.04, anchor="ne")


       container = tk.Frame(self.root, bg=THEME["bg"])
       container.place(relx=0.5, rely=0.5, anchor="center")


       tk.Label(container, text="--- ENTERING THE CURSED CATACOMBS ---",
                font=("Consolas", 13, "bold"), bg=THEME["bg"], fg=THEME["accent"]).pack(pady=(0, 4))


       tk.Label(container, text="DUNGEON ABYSS",
                font=("Impact", 56, "bold"), bg=THEME["bg"], fg=THEME["text"]).pack()


       tk.Label(container, text="SLAY THE NIGHTMARES. JUMP & DUCK THEIR CURSES. SURVIVE.",
                font=("Consolas", 12, "bold"), bg=THEME["bg"], fg=THEME["muted"]).pack(pady=(0, 22))


       name_box = tk.Frame(container, bg=THEME["panel"], padx=25, pady=14,
                           highlightbackground=THEME["accent"], highlightthickness=2)
       name_box.pack(pady=(0, 22))


       tk.Label(name_box, text="STEP 1: INSCRIBE & SET YOUR HERO NAME",
                font=("Consolas", 11, "bold"), bg=THEME["panel"], fg=THEME["gold"]).pack(pady=(0, 8))


       input_row = tk.Frame(name_box, bg=THEME["panel"])
       input_row.pack()


       self.name_entry = tk.Entry(input_row, font=("Consolas", 16, "bold"), justify="center", width=20,
                                  bg="#090910", fg=THEME["text"], insertbackground=THEME["accent"],
                                  relief="flat", bd=6)
       self.name_entry.insert(0, "DANTE")
       self.name_entry.pack(side="left", padx=(0, 10))
       self.name_entry.bind("<Return>", lambda e: self.confirm_hero_name())


       self.set_name_btn = tk.Button(input_row, text="SET NAME", font=("Consolas", 12, "bold"),
                                     bg=THEME["gold"], fg="black", padx=14, pady=5,
                                     relief="flat", cursor="hand2", command=self.confirm_hero_name)
       self.set_name_btn.pack(side="left")


       self.name_status_lbl = tk.Label(name_box, text="Status: Waiting for name confirmation...",
                                       font=("Consolas", 10, "italic"), bg=THEME["panel"], fg=THEME["muted"])
       self.name_status_lbl.pack(pady=(8, 0))


       tk.Label(container, text="STEP 2: CHOOSE YOUR CURSED BLOODLINE",
                font=("Consolas", 13, "bold"), bg=THEME["bg"], fg=THEME["text"]).pack(pady=(0, 12))


       cards_frame = tk.Frame(container, bg=THEME["bg"])
       cards_frame.pack(pady=(0, 26))


       self.class_cards = {}
       for idx, (cls_key, info) in enumerate(CLASS_LORE.items()):
           card = tk.Frame(cards_frame, bg=THEME["panel"], width=295, height=180,
                           padx=18, pady=14, cursor="hand2",
                           highlightthickness=3, highlightbackground="#252538")
           card.grid(row=0, column=idx, padx=14)
           card.pack_propagate(False)


           lbl_badge = tk.Label(card, text=info["badge"], font=("Consolas", 10, "bold"),
                                bg=THEME["panel"], fg=info["color"], cursor="hand2")
           lbl_badge.pack(pady=(2, 6))


           lbl_title = tk.Label(card, text=info["title"], font=("Consolas", 16, "bold"),
                                bg=THEME["panel"], fg=THEME["text"], cursor="hand2")
           lbl_title.pack()


           lbl_desc = tk.Label(card, text=info["tagline"], font=("Arial", 10, "italic"),
                               bg=THEME["panel"], fg=THEME["muted"], wraplength=245, cursor="hand2")
           lbl_desc.pack(pady=(8, 10))


           lbl_stats = tk.Label(card, text=info["stats"], font=("Consolas", 10, "bold"),
                                bg="#0b0b14", fg=THEME["gold"], padx=8, pady=5, cursor="hand2")
           lbl_stats.pack(side="bottom", fill="x")


           widgets = [card, lbl_badge, lbl_title, lbl_desc, lbl_stats]
           self.class_cards[cls_key] = (card, widgets, info["color"])

           for w in widgets:
               w.bind("<Button-1>", lambda e, c=cls_key: self.select_class(c))
               w.bind("<Enter>", lambda e, c=cls_key: self.on_card_hover(c, True))
               w.bind("<Leave>", lambda e, c=cls_key: self.on_card_hover(c, False))


       self.select_class(self.selected_class)


       self.start_btn = tk.Button(container, text="DESCEND INTO THE ABYSS",
                                  font=("Consolas", 18, "bold"), width=34, height=2,
                                  bg=THEME["accent"], fg="white",
                                  activebackground=THEME["accent_glow"], activeforeground="white",
                                  relief="flat", cursor="hand2",
                                  command=self.start_game)
       self.start_btn.pack()


   def confirm_hero_name(self):
       typed = self.name_entry.get().strip().upper()
       if not typed:
           self.name_status_lbl.config(text="Please enter a valid name first!", fg=THEME["accent_glow"])
           return
       self.hero_name = typed
       self.name_confirmed = True
       play_sound("set_name")
       self.name_entry.config(state="disabled", disabledbackground="#101820", disabledforeground=THEME["hp_green"])
       self.set_name_btn.config(text="EDIT NAME", bg="#2b2d42", fg="white", command=self.unlock_hero_name)
       self.name_status_lbl.config(text=f"CONFIRMED: Champion '{self.hero_name}' is ready!", fg=THEME["hp_green"])


   def unlock_hero_name(self):
       self.name_confirmed = False
       self.name_entry.config(state="normal")
       self.name_entry.focus_set()
       self.set_name_btn.config(text="SET NAME", bg=THEME["gold"], fg="black", command=self.confirm_hero_name)
       self.name_status_lbl.config(text="Editing name... Click SET NAME to confirm.", fg=THEME["gold"])


   def init_embers(self):
       self.embers = []
       for _ in range(35):
           x, y = random.randint(0, 1600), random.randint(0, 900)
           size = random.randint(2, 5)
           speed = random.uniform(1.0, 2.8)
           color = random.choice(["#d90429", "#ff5400", "#ffb703", "#6a040f"])
           dot = self.bg_canvas.create_oval(x, y, x + size, y + size, fill=color, outline="")
           self.embers.append([dot, speed])
       self.animate_embers()


   def animate_embers(self):
       if not hasattr(self, "bg_canvas") or not self.bg_canvas.winfo_exists():
           return
       h = self.root.winfo_height() or 800
       w = self.root.winfo_width() or 1400
       for dot, speed in self.embers:
           self.bg_canvas.move(dot, random.uniform(-0.6, 0.6), -speed)
           coords = self.bg_canvas.coords(dot)
           if coords and coords[3] < 0:
               nx = random.randint(0, w)
               self.bg_canvas.coords(dot, nx, h + 10, nx + 4, h + 14)
       self.root.after(35, self.animate_embers)

   def select_class(self, cls_key):
       self.selected_class = cls_key
       for key, (card, widgets, accent_color) in self.class_cards.items():
           if key == cls_key:
               card.config(highlightbackground=accent_color, bg="#191629")
               for w in widgets[1:-1]:
                   w.config(bg="#191629")
           else:
               card.config(highlightbackground="#252538", bg=THEME["panel"])
               for w in widgets[1:-1]:
                   w.config(bg=THEME["panel"])

   def on_card_hover(self, cls_key, is_hover):
       if cls_key == self.selected_class:
           return
       card, widgets, _ = self.class_cards[cls_key]
       new_bg = THEME["card_hover"] if is_hover else THEME["panel"]
       border = THEME["accent"] if is_hover else "#252538"
       card.config(bg=new_bg, highlightbackground=border)
       for w in widgets[1:-1]:
           w.config(bg=new_bg)

   def start_game(self):
                   if not self.name_confirmed:
                       self.confirm_hero_name()
                       if not self.name_confirmed:
                           return
                   self.player = create_player(self.hero_name, self.selected_class)
                   self.next_battle()

   def start_game(self):
                   if not self.name_confirmed:
                       self.confirm_hero_name()
                       if not self.name_confirmed:
                           return
                   self.player = create_player(self.hero_name, self.selected_class)
                   self.next_battle()

   def next_battle(self):
                   self.enemy = spawn_enemy()
                   self.hero_pos = [190, self.ground_y]
                   self.vel_y = 0
                   self.is_jumping = False
                   self.is_ducking = False
                   self.projectiles = []
                   self.dodging_phase = False
                   self.build_battle_ui()
                   self.log(f"[!] A grotesque {self.enemy['name'].upper()} crawls out of the Blood Eclipse!")
                   self.log("[CONTROLS] A/D = Walk | W/Up = Jump | S/Down = Duck | Space = Swing Weapon")
                   self.realtime_loop()


   def build_battle_ui(self):
                   self.clear_screen()


                   snd_btn = self.create_sound_toggle_button(self.root)
                   snd_btn.place(relx=0.97, rely=0.04, anchor="ne")


                   self.battle_wrap = tk.Frame(self.root, bg=THEME["bg"])
                   self.battle_wrap.place(relx=0.5, rely=0.5, anchor="center")


                   hud_frame = tk.Frame(self.battle_wrap, bg=THEME["bg"])
                   hud_frame.pack(fill="x", pady=(0, 8))


                   left_hud = tk.Frame(hud_frame, bg=THEME["bg"])
                   left_hud.pack(side="left")
                   tk.Label(left_hud, text=f"CHAMPION: {self.player['name']} ({self.player['class']})",
                            font=("Consolas", 14, "bold"), bg=THEME["bg"], fg=THEME["hp_green"]).pack(anchor="w")
                   self.player_hp_lbl = tk.Label(left_hud, text="", font=("Consolas", 12, "bold"),
                                                 bg=THEME["bg"], fg=THEME["text"])
                   self.player_hp_lbl.pack(anchor="w")


                   right_hud = tk.Frame(hud_frame, bg=THEME["bg"])
                   right_hud.pack(side="right")
                   tk.Label(right_hud, text=f"NIGHTMARE: {self.enemy['name'].upper()}",
                            font=("Consolas", 14, "bold"), bg=THEME["bg"], fg=THEME["hp_red"]).pack(anchor="e")
                   self.enemy_hp_lbl = tk.Label(right_hud, text="", font=("Consolas", 12, "bold"),
                                                bg=THEME["bg"], fg=THEME["text"])
                   self.enemy_hp_lbl.pack(anchor="e")


                   self.canvas = tk.Canvas(self.battle_wrap, width=880, height=370, bg=THEME["arena_bg"],
                                           highlightthickness=3, highlightbackground=THEME["accent"])
                   self.canvas.pack(pady=6)
                   self.bg_items = create_animated_bg(self.canvas, 880, 370)


                   self.hero_parts = draw_hero_sprite(self.canvas, self.hero_pos[0], self.hero_pos[1],
                                                      self.player["class"])
                   self.enemy_parts = draw_enemy_sprite(self.canvas, 680, 250, self.enemy["name"])


                   self.dodge_banner = self.canvas.create_text(
                       440, 24,
                       text="CONTROLS: A/D Walk | W/Up Jump | S/Down Duck | Space Swing Weapon",
                       fill=THEME["gold"], font=("Consolas", 12, "bold")
                   )


                   self.log_box = tk.Text(self.battle_wrap, height=5, width=88, font=("Consolas", 11),
                                          bg=THEME["panel"], fg=THEME["text"], state="disabled",
                                          bd=2, relief="flat", padx=12, pady=6)
                   self.log_box.pack(pady=8)


                   btn_frame = tk.Frame(self.battle_wrap, bg=THEME["bg"])
                   btn_frame.pack(pady=4)


                   self.btn_normal = tk.Button(btn_frame, text="NORMAL ATTACK", width=22, height=2,
                                               font=("Consolas", 12, "bold"), bg="#1d3557", fg="white",
                                               relief="flat", cursor="hand2",
                                               command=lambda: self.handle_turn("normal"))
                   self.btn_normal.grid(row=0, column=0, padx=8)


                   self.btn_heavy = tk.Button(btn_frame, text="HEAVY STRIKE", width=22, height=2,
                                              font=("Consolas", 12, "bold"), bg="#6a040f", fg="white",
                                              relief="flat", cursor="hand2", command=lambda: self.handle_turn("heavy"))
                   self.btn_heavy.grid(row=0, column=1, padx=8)


                   self.btn_heal = tk.Button(btn_frame, text="", width=24, height=2,
                                             font=("Consolas", 12, "bold"), bg="#1b4332", fg="white",
                                             relief="flat", cursor="hand2", command=lambda: self.handle_turn("heal"))
                   self.btn_heal.grid(row=0, column=2, padx=8)


                   self.update_hud()


   def realtime_loop(self):
                   if not hasattr(self, "canvas") or not self.canvas.winfo_exists():
                       return


                   if self.bg_items:
                       update_animated_bg(self.canvas, self.bg_items, 880, 370)


                   # Idle weapon sway
                   if not self.animating and self.player["hp"] > 0:
                       self.sway_tick += 1
                       if self.sway_tick % 12 == 0:
                           sway_dy = 3 if (self.sway_tick // 12) % 2 == 0 else -3
                           self.canvas.move("weapon", 0, sway_dy)


                   # Ground-locked controls
                   if not self.animating and self.player["hp"] > 0:
                       dx = 0
                       speed = 8
                       if "a" in self.keys_pressed or "left" in self.keys_pressed:
                           dx -= speed
                       if "d" in self.keys_pressed or "right" in self.keys_pressed:
                           dx += speed


                       new_x = self.hero_pos[0] + dx
                       if 55 <= new_x <= 470:
                           self.hero_pos[0] = new_x
                           for p in self.hero_parts:
                               self.canvas.move(p, dx, 0)


                       # Jump (W or Up Arrow)
                       if (
                               "w" in self.keys_pressed or "up" in self.keys_pressed) and not self.is_jumping and not self.is_ducking:
                           self.is_jumping = True
                           self.vel_y = -17


                       # Duck (S or Down Arrow)
                       want_duck = ("s" in self.keys_pressed or "down" in self.keys_pressed) and not self.is_jumping
                       if want_duck and not self.is_ducking:
                           self.is_ducking = True
                           self.hero_pos[1] = self.ground_y + 24
                           for p in self.hero_parts:
                               self.canvas.move(p, 0, 24)
                       elif not want_duck and self.is_ducking:
                           self.is_ducking = False
                           self.hero_pos[1] = self.ground_y
                           for p in self.hero_parts:
                               self.canvas.move(p, 0, -24)


                       # Jump Gravity
                       if self.is_jumping:
                           self.hero_pos[1] += self.vel_y
                           for p in self.hero_parts:
                               self.canvas.move(p, 0, self.vel_y)
                           self.vel_y += 1.3


                           if self.hero_pos[1] >= self.ground_y:
                               diff = self.ground_y - self.hero_pos[1]
                               self.hero_pos[1] = self.ground_y
                               for p in self.hero_parts:
                                   self.canvas.move(p, 0, diff)
                               self.is_jumping = False
                               self.vel_y = 0


                       # Manual Weapon Swing (Spacebar)
                       if "space" in self.keys_pressed:
                           self.keys_pressed.discard("space")
                           self.swing_weapon_anim()


                   # Enemy Projectiles (HIGH orbs = Duck | LOW orbs = Jump)
                   if self.dodging_phase:
                       remaining = []
                       top_hit = self.hero_pos[1] - (22 if self.is_ducking else 50)
                       bot_hit = self.hero_pos[1] + 42


                       for proj in self.projectiles:
                           self.canvas.move(proj["id"], proj["vx"], proj["vy"])
                           proj["x"] += proj["vx"]
                           proj["y"] += proj["vy"]


                           if abs(proj["x"] - self.hero_pos[0]) < 26 and top_hit <= proj["y"] <= bot_hit:
                               self.canvas.delete(proj["id"])
                               if not self.hit_taken_this_turn:
                                   self.hit_taken_this_turn = True
                                   play_sound("hurt")
                                   self.screen_shake()
                                   self.player["hp"] -= self.pending_enemy_dmg
                                   self.trigger_hit_effect(self.hero_pos[0], self.hero_pos[1] - 10,
                                                           f"-{self.pending_enemy_dmg} HIT!")
                                   self.update_hud()
                           elif proj["x"] > 0:
                               remaining.append(proj)
                           else:
                               self.canvas.delete(proj["id"])


                       self.projectiles = remaining


                       if len(self.projectiles) == 0:
                           self.finish_enemy_phase()


                   self.root.after(20, self.realtime_loop)


   def swing_weapon_anim(self):
                   if not self.canvas.winfo_exists():
                       return
                   play_sound("dodge")
                   self.canvas.move("weapon", 22, 18)
                   arc = self.canvas.create_arc(self.hero_pos[0] + 10, self.hero_pos[1] - 55,
                                                self.hero_pos[0] + 75, self.hero_pos[1] + 25,
                                                start=-45, extent=110, style="arc", outline="#00f5d4", width=4)
                   self.root.after(110, lambda: self.canvas.move("weapon", -22,
                                                                 -18) if self.canvas.winfo_exists() else None)
                   self.root.after(120, lambda: self.canvas.delete(arc) if self.canvas.winfo_exists() else None)


   def screen_shake(self, count=6):
                   if not hasattr(self, "battle_wrap") or not self.battle_wrap.winfo_exists():
                       return
                   if count > 0:
                       ox = random.choice([-0.008, 0.008])
                       oy = random.choice([-0.008, 0.008])
                       self.battle_wrap.place(relx=0.5 + ox, rely=0.5 + oy, anchor="center")
                       self.root.after(30, lambda: self.screen_shake(count - 1))
                   else:
                       self.battle_wrap.place(relx=0.5, rely=0.5, anchor="center")


   def trigger_hit_effect(self, x, y, text, color="#ff2a4b"):
                   burst = self.canvas.create_oval(x - 38, y - 38, x + 38, y + 38, outline=color, width=4)
                   slash1 = self.canvas.create_line(x - 45, y - 35, x + 45, y + 35, fill="#ffffff", width=4)
                   slash2 = self.canvas.create_line(x + 45, y - 35, x - 45, y + 35, fill=color, width=4)
                   self.root.after(160, lambda: self.canvas.delete(burst) if self.canvas.winfo_exists() else None)
                   self.root.after(160, lambda: self.canvas.delete(slash1) if self.canvas.winfo_exists() else None)
                   self.root.after(160, lambda: self.canvas.delete(slash2) if self.canvas.winfo_exists() else None)
                   self.show_floating_text(x, y - 55, text, color)


   def animate_lunge(self, parts, target_dx, callback):
                   self.animating = True
                   steps = 6


                   def forward(step=0):
                       if step < steps:
                           for p in parts:
                               self.canvas.move(p, target_dx / steps, 0)
                           self.root.after(25, lambda: forward(step + 1))
                       else:
                           self.swing_weapon_anim()
                           self.root.after(90, backward)


                   def backward(step=0):
                       if step < steps:
                           for p in parts:
                               self.canvas.move(p, -target_dx / steps, 0)
                           self.root.after(25, lambda: backward(step + 1))
                       else:
                           self.animating = False
                           callback()


                   forward()


   def show_floating_text(self, x, y, text, color):
                   txt_id = self.canvas.create_text(x, y, text=text, fill=color, font=("Consolas", 19, "bold"))


                   def float_up(step=0):
                       if step < 15 and self.canvas.winfo_exists():
                           self.canvas.move(txt_id, 0, -3)
                           self.root.after(30, lambda: float_up(step + 1))
                       elif self.canvas.winfo_exists():
                           self.canvas.delete(txt_id)


                   float_up()


   def update_hud(self):
                   self.enemy_hp_lbl.config(text=format_hp_bar(self.enemy["hp"], self.enemy["max_hp"]))
                   self.player_hp_lbl.config(text=format_hp_bar(self.player["hp"], self.player["max_hp"]))
                   self.btn_heal.config(text=f"DRINK POTION ({self.player['potions']})")

   def log(self, message):
                   self.log_box.config(state="normal")
                   self.log_box.insert("end", message + "\n")
                   self.log_box.see("end")
                   self.log_box.config(state="disabled")


   def set_buttons_state(self, state):
                   self.btn_normal.config(state=state)
                   self.btn_heavy.config(state=state)
                   self.btn_heal.config(state=state)


   def handle_turn(self, action):
                   self.set_buttons_state("disabled")
                   dmg, heal, msg = execute_player_action(action, self.player)
                   self.log(msg)


                   def after_player_anim():
                       if dmg > 0:
                           play_sound("attack")
                           self.screen_shake()
                           self.enemy["hp"] -= dmg
                           self.trigger_hit_effect(680, 235, f"-{dmg} DMG!", "#ff2a4b")
                       elif heal > 0:
                           play_sound("heal")
                           self.player["hp"] = min(self.player["max_hp"], self.player["hp"] + heal)
                           self.show_floating_text(self.hero_pos[0], self.hero_pos[1] - 60, f"+{heal} HP", "#2ec4b6")
                       else:
                           self.show_floating_text(680, 165, "MISSED!", "#bdc3c7")


                       self.update_hud()


                       if self.enemy["hp"] <= 0:
                           play_sound("win")
                           for p in self.enemy_parts:
                               self.canvas.delete(p)
                           self.log(f"\n[VICTORY] You vanquished {self.enemy['name'].upper()}!")
                           self.show_end_buttons(won=True)
                           return


                       self.root.after(400, self.start_enemy_dodge_phase)


                   if action in ("normal", "heavy"):
                       dash_dist = max(120, 560 - self.hero_pos[0])
                       self.animate_lunge(self.hero_parts, dash_dist, after_player_anim)
                   else:
                       after_player_anim()


   def start_enemy_dodge_phase(self):
                   dmg, msg = monster_turn(self.enemy)
                   self.log(msg)
                   self.pending_enemy_dmg = dmg
                   self.hit_taken_this_turn = False
                   self.dodging_phase = True
                   self.canvas.itemconfig(
                       self.dodge_banner,
                       text="!!! JUMP (W/UP) OVER LOW ORBS  |  DUCK (S/DOWN) UNDER HIGH ORBS !!!",
                       fill="#ff2a4b"
                   )


                   for i in range(3):
                       lane = random.choice(["high", "low"])
                       orb_y = 222 if lane == "high" else 288
                       color = "#ff2a4b" if lane == "high" else "#ff9f1c"
                       orb = self.canvas.create_oval(625 + i * 95, orb_y - 13, 651 + i * 95, orb_y + 13,
                                                     fill=color, outline="#ffffff", width=2)
                       self.projectiles.append({"id": orb, "x": 638 + i * 95, "y": orb_y, "vx": -11.5, "vy": 0})

   def finish_enemy_phase(self):
       self.dodging_phase = False
       self.canvas.itemconfig(self.dodge_banner, text="YOUR TURN: Choose an Attack or Move with W/A/S/D",
                              fill=THEME["gold"])

       if not self.hit_taken_this_turn:
           play_sound("dodge")
           self.show_floating_text(self.hero_pos[0], self.hero_pos[1] - 60, "DODGED! 0 DMG", "#2ec4b6")
           self.log("[EVADED] You dodged the monster's attack!")

       if self.player["hp"] <= 0:
           play_sound("lose")
           for p in self.hero_parts:
               self.canvas.delete(p)
           self.log(f"\n[DEFEAT] {self.enemy['name'].upper()} claimed your soul...")
           self.show_end_buttons(won=False)
       else:
           self.set_buttons_state("normal")

   def show_end_buttons(self, won):
                   end_frame = tk.Frame(self.root, bg=THEME["bg"])
                   end_frame.place(relx=0.5, rely=0.94, anchor="center")


                   if won:
                       tk.Button(end_frame, text="NEXT MONSTER", font=("Consolas", 13, "bold"),
                                 bg=THEME["hp_green"], fg="black", width=20, relief="flat",
                                 cursor="hand2", command=self.next_battle).pack(side="left", padx=10)
                   tk.Button(end_frame, text="RETURN TO ABYSS MENU", font=("Consolas", 13, "bold"),
                             bg=THEME["accent"], fg="white", width=24, relief="flat",
                             cursor="hand2", command=self.show_setup_screen).pack(side="left", padx=10)


if __name__ == "__main__":
   root = tk.Tk()
   game = AnimatedDungeonRPG(root)
   root.mainloop()
