"""
Basit Tkinter Toplevel oyun (tek dosya).
Oyun: Ekranda rastgele beliren küçük Toplevel pencereler üzerindeki butona tıklayarak puan topla.
Zaman dolunca oyun biter. Zorlaşma: puan arttıkça popup sıklığı artar.

Çalıştırma: python3 tk_toplevel_popup_game.py
Gereksinimler: Sadece Python standart kütüphanesi (Tkinter).

Yazar: Otomatik üretilmiş örnek.
"""

import tkinter as tk
import random
import time

POPUP_SIZE = (120, 60)  # width, height (px)
GAME_TIME = 30  # oyun süresi (saniye)
INITIAL_SPAWN_MS = 900  # başlangıçta popup oluşturma aralığı (ms)
MIN_SPAWN_MS = 250  # en düşük aralık
SPAWN_DECREASE_EVERY = 5  # her X puanda hızlanma
SPAWN_DECREASE_BY = 80  # ms azalması
POPUP_LIFETIME_MS = 2500  # popup kendi kendine kapanmadan önce kalan süre

class PopupGame:
    def __init__(self, root):
        self.root = root
        root.title("Toplevel Catch - Küçük Oyun")
        root.resizable(False, False)

        # Oyun değişkenleri
        self.score = 0
        self.time_left = GAME_TIME
        self.running = False
        self.spawn_interval = INITIAL_SPAWN_MS
        self.active_popups = set()

        # UI
        top_frame = tk.Frame(root)
        top_frame.pack(padx=10, pady=8)

        self.score_label = tk.Label(top_frame, text=f"Puan: {self.score}", font=(None, 12))
        self.score_label.grid(row=0, column=0, padx=6)

        self.time_label = tk.Label(top_frame, text=f"Süre: {self.time_left}s", font=(None, 12))
        self.time_label.grid(row=0, column=1, padx=6)

        self.start_btn = tk.Button(root, text="Başla", width=12, command=self.start_game)
        self.start_btn.pack(pady=(0, 6))

        self.instructions = tk.Label(root, text="Ekranda beliren küçük penceredeki butona tıkla!\nESC ile çık.")
        self.instructions.pack(pady=(0, 8))

        # Kapanma tuşu
        root.bind("<Escape>", lambda e: self.quit_game())

        # Ana loop güncellemesi
        self._timer_job = None
        self._spawn_job = None

    def start_game(self):
        if self.running:
            return
        self.score = 0
        self.time_left = GAME_TIME
        self.spawn_interval = INITIAL_SPAWN_MS
        self.running = True
        self.start_btn.config(state=tk.DISABLED)
        self.update_score()
        self.update_time_label()
        self._schedule_timer()
        self._schedule_spawn()

    def _schedule_timer(self):
        # 100 ms aralıklarla zamanı güncelle
        if not self.running:
            return
        self.time_left -= 0.1
        if self.time_left <= 0:
            self.time_left = 0
            self.update_time_label()
            self.end_game()
            return
        self.update_time_label()
        self._timer_job = self.root.after(100, self._schedule_timer)

    def _schedule_spawn(self):
        if not self.running:
            return
        self.spawn_popup()
        self._spawn_job = self.root.after(self.spawn_interval, self._schedule_spawn)

    def spawn_popup(self):
        # Ekran boyutlarını al
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()

        w, h = POPUP_SIZE
        # Pozisyonu rastgele seç (görülebilir alan içinde)
        x = random.randint(0, max(0, sw - w - 10))
        y = random.randint(30, max(30, sh - h - 50))

        popup = tk.Toplevel(self.root)
        popup.geometry(f"{w}x{h}+{x}+{y}")
        popup.overrideredirect(True)  # pencere çerçevesiz olsun
        popup.attributes("-topmost", True)

        # İçerik
        frame = tk.Frame(popup, relief=tk.RAISED, borderwidth=1)
        frame.pack(expand=True, fill=tk.BOTH)

        btn = tk.Button(frame, text="Yakala!", command=lambda p=popup: self.catch_popup(p))
        btn.pack(expand=True, fill=tk.BOTH)

        # Popup referansını takip et
        self.active_popups.add(popup)

        # Popup belli süre sonra otomatik kapanır
        popup.after(POPUP_LIFETIME_MS, lambda p=popup: self._auto_close_popup(p))

        # Popup kapatılınca setten çıkar
        popup.protocol("WM_DELETE_WINDOW", lambda p=popup: self._remove_popup(p))

    def _auto_close_popup(self, popup):
        if popup.winfo_exists():
            try:
                popup.destroy()
            except Exception:
                pass
        self._remove_popup(popup)

    def _remove_popup(self, popup):
        # Güvenli kaldırma
        if popup in self.active_popups:
            self.active_popups.discard(popup)

    def catch_popup(self, popup):
        # Oyuncu popup'u yakaladı
        if not popup.winfo_exists():
            self._remove_popup(popup)
            return
        try:
            popup.destroy()
        except Exception:
            pass
        self._remove_popup(popup)
        # Puan arttır
        self.score += 1
        self.update_score()
        # Hızlanma: her belirli puanda spawn süresini azalt
        if self.score % SPAWN_DECREASE_EVERY == 0 and self.spawn_interval > MIN_SPAWN_MS:
            self.spawn_interval = max(MIN_SPAWN_MS, self.spawn_interval - SPAWN_DECREASE_BY)

    def update_score(self):
        self.score_label.config(text=f"Puan: {self.score}")

    def update_time_label(self):
        self.time_label.config(text=f"Süre: {int(self.time_left)}s")

    def end_game(self):
        self.running = False
        # Zamanlayıcıları iptal et
        if self._timer_job:
            try:
                self.root.after_cancel(self._timer_job)
            except Exception:
                pass
            self._timer_job = None
        if self._spawn_job:
            try:
                self.root.after_cancel(self._spawn_job)
            except Exception:
                pass
            self._spawn_job = None

        # Tüm aktif popup'ları kapat
        for p in list(self.active_popups):
            try:
                if p.winfo_exists():
                    p.destroy()
            except Exception:
                pass
        self.active_popups.clear()

        # Sonucu gösteren modal
        dlg = tk.Toplevel(self.root)
        dlg.title("Oyun Bitti")
        dlg.transient(self.root)
        dlg.grab_set()
        msg = tk.Label(dlg, text=f"Süre bitti! Puanın: {self.score}")
        msg.pack(padx=20, pady=10)
        btn = tk.Button(dlg, text="Tamam", command=lambda: self._close_end(dlg))
        btn.pack(pady=(0, 10))

    def _close_end(self, dlg):
        try:
            dlg.destroy()
        except Exception:
            pass
        self.start_btn.config(state=tk.NORMAL)

    def quit_game(self):
        # Güvenli çıkış
        self.running = False
        # iptal et
        if self._timer_job:
            try:
                self.root.after_cancel(self._timer_job)
            except Exception:
                pass
        if self._spawn_job:
            try:
                self.root.after_cancel(self._spawn_job)
            except Exception:
                pass
        for p in list(self.active_popups):
            try:
                if p.winfo_exists():
                    p.destroy()
            except Exception:
                pass
        self.root.quit()


if __name__ == "__main__":
    root = tk.Tk()
    game = PopupGame(root)
    root.mainloop()
