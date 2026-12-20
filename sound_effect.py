
import sys
import os
import math
import wave
import struct
import tempfile
import threading


SOUND_ENABLED = True
_WAV_CACHE = {}


def _get_wav_file(name, notes, volume=0.35, wave_type="sine"):
   if name in _WAV_CACHE and os.path.exists(_WAV_CACHE[name]):
       return _WAV_CACHE[name]


   sample_rate = 22050
   frames = bytearray()
   for freq, dur_ms in notes:
       num_samples = int(sample_rate * (dur_ms / 1000.0))
       for i in range(num_samples):
           if freq <= 0:
               val = 0
           else:
               t = i / sample_rate
               env = max(0.0, 1.0 - (i / num_samples) * 0.65)
               if wave_type == "sine":
                   raw = math.sin(2 * math.pi * freq * t)
               elif wave_type == "saw":
                   raw = 2.0 * ((t * freq) - math.floor(0.5 + (t * freq)))
               else:
                   raw = 1.0 if math.sin(2 * math.pi * freq * t) >= 0 else -1.0
               val = int(raw * 32767 * volume * env)
           frames.extend(struct.pack("<h", val))


   fd, path = tempfile.mkstemp(prefix=f"rpg_{name}_", suffix=".wav")
   os.close(fd)
   with wave.open(path, "wb") as wf:
       wf.setnchannels(1)
       wf.setsampwidth(2)
       wf.setframerate(sample_rate)
       wf.writeframes(bytes(frames))


   _WAV_CACHE[name] = path
   return path


def toggle_sound():
   global SOUND_ENABLED
   SOUND_ENABLED = not SOUND_ENABLED
   if not SOUND_ENABLED and sys.platform == "win32":
       import winsound
       winsound.PlaySound(None, winsound.SND_PURGE)
   elif SOUND_ENABLED:
       start_bgm()
   return SOUND_ENABLED


def is_sound_on():
   return SOUND_ENABLED


def start_bgm():
   if sys.platform != "win32" or not SOUND_ENABLED:
       return
   import winsound
   bgm_notes = [
       (146.8, 240), (174.6, 240), (220.0, 240), (233.1, 240),
       (220.0, 240), (174.6, 240), (146.8, 360), (110.0, 360),
       (130.8, 240), (164.8, 240), (196.0, 240), (220.0, 240),
       (174.6, 240), (164.8, 240), (146.8, 480)
   ]
   wav_path = _get_wav_file("bgm", bgm_notes, volume=0.50, wave_type="sine")
   winsound.PlaySound(wav_path, winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_LOOP)


def play_sound(event):
   if not SOUND_ENABLED:
       return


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


   sfx_map = {
       "start":    ([(293.7, 110), (349.2, 110), (440.0, 110), (587.3, 280)], "saw", 0.75),
       "set_name": ([(523.3, 80), (784.0, 150)], "sine", 0.80),
       "attack":   ([(880.0, 40), (520.0, 55), (240.0, 80), (110.0, 120)], "saw", 0.90),
       "heal":     ([(440.0, 70), (554.4, 70), (659.3, 70), (880.0, 200)], "sine", 0.85),
       "dodge":    ([(620.0, 45), (960.0, 75)], "sine", 0.80),
       "hurt":     ([(160.0, 110), (110.0, 140), (75.0, 220)], "saw", 0.95),
       "win":      ([(523.3, 120), (659.3, 120), (784.0, 120), (1046.5, 400)], "saw", 0.90),
       "lose":     ([(293.7, 200), (261.6, 200), (233.1, 200), (146.8, 520)], "saw", 0.90)
   }


   if event not in sfx_map:
       return


   if sys.platform == "win32":
       import winsound
       notes, wtype, vol = sfx_map[event]
       wav_path = _get_wav_file(event, notes, volume=vol, wave_type=wtype)


       def _play_and_resume():
           winsound.PlaySound(wav_path, winsound.SND_FILENAME)
           if SOUND_ENABLED and event != "lose":
               start_bgm()


       threading.Thread(target=_play_and_resume, daemon=True).start()
   else:
       print("\a", end="", flush=True)

