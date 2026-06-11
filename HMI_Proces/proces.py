#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
proces.py  -  Simulatorul de proces (rolul unui PLC / instalatie reala).

Modeleaza o STATIE DE POMPARE cu rezervor:
    - o pompa umple rezervorul,
    - o vana (valve) il goleste,
    - se masoara nivelul (%) si temperatura apei.

Procesul ruleaza independent si expune un server TCP (localhost:5020).
Interfata grafica (hmi.py) se conecteaza ca un client SCADA:
    - primeste continuu telemetria (stare) in format JSON,
    - trimite comenzi (pornire/oprire pompa, vana, regim auto/manual, setpoint).

Comunicarea se face prin mesaje JSON delimitate de linie noua (\\n).
Rulati intai acest fisier, apoi hmi.py.
"""

import socket
import threading
import json
import time

HOST = "127.0.0.1"
PORT = 5020

# --- Starea procesului (partajata, protejata de un lacat) ---
lock = threading.Lock()
state = {
    "level": 35.0,        # nivelul in rezervor, %
    "temp": 22.0,         # temperatura apei, grade C
    "pump": False,        # pompa pornita/oprita
    "valve": 20,          # deschiderea vanei de evacuare, %
    "mode": "auto",       # "auto" sau "manual"
    "setpoint": 60.0,     # nivelul tinta in regim automat, %
    "alarms": []          # lista de alarme active
}

running = True


def bucla_proces():
    """Bucla fizica a procesului (ruleaza la ~10 Hz)."""
    global running
    while running:
        with lock:
            # Regim automat: controler bang-bang care mentine nivelul la setpoint
            if state["mode"] == "auto":
                if state["level"] < state["setpoint"] - 2:
                    state["pump"] = True
                elif state["level"] > state["setpoint"] + 2:
                    state["pump"] = False

            # Bilantul de masa: intrare (pompa) - iesire (vana)
            intrare = 1.2 if state["pump"] else 0.0
            iesire = 0.9 * (state["valve"] / 100.0)
            state["level"] += (intrare - iesire)

            # Limitare 0..100
            if state["level"] > 100:
                state["level"] = 100.0
            if state["level"] < 0:
                state["level"] = 0.0

            # Model simplu de temperatura: pompa incalzeste usor, altfel se raceste spre 22
            if state["pump"]:
                state["temp"] += 0.03
            else:
                state["temp"] += (22.0 - state["temp"]) * 0.01

            # Generarea alarmelor
            alarme = []
            if state["level"] >= 95:
                alarme.append("NIVEL INALT (risc de preaplin)")
            if state["level"] <= 8:
                alarme.append("NIVEL SCAZUT (risc functionare in gol)")
            if state["temp"] >= 35:
                alarme.append("TEMPERATURA RIDICATA")
            state["alarms"] = alarme

        time.sleep(0.1)


def trateaza_comanda(linie):
    """Aplica o comanda primita de la interfata (un sir JSON)."""
    try:
        cmd = json.loads(linie)
    except ValueError:
        return
    if cmd.get("cmd") != "set":
        return
    with lock:
        if "pump" in cmd and state["mode"] == "manual":
            state["pump"] = bool(cmd["pump"])
        if "valve" in cmd:
            state["valve"] = max(0, min(100, int(cmd["valve"])))
        if "mode" in cmd and cmd["mode"] in ("auto", "manual"):
            state["mode"] = cmd["mode"]
        if "setpoint" in cmd:
            state["setpoint"] = max(0.0, min(100.0, float(cmd["setpoint"])))


def deserveste_client(conn, addr):
    """Pentru fiecare client: trimite telemetria si citeste comenzile."""
    print(f"[proces] Client conectat: {addr}")
    conn.settimeout(0.15)
    buffer = ""
    try:
        while running:
            # 1. Trimite starea curenta (telemetrie)
            with lock:
                mesaj = json.dumps(state) + "\n"
            conn.sendall(mesaj.encode("utf-8"))

            # 2. Citeste eventualele comenzi sosite
            try:
                date = conn.recv(4096)
                if not date:
                    break
                buffer += date.decode("utf-8")
                while "\n" in buffer:
                    linie, buffer = buffer.split("\n", 1)
                    if linie.strip():
                        trateaza_comanda(linie.strip())
            except socket.timeout:
                pass

            time.sleep(0.15)
    except (ConnectionResetError, BrokenPipeError):
        pass
    finally:
        conn.close()
        print(f"[proces] Client deconectat: {addr}")


def main():
    global running
    threading.Thread(target=bucla_proces, daemon=True).start()

    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind((HOST, PORT))
    srv.listen(5)
    print(f"[proces] Simulator pornit pe {HOST}:{PORT}. Astept interfata (hmi.py)...")

    try:
        while True:
            conn, addr = srv.accept()
            threading.Thread(target=deserveste_client, args=(conn, addr), daemon=True).start()
    except KeyboardInterrupt:
        print("\n[proces] Oprire.")
    finally:
        running = False
        srv.close()


if __name__ == "__main__":
    main()
