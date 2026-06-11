# Interacțiune Om-Mașină – Interfață grafică pentru un proces (SCADA/HMI)

Proiect pentru disciplina *Interacțiune Om-Mașină*: o interfață grafică care
**comunică cu un proces** printr-o conexiune TCP/IP, după modelul unui sistem
SCADA (interfață ↔ PLC/instalație).

## Tema: stație de pompare cu rezervor
- O **pompă** umple rezervorul, o **vană** îl golește.
- Se monitorizează **nivelul** (%) și **temperatura**.
- Regim **automat** (controler care menține un *setpoint*) sau **manual**.
- **Alarme** la nivel înalt/scăzut și temperatură ridicată.
- **Tendință** (grafic) a nivelului în timp.

## Fișiere
- `proces.py` – simulatorul procesului; rulează fizica și expune un server TCP (port 5020).
- `hmi.py`    – interfața grafică (Tkinter) care se conectează ca un client SCADA.

Cele două rulează ca **procese separate** și comunică prin mesaje JSON pe rețea –
exact separarea proces/interfață dintr-un sistem real.

## Rulare
Necesită doar Python 3 (Tkinter și socket sunt în biblioteca standard).
Pe Linux, dacă lipsește Tkinter: `sudo apt install python3-tk`.

```
# Terminal 1 – procesul:
python proces.py

# Terminal 2 – interfața:
python hmi.py
```

## Ce se demonstrează la prezentare
- Treci pe **Manual**, apasă PORNIRE → nivelul crește; OPRIRE → scade.
- Mărește **vana** → rezervorul se golește mai repede.
- Treci pe **Automat**, mută **setpoint-ul** → pompa pornește/oprește singură
  ca să mențină nivelul dorit (linia galbenă punctată = setpoint).
- Du nivelul spre maxim → apare banner-ul roșu de **alarmă**.

## Concepte de Interacțiune Om-Mașină ilustrate
Feedback vizual în timp real, comenzi directe, regim automat vs. manual,
setpoint, semnalizarea alarmelor, vizualizarea tendinței și separarea clară
dintre procesul controlat și interfața de operare.
