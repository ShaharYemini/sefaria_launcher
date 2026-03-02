"""
Sefaria Quick Launcher
======================
Run this once (or add to Startup). It sits silently in the system tray.
Press Ctrl+Shift+O from anywhere to open the search popup.
"""

import tkinter as tk
import webbrowser
import urllib.parse
import threading
import sys
import os

# ── tray icon (pystray + Pillow) ─────────────────────────────────────────────
try:
    import pystray
    from PIL import Image, ImageDraw
    HAS_TRAY = True
except ImportError:
    HAS_TRAY = False

# ── global hotkey (keyboard library) ─────────────────────────────────────────
try:
    import keyboard
    HAS_KEYBOARD = True
except ImportError:
    HAS_KEYBOARD = False

# ── הגדרות עיצוב ─────────────────────────────────────────────────────────────
BG_COLOR      = "#2b2b2b"
TEXT_COLOR    = "#ffffff"
ACCENT_COLOR  = "#4CAF50"
FONT_NAME     = "Segoe UI"
FONT_SIZE     = 16
HOTKEY        = "ctrl+shift+o"   # ← שנה כאן אם תרצה

# ── מילון קיצורים ────────────────────────────────────────────────────────────
ABBREVIATIONS = {
    "במ": "בבא מציעא", "בק": "בבא קמא", "בב": "בבא בתרא",
    "ברכות": "ברכות", "שבת": "שבת", "עירובין": "עירובין",
    "פסחים": "פסחים", "רנה": "ראש השנה", "יומא": "יומא",
    "סוכה": "סוכה", "ביצה": "ביצה", "תענית": "תענית",
    "מגילה": "מגילה", "מוק": "מועד קטן", "חגיגה": "חגיגה",
    "יבמות": "יבמות", "כתובות": "כתובות", "נדרים": "נדרים",
    "נזיר": "נזיר", "סוטה": "סוטה", "גיטין": "גיטין",
    "קידושין": "קידושין", "סנהדרין": "סנהדרין", "מכות": "מכות",
    "שבועות": "שבועות", "עז": "עבודה זרה", "הוריות": "הוריות",
    "זבחים": "זבחים", "מנחות": "מנחות", "חולין": "חולין",
    "בכורות": "בכורות", "ערכין": "ערכין", "תמורה": "תמורה",
    "כריתות": "כריתות", "מעילה": "מעילה", "נידה": "נידה",
    "רמבם": "משנה תורה,", "רמ": "משנה תורה,",
    "שו": "שולחן ערוך,", "אוח": "אורח חיים",
    "יוד": "יורה דעה", "אהע": "אבן העזר", "חמ": "חושן משפט",
    "משנב": "משנה ברורה",
    "תוס": "תוספות", "רשי": "רש\"י", "רמבן": "רמב\"ן",
    "רשבא": "רשב\"א", "ריטבא": "ריטב\"א", "רן": "ר\"ן",
}

NEEDS_ON = {"תוספות", "רש\"י", "רמב\"ן", "רשב\"א", "ריטב\"א", "ר\"ן", "ברטנורא"}

# ── popup window ──────────────────────────────────────────────────────────────
class Popup:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Sefaria")
        self.root.overrideredirect(True)
        self._center(500, 60)
        self.root.configure(bg=ACCENT_COLOR)
        self.root.attributes("-topmost", True)

        inner = tk.Frame(self.root, bg=BG_COLOR)
        inner.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)

        self.entry = tk.Entry(
            inner, font=(FONT_NAME, FONT_SIZE),
            bg=BG_COLOR, fg=TEXT_COLOR, insertbackground=TEXT_COLOR,
            bd=0, justify="right"
        )
        self.entry.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)
        self.entry.focus_force()

        self.root.bind("<Return>", self._submit)
        self.root.bind("<Escape>", lambda e: self.root.destroy())

    def _center(self, w, h):
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        x = sw // 2 - w // 2
        y = sh // 3 - h // 2
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    def _process(self, raw):
        words = raw.split()
        if not words:
            return ""
        expanded = [ABBREVIATIONS.get(w.replace('"','').replace("'",""), w) for w in words]
        final = []
        for i, word in enumerate(expanded):
            final.append(word)
            if i + 1 < len(expanded):
                nxt = expanded[i + 1]
                if word in NEEDS_ON and nxt != "על":
                    final.append("על")
                if word == "משנה תורה," and nxt != "הלכות":
                    final.append("הלכות")
        return " ".join(final)

    def _submit(self, _=None):
        query = self.entry.get().strip()
        self.root.destroy()
        if not query:
            webbrowser.open("https://www.sefaria.org.il/")
            return
        smart = self._process(query)
        url = f"https://www.sefaria.org.il/{urllib.parse.quote(smart)}"
        webbrowser.open(url)

    def run(self):
        self.root.mainloop()


# ── tray icon helpers ─────────────────────────────────────────────────────────
def _make_icon_image():
    """Draw a tiny green book icon."""
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([6, 4, 58, 60], radius=6, fill="#4CAF50")
    d.rectangle([10, 16, 54, 18], fill="#ffffff")
    d.rectangle([10, 26, 54, 28], fill="#ffffff")
    d.rectangle([10, 36, 40, 38], fill="#ffffff")
    return img


def open_popup_thread():
    """Spawn the popup in the main-ish thread via a flag."""
    global _show_popup
    _show_popup = True


_show_popup = False


def _hotkey_callback():
    global _show_popup
    _show_popup = True


# ── entry point ───────────────────────────────────────────────────────────────
def main():
    global _show_popup

    # Register global hotkey
    if HAS_KEYBOARD:
        keyboard.add_hotkey(HOTKEY, _hotkey_callback, suppress=False)
    else:
        print("WARNING: 'keyboard' package not found – hotkey disabled.")

    # Build tray icon
    if HAS_TRAY:
        icon_img = _make_icon_image()

        def on_open(_icon, _item):
            _hotkey_callback()

        def on_quit(_icon, _item):
            _icon.stop()
            os._exit(0)

        menu = pystray.Menu(
            pystray.MenuItem(f"פתח ({HOTKEY})", on_open, default=True),
            pystray.MenuItem("יציאה", on_quit),
        )
        tray = pystray.Icon("sefaria", icon_img, "Sefaria Launcher", menu)
        tray_thread = threading.Thread(target=tray.run, daemon=True)
        tray_thread.start()
    else:
        print("WARNING: 'pystray'/'Pillow' not found – tray icon disabled.")
        print(f"Running headless. Press {HOTKEY} to open popup.")

    # Main loop: poll for popup flag
    # We must create Tk windows from the main thread on Windows.
    while True:
        if _show_popup:
            _show_popup = False
            try:
                Popup().run()
            except Exception as e:
                print(f"Popup error: {e}")
        # tiny sleep to avoid 100% CPU
        threading.Event().wait(0.05)


if __name__ == "__main__":
    main()
