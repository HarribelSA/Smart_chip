"""Desktop version of the Yaqiz dashboard (Tkinter).

It uses the same engine as the web dashboard (smart_chip.py), so the
camera analysis, GPS, speeding, tracking and diagnostics are identical.
For the full dashboard with the live map, run web_app.py instead.
"""
import io
import tkinter as tk
from tkinter import filedialog, messagebox

import cv2
from PIL import Image, ImageTk

from smart_chip import SmartChip

BG, PANEL, SAND, MUTED, SAFFRON = "#14121C", "#1D1A28", "#F4EFE6", "#A59FB2", "#F0A42B"
LEVEL_COLORS = {"LOW": "#3FD0B2", "MEDIUM": SAFFRON, "HIGH": "#FF8A6E"}


class DashboardApp:
    def __init__(self, root):
        self.root = root
        root.title("يَقِظ · لوحة المراقبة")
        root.geometry("1240x820")
        root.configure(bg=BG)
        root.protocol("WM_DELETE_WINDOW", self.close)

        self.chip = SmartChip()
        self.chip.start()
        self._build()
        self.refresh()

    def _panel(self, x, y, w, h, title):
        f = tk.Frame(self.root, bg=PANEL)
        f.place(x=x, y=y, width=w, height=h)
        tk.Label(f, text=title, bg=PANEL, fg=SAND, font=("Arial", 14, "bold")).pack(anchor="e", padx=12, pady=8)
        return f

    def _build(self):
        v = self._panel(20, 20, 660, 520, "كاميرا المقصورة")
        self.video = tk.Label(v, bg=PANEL)
        self.video.pack()

        r = self._panel(700, 20, 520, 130, "مستوى الخطورة")
        self.level = tk.Label(r, text="-", bg=PANEL, fg=SAND, font=("Arial", 30, "bold"))
        self.level.pack()

        s = self._panel(700, 165, 520, 375, "البيانات الحية")
        self.info = tk.Label(s, bg=PANEL, fg=SAND, font=("Courier", 11), justify="right", anchor="ne")
        self.info.pack(fill="both", expand=True, padx=12)

        c = tk.Frame(self.root, bg=BG)
        c.place(x=20, y=555, width=1200, height=50)
        for text, cmd in [("حفظ التقرير", self.save_report), ("محاكاة حادث", self.chip.crash.trigger),
                          ("إعادة الضبط", self.chip.crash.reset), ("الإبلاغ عن فقدان", self.chip.tracker.report_lost),
                          ("تم العثور عليها", self.chip.tracker.mark_found), ("تحليل صورة/فيديو", self.analyze)]:
            tk.Button(c, text=text, command=cmd, bg=SAFFRON, fg=BG, relief="flat",
                      font=("Arial", 11, "bold"), padx=12).pack(side="right", padx=6, pady=6)

        f = self._panel(20, 620, 1200, 180, "الأعطال والتنبيهات")
        self.faults = tk.Label(f, bg=PANEL, fg=SAND, font=("Arial", 11), justify="right", anchor="ne")
        self.faults.pack(fill="both", expand=True, padx=12)

    def refresh(self):
        jpg = self.chip.frame_jpeg()
        if jpg:
            img = ImageTk.PhotoImage(Image.open(io.BytesIO(jpg)).resize((640, 480)))
            self.video.imgtk = img
            self.video.configure(image=img)

        s = self.chip.snapshot()
        if s:
            lvl = s["risk_level"]
            self.level.config(text=f"{s['risk_level_ar']}  {lvl}", fg=LEVEL_COLORS.get(lvl, SAND))
            g = s["gps"] or {}
            crash = s["crash"]
            lines = [
                f"السرعة: {s['speed']['current']} كم/س (الحد {s['speed']['limit']})",
                f"مخالفات السرعة: {s['speed']['count']}",
                f"الموقع: {g.get('road', '-')}  {g.get('lat', '')}, {g.get('lon', '')}",
                f"وضع المفقودة: {'مفعّل' if s['tracking']['lost_mode'] else 'لا'}",
                f"الركاب: {s['passenger_count']}  ·  كشف: {s['camera']['person_backend']}",
            ]
            for i, p in enumerate(s["passengers"], 1):
                lines.append(f"  راكب {i}: {p['level_ar']} · {p['posture']} · دم {int(p['blood_score'] * 100)}%")
            m = s["model"]
            lines.append(f"النموذج: {m['level']} ({int(m['confidence'] * 100)}%)" if m["ready"] else "النموذج غير محمّل")
            lines.append(f"صحة المركبة: {s['diagnostics']['health_score']}/100")
            if crash:
                lines.append(f"حادث: {crash['severity']} · {crash['g_force']} G · {crash['reason']}")
            self.info.config(text="\n".join(lines))
            faults = [f"[{f['severity']}] {f['code']} {f['description']} · {f['advice']}" for f in s["diagnostics"]["faults"][:4]]
            self.faults.config(text="\n".join(faults + s["tracking"]["alerts"][:3]) or "لا توجد أعطال")
        self.root.after(200, self.refresh)

    def save_report(self):
        _, txt = self.chip.write_report()
        messagebox.showinfo("تم الحفظ", f"تم حفظ التقرير:\n{txt}")

    def analyze(self):
        path = filedialog.askopenfilename()
        if not path:
            return
        if path.lower().endswith((".mp4", ".avi", ".mov", ".mkv")):
            lvl, conf = self.chip.model.classify_video(path)
        else:
            frame = cv2.imread(path)
            if frame is None:
                messagebox.showerror("خطأ", "تعذر قراءة الصورة")
                return
            lvl, conf = self.chip.model.classify(frame)
        messagebox.showinfo("النتيجة", f"المستوى: {lvl}  ·  الثقة: {int(conf * 100)}%")

    def close(self):
        self.chip.stop()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    DashboardApp(root)
    root.mainloop()
