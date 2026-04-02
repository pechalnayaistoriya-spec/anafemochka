# ANAFEMA CHECKER v4.0 — by brandon
# Neon Red Edition | Rose Logo | Key Auth | Music Fixed | Ultra GUI
# pip install pygame pillow

import tkinter as tk
from tkinter import ttk, scrolledtext
import threading
import os, sys, winreg, subprocess, glob, time, random, hashlib, base64, io, math
from datetime import datetime
from pathlib import Path

try:
    import pygame
    PYGAME_OK = True
except ImportError:
    PYGAME_OK = False

try:
    from PIL import Image, ImageTk, ImageFilter, ImageDraw
    PIL_OK = True
except ImportError:
    PIL_OK = False

# ══════════════════════════════════════════════════════════════
#  LICENSE KEYS
# ══════════════════════════════════════════════════════════════
VALID_KEY_HASHES = {
    hashlib.sha256("ANAF-50F4-E8F3-DDD0-7F81".encode()).hexdigest(),
    hashlib.sha256("ANAF-2BFC-EF6B-1A0A-E6FF".encode()).hexdigest(),
    hashlib.sha256("ANAF-0E69-18D0-97F0-9650".encode()).hexdigest(),
    hashlib.sha256("ANAF-12CA-326E-918F-D7B4".encode()).hexdigest(),
    hashlib.sha256("ANAF-9AFB-08A3-43B1-9FAD".encode()).hexdigest(),
    hashlib.sha256("ANAF-0ED3-8CBF-5104-208A".encode()).hexdigest(),
    hashlib.sha256("ANAF-6BA9-7CD3-8E19-91E5".encode()).hexdigest(),
    hashlib.sha256("ANAF-06A4-8D24-DD14-E416".encode()).hexdigest(),
    hashlib.sha256("ANAF-C529-A5AA-3D89-4658".encode()).hexdigest(),
    hashlib.sha256("ANAF-323A-A448-BF5B-D006".encode()).hexdigest(),
}
KEY_STORE = os.path.join(os.path.expanduser("~"), ".anafema_key")

def check_key(key: str) -> bool:
    return hashlib.sha256(key.strip().upper().encode()).hexdigest() in VALID_KEY_HASHES

def load_saved_key() -> bool:
    if os.path.exists(KEY_STORE):
        try:
            with open(KEY_STORE, "r") as f:
                return check_key(f.read().strip())
        except:
            return False
    return False

def save_key(key: str):
    with open(KEY_STORE, "w") as f:
        f.write(key.strip().upper())

# ══════════════════════════════════════════════════════════════
#  COLORS — Neon Red Dark
# ══════════════════════════════════════════════════════════════
BG         = "#080808"
BG2        = "#0e0e0e"
BG3        = "#121212"
BG_CARD    = "#0f0f0f"
RED        = "#c0392b"
RED2       = "#e74c3c"
RED3       = "#ff4757"
RED_NEON   = "#ff2442"
RED_DIM    = "#1a0505"
RED_MED    = "#2d0a0a"
RED_GLOW   = "#ff000055"
GREEN      = "#2ecc71"
GREEN2     = "#00ff88"
YELLOW     = "#f39c12"
TEXT       = "#f0f0f0"
TEXT_DIM   = "#555555"
TEXT_MID   = "#888888"
BORDER     = "#1a1a1a"
BORDER2    = "#222222"
CYAN_DIM   = "#003333"

FONT_MONO  = ("Consolas", 10)
FONT_SM    = ("Segoe UI", 9)
FONT_UI    = ("Segoe UI", 10)
FONT_BOLD  = ("Segoe UI", 10, "bold")
FONT_LG    = ("Segoe UI", 13, "bold")
FONT_TITLE = ("Segoe UI", 18, "bold")

# ══════════════════════════════════════════════════════════════
#  MUSIC ENGINE — fixed, reliable
# ══════════════════════════════════════════════════════════════
class MusicEngine:
    def __init__(self):
        self.ready = False
        self.playing = False
        self.music_vol = 0.35
        self.sfx_vol   = 0.65
        self._init_pygame()

    def _init_pygame(self):
        if not PYGAME_OK:
            return
        try:
            pygame.mixer.pre_init(44100, -16, 2, 2048)
            pygame.mixer.init()
            pygame.mixer.set_num_channels(8)
            self.ready = True
        except Exception as e:
            print(f"[AUDIO] pygame init failed: {e}")

    def load_and_play(self, path: str):
        """Load music file and start playing on loop."""
        if not self.ready:
            return
        if not os.path.exists(path):
            print(f"[AUDIO] File not found: {path}")
            return
        try:
            pygame.mixer.music.load(path)
            pygame.mixer.music.set_volume(self.music_vol)
            pygame.mixer.music.play(-1)  # -1 = infinite loop
            self.playing = True
            print(f"[AUDIO] Playing: {path}")
        except Exception as e:
            print(f"[AUDIO] Play failed: {e}")

    def toggle(self):
        if not self.ready:
            return
        try:
            if self.playing:
                pygame.mixer.music.pause()
                self.playing = False
            else:
                pygame.mixer.music.unpause()
                self.playing = True
        except:
            pass

    def set_vol(self, v):
        self.music_vol = float(v)
        if self.ready:
            try:
                pygame.mixer.music.set_volume(self.music_vol)
            except:
                pass

    def set_sfx(self, v):
        self.sfx_vol = float(v)

    # ── SFX using numpy ──────────────────────────────────────
    def _beep(self, freq, dur_ms, vol=None):
        if not self.ready:
            return
        v = vol if vol is not None else self.sfx_vol
        try:
            import numpy as np
            sr = 44100
            n  = int(sr * dur_ms / 1000)
            t  = np.linspace(0, dur_ms / 1000, n, False)
            w  = np.sin(2 * np.pi * freq * t)
            # envelope
            fade = np.ones(n, dtype=np.float32)
            ramp = int(n * 0.06)
            fade[:ramp] = np.linspace(0, 1, ramp)
            fade[int(n * 0.75):] = np.linspace(1, 0, n - int(n * 0.75))
            w = (w * fade * v * 32767).astype(np.int16)
            stereo = np.column_stack([w, w])
            snd = pygame.sndarray.make_sound(stereo)
            snd.play()
        except Exception as e:
            pass  # numpy not available silently fails

    def sfx_start(self):
        def _():
            for f in [380, 480, 620]:
                self._beep(f, 55, 0.45)
                time.sleep(0.05)
        threading.Thread(target=_, daemon=True).start()

    def sfx_found(self):
        def _():
            for f in [900, 700, 450, 560]:
                self._beep(f, 65, 0.7)
                time.sleep(0.06)
        threading.Thread(target=_, daemon=True).start()

    def sfx_clean(self):
        def _():
            for f in [523, 659, 784, 1047]:
                self._beep(f, 80, 0.5)
                time.sleep(0.07)
        threading.Thread(target=_, daemon=True).start()

    def sfx_tick(self):
        self._beep(1100, 22, 0.12)

    def sfx_key_ok(self):
        def _():
            for f in [440, 660, 880, 1100, 1320]:
                self._beep(f, 60, 0.5)
                time.sleep(0.055)
        threading.Thread(target=_, daemon=True).start()

    def sfx_key_fail(self):
        def _():
            for f in [280, 230, 190]:
                self._beep(f, 130, 0.65)
                time.sleep(0.11)
        threading.Thread(target=_, daemon=True).start()

    def sfx_open(self):
        def _():
            for f in [300, 450, 600]:
                self._beep(f, 45, 0.35)
                time.sleep(0.04)
        threading.Thread(target=_, daemon=True).start()

audio = MusicEngine()

# ══════════════════════════════════════════════════════════════
#  EXPLOIT DB
# ══════════════════════════════════════════════════════════════
KNOWN_EXPLOITS = {
    "solara","solarabootstrapper","xeno","xenoexecutor","synapsex","synapse",
    "krnl","fluxus","fluxusbootstrapper","evon","evonexecutor","oxygenu",
    "trigonevo","trigon","jjsploit","wearedevs","protosmasher","calamari",
    "sirhurt","arceusx","nihon","valyse","zorara","elysian","dansploit",
    "vegax","proxo","codexexecutor","codex","celeryexecutor","celery",
    "cometexecutor","deltaexecutor","hydrogenexecutor","hydrogen","templeexecutor",
    "ezhub","owlhub","scriptware","sentinelrbx","wrdhub","electronrbx",
    "nitroexecutor","blazeexecutor","phantomx","velocityx","zenithexecutor",
    "vertexexecutor","cipherexecutor","nexusexecutor","spectrex","eclipseexecutor",
    "vortexexecutor","novaexecutor","pulsarx","quantumexecutor","raptorx",
    "reaperx","shadowexecutor","strikerx","surgeexecutor","thunderx",
    "titanexecutor","turbox","venomx","voltexecutor","wraithx","zapexecutor",
    "zerox","apexexecutor","rayfield","rayfieldhub","ryshub","pulsehub",
    "zephyrhub","acidhub","darkhub","infinityhub","crystalhub","omegahub",
    "alphahub","nighthub","ghosthub","shadowhub","icehub","firehub",
    "fishtrap","fishtrapbootstrapper","blockstrap","roexecutor","roexec",
    "hyperionbypass","byfronbypass","byfronunlock","antihyperion",
    "anticheatbypass","rbxunlock","rblxunlock","seliware","cocoz",
    "crypticexecutor","roninexecutor","blackoutexecutor","abyssexecutor",
    "axonexecutor","finityexecutor","oxygenexecutor","aspectexecutor",
    "mangoexecutor","atomexecutor","bladeexecutor","dexexplorer","dexadmin",
    "infiniteyield","namelessexecutor","siriusexecutor","lunarexecutor",
    "rohack","scriptblox","scriptbloxhub","pasteblox","hohohub",
    "rbxcheat","rbxhack","rbxexploit","robloxcheat","robloxhack",
    "luainjector","scriptinjector","dllinjector","rbxloader","rbxbootstrap",
    "keybypass","keygen_roblox","roblox_inject","roblox_executor",
}

WHITELIST = [
    "vegas","sony","magix","waves","obs-studio","obs64","obs32","safenet",
    "vimeworld","adobe","microsoft","windows","system32","syswow","nvidia",
    "intel","amd","realtek","discord","steam","epic","rockstar","ubisoft",
    "origin","blizzard","geforce","radeon","steelseries","logitech","corsair",
    "razer","hyperx","asus","msi","gigabyte","7-zip","winrar","vlc","firefox",
    "chrome","edge","spotify","zoom","teams","skype","telegram","python","node",
    "java","dotnet","visual studio","minigames","sentinel_log","obs.sentinel",
    "anticheat_sdk","anti_cheat","anti-cheat","eac","battleye","vanguard","faceit",
    "nks\\codex","waves\\data","applications v12\\codex",
]
SKIP_ROOTS = [
    "windows\\winsxs","windows\\assembly","windows\\servicing",
    "$recycle.bin","appdata\\local\\packages","windows\\softwaredistribution",
    "windows\\installer","windows\\syswow64\\dllcache",
    "programdata\\microsoft\\windows defender",
    "programdata\\microsoft\\windows\\wer",
    "appdata\\local\\microsoft\\windows\\inetcache",
]
SCAN_EXT = {'.exe','.dll','.zip','.rar','.lua','.bat','.ps1','.7z',
            '.log','.cfg','.ini','.json','.txt','.dat','.key','.lic','.sys'}

def is_whitelisted(name: str) -> bool:
    nl = name.lower()
    return any(w in nl for w in WHITELIST)

def exploit_match(name: str):
    if not name: return None
    nl = name.lower().strip()
    for ext in ('.exe','.dll','.zip','.rar','.7z','.lua','.bat','.ps1',
                '.log','.cfg','.ini','.json','.txt','.dat','.key','.lic','.lnk','.pf','.sys'):
        if nl.endswith(ext): nl = nl[:-len(ext)]; break
    if nl in KNOWN_EXPLOITS: return nl.title()
    for exploit in KNOWN_EXPLOITS:
        if len(exploit) >= 5:
            if nl.startswith(exploit):
                rest = nl[len(exploit):]
                if rest == "" or rest[0] in "_-. 0123456789vV":
                    return exploit.title()
            if nl.endswith(exploit):
                rest = nl[:-len(exploit)]
                if rest == "" or rest[-1] in "_-. 0123456789vV":
                    return exploit.title()
    return None

def get_scan_paths():
    paths = []
    for var in ["LOCALAPPDATA","APPDATA","TEMP","USERPROFILE","PROGRAMFILES",
                "PROGRAMFILES(X86)","PROGRAMW6432","PUBLIC","SYSTEMDRIVE"]:
        v = os.environ.get(var)
        if v and os.path.exists(v): paths.append(v)
    for letter in "CDEFGHIJKLMNOPQRSTUVWXYZ":
        p = letter + ":\\"
        if os.path.exists(p): paths.append(p)
    return list(dict.fromkeys(paths))

# ══════════════════════════════════════════════════════════════
#  ROSE PNG (compact inline, generated if PIL available)
# ══════════════════════════════════════════════════════════════
def make_rose_image(size=120):
    """Generate a stylized rose programmatically."""
    if not PIL_OK:
        return None
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    cx, cy = size // 2, size // 2
    r = size // 2 - 4

    # Petals
    petal_colors = [
        (220, 30, 50, 240), (200, 20, 40, 230), (180, 15, 35, 220),
        (240, 50, 60, 250), (210, 25, 45, 235),
    ]
    for i in range(8):
        angle = math.radians(i * 45)
        px = cx + int(r * 0.55 * math.cos(angle))
        py = cy + int(r * 0.55 * math.sin(angle))
        pr = r * 0.42
        col = petal_colors[i % len(petal_colors)]
        draw.ellipse([px - pr, py - pr, px + pr, py + pr], fill=col)

    # Inner petals
    for i in range(5):
        angle = math.radians(i * 72 + 20)
        px = cx + int(r * 0.30 * math.cos(angle))
        py = cy + int(r * 0.30 * math.sin(angle))
        pr = r * 0.28
        draw.ellipse([px - pr, py - pr, px + pr, py + pr], fill=(230, 40, 55, 245))

    # Center
    draw.ellipse([cx - r*0.18, cy - r*0.18, cx + r*0.18, cy + r*0.18],
                 fill=(255, 60, 80, 255))

    # Glow effect
    glow = img.filter(ImageFilter.GaussianBlur(3))
    result = Image.alpha_composite(glow, img)
    return result

# ══════════════════════════════════════════════════════════════
#  KEY SCREEN
# ══════════════════════════════════════════════════════════════
class KeyScreen(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("ANAFEMA — Authorization")
        self.configure(bg=BG)
        self.resizable(False, False)
        w, h = 500, 420
        sw = self.winfo_screenwidth(); sh = self.winfo_screenheight()
        self.geometry(f"{w}x{h}+{(sw-w)//2}+{(sh-h)//2}")
        self.authorized = False
        self._tick = 0
        self._pts = []
        self._build()
        self._animate()

    def _build(self):
        self._c = tk.Canvas(self, width=500, height=420, bg=BG, highlightthickness=0)
        self._c.pack(fill="both", expand=True)
        c = self._c

        # Scanline overlay
        for y in range(0, 420, 4):
            c.create_line(0, y, 500, y, fill="#0a0a0a", width=1)

        # Particles
        for _ in range(25):
            self._pts.append({
                'x': random.randint(0, 500), 'y': random.randint(-10, 420),
                'vy': random.uniform(0.4, 1.2), 'size': random.randint(1, 3), 'id': None
            })

        # Rose
        self._rose_img = None
        rose = make_rose_image(110)
        if rose:
            self._rose_img = ImageTk.PhotoImage(rose)
            c.create_image(250, 95, image=self._rose_img)
        else:
            c.create_text(250, 95, text="❀", font=("Georgia", 60), fill=RED2)

        # Glow circle behind rose
        c.create_oval(175, 20, 325, 170, outline=RED_NEON, width=1)
        c.create_oval(178, 23, 322, 167, outline="#550000", width=1)

        # Title
        c.create_text(250, 168, text="ANAFEMA CHECKER", font=("Segoe UI", 18, "bold"), fill=TEXT)
        c.create_text(250, 192, text="by  brandon", font=("Segoe UI", 9), fill=TEXT_DIM)

        # Divider
        c.create_line(80, 208, 420, 208, fill="#1e1e1e", width=1)

        c.create_text(250, 224, text="ENTER LICENSE KEY", font=("Segoe UI", 9, "bold"), fill=TEXT_DIM)

        # Entry
        ef = tk.Frame(self, bg=RED_NEON, padx=1, pady=1)
        ef.place(x=70, y=238, width=360, height=42)
        eif = tk.Frame(ef, bg=BG3)
        eif.pack(fill="both", expand=True)
        self._key_var = tk.StringVar()
        self._entry = tk.Entry(
            eif, textvariable=self._key_var,
            bg=BG3, fg=RED3, font=("Consolas", 13, "bold"),
            relief="flat", bd=0, insertbackground=RED_NEON,
            selectbackground=RED_MED, justify="center"
        )
        self._entry.pack(fill="both", expand=True, padx=10, pady=8)
        self._entry.insert(0, "ANAF-XXXX-XXXX-XXXX-XXXX")
        self._entry.bind("<FocusIn>", lambda e:
            self._entry.delete(0, "end") if "XXXX" in self._key_var.get() else None)
        self._entry.bind("<Return>", lambda e: self._submit())

        # Message
        self._msg_id = c.create_text(250, 294, text="", font=("Segoe UI", 9, "bold"), fill=RED3)

        # Button
        self._btn = tk.Button(
            self, text="▶  AUTHORIZE", bg=RED, fg="white",
            font=("Segoe UI", 11, "bold"), relief="flat", bd=0,
            padx=0, pady=0, cursor="hand2",
            activebackground=RED2, activeforeground="white",
            command=self._submit
        )
        self._btn.place(x=160, y=308, width=180, height=44)

        # Footer
        c.create_text(250, 390, text="❀  rose edition  ·  v4.0", font=("Segoe UI", 8), fill="#222222")
        c.create_text(250, 406, text="unauthorized access is prohibited", font=("Segoe UI", 7), fill="#1a1a1a")

    def _animate(self):
        self._tick += 1
        c = self._c
        for p in self._pts:
            if p['id']:
                try: c.delete(p['id'])
                except: pass
            p['y'] += p['vy']
            if p['y'] > 430: p['y'] = -5; p['x'] = random.randint(0, 500)
            s = p['size']
            r = random.randint(60, 100)
            p['id'] = c.create_oval(
                p['x']-s, p['y']-s//2, p['x']+s, p['y']+s//2,
                fill=f"#{r:02x}0000", outline=""
            )
        # Pulsing glow on button
        t = self._tick
        pulse = int(140 + 60 * math.sin(t * 0.08))
        self._btn.configure(bg=f"#{pulse:02x}1010")
        self.after(45, self._animate)

    def _submit(self):
        key = self._key_var.get().strip()
        if check_key(key):
            save_key(key)
            audio.sfx_key_ok()
            self._c.itemconfigure(self._msg_id, text="✓  ACCESS GRANTED — loading...", fill=GREEN2)
            self.after(1000, self._launch)
        else:
            audio.sfx_key_fail()
            self._c.itemconfigure(self._msg_id, text="✗  INVALID KEY", fill=RED3)
            self._entry.delete(0, "end")

    def _launch(self):
        self.authorized = True
        self.destroy()

# ══════════════════════════════════════════════════════════════
#  SPLASH
# ══════════════════════════════════════════════════════════════
class Splash(tk.Toplevel):
    def __init__(self, parent, on_done):
        super().__init__(parent)
        self.on_done = on_done
        self.overrideredirect(True)
        self.configure(bg=BG)
        w, h = 520, 440
        sw = self.winfo_screenwidth(); sh = self.winfo_screenheight()
        self.geometry(f"{w}x{h}+{(sw-w)//2}+{(sh-h)//2}")
        self.lift(); self.attributes("-topmost", True)
        self._tick = 0
        self._pts = []
        self._build()
        self._animate()

    def _build(self):
        c = tk.Canvas(self, width=520, height=440, bg=BG, highlightthickness=0)
        c.pack(fill="both", expand=True)
        self._c = c

        # Scanlines
        for y in range(0, 440, 3):
            c.create_line(0, y, 520, y, fill="#070707", width=1)

        # Particles
        for _ in range(30):
            self._pts.append({
                'x': random.randint(0, 520), 'y': random.randint(-20, 440),
                'vy': random.uniform(0.5, 1.8), 'size': random.randint(1, 5), 'id': None
            })

        # Rose
        self._rose_img = None
        rose = make_rose_image(200)
        if rose:
            self._rose_img = ImageTk.PhotoImage(rose)
            c.create_image(260, 185, image=self._rose_img)
        else:
            c.create_text(260, 185, text="❀", font=("Georgia", 90), fill=RED2)

        # Outer glow ring
        c.create_oval(155, 80, 365, 290, outline="#3a0000", width=2)
        c.create_oval(158, 83, 362, 287, outline="#1a0000", width=1)

        # Text elements
        self._t1 = c.create_text(260, 318, text="", font=("Segoe UI", 22, "bold"), fill=TEXT)
        self._t2 = c.create_text(260, 346, text="", font=("Segoe UI", 10), fill=TEXT_DIM)
        self._t3 = c.create_text(260, 368, text="", font=("Segoe UI", 8), fill="#333333")

        # Bar bg
        c.create_rectangle(70, 390, 450, 402, fill=BG3, outline="#1a1a1a")
        self._bar = c.create_rectangle(70, 390, 70, 402, fill=RED, outline="")
        self._bar_glow = c.create_rectangle(70, 390, 70, 402, fill="", outline=RED_NEON, width=1)
        self._bar_lbl = c.create_text(260, 416, text="INITIALIZING...",
                                       font=("Consolas", 8), fill=TEXT_DIM)
        self._pct_lbl = c.create_text(260, 430, text="0%",
                                       font=("Consolas", 8), fill="#333333")

    def _animate(self):
        self._tick += 1
        t = self._tick
        c = self._c

        for p in self._pts:
            if p['id']:
                try: c.delete(p['id'])
                except: pass
            p['y'] += p['vy']
            if p['y'] > 450: p['y'] = -8; p['x'] = random.randint(0, 520)
            s = p['size']
            rv = random.randint(40, 80)
            p['id'] = c.create_oval(
                p['x']-s, p['y']-s//2, p['x']+s, p['y']+s//2,
                fill=f"#{rv:02x}0000", outline=""
            )

        pct = min(t / 110, 1.0)
        bx = 70 + int(380 * pct)
        c.coords(self._bar, 70, 390, bx, 402)
        c.coords(self._bar_glow, 70, 390, bx, 402)
        c.itemconfigure(self._pct_lbl, text=f"{int(pct*100)}%")

        if t == 25:
            c.itemconfigure(self._t1, text="ANAFEMA CHECKER")
            c.itemconfigure(self._bar_lbl, text="LOADING MODULES...")
        if t == 50:
            c.itemconfigure(self._t2, text="rose edition  ·  by brandon")
        if t == 70:
            c.itemconfigure(self._t3, text="deep exploit detection · multi-phase scanner")
            c.itemconfigure(self._bar_lbl, text="WARMING UP ENGINES...")
        if t == 95:
            c.itemconfigure(self._bar_lbl, text="READY")

        if t < 120:
            self.after(28, self._animate)
        else:
            self.destroy()
            self.on_done()

# ══════════════════════════════════════════════════════════════
#  MAIN APP
# ══════════════════════════════════════════════════════════════
class AnafemaApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.withdraw()
        self.title("ANAFEMA CHECKER  —  by brandon")
        self.geometry("1280x760")
        self.minsize(1050, 650)
        self.configure(bg=BG)
        self._scanning = False
        self._stop_flag = False

        # Find music next to script
        self._music_path = self._find_music()

        splash = Splash(self, self._after_splash)
        self.wait_window(splash)

    def _find_music(self):
        """Search for music file in multiple locations."""
        script_dir = os.path.dirname(os.path.abspath(sys.argv[0]))
        candidates = [
            os.path.join(script_dir, "theme.mp3"),
            os.path.join(script_dir, "Marilyn_Manson_Charlie_Clouser_-_Resident_Evil_Theme__SkySound_cc_.mp3"),
            os.path.join(os.path.expanduser("~"), "theme.mp3"),
        ]
        for c in candidates:
            if os.path.exists(c):
                return c
        return None

    def _after_splash(self):
        self._build_ui()
        self.deiconify()
        self._clock_loop()
        self._bg_animate()
        audio.sfx_open()

        # Start music after short delay so UI renders first
        if self._music_path:
            self.after(800, lambda: audio.load_and_play(self._music_path))
        else:
            print("[AUDIO] No music file found. Place theme.mp3 next to anafema.py")

    # ══════════════════════════════════════════════════════════
    #  UI BUILD
    # ══════════════════════════════════════════════════════════
    def _build_ui(self):
        # Background canvas for particles
        self._bgc = tk.Canvas(self, bg=BG, highlightthickness=0)
        self._bgc.place(x=0, y=0, relwidth=1, relheight=1)
        self._bgpts = []
        for _ in range(18):
            self._bgpts.append({
                'x': random.randint(0, 1280), 'y': random.randint(-10, 760),
                'vy': random.uniform(0.1, 0.5), 'size': random.randint(1, 4), 'id': None
            })

        root = tk.Frame(self, bg=BG)
        root.place(x=0, y=0, relwidth=1, relheight=1)

        # ── TOPBAR ────────────────────────────────────────────
        self._build_topbar(root)
        tk.Frame(root, bg=RED_NEON, height=1).pack(fill="x")

        # ── BODY ──────────────────────────────────────────────
        body = tk.Frame(root, bg=BG)
        body.pack(fill="both", expand=True)

        self._build_sidebar(body)
        self._build_main(body)

    def _build_topbar(self, parent):
        bar = tk.Frame(parent, bg=BG2, height=58)
        bar.pack(fill="x"); bar.pack_propagate(False)

        # Left: logo
        left = tk.Frame(bar, bg=BG2)
        left.pack(side="left", padx=18)

        # Mini rose
        rose_mini = make_rose_image(32)
        if rose_mini:
            self._logo_rose = ImageTk.PhotoImage(rose_mini)
            tk.Label(left, image=self._logo_rose, bg=BG2).pack(side="left", padx=(0, 10))
        else:
            tk.Label(left, text="❀", bg=BG2, fg=RED2, font=("Georgia", 18)).pack(side="left", padx=(0, 10))

        tk.Label(left, text="ANAFEMA", bg=BG2, fg=RED_NEON,
                 font=("Segoe UI", 15, "bold")).pack(side="left")
        tk.Label(left, text=" CHECKER", bg=BG2, fg=TEXT,
                 font=("Segoe UI", 15, "bold")).pack(side="left")

        # Center: now playing
        center = tk.Frame(bar, bg=BG2)
        center.pack(side="left", padx=30)
        self._np_var = tk.StringVar(value="♫  Marilyn Manson — Resident Evil Theme" if self._music_path else "♫  no music file (place theme.mp3 next to script)")
        tk.Label(center, textvariable=self._np_var, bg=BG2, fg="#3a3a3a",
                 font=("Segoe UI", 8)).pack()

        # Right panel
        right = tk.Frame(bar, bg=BG2)
        right.pack(side="right", padx=16)

        # Status dot
        self._status = tk.Label(right, text="● READY", bg=BG2, fg=GREEN2,
                                font=("Segoe UI", 9, "bold"))
        self._status.pack(side="right", padx=(14, 0))

        # Clock
        self._clock = tk.Label(right, text="00:00:00", bg=BG2, fg=RED2,
                               font=("Consolas", 13, "bold"))
        self._clock.pack(side="right", padx=(14, 0))

        # Separator
        tk.Frame(right, bg=BORDER2, width=1, height=30).pack(side="right", padx=8)

        # Music controls
        mc = tk.Frame(right, bg=BG2)
        mc.pack(side="right")

        self._play_btn = tk.Button(mc, text="⏸", bg=BG2, fg=RED2,
            font=("Segoe UI Symbol", 13), relief="flat", bd=0, cursor="hand2",
            activebackground=BG3, activeforeground=RED3,
            command=self._toggle_music)
        self._play_btn.pack(side="left", padx=(0, 6))

        tk.Label(mc, text="♪", bg=BG2, fg=TEXT_DIM, font=("Segoe UI", 10)).pack(side="left")
        self._mvol = tk.DoubleVar(value=0.35)
        tk.Scale(mc, from_=0, to=1, resolution=0.05, orient="horizontal",
                 variable=self._mvol, bg=BG2, fg=TEXT_DIM, troughcolor=BG3,
                 activebackground=RED, highlightthickness=0, bd=0, length=90,
                 showvalue=False, sliderrelief="flat",
                 command=lambda v: audio.set_vol(float(v))).pack(side="left")

        tk.Label(mc, text="SFX", bg=BG2, fg=TEXT_DIM, font=("Segoe UI", 8)).pack(side="left", padx=(10, 0))
        self._svol = tk.DoubleVar(value=0.65)
        tk.Scale(mc, from_=0, to=1, resolution=0.05, orient="horizontal",
                 variable=self._svol, bg=BG2, fg=TEXT_DIM, troughcolor=BG3,
                 activebackground=RED, highlightthickness=0, bd=0, length=75,
                 showvalue=False, sliderrelief="flat",
                 command=lambda v: audio.set_sfx(float(v))).pack(side="left")

    def _toggle_music(self):
        audio.toggle()
        self._play_btn.configure(text="▶" if not audio.playing else "⏸")

    def _build_sidebar(self, parent):
        side = tk.Frame(parent, bg=BG2, width=220)
        side.pack(fill="y", side="left"); side.pack_propagate(False)
        tk.Frame(side, bg=RED_NEON, width=1).pack(fill="y", side="right")

        # Header
        sh = tk.Frame(side, bg=BG2)
        sh.pack(fill="x", pady=(14, 2))
        tk.Label(sh, text="SCANNERS", bg=BG2, fg="#2a2a2a",
                 font=("Segoe UI", 8, "bold")).pack(fill="x", padx=16)
        tk.Frame(side, bg=BORDER, height=1).pack(fill="x", padx=16, pady=(4, 10))

        self._active_nav = None
        self._nav_frames = []

        pages = [
            ("❀", "EXPLOIT CHECKER",  "exploit"),
            ("⚙", "PROCESSES",        "process"),
            ("💾", "USB SCANNER",     "usb"),
            ("📋", "ROBLOX LOGS",     "logs"),
            ("🔧", "KERNEL DRIVERS",  "kernel"),
            ("💉", "DLL SCANNER",     "dll"),
            ("🔑", "KEY SCANNER",     "keys"),
            ("👻", "ARTIFACTS",       "artifact"),
        ]
        for icon, label, page_key in pages:
            self._nav_item(side, icon, label, page_key)

        tk.Frame(side, bg=BORDER, height=1).pack(fill="x", padx=16, pady=10)
        tk.Label(side, text="TOOLS", bg=BG2, fg="#2a2a2a",
                 font=("Segoe UI", 8, "bold")).pack(fill="x", padx=16, pady=(0, 10))

        tools = [
            ("🕐", "HISTORY",         "timeline"),
            ("🖥", "SYSTEM INFO",     "sysinfo"),
        ]
        for icon, label, page_key in tools:
            self._nav_item(side, icon, label, page_key)

        # User card
        tk.Frame(side, bg=BORDER, height=1).pack(side="bottom", fill="x", padx=16, pady=8)
        uf = tk.Frame(side, bg=BG2)
        uf.pack(side="bottom", fill="x", padx=14, pady=(0, 14))
        tk.Label(uf, text="❀", bg=BG2, fg=RED2, font=("Georgia", 16)).pack(side="left", padx=(0, 10))
        info = tk.Frame(uf, bg=BG2)
        info.pack(side="left")
        tk.Label(info, text="brandon", bg=BG2, fg=TEXT,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w")
        tk.Label(info, text="● Licensed", bg=BG2, fg=GREEN2,
                 font=("Segoe UI", 8)).pack(anchor="w")

    def _nav_item(self, parent, icon, label, page_key):
        f = tk.Frame(parent, bg=BG2, height=40, cursor="hand2")
        f.pack(fill="x"); f.pack_propagate(False)

        accent = tk.Frame(f, bg=BG2, width=3)
        accent.pack(side="left", fill="y")
        row = tk.Frame(f, bg=BG2)
        row.pack(side="left", fill="both", expand=True, padx=(8, 12))
        il = tk.Label(row, text=icon, bg=BG2, font=("Segoe UI Symbol", 11), width=2)
        il.pack(side="left")
        tl = tk.Label(row, text=label, bg=BG2, fg=TEXT_DIM,
                      font=("Segoe UI", 9), anchor="w")
        tl.pack(side="left", padx=6)

        widgets = [f, row, il, tl]

        def enter(_):
            if self._active_nav != (f, accent, widgets):
                for w in widgets: w.configure(bg="#111111")
                accent.configure(bg="#111111")

        def leave(_):
            if self._active_nav != (f, accent, widgets):
                for w in widgets: w.configure(bg=BG2)
                accent.configure(bg=BG2)

        def click(_):
            if self._active_nav:
                pf, pa, pw = self._active_nav
                for w in pw: w.configure(bg=BG2)
                pa.configure(bg=BG2)
                pw[3].configure(fg=TEXT_DIM)
            for w in widgets: w.configure(bg="#0d0d0d")
            accent.configure(bg=RED_NEON)
            tl.configure(fg=TEXT)
            self._active_nav = (f, accent, widgets)
            self._show_page(page_key)

        for w in widgets:
            w.bind("<Enter>", enter)
            w.bind("<Leave>", leave)
            w.bind("<Button-1>", click)

    def _build_main(self, parent):
        self._main = tk.Frame(parent, bg=BG)
        self._main.pack(fill="both", expand=True)
        self._pages = {}

        scan_pages = [
            ("exploit",  "❀  ROBLOX EXPLOIT CHECKER",
             "Files · Folders · Processes · Registry · Startup  ·  Precise name matching"),
            ("process",  "⚙  PROCESS SCANNER",
             "All running processes — exact exploit name detection"),
            ("usb",      "💾  USB EXPLOIT SCANNER",
             "Removable drives — recursive deep scan"),
            ("logs",     "📋  ROBLOX LOG SCANNER",
             "Injection patterns in %LOCALAPPDATA%\\Roblox\\logs"),
            ("kernel",   "🔧  KERNEL DRIVER SCANNER",
             "Loaded drivers · .sys files · Service registry"),
            ("dll",      "💉  DLL INJECT SCANNER",
             "Unsigned DLLs · Known injector DLLs in user dirs"),
            ("keys",     "🔑  KEY / LICENSE SCANNER",
             "KeyAuth files · HWID · MuiCache · UserAssist traces"),
            ("artifact", "👻  CHEAT ARTIFACT SCANNER",
             "Configs · Cache · Prefetch · Recent · Registry residue — 6-phase"),
        ]
        for key, title, desc in scan_pages:
            self._make_scan_page(key, title, desc)

        self._make_timeline_page()
        self._make_sysinfo_page()
        self._show_page("exploit")

    # ──────────────────────────────────────────────────────────
    def _make_scan_page(self, key, title, desc):
        page = tk.Frame(self._main, bg=BG)
        self._pages[key] = page

        # Header
        hdr = tk.Frame(page, bg=BG2)
        hdr.pack(fill="x")
        hi = tk.Frame(hdr, bg=BG2)
        hi.pack(fill="x", padx=24, pady=(16, 14))
        tk.Label(hi, text=title, bg=BG2, fg=TEXT,
                 font=("Segoe UI", 13, "bold")).pack(anchor="w")
        tk.Label(hi, text=desc, bg=BG2, fg=TEXT_DIM,
                 font=("Segoe UI", 9)).pack(anchor="w", pady=(3, 0))
        tk.Frame(page, bg=BORDER, height=1).pack(fill="x")

        # Toolbar
        tb = tk.Frame(page, bg=BG3)
        tb.pack(fill="x")

        tf = tk.Frame(tb, bg=BG3)
        tf.pack(side="left", padx=16, pady=10)

        scan_btn = self._neon_btn(tf, "▶  Start Scan",
            lambda: self._start_scan(key, scan_btn, stop_btn, pvar, plbl))
        scan_btn.pack(side="left", padx=(0, 8))

        stop_btn = tk.Button(tf, text="■  Stop", bg=BG2, fg=TEXT_DIM,
            font=("Segoe UI", 9), relief="flat", bd=0,
            padx=12, pady=7, cursor="hand2",
            activebackground=BG3, state="disabled",
            command=self._stop_scan)
        stop_btn.pack(side="left", padx=4)

        tk.Button(tf, text="✕  Clear", bg=BG2, fg=TEXT_DIM,
            font=("Segoe UI", 9), relief="flat", bd=0,
            padx=12, pady=7, cursor="hand2",
            activebackground=BG3,
            command=lambda: self._clear(key)).pack(side="left", padx=4)

        plbl = tk.Label(tb, text="Idle", bg=BG3, fg=TEXT_DIM, font=("Segoe UI", 9))
        plbl.pack(side="left", padx=16)

        pvar = tk.DoubleVar()
        style = ttk.Style()
        style.theme_use("default")
        style.configure("neon.Horizontal.TProgressbar",
            background=RED_NEON, troughcolor=BG,
            bordercolor=BG, lightcolor=RED2, darkcolor=RED_DIM)
        ttk.Progressbar(tb, variable=pvar, maximum=100, length=180,
                        mode="determinate",
                        style="neon.Horizontal.TProgressbar").pack(side="left", pady=10)

        # Log
        log_frame = tk.Frame(page, bg=BG)
        log_frame.pack(fill="both", expand=True)

        # Line numbers column
        ln = tk.Text(log_frame, bg="#0a0a0a", fg="#2a2a2a", width=5,
                     font=("Consolas", 10), relief="flat", bd=0,
                     state="disabled", padx=4, pady=8)
        ln.pack(side="left", fill="y")
        tk.Frame(log_frame, bg=BORDER, width=1).pack(side="left", fill="y")

        log = scrolledtext.ScrolledText(
            log_frame, bg=BG, fg=TEXT,
            font=("Consolas", 10), relief="flat", bd=0,
            insertbackground=RED, selectbackground=RED_MED,
            wrap="word", state="disabled", padx=14, pady=8
        )
        log.pack(fill="both", expand=True)

        # Tags
        log.tag_configure("time",    foreground="#2a2a2a")
        log.tag_configure("info",    foreground="#4a7a9b")
        log.tag_configure("scan",    foreground="#3a3a3a")
        log.tag_configure("alert",   foreground=RED3, font=("Consolas", 10, "bold"))
        log.tag_configure("clean",   foreground=GREEN2)
        log.tag_configure("dim",     foreground="#252525")
        log.tag_configure("path",    foreground="#404040")
        log.tag_configure("white",   foreground=TEXT)
        log.tag_configure("heading", foreground=RED2, font=("Segoe UI", 10, "bold"))
        log.tag_configure("neon",    foreground=RED_NEON, font=("Consolas", 10, "bold"))

        # Status bar
        sb = tk.Frame(page, bg=BG2, height=34)
        sb.pack(fill="x", side="bottom"); sb.pack_propagate(False)
        tk.Frame(sb, bg=BORDER, height=1).pack(fill="x", side="top")
        res_lbl = tk.Label(sb, text="", bg=BG2, fg=TEXT_DIM, font=("Segoe UI", 9))
        res_lbl.pack(side="left", padx=20, pady=7)

        # Store refs
        page._log     = log
        page._ln      = ln
        page._pvar    = pvar
        page._plbl    = plbl
        page._res     = res_lbl
        page._sbtn    = scan_btn
        page._stopbtn = stop_btn
        page._linenum = 0

    def _neon_btn(self, parent, text, cmd):
        btn = tk.Button(parent, text=text, bg=RED, fg="white",
            font=("Segoe UI", 10, "bold"), relief="flat", bd=0,
            padx=18, pady=7, cursor="hand2",
            activebackground=RED2, activeforeground="white",
            command=cmd)
        btn.bind("<Enter>", lambda e: btn.configure(bg=RED_NEON))
        btn.bind("<Leave>", lambda e: btn.configure(bg=RED))
        return btn

    def _make_timeline_page(self):
        page = tk.Frame(self._main, bg=BG)
        self._pages["timeline"] = page

        hdr = tk.Frame(page, bg=BG2)
        hdr.pack(fill="x")
        hi = tk.Frame(hdr, bg=BG2)
        hi.pack(fill="x", padx=24, pady=(16, 14))
        tk.Label(hi, text="🕐  HISTORY TIMELINE", bg=BG2, fg=TEXT,
                 font=("Segoe UI", 13, "bold")).pack(anchor="w")
        tk.Label(hi, text="Forensic reconstruction — full cheat history analysis",
                 bg=BG2, fg=TEXT_DIM, font=("Segoe UI", 9)).pack(anchor="w", pady=(3, 0))
        tk.Frame(page, bg=BORDER, height=1).pack(fill="x")

        grid = tk.Frame(page, bg=BG)
        grid.pack(fill="both", expand=True, padx=20, pady=16)

        tools = [
            ("EVERYTHING",       "Full recursive scan on all drives",                 "tl_everything"),
            ("LASTACTIVITYVIEW", "Prefetch + Recent shortcuts + JumpLists",           "tl_lastactivity"),
            ("REGSCANNER",       "Registry: installs · autoruns · MuiCache",          "tl_registry"),
            ("NETWORKTRACER",    "DNS cache · hosts file · firewall rules",            "tl_network"),
            ("BROWSERSPY",       "Downloads · browser history files",                 "tl_browser"),
            ("SHADOWLOG",        "Event logs · crash dumps · WER reports",            "tl_shadowlog"),
            ("VOLUMESNAPSHOT",   "Recycle Bin · Temp · installer cache",              "tl_volume"),
        ]
        for i, (title, desc, tkey) in enumerate(tools):
            r, col = divmod(i, 2)
            card = tk.Frame(grid, bg=BG_CARD)
            card.grid(row=r, column=col, padx=7, pady=7, sticky="nsew")
            grid.columnconfigure(col, weight=1)
            tk.Frame(card, bg=RED_NEON, height=2).pack(fill="x")
            ci = tk.Frame(card, bg=BG_CARD)
            ci.pack(fill="both", expand=True, padx=14, pady=10)
            tk.Label(ci, text=f"#  {title}", bg=BG_CARD, fg=TEXT,
                     font=("Segoe UI", 10, "bold")).pack(anchor="w")
            tk.Label(ci, text=desc, bg=BG_CARD, fg=TEXT_DIM,
                     font=("Segoe UI", 8)).pack(anchor="w", pady=(2, 10))
            b = tk.Button(ci, text="▶  Run", bg=RED_MED, fg=RED3,
                font=("Segoe UI", 9, "bold"), relief="flat", bd=0,
                padx=12, pady=5, cursor="hand2",
                activebackground=RED, activeforeground="white",
                command=lambda k=tkey: self._run_tl_tool(k))
            b.bind("<Enter>", lambda e, btn=b: btn.configure(bg=RED, fg="white"))
            b.bind("<Leave>", lambda e, btn=b: btn.configure(bg=RED_MED, fg=RED3))
            b.pack(anchor="w")

    def _make_sysinfo_page(self):
        page = tk.Frame(self._main, bg=BG)
        self._pages["sysinfo"] = page
        hdr = tk.Frame(page, bg=BG2)
        hdr.pack(fill="x")
        hi = tk.Frame(hdr, bg=BG2)
        hi.pack(fill="x", padx=24, pady=(16, 14))
        tk.Label(hi, text="🖥  SYSTEM INFORMATION", bg=BG2, fg=TEXT,
                 font=("Segoe UI", 13, "bold")).pack(anchor="w")
        tk.Label(hi, text="Hardware · OS · Network · Uptime",
                 bg=BG2, fg=TEXT_DIM, font=("Segoe UI", 9)).pack(anchor="w", pady=(3, 0))
        tk.Frame(page, bg=BORDER, height=1).pack(fill="x")

        log = scrolledtext.ScrolledText(page, bg=BG, fg=TEXT, font=("Consolas", 10),
            relief="flat", bd=0, state="disabled", wrap="word", padx=16, pady=10)
        log.pack(fill="both", expand=True)
        log.tag_configure("key",  foreground="#4a7a9b")
        log.tag_configure("val",  foreground=TEXT)
        log.tag_configure("head", foreground=RED_NEON, font=("Segoe UI", 12, "bold"))
        log.tag_configure("dim",  foreground="#252525")
        log.tag_configure("sep",  foreground="#1a1a1a")
        page._log = log

        btn_f = tk.Frame(page, bg=BG2)
        btn_f.pack(fill="x", side="bottom")
        tk.Frame(btn_f, bg=BORDER, height=1).pack(fill="x")
        self._neon_btn(btn_f, "↻  Refresh", lambda: self._load_sysinfo(log)).pack(
            side="left", padx=16, pady=8)

    # ──────────────────────────────────────────────────────────
    def _show_page(self, name):
        for p in self._pages.values(): p.pack_forget()
        if name in self._pages:
            self._pages[name].pack(fill="both", expand=True)
        if name == "sysinfo":
            self._load_sysinfo(self._pages["sysinfo"]._log)

    def _bg_animate(self):
        c = self._bgc
        for p in self._bgpts:
            if p['id']:
                try: c.delete(p['id'])
                except: pass
            p['y'] += p['vy']
            if p['y'] > 780: p['y'] = -8; p['x'] = random.randint(0, 1280)
            s = p['size']
            rv = random.randint(22, 45)
            p['id'] = c.create_oval(
                p['x']-s, p['y']-s//2, p['x']+s, p['y']+s//2,
                fill=f"#{rv:02x}0000", outline=""
            )
        self.after(100, self._bg_animate)

    def _clock_loop(self):
        self._clock.configure(text=datetime.now().strftime("%H:%M:%S"))
        self.after(1000, self._clock_loop)

    # ══════════════════════════════════════════════════════════
    #  LOGGING
    # ══════════════════════════════════════════════════════════
    def _log(self, key, tag, prefix, msg):
        page = self._pages.get(key)
        if not page: return
        log = page._log
        log.configure(state="normal")

        # Line number
        page._linenum += 1
        ln = page._ln
        ln.configure(state="normal")
        ln.insert("end", f"{page._linenum:>4}\n")
        ln.configure(state="disabled")
        ln.see("end")

        ts = datetime.now().strftime("%H:%M:%S")
        log.insert("end", f"  {ts}  ", "time")
        log.insert("end", f"[{prefix}] ", tag)
        log.insert("end", f"{msg}\n",
                   "white" if tag not in ("dim", "path", "scan", "time") else tag)
        log.see("end")
        log.configure(state="disabled")

    def _clear(self, key):
        page = self._pages.get(key)
        if not page: return
        for w in (page._log, page._ln):
            w.configure(state="normal"); w.delete("1.0", "end"); w.configure(state="disabled")
        page._linenum = 0
        page._res.configure(text="")
        page._pvar.set(0)
        page._plbl.configure(text="Idle")

    def _set_prog(self, key, pct, label=""):
        page = self._pages.get(key)
        if not page: return
        page._pvar.set(min(pct, 100))
        if label: page._plbl.configure(text=label[:55])

    def _set_result(self, key, found, scanned):
        page = self._pages.get(key)
        if not page: return
        ts = datetime.now().strftime("%H:%M:%S")
        if found == 0:
            page._res.configure(
                text=f"  ✓  CLEAN  ·  {scanned} items scanned  ·  {ts}", fg=GREEN2)
            audio.sfx_clean()
        else:
            page._res.configure(
                text=f"  ⚠  {found} THREAT(S) FOUND  ·  {scanned} items scanned  ·  {ts}",
                fg=RED_NEON)
            audio.sfx_found()

    def _set_status(self, text, color=GREEN2):
        self._status.configure(text=text, fg=color)

    # ══════════════════════════════════════════════════════════
    #  SCAN CONTROL
    # ══════════════════════════════════════════════════════════
    def _start_scan(self, key, sbtn, stopbtn, pvar, plbl):
        if self._scanning: return
        self._scanning = True
        self._stop_flag = False
        sbtn.configure(state="disabled", bg="#333333")
        stopbtn.configure(state="normal")
        self._set_status("⏳ SCANNING...", YELLOW)
        self._clear(key)
        audio.sfx_start()
        fn_map = {
            "exploit":  self._scan_exploit,
            "process":  self._scan_processes,
            "usb":      self._scan_usb,
            "logs":     self._scan_logs,
            "kernel":   self._scan_kernel,
            "dll":      self._scan_dll,
            "keys":     self._scan_keys,
            "artifact": self._scan_artifact,
        }
        fn = fn_map.get(key, lambda k: None)
        threading.Thread(target=self._run_thread,
                         args=(key, fn, sbtn, stopbtn), daemon=True).start()

    def _run_thread(self, key, fn, sbtn, stopbtn):
        try:
            fn(key)
        except Exception as ex:
            self._log(key, "alert", "ERR ", str(ex))
        finally:
            self._scanning = False
            sbtn.configure(state="normal", bg=RED)
            stopbtn.configure(state="disabled")
            self._set_status("● READY", GREEN2)
            self._set_prog(key, 100, "Done")

    def _stop_scan(self): self._stop_flag = True
    def _stopped(self):   return self._stop_flag

    # ══════════════════════════════════════════════════════════
    #  SCANNERS
    # ══════════════════════════════════════════════════════════
    def _scan_exploit(self, key):
        found = 0; scanned = 0
        paths = get_scan_paths()
        self._log(key, "heading", "INIT", "ANAFEMA CHECKER v4.0 — deep exploit scan started")
        self._log(key, "scan",    "INFO", f"Scan bases: {len(paths)} | Whitelist active | Precise matching")
        self._log(key, "dim",     "────", "─" * 60)
        total = len(paths) + 3

        for i, base in enumerate(paths):
            if self._stopped(): break
            self._set_prog(key, (i+1)/total*75, f"Scanning {base[:40]}")
            self._log(key, "scan", "DIR ", f"→ {base}")
            try:
                for root, dirs, files in os.walk(base):
                    if self._stopped(): break
                    if any(s in root.lower() for s in SKIP_ROOTS):
                        dirs[:] = []; continue
                    for d in list(dirs):
                        if self._stopped(): break
                        if is_whitelisted(d): continue
                        m = exploit_match(d)
                        if m:
                            scanned += 1; found += 1
                            self._log(key, "alert", "FLDR", f"[{m}]  📁 {os.path.join(root, d)}")
                    for f in files:
                        if self._stopped(): break
                        scanned += 1
                        if is_whitelisted(f): continue
                        if os.path.splitext(f)[1].lower() not in SCAN_EXT: continue
                        m = exploit_match(f)
                        if m:
                            found += 1
                            self._log(key, "alert", "FILE", f"[{m}]  📄 {os.path.join(root, f)}")
            except (PermissionError, OSError):
                pass

        if not self._stopped():
            self._set_prog(key, 80, "Scanning processes...")
            self._log(key, "scan", "PROC", "Running processes...")
            try:
                r = subprocess.run(["tasklist", "/fo", "csv", "/nh"],
                                   capture_output=True, text=True, timeout=12)
                for line in r.stdout.splitlines():
                    parts = line.strip('"').split('","')
                    if not parts: continue
                    pname = parts[0]; scanned += 1
                    if is_whitelisted(pname): continue
                    m = exploit_match(pname)
                    if m:
                        found += 1
                        pid = parts[1] if len(parts) > 1 else "?"
                        self._log(key, "alert", "PROC", f"[{m}]  ⚙ {pname}  PID:{pid}")
            except: pass

        if not self._stopped():
            self._set_prog(key, 88, "Registry...")
            self._log(key, "scan", "REG ", "Registry scan...")
            for hive, subkey in [
                (winreg.HKEY_CURRENT_USER, "Software"),
                (winreg.HKEY_LOCAL_MACHINE, "Software"),
                (winreg.HKEY_CURRENT_USER,  r"SOFTWARE\Microsoft\Windows\CurrentVersion\Run"),
                (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Run"),
            ]:
                if self._stopped(): break
                try:
                    with winreg.OpenKey(hive, subkey) as k:
                        i = 0
                        while True:
                            try:
                                name = winreg.EnumKey(k, i); scanned += 1
                                m = exploit_match(name)
                                if m and not is_whitelisted(name):
                                    found += 1
                                    self._log(key, "alert", "REG ", f"[{m}]  🔑 {subkey}\\{name}")
                                i += 1
                            except OSError: break
                except: pass

        if not self._stopped():
            self._set_prog(key, 95, "Startup folders...")
            self._log(key, "scan", "STRT", "Startup folders...")
            for sp in [
                os.path.join(os.environ.get("APPDATA", ""),
                             r"Microsoft\Windows\Start Menu\Programs\Startup"),
                r"C:\ProgramData\Microsoft\Windows\Start Menu\Programs\StartUp",
            ]:
                if not os.path.exists(sp): continue
                for f in os.listdir(sp):
                    scanned += 1; m = exploit_match(f)
                    if m:
                        found += 1
                        self._log(key, "alert", "STRT", f"[{m}]  🚀 {os.path.join(sp, f)}")

        self._log(key, "dim", "────", "─" * 60)
        if found == 0:
            self._log(key, "clean", " OK ", f"CLEAN — no exploits detected. Scanned {scanned} items.")
        else:
            self._log(key, "neon", "BUST", f"⚠  BUSTED!  {found} exploit(s) found!  Scanned {scanned} items.")
        self._set_result(key, found, scanned)

    def _scan_processes(self, key):
        found = 0; scanned = 0
        self._log(key, "info", "INIT", "Scanning all running processes...")
        try:
            r = subprocess.run(["tasklist", "/fo", "csv", "/nh"],
                               capture_output=True, text=True, timeout=15)
            lines = r.stdout.splitlines()
            for i, line in enumerate(lines):
                if self._stopped(): break
                self._set_prog(key, (i+1)/max(len(lines), 1)*100)
                parts = line.strip('"').split('","')
                if not parts: continue
                pname = parts[0]; scanned += 1
                if is_whitelisted(pname): continue
                m = exploit_match(pname)
                if m:
                    found += 1
                    pid = parts[1] if len(parts) > 1 else "?"
                    mem = parts[4] if len(parts) > 4 else "?"
                    self._log(key, "alert", "PROC",
                              f"[{m}]  {pname}  PID:{pid}  MEM:{mem}")
        except Exception as e:
            self._log(key, "alert", "ERR ", str(e))
        if found == 0:
            self._log(key, "clean", " OK ", f"Clean — no suspicious processes. Checked {scanned}.")
        else:
            self._log(key, "neon", "BUST", f"⚠ {found} suspicious process(es)!")
        self._set_result(key, found, scanned)

    def _scan_usb(self, key):
        found = 0; scanned = 0
        self._log(key, "info", "INIT", "Detecting USB/removable drives...")
        usb_drives = []
        try:
            r = subprocess.run(
                ["wmic", "logicaldisk", "where", "drivetype=2",
                 "get", "deviceid,volumename"],
                capture_output=True, text=True, timeout=10)
            for line in r.stdout.splitlines()[1:]:
                line = line.strip()
                if line and len(line) >= 2:
                    usb_drives.append(line[:2] + "\\")
        except: pass

        if not usb_drives:
            self._log(key, "scan", "USB ", "No USB drives detected.")
            self._set_result(key, 0, 0); return

        for drive in usb_drives:
            self._log(key, "scan", "USB ", f"Scanning: {drive}")
            try:
                for root, dirs, files in os.walk(drive):
                    if self._stopped(): break
                    for name in dirs + files:
                        scanned += 1
                        if is_whitelisted(name): continue
                        m = exploit_match(name)
                        if m:
                            found += 1
                            self._log(key, "alert", "USB ", f"[{m}]  {os.path.join(root, name)}")
            except: pass

        if found == 0:
            self._log(key, "clean", " OK ", f"USB clean. Scanned {scanned} items.")
        else:
            self._log(key, "neon", "BUST", f"⚠ {found} exploit(s) on USB!")
        self._set_result(key, found, scanned)

    def _scan_logs(self, key):
        found = 0; scanned = 0
        log_path = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Roblox", "logs")
        if not os.path.exists(log_path):
            self._log(key, "alert", "ERR ", f"Roblox logs not found: {log_path}")
            self._set_result(key, 0, 0); return

        patterns = [
            "loadstring(", "require(game", "hookfunction", "hookmetamethod",
            "getrawmetatable", "setreadonly", "syn.request", "http.request",
            "readfile(", "writefile(", "appendfile(", "getscripts(", "getrenv(",
            "getsenv(", "getgc(", "getinstances(", "fireclickdetector",
            "firetouchinterest", "fireproximityprompt", "executor", "inject",
            "synapse", "krnl", "solara", "fluxus", "xeno", "readprocessmemory",
            "writeprocessmemory", "hyperion_bypass", "byfron_patch",
            "getconnections(", "filtergamepassservice", "game:httpget",
            "game.httpget", "mousemoverel", "mouse1click", "keypress(",
        ]

        log_files = sorted(
            [os.path.join(log_path, f) for f in os.listdir(log_path) if f.endswith(".log")],
            key=os.path.getmtime, reverse=True
        )[:30]

        self._log(key, "info", "INIT", f"Found {len(log_files)} log files — scanning latest 30...")

        for i, lf in enumerate(log_files):
            if self._stopped(): break
            self._set_prog(key, (i+1)/max(len(log_files), 1)*100, os.path.basename(lf))
            scanned += 1
            try:
                with open(lf, encoding="utf-8", errors="ignore") as fh:
                    content = fh.read().lower()
                hits = [p for p in patterns if p in content]
                if hits:
                    found += 1; sz = os.path.getsize(lf)
                    self._log(key, "alert", "LOG ",
                              f"Patterns {hits[:4]} in {os.path.basename(lf)} ({sz//1024}KB)")
            except: pass

        if found == 0:
            self._log(key, "clean", " OK ", f"Clean — no suspicious log entries. {scanned} files.")
        else:
            self._log(key, "neon", "BUST", f"⚠ {found} suspicious log file(s)!")
        self._set_result(key, found, scanned)

    def _scan_kernel(self, key):
        found = 0; scanned = 0
        self._log(key, "info", "INIT", "Scanning kernel drivers and services...")

        # Services registry
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                                r"SYSTEM\CurrentControlSet\Services") as k:
                i = 0
                while True:
                    if self._stopped(): break
                    try:
                        name = winreg.EnumKey(k, i); scanned += 1
                        m = exploit_match(name)
                        if m and not is_whitelisted(name):
                            found += 1
                            self._log(key, "alert", "SVC ", f"[{m}]  Service: {name}")
                        # Check type=1 (kernel driver)
                        try:
                            with winreg.OpenKey(k, name) as sk:
                                t, _ = winreg.QueryValueEx(sk, "Type")
                                if t == 1 and m and not is_whitelisted(name):
                                    self._log(key, "alert", "KRN ", f"[{m}]  Kernel driver: {name}")
                        except: pass
                        i += 1
                    except OSError: break
        except: pass

        # .sys files in user dirs
        self._log(key, "scan", "SYS ", "Scanning .sys files in user directories...")
        scan_dirs = [
            os.environ.get("LOCALAPPDATA", ""),
            os.environ.get("APPDATA", ""),
            os.environ.get("TEMP", ""),
            os.path.join(os.environ.get("USERPROFILE", ""), "Downloads"),
            os.path.join(os.environ.get("USERPROFILE", ""), "Desktop"),
        ]
        for base in scan_dirs:
            if not base or not os.path.exists(base): continue
            if self._stopped(): break
            for root, _, files in os.walk(base):
                for f in files:
                    if not f.endswith(".sys"): continue
                    scanned += 1
                    if is_whitelisted(f): continue
                    m = exploit_match(f)
                    if m:
                        found += 1
                        self._log(key, "alert", "SYS ", f"[{m}]  {os.path.join(root, f)}")

        if found == 0:
            self._log(key, "clean", " OK ", f"Clean — no suspicious drivers. Scanned {scanned}.")
        else:
            self._log(key, "neon", "BUST", f"⚠ {found} suspicious driver(s)!")
        self._set_result(key, found, scanned)

    def _scan_dll(self, key):
        found = 0; scanned = 0
        self._log(key, "info", "INIT", "DLL Scanner — checking user directories...")

        # Roblox process
        rbx_pid = None
        try:
            r = subprocess.run(
                ["tasklist", "/fi", "imagename eq RobloxPlayerBeta.exe", "/fo", "csv", "/nh"],
                capture_output=True, text=True, timeout=10)
            for line in r.stdout.splitlines():
                parts = line.strip('"').split('","')
                if parts and "roblox" in parts[0].lower():
                    rbx_pid = parts[1] if len(parts) > 1 else None; break
        except: pass

        if rbx_pid:
            self._log(key, "scan", "INFO", f"Roblox running — PID: {rbx_pid}")
            try:
                r = subprocess.run(
                    ["tasklist", "/fi", f"pid eq {rbx_pid}", "/m", "/fo", "csv"],
                    capture_output=True, text=True, timeout=15)
                for line in r.stdout.splitlines():
                    parts = line.strip('"').split('","')
                    if len(parts) < 2: continue
                    dll = parts[1]; scanned += 1
                    if is_whitelisted(dll): continue
                    m = exploit_match(dll)
                    if m:
                        found += 1
                        self._log(key, "alert", "MOD ", f"[{m}]  Loaded: {dll}")
            except: pass
        else:
            self._log(key, "scan", "INFO", "Roblox not running — scanning DLLs on disk")

        scan_dirs = [
            os.environ.get("LOCALAPPDATA", ""),
            os.environ.get("APPDATA", ""),
            os.environ.get("TEMP", ""),
            os.path.join(os.environ.get("USERPROFILE", ""), "Downloads"),
            os.path.join(os.environ.get("USERPROFILE", ""), "Desktop"),
            os.path.join(os.environ.get("USERPROFILE", ""), "Documents"),
        ]
        for base in scan_dirs:
            if not base or not os.path.exists(base): continue
            if self._stopped(): break
            for root, dirs, files in os.walk(base):
                if self._stopped(): break
                for f in files:
                    if not f.lower().endswith(".dll"): continue
                    scanned += 1
                    if is_whitelisted(f): continue
                    m = exploit_match(f)
                    if m:
                        found += 1
                        self._log(key, "alert", "DLL ", f"[{m}]  {os.path.join(root, f)}")

        if found == 0:
            self._log(key, "clean", " OK ", f"Clean — no suspicious DLLs. Scanned {scanned}.")
        else:
            self._log(key, "neon", "BUST", f"⚠ {found} suspicious DLL(s)!")
        self._set_result(key, found, scanned)

    def _scan_keys(self, key):
        found = 0; scanned = 0
        self._log(key, "info", "INIT", "Scanning for key/license files and traces...")

        key_files = {
            "key.txt", "getkey.txt", "hwid.txt", "license.txt",
            "keyauth.txt", "keyauth.json", "serial.txt", "token.txt",
        }
        exploit_dirs_kw = [
            "solara","krnl","fluxus","xeno","evon","trigon","synapse",
            "jjsploit","delta","hydrogen","fishtrap","blockstrap","roexec",
            "seliware","cocoz","codex","celery","proxo","arceusx","infiniteyield",
        ]
        scan_dirs = [
            os.environ.get("LOCALAPPDATA", ""),
            os.environ.get("APPDATA", ""),
            os.environ.get("TEMP", ""),
            os.path.join(os.environ.get("USERPROFILE", ""), "Downloads"),
            os.path.join(os.environ.get("USERPROFILE", ""), "Desktop"),
            os.path.join(os.environ.get("USERPROFILE", ""), "Documents"),
        ]
        for base in scan_dirs:
            if not base or not os.path.exists(base): continue
            if self._stopped(): break
            for root, dirs, files in os.walk(base):
                if self._stopped(): break
                rl = root.lower()
                in_exploit = any(ex in rl for ex in exploit_dirs_kw)
                for f in files:
                    scanned += 1; fl = f.lower()
                    if in_exploit and not is_whitelisted(f):
                        m = exploit_match(os.path.basename(root))
                        if m and fl.endswith(('.txt','.json','.cfg','.ini','.key','.lic')):
                            found += 1
                            self._log(key, "alert", "KEY ",
                                      f"Config in [{m}] folder: {os.path.join(root, f)}")
                            continue
                    if fl in key_files and not is_whitelisted(f):
                        found += 1
                        self._log(key, "alert", "KEY ", f"Key file: {os.path.join(root, f)}")

        # MuiCache
        self._log(key, "scan", "MUI ", "MuiCache (executed apps history)...")
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                r"SOFTWARE\Classes\Local Settings\Software\Microsoft\Windows\Shell\MuiCache") as k:
                i = 0
                while True:
                    if self._stopped(): break
                    try:
                        name, data, _ = winreg.EnumValue(k, i); scanned += 1
                        m = exploit_match(os.path.basename(name))
                        if m and not is_whitelisted(name):
                            found += 1
                            self._log(key, "alert", "MUI ", f"[{m}] Executed: {name}")
                        i += 1
                    except OSError: break
        except: pass

        # UserAssist (ROT13 decoded)
        self._log(key, "scan", "UA  ", "UserAssist (recently launched)...")
        try:
            ua = r"SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\UserAssist"
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, ua) as k:
                i = 0
                while True:
                    try:
                        guid = winreg.EnumKey(k, i); i += 1
                        try:
                            with winreg.OpenKey(k, guid + r"\Count") as ck:
                                j = 0
                                while True:
                                    if self._stopped(): break
                                    try:
                                        name, _, __ = winreg.EnumValue(ck, j); j += 1
                                        scanned += 1
                                        decoded = "".join(
                                            chr(ord(c)+13) if 'a'<=c<='m' or 'A'<=c<='M'
                                            else chr(ord(c)-13) if 'n'<=c<='z' or 'N'<=c<='Z'
                                            else c for c in name)
                                        m = exploit_match(os.path.basename(decoded))
                                        if m and not is_whitelisted(decoded):
                                            found += 1
                                            self._log(key, "alert", "UA  ",
                                                      f"[{m}] UserAssist: {decoded}")
                                    except OSError: break
                        except: pass
                    except OSError: break
        except: pass

        if found == 0:
            self._log(key, "clean", " OK ", f"Clean — no key/license traces. Scanned {scanned}.")
        else:
            self._log(key, "neon", "BUST", f"⚠ {found} key/license item(s)!")
        self._set_result(key, found, scanned)

    def _scan_artifact(self, key):
        found = 0; scanned = 0
        self._log(key, "heading", "INIT", "Artifact Scanner — 6-phase deep scan")

        artifact_names = {
            "autoexec.lua","auto_exec.lua","executor.cfg","executor.ini",
            "inject.log","injector.log","hook.log","cheat.cfg",
            "hyperion_bypass.log","byfron_log.txt","getkey.txt","hwid.txt",
            "workspace.lua","exploit_log.txt","cheat_log.txt",
        }
        scan_dirs = [
            os.environ.get("LOCALAPPDATA", ""),
            os.environ.get("APPDATA", ""),
            os.environ.get("TEMP", ""),
            os.path.join(os.environ.get("USERPROFILE", ""), "Desktop"),
            os.path.join(os.environ.get("USERPROFILE", ""), "Downloads"),
            os.path.join(os.environ.get("USERPROFILE", ""), "Documents"),
            r"C:\Users\Public", r"C:\ProgramData",
        ]

        # Phase 1
        self._log(key, "scan", "PH1 ", "Phase 1 — Known cheat folders")
        for base in scan_dirs:
            if not base or not os.path.exists(base): continue
            if self._stopped(): break
            try:
                for d in os.listdir(base):
                    scanned += 1
                    if is_whitelisted(d): continue
                    m = exploit_match(d)
                    if m:
                        found += 1
                        self._log(key, "alert", "FLDR", f"[{m}]: {os.path.join(base, d)}")
            except: pass
        self._set_prog(key, 16, "Phase 1...")

        # Phase 2
        self._log(key, "scan", "PH2 ", "Phase 2 — Artifact filenames")
        for base in scan_dirs:
            if not base or not os.path.exists(base): continue
            if self._stopped(): break
            for af in artifact_names:
                for match in glob.glob(os.path.join(base, "**", af), recursive=True):
                    scanned += 1; found += 1
                    self._log(key, "alert", "FILE", f"Artifact: {match}")
        self._set_prog(key, 32, "Phase 2...")

        # Phase 3
        self._log(key, "scan", "PH3 ", "Phase 3 — Prefetch traces")
        pfetch = r"C:\Windows\Prefetch"
        if os.path.exists(pfetch):
            try:
                for f in os.listdir(pfetch):
                    if not f.endswith(".pf"): continue
                    scanned += 1; m = exploit_match(f)
                    if m:
                        found += 1
                        self._log(key, "alert", "PF  ", f"[{m}] Was launched: {f}")
            except PermissionError:
                self._log(key, "scan", "PF  ", "Need Admin for Prefetch")
        self._set_prog(key, 48, "Phase 3...")

        # Phase 4
        self._log(key, "scan", "PH4 ", "Phase 4 — Registry residue & Uninstall")
        for hive, subkey in [
            (winreg.HKEY_CURRENT_USER, "Software"),
            (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"),
        ]:
            if self._stopped(): break
            try:
                with winreg.OpenKey(hive, subkey) as k:
                    i = 0
                    while True:
                        if self._stopped(): break
                        try:
                            name = winreg.EnumKey(k, i); scanned += 1
                            m = exploit_match(name)
                            if m and not is_whitelisted(name):
                                found += 1
                                self._log(key, "alert", "REG ", f"[{m}] Residue: {subkey}\\{name}")
                            i += 1
                        except OSError: break
            except: pass
        self._set_prog(key, 64, "Phase 4...")

        # Phase 5
        self._log(key, "scan", "PH5 ", "Phase 5 — Recent files & LNK shortcuts")
        recent = os.path.join(os.environ.get("APPDATA", ""),
                              r"Microsoft\Windows\Recent")
        if os.path.exists(recent):
            try:
                for f in os.listdir(recent):
                    scanned += 1; m = exploit_match(f)
                    if m and not is_whitelisted(f):
                        found += 1
                        self._log(key, "alert", "REC ", f"[{m}] Recent: {f}")
            except: pass
        self._set_prog(key, 80, "Phase 5...")

        # Phase 6
        self._log(key, "scan", "PH6 ", "Phase 6 — MuiCache & UserAssist")
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                r"SOFTWARE\Classes\Local Settings\Software\Microsoft\Windows\Shell\MuiCache") as k:
                i = 0
                while True:
                    if self._stopped(): break
                    try:
                        name, data, _ = winreg.EnumValue(k, i); scanned += 1
                        m = exploit_match(os.path.basename(name))
                        if m and not is_whitelisted(name):
                            found += 1
                            self._log(key, "alert", "MUI ", f"[{m}] Executed: {name}")
                        i += 1
                    except OSError: break
        except: pass
        self._set_prog(key, 95, "Phase 6...")

        self._log(key, "dim", "────", "─" * 60)
        if found == 0:
            self._log(key, "clean", " OK ", f"Clean — no artifacts found. Scanned {scanned}.")
        else:
            self._log(key, "neon", "BUST", f"⚠ {found} artifact(s) found!")
        self._set_result(key, found, scanned)

    # ══════════════════════════════════════════════════════════
    #  TIMELINE TOOLS
    # ══════════════════════════════════════════════════════════
    def _run_tl_tool(self, tool_key):
        self._show_page("artifact")
        self._clear("artifact")
        page = self._pages["artifact"]
        page._sbtn.configure(state="disabled")
        fn_map = {
            "tl_everything":   self._tl_everything,
            "tl_lastactivity": self._tl_lastactivity,
            "tl_registry":     self._tl_registry,
            "tl_network":      self._tl_network,
            "tl_browser":      self._tl_browser,
            "tl_shadowlog":    self._tl_shadowlog,
            "tl_volume":       self._tl_volume,
        }
        fn = fn_map.get(tool_key, lambda k: None)
        threading.Thread(target=self._tl_runner,
                         args=("artifact", fn), daemon=True).start()

    def _tl_runner(self, key, fn):
        self._scanning = True; self._stop_flag = False
        self._set_status("⏳ SCANNING...", YELLOW)
        try: fn(key)
        except Exception as ex: self._log(key, "alert", "ERR ", str(ex))
        finally:
            self._scanning = False
            self._set_status("● READY", GREEN2)
            p = self._pages.get(key)
            if p: p._sbtn.configure(state="normal")

    def _tl_everything(self, key):
        self._log(key, "info", "INIT", "EVERYTHING — full drive scan...")
        found = 0; scanned = 0
        for drive in "CDEFGHIJKLMNOPQRSTUVWXYZ":
            base = drive + ":\\"
            if not os.path.exists(base): continue
            if self._stopped(): break
            self._log(key, "scan", "DRIV", f"Drive {base}...")
            try:
                for root, dirs, files in os.walk(base):
                    if self._stopped(): break
                    if any(s in root.lower() for s in SKIP_ROOTS):
                        dirs[:] = []; continue
                    for name in dirs + files:
                        scanned += 1
                        if is_whitelisted(name): continue
                        m = exploit_match(name)
                        if m:
                            found += 1
                            self._log(key, "alert", "FIND", f"[{m}]  {os.path.join(root, name)}")
            except: pass
        if found == 0: self._log(key, "clean", " OK ", f"Nothing found. Scanned {scanned}.")
        else: self._log(key, "neon", "BUST", f"⚠ {found} item(s) found!")
        self._set_result(key, found, scanned)

    def _tl_lastactivity(self, key):
        self._log(key, "info", "INIT", "LASTACTIVITYVIEW...")
        found = 0; scanned = 0
        pfetch = r"C:\Windows\Prefetch"
        if os.path.exists(pfetch):
            try:
                for f in os.listdir(pfetch):
                    if not f.endswith(".pf"): continue
                    scanned += 1; m = exploit_match(f)
                    if m:
                        found += 1
                        mt = datetime.fromtimestamp(
                            os.path.getmtime(os.path.join(pfetch, f))
                        ).strftime("%d.%m.%Y %H:%M")
                        self._log(key, "alert", "PF  ", f"[{m}] {mt}  {f}")
            except: self._log(key, "scan", "PF  ", "Access denied — run as Admin")
        recent = os.path.join(os.environ.get("APPDATA", ""),
                              r"Microsoft\Windows\Recent")
        if os.path.exists(recent):
            for f in os.listdir(recent):
                if not f.endswith(".lnk"): continue
                scanned += 1; m = exploit_match(f)
                if m:
                    found += 1
                    self._log(key, "alert", "LNK ", f"[{m}] Shortcut: {f}")
        if found == 0: self._log(key, "clean", " OK ", f"Nothing found. Checked {scanned}.")
        else: self._log(key, "neon", "BUST", f"⚠ {found} trace(s)!")
        self._set_result(key, found, scanned)

    def _tl_registry(self, key):
        self._log(key, "info", "INIT", "REGSCANNER...")
        found = 0; scanned = 0
        for hive, subkey in [
            (winreg.HKEY_CURRENT_USER,  "Software"),
            (winreg.HKEY_LOCAL_MACHINE, "Software"),
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node"),
            (winreg.HKEY_CURRENT_USER,  r"SOFTWARE\Microsoft\Windows\CurrentVersion\Run"),
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Run"),
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
            (winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Services"),
        ]:
            if self._stopped(): break
            self._log(key, "scan", "REG ", f"→ {subkey}")
            try:
                with winreg.OpenKey(hive, subkey) as k:
                    i = 0
                    while True:
                        if self._stopped(): break
                        try:
                            name = winreg.EnumKey(k, i); scanned += 1
                            m = exploit_match(name)
                            if m and not is_whitelisted(name):
                                found += 1
                                self._log(key, "alert", "REG ", f"[{m}]  {subkey}\\{name}")
                            i += 1
                        except OSError: break
            except: pass
        if found == 0: self._log(key, "clean", " OK ", f"Registry clean. Checked {scanned}.")
        else: self._log(key, "neon", "BUST", f"⚠ {found} registry trace(s)!")
        self._set_result(key, found, scanned)

    def _tl_network(self, key):
        self._log(key, "info", "INIT", "NETWORKTRACER...")
        found = 0
        cheat_domains = [
            "solara","wearedevs","krnl.ca","krnl.io","fluxteam",
            "evon.to","trigon.to","jjsploit","arceusx","seliware",
            "fishtrap","blockstrap","roexec","getkey","keyauth",
            "scriptblox","pasteblox","v3rmillion","linkvertise","lootlabs",
        ]
        hosts = r"C:\Windows\System32\drivers\etc\hosts"
        if os.path.exists(hosts):
            try:
                with open(hosts, encoding="utf-8", errors="ignore") as fh:
                    for line in fh:
                        if line.strip().startswith("#"): continue
                        ll = line.lower()
                        for cd in cheat_domains:
                            if cd in ll:
                                found += 1
                                self._log(key, "alert", "HOST", f"Cheat domain: {line.strip()}")
                                break
            except: pass
        try:
            r = subprocess.run(["ipconfig", "/displaydns"],
                               capture_output=True, text=True, timeout=15)
            for line in r.stdout.splitlines():
                ll = line.lower()
                if "record name" in ll:
                    for cd in cheat_domains:
                        if cd in ll:
                            found += 1
                            self._log(key, "alert", "DNS ", f"DNS cache: {line.strip()}")
                            break
        except: pass
        if found == 0: self._log(key, "clean", " OK ", "No cheat network traces.")
        else: self._log(key, "neon", "BUST", f"⚠ {found} network trace(s)!")
        self._set_result(key, found, 0)

    def _tl_browser(self, key):
        self._log(key, "info", "INIT", "BROWSERSPY...")
        found = 0; scanned = 0
        dl = os.path.join(os.environ.get("USERPROFILE", ""), "Downloads")
        if os.path.exists(dl):
            for f in os.listdir(dl):
                scanned += 1
                if is_whitelisted(f): continue
                m = exploit_match(f)
                if m:
                    found += 1
                    self._log(key, "alert", "DL  ", f"[{m}] Download: {os.path.join(dl, f)}")
        cheat_urls = [
            "solara","wearedevs","krnl","fluxus","getkey","keyauth",
            "scriptblox","pasteblox","v3rmillion","linkvertise",
        ]
        profiles = [
            os.path.join(os.environ.get("LOCALAPPDATA",""), r"Google\Chrome\User Data"),
            os.path.join(os.environ.get("LOCALAPPDATA",""), r"Microsoft\Edge\User Data"),
            os.path.join(os.environ.get("LOCALAPPDATA",""), r"BraveSoftware\Brave-Browser\User Data"),
            os.path.join(os.environ.get("APPDATA",""), r"Mozilla\Firefox\Profiles"),
        ]
        for profile in profiles:
            if not os.path.exists(profile): continue
            for root, _, files in os.walk(profile):
                if self._stopped(): break
                for f in files:
                    if f not in ("History","Visited Links","places.sqlite"): continue
                    fp = os.path.join(root, f); scanned += 1
                    try:
                        with open(fp, "rb") as fh:
                            content = fh.read(800000).decode("utf-8","ignore").lower()
                        for cu in cheat_urls:
                            if cu in content:
                                found += 1
                                self._log(key, "alert", "BROW", f"[{cu}] in: {fp}")
                                break
                    except: pass
        if found == 0: self._log(key, "clean", " OK ", f"No browser traces. Scanned {scanned}.")
        else: self._log(key, "neon", "BUST", f"⚠ {found} browser trace(s)!")
        self._set_result(key, found, scanned)

    def _tl_shadowlog(self, key):
        self._log(key, "info", "INIT", "SHADOWLOG...")
        found = 0; scanned = 0
        for wp in [
            os.path.join(os.environ.get("LOCALAPPDATA",""),
                         r"Microsoft\Windows\WER\ReportArchive"),
            os.path.join(os.environ.get("LOCALAPPDATA",""),
                         r"Microsoft\Windows\WER\ReportQueue"),
        ]:
            if not os.path.exists(wp): continue
            for root, _, files in os.walk(wp):
                for f in files:
                    scanned += 1; m = exploit_match(f)
                    if m:
                        found += 1
                        self._log(key, "alert", "WER ", f"[{m}] Crash: {f}")
        for dp in [os.environ.get("LOCALAPPDATA",""), os.environ.get("APPDATA","")]:
            if not dp or not os.path.exists(dp): continue
            for root, _, files in os.walk(dp):
                for f in files:
                    if not f.endswith(".dmp"): continue
                    scanned += 1; m = exploit_match(f)
                    if m:
                        found += 1
                        self._log(key, "alert", "DMP ", f"[{m}] Dump: {os.path.join(root,f)}")
        if found == 0: self._log(key, "clean", " OK ", f"No crash traces. Scanned {scanned}.")
        else: self._log(key, "neon", "BUST", f"⚠ {found} trace(s)!")
        self._set_result(key, found, scanned)

    def _tl_volume(self, key):
        self._log(key, "info", "INIT", "VOLUMESNAPSHOT...")
        found = 0; scanned = 0
        for drive in "CD":
            rb = drive + ":\\$Recycle.Bin"
            if not os.path.exists(rb): continue
            try:
                for root, _, files in os.walk(rb):
                    for f in files:
                        scanned += 1; m = exploit_match(f)
                        if m:
                            found += 1
                            self._log(key, "alert", "RB  ", f"[{m}] Deleted: {os.path.join(root,f)}")
            except: pass
        temp = os.environ.get("TEMP","")
        if os.path.exists(temp):
            for f in os.listdir(temp):
                scanned += 1
                if is_whitelisted(f): continue
                m = exploit_match(f)
                if m:
                    found += 1
                    self._log(key, "alert", "TMP ", f"[{m}] Temp: {f}")
        if found == 0: self._log(key, "clean", " OK ", f"Nothing found. Scanned {scanned}.")
        else: self._log(key, "neon", "BUST", f"⚠ {found} item(s)!")
        self._set_result(key, found, scanned)

    # ══════════════════════════════════════════════════════════
    #  SYSTEM INFO
    # ══════════════════════════════════════════════════════════
    def _load_sysinfo(self, log):
        log.configure(state="normal"); log.delete("1.0","end")

        def row(label, value):
            log.insert("end", f"  {label:<22}", "key")
            log.insert("end", f"  {value}\n", "val")

        def section(title):
            log.insert("end", f"\n  {title}\n", "head")
            log.insert("end", "  " + "─"*55 + "\n\n", "sep")

        section("SYSTEM INFORMATION")
        try:
            row("USER", os.environ.get("USERNAME","?") + "  @  " +
                os.environ.get("COMPUTERNAME","?"))
            try:
                r = subprocess.run(["wmic","os","get","Caption,Version,BuildNumber","/value"],
                                   capture_output=True, text=True, timeout=8)
                for line in r.stdout.splitlines():
                    if "Caption=" in line: row("OS", line.split("=",1)[1].strip())
                    if "Version=" in line: row("OS VERSION", line.split("=",1)[1].strip())
            except: row("OS", sys.platform)

            try:
                r = subprocess.run(["wmic","cpu","get","Name,NumberOfCores,MaxClockSpeed","/value"],
                                   capture_output=True, text=True, timeout=8)
                for line in r.stdout.splitlines():
                    if "Name=" in line: row("CPU", line.split("=",1)[1].strip())
                    if "NumberOfCores=" in line: row("CPU CORES", line.split("=",1)[1].strip())
                    if "MaxClockSpeed=" in line:
                        v = line.split("=",1)[1].strip()
                        if v: row("CPU SPEED", f"{int(v)/1000:.2f} GHz")
            except: pass

            try:
                r = subprocess.run(["wmic","os","get","TotalVisibleMemorySize,FreePhysicalMemory","/value"],
                                   capture_output=True, text=True, timeout=8)
                total = free = None
                for line in r.stdout.splitlines():
                    if "TotalVisibleMemorySize=" in line:
                        v = line.split("=",1)[1].strip()
                        if v: total = round(int(v)/1024/1024, 1)
                    if "FreePhysicalMemory=" in line:
                        v = line.split("=",1)[1].strip()
                        if v: free = round(int(v)/1024/1024, 1)
                if total:
                    used = round(total - free, 1) if free else "?"
                    row("RAM", f"{total} GB total  ·  {free} GB free  ·  {used} GB used")
            except: pass

            try:
                r = subprocess.run(["wmic","path","win32_VideoController","get","Name","/value"],
                                   capture_output=True, text=True, timeout=8)
                for line in r.stdout.splitlines():
                    if "Name=" in line and line.split("=",1)[1].strip():
                        row("GPU", line.split("=",1)[1].strip()); break
            except: pass

            try:
                r = subprocess.run(["wmic","logicaldisk","where","drivetype=3",
                                    "get","deviceid,size,freespace","/value"],
                                   capture_output=True, text=True, timeout=8)
                did = sz = fs = None
                for line in r.stdout.splitlines():
                    if "DeviceID=" in line: did = line.split("=",1)[1].strip()
                    if "Size=" in line:
                        v = line.split("=",1)[1].strip()
                        if v: sz = round(int(v)/1e9, 1)
                    if "FreeSpace=" in line:
                        v = line.split("=",1)[1].strip()
                        if v:
                            fs = round(int(v)/1e9, 1)
                            if did and sz:
                                row(f"DISK {did}", f"{sz} GB total  ·  {fs} GB free")
            except: pass

            try:
                r = subprocess.run(["ipconfig"], capture_output=True, text=True, timeout=8)
                for line in r.stdout.splitlines():
                    if "IPv4" in line and "127." not in line:
                        ip = line.split(":",1)[1].strip() if ":" in line else line.strip()
                        if ip: row("LOCAL IP", ip); break
            except: pass

            try:
                r = subprocess.run(["wmic","os","get","LastBootUpTime","/value"],
                                   capture_output=True, text=True, timeout=8)
                for line in r.stdout.splitlines():
                    if "LastBootUpTime=" in line:
                        bt = line.split("=",1)[1].strip()
                        if bt:
                            boot = datetime.strptime(bt[:14], "%Y%m%d%H%M%S")
                            up = datetime.now() - boot
                            h = int(up.total_seconds()//3600)
                            m = int((up.total_seconds()%3600)//60)
                            row("UPTIME", f"{h}h {m}m  ·  booted {boot.strftime('%d.%m.%Y %H:%M')}")
            except: pass

            row("PYTHON", sys.version.split()[0])
            row("PYGAME", pygame.version.ver if PYGAME_OK else "not installed")
            row("PIL", "installed" if PIL_OK else "not installed")
            row("MUSIC", self._music_path if self._music_path else "not found")

        except Exception as ex:
            log.insert("end", f"\n  Error: {ex}\n", "key")

        log.insert("end", "\n  " + "─"*55 + "\n", "sep")
        log.configure(state="disabled")


# ══════════════════════════════════════════════════════════════
#  ENTRY POINT
# ══════════════════════════════════════════════════════════════
if __name__ == "__main__":
    if not load_saved_key():
        ks = KeyScreen()
        ks.mainloop()
        if not ks.authorized:
            sys.exit(0)

    app = AnafemaApp()
    app.mainloop()
