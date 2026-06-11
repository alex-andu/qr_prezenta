#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
hmi.py  -  Interfata grafica (HMI / SCADA) pentru statia de pompare.

Se conecteaza prin TCP la simulatorul de proces (proces.py) si ofera:
    - monitorizare in timp real (nivel rezervor animat, temperatura, stare pompa);
    - control supervizor: regim AUTO/MANUAL, pornire/oprire pompa, vana, setpoint;
    - semnalizare alarme;
    - tendinta (trend) a nivelului in ultimele secunde.

Concepte de Interactiune Om-Masina ilustrate:
    feedback vizual continuu, comenzi directe, regim automat vs. manual,
    setpoint, gestionarea alarmelor, separarea proces / interfata.

Utilizare:
    1. python proces.py    (intr-un terminal)
    2. python hmi.py       (in alt terminal)

(Pe Linux poate fi nevoie de:  sudo apt install python3-tk)
"""

import socket
import threading
import json
import tkinter as tk
from collections import deque

HOST = "127.0.0.1"
PORT = 5020

# Culori (tema industriala intunecata)
C_BG = "#1e242b"
C_PANEL = "#2a313a"
C_TEXT = "#e6edf3"
C_ACCENT = "#3fb6ff"
C_WATER = "#2a82c8"
C_OK = "#3ddc84"
C_OFF = "#5a6470"
C_ALARM = "#ff4d4d"


class HMI:
    def __init__(self, root):
        self.root = root
        self.root.title("HMI - Statie de pompare (SCADA)")
        self.root.configure(bg=C_BG)
        self.root.geometry("860x560")

        # Ultima stare primita de la proces
        self.stare = {}
        self.istoric_nivel = deque(maxlen=120)  # pentru graficul de tendinta
        self.sock = None
        self.conectat = False

        self._build_ui()
        self._conecteaza()
        self._actualizeaza_periodic()

    # ---------------- Interfata ----------------
    def _build_ui(self):
        # Bara de titlu
        top = tk.Frame(self.root, bg=C_BG)
        top.pack(fill="x", padx=12, pady=(10, 4))
        tk.Label(top, text="STATIE DE POMPARE  -  Panou de comanda",
                 bg=C_BG, fg=C_ACCENT, font=("Segoe UI", 16, "bold")).pack(side="left")
        self.lbl_conn = tk.Label(top, text="● deconectat", bg=C_BG, fg=C_OFF,
                                 font=("Segoe UI", 10, "bold"))
        self.lbl_conn.pack(side="right")

        # Banner alarme
        self.lbl_alarma = tk.Label(self.root, text="", bg=C_BG, fg=C_ALARM,
                                   font=("Segoe UI", 11, "bold"))
        self.lbl_alarma.pack(fill="x", padx=12)

        corp = tk.Frame(self.root, bg=C_BG)
        corp.pack(fill="both", expand=True, padx=12, pady=8)

        # ---- Stanga: desenul procesului ----
        stanga = tk.Frame(corp, bg=C_PANEL, bd=0, highlightthickness=0)
        stanga.pack(side="left", fill="both", expand=True, padx=(0, 8))
        self.canvas = tk.Canvas(stanga, bg=C_PANEL, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True, padx=10, pady=10)

        # ---- Dreapta: controale + valori ----
        dreapta = tk.Frame(corp, bg=C_PANEL, width=300)
        dreapta.pack(side="right", fill="y")
        dreapta.pack_propagate(False)

        def titlu(text):
            tk.Label(dreapta, text=text, bg=C_PANEL, fg=C_ACCENT,
                     font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=14, pady=(12, 2))

        # Valori masurate
        titlu("VALORI MASURATE")
        self.lbl_nivel = tk.Label(dreapta, text="Nivel:  -- %", bg=C_PANEL, fg=C_TEXT,
                                  font=("Consolas", 13))
        self.lbl_nivel.pack(anchor="w", padx=18)
        self.lbl_temp = tk.Label(dreapta, text="Temp:   -- °C", bg=C_PANEL, fg=C_TEXT,
                                 font=("Consolas", 13))
        self.lbl_temp.pack(anchor="w", padx=18)
        self.lbl_pompa = tk.Label(dreapta, text="Pompa:  --", bg=C_PANEL, fg=C_TEXT,
                                  font=("Consolas", 13))
        self.lbl_pompa.pack(anchor="w", padx=18)

        # Regim de lucru
        titlu("REGIM DE LUCRU")
        self.var_mod = tk.StringVar(value="auto")
        rframe = tk.Frame(dreapta, bg=C_PANEL)
        rframe.pack(anchor="w", padx=14)
        tk.Radiobutton(rframe, text="Automat", variable=self.var_mod, value="auto",
                       command=self._schimba_mod, bg=C_PANEL, fg=C_TEXT,
                       selectcolor=C_BG, activebackground=C_PANEL).pack(side="left")
        tk.Radiobutton(rframe, text="Manual", variable=self.var_mod, value="manual",
                       command=self._schimba_mod, bg=C_PANEL, fg=C_TEXT,
                       selectcolor=C_BG, activebackground=C_PANEL).pack(side="left")

        # Setpoint (regim automat)
        titlu("SETPOINT NIVEL (auto)")
        self.scl_setpoint = tk.Scale(dreapta, from_=0, to=100, orient="horizontal",
                                     bg=C_PANEL, fg=C_TEXT, troughcolor=C_BG,
                                     highlightthickness=0, command=self._set_setpoint)
        self.scl_setpoint.set(60)
        self.scl_setpoint.pack(fill="x", padx=14)

        # Vana de evacuare
        titlu("VANA EVACUARE (%)")
        self.scl_valve = tk.Scale(dreapta, from_=0, to=100, orient="horizontal",
                                  bg=C_PANEL, fg=C_TEXT, troughcolor=C_BG,
                                  highlightthickness=0, command=self._set_valve)
        self.scl_valve.set(20)
        self.scl_valve.pack(fill="x", padx=14)

        # Pompa (manual)
        titlu("POMPA (regim manual)")
        bframe = tk.Frame(dreapta, bg=C_PANEL)
        bframe.pack(anchor="w", padx=14, pady=4)
        tk.Button(bframe, text="PORNIRE", width=9, command=lambda: self._set_pompa(True),
                  bg=C_OK, fg="#06210f", relief="flat",
                  font=("Segoe UI", 9, "bold")).pack(side="left", padx=4)
        tk.Button(bframe, text="OPRIRE", width=9, command=lambda: self._set_pompa(False),
                  bg=C_ALARM, fg="#2a0606", relief="flat",
                  font=("Segoe UI", 9, "bold")).pack(side="left", padx=4)

    # ---------------- Retea (comunicarea cu procesul) ----------------
    def _conecteaza(self):
        threading.Thread(target=self._bucla_receptie, daemon=True).start()

    def _bucla_receptie(self):
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.connect((HOST, PORT))
            self.conectat = True
            buffer = ""
            while True:
                date = self.sock.recv(4096)
                if not date:
                    break
                buffer += date.decode("utf-8")
                while "\n" in buffer:
                    linie, buffer = buffer.split("\n", 1)
                    if linie.strip():
                        try:
                            self.stare = json.loads(linie)
                        except ValueError:
                            pass
        except Exception as e:
            print("[hmi] Eroare conexiune:", e)
        finally:
            self.conectat = False

    def _trimite(self, comanda):
        if self.conectat and self.sock:
            try:
                self.sock.sendall((json.dumps(comanda) + "\n").encode("utf-8"))
            except Exception as e:
                print("[hmi] Eroare trimitere:", e)

    # ---------------- Comenzi de la utilizator ----------------
    def _schimba_mod(self):
        self._trimite({"cmd": "set", "mode": self.var_mod.get()})

    def _set_setpoint(self, val):
        self._trimite({"cmd": "set", "setpoint": float(val)})

    def _set_valve(self, val):
        self._trimite({"cmd": "set", "valve": int(float(val))})

    def _set_pompa(self, pornit):
        self._trimite({"cmd": "set", "pump": pornit})

    # ---------------- Redesenare periodica ----------------
    def _actualizeaza_periodic(self):
        self._deseneaza()
        self.root.after(150, self._actualizeaza_periodic)

    def _deseneaza(self):
        # Stare conexiune
        if self.conectat:
            self.lbl_conn.config(text="● conectat", fg=C_OK)
        else:
            self.lbl_conn.config(text="● deconectat", fg=C_OFF)

        if not self.stare:
            return

        nivel = self.stare.get("level", 0)
        temp = self.stare.get("temp", 0)
        pompa = self.stare.get("pump", False)
        alarme = self.stare.get("alarms", [])

        self.istoric_nivel.append(nivel)

        # Valori text
        self.lbl_nivel.config(text=f"Nivel:  {nivel:5.1f} %")
        self.lbl_temp.config(text=f"Temp:   {temp:5.1f} °C")
        self.lbl_pompa.config(text=f"Pompa:  {'PORNITA' if pompa else 'oprita'}",
                              fg=C_OK if pompa else C_TEXT)

        # Banner alarme
        if alarme:
            self.lbl_alarma.config(text="⚠ ALARMA:  " + "   |   ".join(alarme))
        else:
            self.lbl_alarma.config(text="")

        self._deseneaza_proces(nivel, pompa)

    def _deseneaza_proces(self, nivel, pompa):
        c = self.canvas
        c.delete("all")
        w = c.winfo_width()
        h = c.winfo_height()
        if w < 10 or h < 10:
            return

        # Rezervorul
        tx, ty = int(w * 0.30), int(h * 0.12)
        tw, th = int(w * 0.34), int(h * 0.62)
        # apa (de jos in sus)
        apa_h = int(th * (nivel / 100.0))
        c.create_rectangle(tx, ty + th - apa_h, tx + tw, ty + th,
                           fill=C_WATER, outline="")
        # peretii rezervorului
        c.create_rectangle(tx, ty, tx + tw, ty + th, outline=C_TEXT, width=3)
        # marcaj setpoint
        sp = self.stare.get("setpoint", 0)
        spy = ty + th - int(th * (sp / 100.0))
        c.create_line(tx - 8, spy, tx + tw + 8, spy, fill="#ffd166", dash=(4, 3))
        c.create_text(tx + tw + 40, spy, text=f"SP {sp:.0f}%", fill="#ffd166",
                      font=("Consolas", 9))

        # Conducta + pompa (stanga sus)
        py = ty + 10
        c.create_line(tx - 70, py, tx, py, fill=C_TEXT, width=4)
        cul_pompa = C_OK if pompa else C_OFF
        c.create_oval(tx - 95, py - 16, tx - 63, py + 16, fill=cul_pompa, outline=C_TEXT)
        c.create_text(tx - 79, py + 30, text="POMPA", fill=C_TEXT, font=("Consolas", 8))

        # Vana de evacuare (jos)
        valve = self.stare.get("valve", 0)
        vy = ty + th - 6
        c.create_line(tx + tw, vy, tx + tw + 60, vy, fill=C_TEXT, width=4)
        c.create_text(tx + tw + 90, vy, text=f"VANA {valve}%", fill=C_TEXT,
                      font=("Consolas", 8))

        # Eticheta nivel mare
        c.create_text(tx + tw // 2, ty + th + 28, text=f"{nivel:.0f} %",
                      fill=C_ACCENT, font=("Segoe UI", 22, "bold"))

        # Grafic de tendinta jos
        gy0 = int(h * 0.82)
        gh = int(h * 0.15)
        c.create_text(20, gy0 - 12, text="Tendinta nivel:", fill=C_TEXT,
                      anchor="w", font=("Consolas", 9))
        c.create_rectangle(20, gy0, w - 20, gy0 + gh, outline=C_OFF)
        puncte = list(self.istoric_nivel)
        if len(puncte) > 1:
            gw = (w - 40)
            pas = gw / max(1, len(puncte) - 1)
            coords = []
            for i, v in enumerate(puncte):
                x = 20 + i * pas
                y = gy0 + gh - (v / 100.0) * gh
                coords += [x, y]
            c.create_line(*coords, fill=C_ACCENT, width=2)


if __name__ == "__main__":
    root = tk.Tk()
    HMI(root)
    root.mainloop()
