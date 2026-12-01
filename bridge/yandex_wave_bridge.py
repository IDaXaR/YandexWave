import os
import time
import ctypes
import threading
import tkinter as tk
import webview
from PIL import ImageGrab

os.environ["WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS"] = "--autoplay-policy=no-user-gesture-required"

try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass

user32 = ctypes.windll.user32
GWL_EXSTYLE = -20
WS_EX_TOOLWINDOW = 0x00000080
WS_EX_NOACTIVATE = 0x08000000
WS_EX_TRANSPARENT = 0x00000020
WS_EX_LAYERED = 0x00080000

SWP_SHOWWINDOW = 0x0040
SWP_NOACTIVATE = 0x0010
SWP_ASYNCWINDOWPOS = 0x4000

VK_MEDIA_NEXT_TRACK = 0xB0
VK_MEDIA_PREV_TRACK = 0xB1
VK_MEDIA_STOP = 0xB2
VK_MEDIA_PLAY_PAUSE = 0xB3
KEYEVENTF_KEYUP = 0x0002

PROFILE_DIR = os.path.join(os.path.expanduser("~"), ".wow_yandex_music_profile")

def press_media_key(vk_code):
    user32.keybd_event(vk_code, 0, 0, 0)
    time.sleep(0.02)
    user32.keybd_event(vk_code, 0, KEYEVENTF_KEYUP, 0)

class YandexWaveBridge:
    def __init__(self):
        self.window = None
        self.hwnd = None
        self.last_cmd = 0
        self.last_vol = -1
        self.auth_visible = True
        self.auto_hidden_once = False
        self.is_playing = False

        self.current_title = "Моя волна"
        self.current_artist = "Яндекс Музыка"
        self.hud_visible = False
        self.hud_pos = (0, 0)

    def get_hwnd(self):
        if not self.hwnd:
            self.hwnd = user32.FindWindowW(None, "YandexWaveBackground")
        return self.hwnd

    def toggle_auth_window(self, show):
        hwnd = self.get_hwnd()
        if not hwnd:
            return
        self.auth_visible = show
        ex = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
        SWP_FRAMECHANGED = 0x0020
        if show:
            # Возвращаем на панель задач для авторизации
            new_ex = (ex | 0x00040000) & ~WS_EX_TOOLWINDOW # WS_EX_APPWINDOW
            user32.SetWindowLongW(hwnd, GWL_EXSTYLE, new_ex)
            user32.SetWindowPos(hwnd, -1, 120, 120, 960, 720, SWP_SHOWWINDOW | SWP_FRAMECHANGED | SWP_ASYNCWINDOWPOS)
        else:
            # Убираем с панели задач и из Alt+Tab полностью
            new_ex = (ex & ~0x00040000) | WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE
            user32.SetWindowLongW(hwnd, GWL_EXSTYLE, new_ex)
            user32.SetWindowPos(hwnd, 0, -32000, -32000, 960, 720, SWP_NOACTIVATE | SWP_FRAMECHANGED | SWP_ASYNCWINDOWPOS)

    def fetch_track_metadata(self):
        if not self.window:
            return
        try:
            meta = self.window.evaluate_js("""
                (function() {
                    if (navigator.mediaSession && navigator.mediaSession.metadata) {
                        var m = navigator.mediaSession.metadata;
                        if (m.title) {
                            return { title: m.title, artist: m.artist || "Яндекс Музыка" };
                        }
                    }
                    var titleEl = document.querySelector('[data-test-id="TRACK_TITLE"], [class*="PlayerBarTitle"] a, [class*="Meta_title"]');
                    var artistEl = document.querySelector('[data-test-id="TRACK_ARTISTS"], [class*="PlayerBarArtists"], [class*="Meta_artists"]');
                    if (titleEl && titleEl.innerText) {
                        return {
                            title: titleEl.innerText.trim(),
                            artist: (artistEl && artistEl.innerText) ? artistEl.innerText.trim() : "Яндекс Музыка"
                        };
                    }
                    return null;
                })();
            """)
            if meta and isinstance(meta, dict):
                t = meta.get("title", "").strip()
                a = meta.get("artist", "").strip()
                if t and (t != self.current_title or a != self.current_artist):
                    self.current_title = t
                    self.current_artist = a
                    print(f"[Трек]: {a} — {t}")
        except Exception:
            pass

    def check_url_and_auth(self):
        if not self.window:
            return
        try:
            url = self.window.get_current_url() or ""
            if any(domain in url for domain in ["dzen.ru", "ya.ru", "yandex.ru/search", "id.yandex.ru"]) and "music.yandex" not in url:
                print("[INFO] Возврат на Яндекс Музыку...")
                self.window.load_url("https://music.yandex.ru")
                return

            if self.auth_visible and not self.auto_hidden_once and "music.yandex" in url:
                is_logged_in = self.window.evaluate_js("""
                    (function() {
                        var hasLoginBtn = Array.from(document.querySelectorAll('a, button')).some(el => el.textContent && el.textContent.trim() === 'Войти');
                        var hasMusicApp = document.querySelector('[data-test-id="VIBE_BUTTON"], [data-test-id="PLAY_BUTTON"], [data-test-id="PAUSE_BUTTON"], [class*="PlayerBar"], [class*="Vibe"], canvas');
                        return Boolean(hasMusicApp && !hasLoginBtn);
                    })();
                """)
                if is_logged_in:
                    print("[OK] Вход подтвержден! Убираю окно в фон...")
                    self.auto_hidden_once = True
                    time.sleep(0.5)
                    self.toggle_auth_window(False)
        except Exception:
            pass

    def decode_number(self, r, g):
        return (r * 256) + g
    def watch_wow(self):
        print("[OK] Фоновый движок Яндекс Музыки запущен! Ищу сигнал от WoW...")
        while not self.get_hwnd():
            time.sleep(0.1)

        tick = 0
        connected = False
        while True:
            try:
                tick += 1
                if tick % 20 == 0:
                    self.check_url_and_auth()
                    self.fetch_track_metadata()

                img = ImageGrab.grab(bbox=(0, 0, 24, 4))
                r1, g1, b1 = img.getpixel((2, 1))
                r2, g2, b2 = img.getpixel((7, 1))

                if r2 < 60 and g2 < 60 and b2 > 180:
                    if not connected:
                        connected = True
                        print("[WoW]: Связь с аддоном YandexWave установлена!")

                    show_hud = r1 > 128
                    cmd_id = round(g1 / 38.25)
                    vol = round((b1 / 255.0) * 100)

                    if show_hud:
                        r3, g3, _ = img.getpixel((12, 1))
                        r4, g4, _ = img.getpixel((17, 1))
                        tx = self.decode_number(r3, g3)
                        ty = self.decode_number(r4, g4)
                        if 0 < tx < 4000 and 0 < ty < 3000:
                            self.hud_pos = (tx, ty)
                            self.hud_visible = True
                        else:
                            self.hud_visible = False
                    else:
                        self.hud_visible = False

                    if abs(vol - self.last_vol) >= 2:
                        self.last_vol = vol
                        self.set_volume(vol)

                    if cmd_id != 0 and cmd_id != self.last_cmd:
                        self.last_cmd = cmd_id
                        self.execute_command(cmd_id)
                    elif cmd_id == 0:
                        self.last_cmd = 0
                else:
                    self.hud_visible = False
                    if connected:
                        connected = False
                        print("[WoW]: Сигнал потерян")

            except Exception:
                self.hud_visible = False
            time.sleep(0.05)

    def set_volume(self, vol):
        if not self.window:
            return
        vol_float = max(0.0, min(1.0, vol / 100.0))
        try:
            self.window.evaluate_js(f"""
                (function() {{
                    var target = {vol_float};
                    document.querySelectorAll('audio, video').forEach(el => {{ el.volume = target; }});
                    var sliders = Array.from(document.querySelectorAll('input[type="range"]'));
                    var volSlider = sliders.find(s => {{
                        var label = (s.getAttribute('aria-label') || '').toLowerCase();
                        return label.includes('громкость') || label.includes('volume') || (s.max === '1' && s.step !== '1');
                    }});
                    if (volSlider) {{
                        var nativeSetter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set;
                        nativeSetter.call(volSlider, target);
                        volSlider.dispatchEvent(new Event('input', {{ bubbles: true }}));
                        volSlider.dispatchEvent(new Event('change', {{ bubbles: true }}));
                    }}
                }})();
            """)
        except Exception:
            pass

    def execute_command(self, cmd_id):
        if not self.window:
            return
        try:
            if cmd_id == 1:
                print("[Команда из WoW]: Плей")
                if self.auth_visible:
                    self.toggle_auth_window(False)
                state = self.window.evaluate_js("""
                    (function() {
                        // 1. Если уже играет — выходим
                        if (document.querySelector('[data-test-id="PAUSE_BUTTON"]')) return "already_playing";

                        // 2. Ищем кнопку строго МЕЖДУ «Предыдущий трек» и «Следующий трек» в нижней панели плеера
                        var nextBtn = document.querySelector('[data-test-id="NEXT_TRACK_BUTTON"], button[aria-label*="Следующий"]');
                        if (nextBtn && nextBtn.parentElement) {
                            var btns = Array.from(nextBtn.parentElement.querySelectorAll('button'));
                            var nextIdx = btns.indexOf(nextBtn);
                            if (nextIdx > 0) {
                                btns[nextIdx - 1].click();
                                return "clicked_between_prev_next";
                            }
                        }

                        // 3. Если трек еще ни разу не запускался — жмем «Моя волна» на главном экране
                        var vibeBtn = document.querySelector('[data-test-id="VIBE_BUTTON"]') ||
                                      Array.from(document.querySelectorAll('button')).find(b => b.innerText && b.innerText.includes('Моя волна'));
                        if (vibeBtn) {
                            vibeBtn.click();
                            return "clicked_vibe";
                        }

                        // 4. Отправляем встроенную горячую клавишу Яндекс Музыки (KeyK)
                        document.dispatchEvent(new KeyboardEvent('keydown', {
                            key: 'k', code: 'KeyK', keyCode: 75, which: 75, bubbles: true
                        }));
                        return "sent_key_k";
                    })();
                """)
                print(f"[Плей ответ]: {state}")
                self.is_playing = True
                time.sleep(0.4)
                self.fetch_track_metadata()
                if self.last_vol >= 0:
                    self.set_volume(self.last_vol)

            elif cmd_id == 2:
                print("[Команда из WoW]: Пауза")
                state = self.window.evaluate_js("""
                    (function() {
                        var pauseBtn = document.querySelector('[data-test-id="PAUSE_BUTTON"], button[aria-label*="Пауза"]');
                        if (pauseBtn) { pauseBtn.click(); return "clicked_pause"; }
                        var playBtn = document.querySelector('[data-test-id="PLAY_BUTTON"], button[aria-label*="Воспроизвести"]');
                        if (playBtn) return "already_paused";
                        return "need_media_key";
                    })();
                """)
                if state == "need_media_key" and self.is_playing:
                    press_media_key(VK_MEDIA_PLAY_PAUSE)
                self.is_playing = False

            elif cmd_id == 3:
                print("[Команда из WoW]: Стоп")
                self.window.evaluate_js("""
                    (function() {
                        var pauseBtn = document.querySelector('[data-test-id="PAUSE_BUTTON"], button[aria-label*="Пауза"]');
                        if (pauseBtn) pauseBtn.click();
                        document.querySelectorAll('audio, video').forEach(el => {
                            try { el.pause(); el.currentTime = 0; } catch(e) {}
                        });
                    })();
                """)
                press_media_key(VK_MEDIA_STOP)
                self.is_playing = False
                self.current_title = "Остановлено"
                self.current_artist = "Яндекс Музыка"

            elif cmd_id == 4:
                print("[Команда из WoW]: Следующий трек")
                clicked = self.window.evaluate_js("""
                    (function() {
                        var nextBtn = document.querySelector('[data-test-id="NEXT_TRACK_BUTTON"], button[aria-label*="Следующий"]');
                        if (nextBtn) { nextBtn.click(); return true; }
                        return false;
                    })();
                """)
                if not clicked:
                    press_media_key(VK_MEDIA_NEXT_TRACK)
                self.is_playing = True
                time.sleep(0.5)
                self.fetch_track_metadata()
                if self.last_vol >= 0:
                    self.set_volume(self.last_vol)

            elif cmd_id == 5:
                print("[Команда из WoW]: Предыдущий трек")
                clicked = self.window.evaluate_js("""
                    (function() {
                        var prevBtn = document.querySelector('[data-test-id="PREVIOUS_TRACK_BUTTON"], button[aria-label*="Предыдущий"]');
                        if (prevBtn) { prevBtn.click(); return true; }
                        return false;
                    })();
                """)
                if not clicked:
                    press_media_key(VK_MEDIA_PREV_TRACK)
                self.is_playing = True
                time.sleep(0.5)
                self.fetch_track_metadata()

            elif cmd_id == 6:
                print("[Команда из WoW]: Окно входа")
                self.toggle_auth_window(not self.auth_visible)
        except Exception as e:
            print(f"[Ошибка]: {e}")

def run_track_hud(bridge):
    root = tk.Tk()
    root.overrideredirect(True)
    root.attributes("-topmost", True)
    root.attributes("-transparentcolor", "#010101")
    root.configure(bg="#010101")
    root.withdraw()

    root.update_idletasks()
    hud_hwnd = ctypes.windll.user32.GetParent(root.winfo_id())
    if hud_hwnd:
        ex_style = user32.GetWindowLongW(hud_hwnd, GWL_EXSTYLE)
        user32.SetWindowLongW(hud_hwnd, GWL_EXSTYLE, ex_style | WS_EX_LAYERED | WS_EX_TRANSPARENT | WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE)

    title_lbl = tk.Label(root, text="", fg="#FFD100", bg="#010101", font=("Segoe UI", 9, "bold"), anchor="w", width=36)
    title_lbl.pack(anchor="w")

    artist_lbl = tk.Label(root, text="", fg="#CCCCCC", bg="#010101", font=("Segoe UI", 8), anchor="w", width=40)
    artist_lbl.pack(anchor="w")

    def update_hud():
        if bridge.hud_visible:
            x, y = bridge.hud_pos
            title_lbl.config(text=bridge.current_title[:36])
            artist_lbl.config(text=bridge.current_artist[:42])
            root.geometry(f"+{x}+{y}")
            root.deiconify()
            root.lift()
        else:
            root.withdraw()
        root.after(100, update_hud)

    root.after(100, update_hud)
    root.mainloop()

def start():
    bridge = YandexWaveBridge()
    window = webview.create_window(
        title='YandexWaveBackground',
        url='https://music.yandex.ru',
        width=960,
        height=720,
        x=120,
        y=120
    )
    bridge.window = window

    threading.Thread(target=bridge.watch_wow, daemon=True).start()
    threading.Thread(target=run_track_hud, args=(bridge,), daemon=True).start()

    webview.start(private_mode=False, storage_path=PROFILE_DIR)

if __name__ == '__main__':
    start()