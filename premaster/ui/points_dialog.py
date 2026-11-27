# -*- coding: utf-8 -*-
"""Punts de sibilància d'un tema: escoltar-los i desmarcar els que no s'han de corregir."""
import tkinter as tk
from tkinter import ttk, messagebox

from ..audio_io import read_audio
from ..texts import ftime, fsib
from . import player as pl
from . import theme as th
from .scrollframe import ScrollFrame

LISTEN_BEFORE = 1.5   # segons abans del punt
LISTEN_LEN = 3.0      # durada de l'escolta


class PointsDialog(tk.Toplevel):
    """points: [(s, dB)]; skipped: conjunt d'instants desmarcats. on_close(set) en tancar."""

    def __init__(self, app, track, points, skipped, target_db, red_db, on_close):
        tk.Toplevel.__init__(self, app.root)
        self.app = app
        self.track = track
        self.points = points
        self.on_close = on_close
        self.player = None
        self._stop_job = None
        self.title("Punts «s» — %s %s" % (track.pos, track.title))
        self.configure(bg=th.BG)
        self.transient(app.root)
        try:
            app.root.update_idletasks()
            x = app.root.winfo_rootx() + max(0, (app.root.winfo_width() - 520) // 2)
            y = app.root.winfo_rooty() + max(0, (app.root.winfo_height() - 520) // 3)
            self.geometry("520x520+%d+%d" % (x, y))
        except tk.TclError:
            self.geometry("520x520")
        self.minsize(420, 300)

        head = tk.Frame(self, bg=th.BG)
        head.pack(fill="x", padx=12, pady=(10, 4))
        tk.Label(head, text="%s  %s" % (track.pos, track.title), bg=th.BG, fg=th.NAVY,
                 font=th.FONTS["bold"], anchor="w").pack(fill="x")
        tk.Label(head, text="«s» que tractarà el de-esser (per sobre de %s dB). Desmarca les que no vulguis "
                            "corregir; «Escolta» reprodueix %d s al voltant del punt." % (fsib(target_db, "es"), LISTEN_LEN),
                 bg=th.BG, fg=th.MUTED, justify="left", anchor="w", wraplength=480).pack(fill="x", pady=(2, 0))

        box = ScrollFrame(self, bg=th.CARD)
        box.pack(fill="both", expand=True, padx=12, pady=6)
        inner = box.inner
        for c, h in enumerate(("Corregir", "Instant", "Nivell", "")):
            tk.Label(inner, text=h, bg=th.NAVY, fg=th.WHITE, font=th.FONTS["bold"], padx=8, pady=4).grid(
                row=0, column=c, sticky="nsew")
        inner.grid_columnconfigure(3, weight=1)
        self.vars = []
        can_play = pl.AVAILABLE
        for i, (t, db) in enumerate(points, start=1):
            bg = th.CARD if i % 2 else th.PANEL
            v = tk.BooleanVar(value=not any(abs(t - s) < 0.05 for s in skipped))
            self.vars.append(v)
            cell = tk.Frame(inner, bg=bg)
            cell.grid(row=i, column=0, sticky="nsew")
            ttk.Checkbutton(cell, variable=v).pack(anchor="center", pady=1)
            tk.Label(inner, text=ftime(t, "es"), bg=bg, fg=th.TEXT, padx=8).grid(row=i, column=1, sticky="nsew")
            tk.Label(inner, text="%s dB" % fsib(db, "es"), bg=bg, fg=th.RED if db > red_db else th.TEXT,
                     font=th.FONTS["bold"] if db > red_db else th.FONTS["normal"], padx=8).grid(
                row=i, column=2, sticky="nsew")
            cell2 = tk.Frame(inner, bg=bg)
            cell2.grid(row=i, column=3, sticky="nsew")
            ttk.Button(cell2, text="Escolta", width=8, state="normal" if can_play else "disabled",
                       command=lambda tt=t: self.listen(tt)).pack(anchor="w", padx=6, pady=1)

        foot = tk.Frame(self, bg=th.BG)
        foot.pack(fill="x", padx=12, pady=(0, 10))
        ttk.Button(foot, text="Marca-les totes", command=lambda: self._set_all(True)).pack(side="left")
        ttk.Button(foot, text="Desmarca-les totes", command=lambda: self._set_all(False)).pack(side="left", padx=6)
        ttk.Button(foot, text="Atura", command=self.stop, state="normal" if can_play else "disabled").pack(
            side="left", padx=6)
        ttk.Button(foot, text="D'acord", style="Accent.TButton", command=self.close).pack(side="right")
        if not can_play:
            tk.Label(self, text="No hi ha sortida d'àudio disponible: escolta els punts amb un altre programa.",
                     bg=th.BG, fg=th.MUTED, font=th.FONTS["small"]).pack(fill="x", padx=12, pady=(0, 8))
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.grab_set()

    def _set_all(self, value):
        for v in self.vars:
            v.set(value)

    def skipped(self):
        return set(t for (t, _db), v in zip(self.points, self.vars) if not v.get())

    def listen(self, t):
        try:
            rt = getattr(self.app, "result_tab", None)
            if rt is not None:
                rt.player.stop()
            if self.player is None:
                x, info = read_audio(self.track.path)
                self.player = pl.ABPlayer()
                self.player.load(x, x, info.fs)
            self.player.stop()
            self.player.seek(max(0.0, t - LISTEN_BEFORE))
            self.player.play()
            if self._stop_job is not None:
                self.after_cancel(self._stop_job)
            self._stop_job = self.after(int(LISTEN_LEN * 1000), self.stop)
        except Exception as exc:   # sense dispositiu d'àudio o fitxer inaccessible
            messagebox.showerror("Punts «s»", "No s'ha pogut reproduir: %s" % exc, parent=self)

    def stop(self):
        self._stop_job = None
        if self.player is not None:
            self.player.stop()

    def close(self):
        self.stop()
        self.player = None
        try:
            self.grab_release()
        except tk.TclError:
            pass
        self.on_close(self.skipped())
        self.destroy()
