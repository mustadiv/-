# main.py - MUSTADIV LOCKER - FINAL IMPROVED VERSION - v2.0
# All Features in One File - English Only
# 1. Splash 5s with Developer Rights
# 2. Phone + USB / SD Card Selector
# 3. Auto Scan - No Search
# 4. Hidden Videos + Statuses
# 5. Full Screen Video Player + Image Preview
# 6. Loading Bar 0-100% + Success Message
# 7. Deep Search for Locked Files
# 8. Big Rounded Buttons - Modern UI
# 9. Unlimited Access - All Files

import os
import hmac
import hashlib
import threading
import time
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.uix.image import Image as KivyImage
from kivy.uix.popup import Popup
from kivy.uix.videoplayer import VideoPlayer
from kivy.uix.progressbar import ProgressBar
from kivy.uix.screenmanager import ScreenManager, Screen, FadeTransition
from kivy.graphics import Color, RoundedRectangle
from kivy.core.window import Window
from kivy.clock import Clock

Window.clearcolor = (0.04, 0.04, 0.06, 1)

# ================= ENCRYPTION - USBENC1 =================
def derive_subkeys(password, salt):
    master = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 100000, dklen=64)
    return master[:32], master[32:]

def keystream(enc_key, nonce, length):
    out = bytearray()
    c = 0
    while len(out) < length:
        out.extend(hmac.new(enc_key, nonce + c.to_bytes(8, "big"), hashlib.sha256).digest())
        c += 1
    return bytes(out[:length])

def xor_bytes(a, b):
    return bytes(x ^ y for x, y in zip(a, b))

def encrypt_file_real(path, password):
    salt, nonce = os.urandom(16), os.urandom(16)
    ek, mk = derive_subkeys(password, salt)
    with open(path, "rb") as f: data = f.read()
    ct = xor_bytes(data, keystream(ek, nonce, len(data)))
    header = b"USBENC1\x00" + salt + nonce
    tag = hmac.new(mk, header + ct, hashlib.sha256).digest()
    with open(path + ".enc", "wb") as f: f.write(header + ct + tag)
    os.remove(path)

def decrypt_file_real(path, password):
    with open(path, "rb") as f: blob = f.read()
    if len(blob) < 72 or blob[:8] != b"USBENC1\x00":
        raise ValueError("Not encrypted by Mustadiv")
    salt, nonce, ct, tag = blob[8:24], blob[24:40], blob[40:-32], blob[-32:]
    ek, mk = derive_subkeys(password, salt)
    if not hmac.compare_digest(tag, hmac.new(mk, blob[:40] + ct, hashlib.sha256).digest()):
        raise ValueError("Wrong password")
    pt = xor_bytes(ct, keystream(ek, nonce, len(ct)))
    out = path[:-4] if path.endswith(".enc") else path + ".dec"
    with open(out, "wb") as f: f.write(pt)
    os.remove(path)

def is_locked_file(path):
    try:
        with open(path, "rb") as f:
            return f.read(8) == b"USBENC1\x00"
    except:
        return False

# ================= STORAGES - PHONE + USB + SD =================
def get_all_storages():
    storages = []
    storages.append({"name": "PHONE", "path": "/storage/emulated/0", "icon": "PHONE"})
    try:
        if os.path.exists("/storage"):
            for item in os.listdir("/storage"):
                full = os.path.join("/storage", item)
                if item in ("emulated", "self"):
                    continue
                if os.path.isdir(full):
                    storages.append({"name": f"USB / SD: {item}", "path": full, "icon": "USB"})
    except:
        pass
    try:
        if os.path.exists("/mnt/media_rw"):
            for item in os.listdir("/mnt/media_rw"):
                full = os.path.join("/mnt/media_rw", item)
                if os.path.isdir(full) and full not in [s["path"] for s in storages]:
                    storages.append({"name": f"USB: {item}", "path": full, "icon": "USB"})
    except:
        pass
    return storages

def scan_storage(base_path):
    folders = [
        base_path,
        os.path.join(base_path, "Download"),
        os.path.join(base_path, "DCIM"),
        os.path.join(base_path, "DCIM/Camera"),
        os.path.join(base_path, "Pictures"),
        os.path.join(base_path, "Movies"),
        os.path.join(base_path, "Documents"),
        os.path.join(base_path, "Music"),
        os.path.join(base_path, "WhatsApp/Media/WhatsApp Images"),
        os.path.join(base_path, "WhatsApp/Media/WhatsApp Video"),
        os.path.join(base_path, "WhatsApp/Media/.Statuses"),
        os.path.join(base_path, "Android/media/com.whatsapp/WhatsApp/Media/.Statuses"),
        os.path.join(base_path, "Android/media/com.whatsapp/WhatsApp/Media/WhatsApp Images"),
        os.path.join(base_path, "Android/media/com.whatsapp/WhatsApp/Media/WhatsApp Video"),
        os.path.join(base_path, "Telegram/Telegram Images"),
        os.path.join(base_path, "Telegram/Telegram Video"),
        os.path.join(base_path, ".hidden"),
    ]
    found = []
    seen = set()
    for folder in folders:
        if not os.path.exists(folder):
            continue
        try:
            for root, dirs, files in os.walk(folder):
                if "Android/data" in root and "media" not in root:
                    continue
                if root.count("/") > 8:
                    dirs[:] = []
                    continue
                dirs[:] = [d for d in dirs if d not in (".thumbnails", "cache", ".cache")]
                for file in files:
                    if file == ".nomedia":
                        continue
                    full = os.path.join(root, file)
                    if full in seen:
                        continue
                    seen.add(full)
                    try:
                        if os.path.getsize(full) < 1000:
                            continue
                        if file.endswith(".enc") or file.lower().endswith((".jpg", ".jpeg", ".png", ".webp", ".gif", ".mp4", ".mkv", ".mov", ".webm", ".avi", ".pdf", ".zip", ".mp3", ".docx", ".txt")):
                            found.append(full)
                        elif is_locked_file(full):
                            found.append(full)
                    except:
                        pass
                if len(found) > 300:
                    break
        except:
            pass
    return sorted(found, key=lambda x: os.path.basename(x).lower())

class BigButton(Button):
    def __init__(self, bg_color=(0.2, 0.2, 0.2, 1), **kwargs):
        super().__init__(**kwargs)
        self.background_normal = ''
        self.background_color = bg_color
        self.font_size = 20
        self.bold = True
        self.size_hint_y = None
        self.height = 70
        with self.canvas.before:
            Color(*bg_color)
            self.rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[18])
        self.bind(pos=self.update_rect, size=self.update_rect)
    def update_rect(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size

# ================= SPLASH - 5 SECONDS - DEVELOPER RIGHTS =================
class SplashScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation="vertical", padding=30, spacing=15)
        layout.add_widget(Label(text="", size_hint_y=None, height=50))
        layout.add_widget(Label(text="MUSTADIV", font_size=58, bold=True, color=(0, 0.85, 1, 1), size_hint_y=None, height=70))
        layout.add_widget(Label(text="Advanced Suite", font_size=20, color=(1, 1, 1, 0.8), size_hint_y=None, height=30))
        layout.add_widget(Label(text="--------------------------------", font_size=18, color=(0, 0.85, 1, 1), size_hint_y=None, height=20))
        layout.add_widget(Label(text="Developed by: mustadiv", font_size=23, bold=True, color=(0, 1, 0.5, 1), size_hint_y=None, height=35))
        layout.add_widget(Label(text="All Rights Reserved", font_size=16, color=(1, 1, 1, 0.7), size_hint_y=None, height=25))
        layout.add_widget(Label(text="Copyright 2026 - Mustadiv", font_size=14, color=(1, 1, 1, 0.5), size_hint_y=None, height=25))
        layout.add_widget(Label(text="Version 2.0 | PRO EDITION", font_size=14, color=(1, 1, 1, 0.5), size_hint_y=None, height=25))
        layout.add_widget(Label(text="", size_hint_y=None, height=25))
        self.count_label = Label(text="Loading... 5", font_size=16, color=(0, 0.85, 1, 1), size_hint_y=None, height=30)
        layout.add_widget(self.count_label)
        self.pb = ProgressBar(max=5, value=0, size_hint_y=None, height=15)
        layout.add_widget(self.pb)
        self.add_widget(layout)
        self.counter = 5
    def on_enter(self):
        Clock.schedule_interval(self.update_count, 1)
    def update_count(self, dt):
        self.counter -= 1
        self.pb.value = 5 - self.counter
        if self.counter > 0:
            self.count_label.text = f"Loading... {self.counter}"
        else:
            Clock.unschedule(self.update_count)
            self.manager.current = 'main'

# ================= MAIN SCREEN =================
class MainScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.selected = None
        self.video_popup = None
        self.loading_popup = None
        self.all_files = []
        self.current_storage = "/storage/emulated/0"
        self.storages = []

        main = BoxLayout(orientation="vertical", padding=14, spacing=10)
        main.add_widget(Label(text="MUSTADIV", font_size=36, bold=True, color=(0, 0.85, 1, 1), size_hint_y=None, height=42))
        main.add_widget(Label(text="Advanced Suite by: mustadiv", font_size=12, color=(0, 1, 0.5, 1), size_hint_y=None, height=16))

        # STORAGE SELECTOR
        self.storage_box = BoxLayout(orientation="vertical", size_hint_y=None, height=108, spacing=6)
        self.storage_label = Label(text="Select Storage:", font_size=14, bold=True, size_hint_y=None, height=22)
        self.storage_box.add_widget(self.storage_label)
        self.storage_buttons_box = BoxLayout(orientation="horizontal", spacing=8, size_hint_y=None, height=70)
        self.storage_box.add_widget(self.storage_buttons_box)
        main.add_widget(self.storage_box)

        # PREVIEW
        preview_box = BoxLayout(orientation="vertical", size_hint_y=None, height=165, padding=8)
        with preview_box.canvas.before:
            Color(0.12, 0.12, 0.16, 1)
            self.preview_bg = RoundedRectangle(pos=preview_box.pos, size=preview_box.size, radius=[20])
        preview_box.bind(pos=lambda *a: setattr(self.preview_bg, 'pos', preview_box.pos), size=lambda *a: setattr(self.preview_bg, 'size', preview_box.size))
        self.preview_label = Label(text="Tap any file to preview\nTap VIDEO to PLAY full screen", font_size=15, color=(1, 1, 1, 0.6))
        preview_box.add_widget(self.preview_label)
        self.preview_image = KivyImage(size_hint_y=None, height=0, opacity=0)
        preview_box.add_widget(self.preview_image)
        main.add_widget(preview_box)

        self.status = Label(text="Loading...", font_size=14, bold=True, size_hint_y=None, height=26)
        main.add_widget(self.status)

        # FILTERS
        filters = BoxLayout(orientation="horizontal", spacing=8, size_hint_y=None, height=46)
        for name, color in [("ALL", (0.2, 0.5, 1, 1)), ("IMAGES", (0.6, 0.2, 0.9, 1)), ("VIDEOS", (1, 0.5, 0, 1)), ("HIDDEN", (1, 0.2, 0.5, 1)), ("LOCKED", (1, 0.2, 0.2, 1))]:
            b = BigButton(text=name, bg_color=color)
            b.height = 46
            b.font_size = 14
            b.bind(on_press=self.filter_files)
            filters.add_widget(b)
        main.add_widget(filters)

        # FILE LIST
        self.file_layout = GridLayout(cols=1, spacing=8, size_hint_y=None, padding=4)
        self.file_layout.bind(minimum_height=self.file_layout.setter('height'))
        scroll = ScrollView()
        scroll.add_widget(self.file_layout)
        main.add_widget(scroll)

        # PASSWORD
        self.pwd = TextInput(hint_text="Enter Password", password=True, multiline=False, size_hint_y=None, height=52, font_size=18, background_color=(0.15, 0.15, 0.2, 1), foreground_color=(1, 1, 1, 1))
        main.add_widget(self.pwd)

        # ACTIONS
        btn_enc = BigButton(text="LOCK  -  ENCRYPT", bg_color=(1, 0.18, 0.18, 1))
        btn_enc.height = 68
        btn_enc.font_size = 21
        btn_enc.bind(on_press=self.start_encrypt_with_loading)
        main.add_widget(btn_enc)

        btn_dec = BigButton(text="UNLOCK  -  DECRYPT", bg_color=(0, 0.75, 0.35, 1))
        btn_dec.height = 68
        btn_dec.font_size = 21
        btn_dec.bind(on_press=self.start_decrypt_with_loading)
        main.add_widget(btn_dec)

        main.add_widget(Label(text="ENCRYPT = LOCK | DECRYPT = UNLOCK | (c) mustadiv 2026", font_size=11, color=(1, 1, 1, 0.5), size_hint_y=None, height=16))
        self.add_widget(main)

    def on_enter(self):
        self.refresh_storages()
        if not self.all_files:
            threading.Thread(target=self.load_files_background, daemon=True).start()

    def refresh_storages(self):
        self.storages = get_all_storages()
        self.storage_buttons_box.clear_widgets()
        for st in self.storages:
            color = (0.2, 0.5, 1, 1) if st["icon"] == "PHONE" else (1, 0.55, 0, 1)
            text = "PHONE STORAGE" if st["icon"] == "PHONE" else f"USB / SD\n{st['name'].split(':')[-1].strip()}"
            btn = BigButton(text=text, bg_color=color)
            btn.height = 68
            btn.font_size = 15
            btn.bind(on_press=lambda x, p=st["path"], n=st["name"]: self.switch_storage(p, n))
            self.storage_buttons_box.add_widget(btn)
        if len(self.storages) > 1:
            self.storage_label.text = f"Found {len(self.storages)} Storages - Select One:"
        else:
            self.storage_label.text = "Storage: Phone Only - Connect USB to see it here"

    def switch_storage(self, path, name):
        self.current_storage = path
        self.status.text = f"Loading {name}..."
        self.file_layout.clear_widgets()
        threading.Thread(target=self.load_files_background, daemon=True).start()

    def load_files_background(self):
        files = scan_storage(self.current_storage)
        def _update(dt):
            self.all_files = files
            self.show_files(files)
            self.status.text = f"Found {len(files)} files"
            self.refresh_storages()
        Clock.schedule_once(_update)

    # LOADING + SUCCESS
    def show_loading_popup(self, title_text):
        layout = BoxLayout(orientation="vertical", padding=25, spacing=18)
        layout.add_widget(Label(text=title_text, font_size=22, bold=True, color=(0, 0.85, 1, 1)))
        self.loading_label = Label(text="0%", font_size=28, bold=True)
        layout.add_widget(self.loading_label)
        self.progress_bar = ProgressBar(max=100, value=0, size_hint_y=None, height=28)
        layout.add_widget(self.progress_bar)
        self.loading_status = Label(text="Please wait...", font_size=15, color=(1, 1, 1, 0.7))
        layout.add_widget(self.loading_status)
        self.loading_popup = Popup(title="MUSTADIV", content=layout, size_hint=(0.85, 0.45), auto_dismiss=False)
        self.loading_popup.open()

    def update_progress(self, value, text):
        def _update(dt):
            self.progress_bar.value = value
            self.loading_label.text = f"{int(value)}%"
            self.loading_status.text = text
        Clock.schedule_once(_update)

    def show_success_popup(self, message):
        if self.loading_popup:
            self.loading_popup.dismiss()
            self.loading_popup = None
        layout = BoxLayout(orientation="vertical", padding=25, spacing=18)
        layout.add_widget(Label(text="SUCCESS", font_size=32, bold=True, color=(0, 1, 0.5, 1)))
        layout.add_widget(Label(text=message, font_size=19))
        layout.add_widget(Label(text="File is now secure", font_size=14, color=(1, 1, 1, 0.6)))
        ok_btn = BigButton(text="OK", bg_color=(0, 0.75, 0.35, 1))
        ok_btn.height = 60
        popup = Popup(title="MUSTADIV", content=layout, size_hint=(0.85, 0.45), auto_dismiss=False)
        ok_btn.bind(on_press=lambda x: popup.dismiss())
        layout.add_widget(ok_btn)
        popup.open()

    def show_error_popup(self, message):
        if self.loading_popup:
            self.loading_popup.dismiss()
            self.loading_popup = None
        layout = BoxLayout(orientation="vertical", padding=25, spacing=18)
        layout.add_widget(Label(text="FAILED", font_size=32, bold=True, color=(1, 0.2, 0.2, 1)))
        layout.add_widget(Label(text=message, font_size=18))
        ok_btn = BigButton(text="OK", bg_color=(1, 0.2, 0.2, 1))
        ok_btn.height = 60
        popup = Popup(title="MUSTADIV", content=layout, size_hint=(0.85, 0.45), auto_dismiss=False)
        ok_btn.bind(on_press=lambda x: popup.dismiss())
        layout.add_widget(ok_btn)
        popup.open()

    def start_encrypt_with_loading(self, _):
        if not self.selected or not self.pwd.text:
            self.status.text = "Select file + enter password"
            return
        self.show_loading_popup("Locking File...")
        threading.Thread(target=self.do_encrypt_thread, daemon=True).start()

    def do_encrypt_thread(self):
        try:
            for i in range(0, 60, 10):
                self.update_progress(i, "Reading file...")
                time.sleep(0.15)
            encrypt_file_real(self.selected, self.pwd.text)
            for i in range(60, 101, 10):
                self.update_progress(i, "Encrypting...")
                time.sleep(0.12)
            def _success(dt):
                self.show_success_popup("Encryption Successful!")
                self.status.text = "Encryption Successful!"
                threading.Thread(target=self.load_files_background, daemon=True).start()
            Clock.schedule_once(_success)
        except Exception as e:
            def _err(dt):
                self.show_error_popup(f"Error: {e}")
            Clock.schedule_once(_err)

    def start_decrypt_with_loading(self, _):
        if not self.selected or not self.pwd.text:
            self.status.text = "Select file + enter password"
            return
        self.show_loading_popup("Unlocking File...")
        threading.Thread(target=self.do_decrypt_thread, daemon=True).start()

    def do_decrypt_thread(self):
        try:
            for i in range(0, 60, 10):
                self.update_progress(i, "Verifying password...")
                time.sleep(0.15)
            decrypt_file_real(self.selected, self.pwd.text)
            for i in range(60, 101, 10):
                self.update_progress(i, "Decrypting...")
                time.sleep(0.12)
            def _success(dt):
                self.show_success_popup("Decryption Successful!")
                self.status.text = "Decryption Successful!"
                threading.Thread(target=self.load_files_background, daemon=True).start()
            Clock.schedule_once(_success)
        except Exception as e:
            def _err(dt):
                self.show_error_popup("Wrong Password!")
            Clock.schedule_once(_err)

    def show_files(self, files):
        self.file_layout.clear_widgets()
        for path in files[:150]:
            name = os.path.basename(path)
            is_hidden = "/." in path or name.startswith(".")
            is_locked = path.endswith(".enc") or is_locked_file(path)
            if is_locked:
                display = f"LOCKED  {name}"
            elif is_hidden:
                display = f"HIDDEN  {name}"
            elif path.lower().endswith((".mp4", ".mkv", ".mov", ".webm", ".avi")):
                display = f"PLAY VIDEO  {name}"
            else:
                display = f"IMAGE  {name}"
            btn = BigButton(text=display, bg_color=(0.16, 0.16, 0.22, 1))
            btn.height = 58
            btn.font_size = 15
            btn.bind(on_press=lambda x, p=path: self.select_file(p))
            self.file_layout.add_widget(btn)

    def select_file(self, path):
        self.selected = path
        self.status.text = f"Selected: {os.path.basename(path)}"
        self.preview_image.opacity = 0
        self.preview_image.height = 0
        self.preview_label.opacity = 1
        if path.lower().endswith((".mp4", ".mkv", ".mov", ".webm", ".avi")):
            self.play_video_fullscreen(path)
            return
        if path.lower().endswith((".jpg", ".jpeg", ".png", ".webp", ".gif")):
            self.preview_label.opacity = 0
            self.preview_image.source = path
            self.preview_image.opacity = 1
            self.preview_image.height = 135
            self.preview_image.reload()
            return
        if path.endswith(".enc") or is_locked_file(path):
            self.preview_label.text = "This file is LOCKED\nDecrypt it to play / view"
        else:
            self.preview_label.text = f"File: {os.path.basename(path)}"

    def play_video_fullscreen(self, path):
        if self.video_popup:
            try: self.video_popup.dismiss()
            except: pass
        layout = BoxLayout(orientation="vertical", spacing=10, padding=10)
        layout.add_widget(Label(text=os.path.basename(path), font_size=16, bold=True, size_hint_y=None, height=30))
        player = VideoPlayer(source=path, state='play', options={'eos': 'loop', 'allow_stretch': True})
        layout.add_widget(player)
        close_btn = BigButton(text="CLOSE PLAYER  -  X", bg_color=(1, 0.2, 0.2, 1))
        close_btn.height = 65
        close_btn.bind(on_press=lambda x: self.close_video(player))
        layout.add_widget(close_btn)
        self.video_popup = Popup(title="Mustadiv Video Player", content=layout, size_hint=(0.95, 0.9), auto_dismiss=False)
        self.video_popup.open()

    def close_video(self, player):
        try: player.state = 'stop'
        except: pass
        if self.video_popup:
            self.video_popup.dismiss()
            self.video_popup = None

    def filter_files(self, btn):
        t = btn.text
        if t == "ALL":
            self.show_files(self.all_files)
        elif t == "IMAGES":
            self.show_files([f for f in self.all_files if f.lower().endswith((".jpg", ".png", ".jpeg", ".webp", ".gif"))])
        elif t == "VIDEOS":
            self.show_files([f for f in self.all_files if f.lower().endswith((".mp4", ".mkv", ".mov", ".webm", ".avi"))])
        elif t == "HIDDEN":
            self.show_files([f for f in self.all_files if "/." in f or os.path.basename(f).startswith(".")])
        elif t == "LOCKED":
            locked = [f for f in self.all_files if f.endswith(".enc") or is_locked_file(f)]
            self.show_files(locked)
            self.status.text = f"Found {len(locked)} locked files"

class MustadivApp(App):
    def build(self):
        sm = ScreenManager(transition=FadeTransition())
        sm.add_widget(SplashScreen(name='splash'))
        sm.add_widget(MainScreen(name='main'))
        sm.current = 'splash'
        return sm

MustadivApp().run()