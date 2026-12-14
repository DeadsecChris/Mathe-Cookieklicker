"""
Mathecookie starten.

    python start.py

Startet nur, richtet nichts ein (Konvention im Unibrain):
  1. prüft, ob einrichten.py schon gelaufen ist (.venv, Pakete, Datenbank mit allen Tabellen)
  2. startet den Webserver (FastAPI)
  3. öffnet die Anmeldeseite im Browser

Die Datenbank (SQLite) ist nur eine Datei und muss nicht extra gestartet werden.

Beenden: Strg+C in diesem Fenster.
"""

import os
import socket
import sqlite3
import subprocess
import sys
import time
import webbrowser
from pathlib import Path

import einstellungen

ORDNER = Path(__file__).resolve().parent
VENV = ORDNER / ".venv"
DATENBANK = ORDNER / einstellungen.DATENBANK_DATEI


def venv_python() -> Path:
    if os.name == "nt":
        return VENV / "Scripts" / "python.exe"
    return VENV / "bin" / "python"


def abbrechen(grund: str):
    print(f"\nFEHLER: {grund}")
    input("\nEnter zum Schließen ...")
    sys.exit(1)


def port_offen(host: str, port: int) -> bool:
    try:
        with socket.create_connection((host, port), timeout=0.5):
            return True
    except OSError:
        return False


def warten_auf_port(host: str, port: int, sekunden: float) -> bool:
    ende = time.time() + sekunden
    while time.time() < ende:
        if port_offen(host, port):
            return True
        time.sleep(0.3)
    return False


def pruefe_einrichtung():
    if not venv_python().exists():
        abbrechen("Die virtuelle Umgebung .venv fehlt. Bitte zuerst ausführen:  python einrichten.py")
    test = subprocess.run(
        [str(venv_python()), "-c", "import fastapi, uvicorn"],
        capture_output=True,
    )
    if test.returncode != 0:
        abbrechen("Es fehlen Pakete in .venv. Bitte ausführen:  python einrichten.py")
    if not DATENBANK.exists():
        abbrechen(f"Die Datenbank {DATENBANK} fehlt. Bitte ausführen:  python einrichten.py")
    with sqlite3.connect(DATENBANK) as verbindung:
        tabellen = {zeile[0] for zeile in verbindung.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
    fehlend = {"spieler", "spielstand", "stufe", "rang", "verlauf"} - tabellen
    if fehlend:
        abbrechen(f"In der Datenbank fehlen Tabellen ({', '.join(sorted(fehlend))}). Bitte ausführen:  python einrichten.py")


def server_starten():
    host, port = einstellungen.SERVER_HOST, einstellungen.SERVER_PORT
    if port_offen(host, port):
        abbrechen(f"Port {port} ist schon belegt. Läuft Mathecookie schon in einem anderen Fenster?")
    print("Starte Webserver ...")
    prozess = subprocess.Popen(
        [str(venv_python()), "-m", "uvicorn", "app.main:erstelle_app", "--factory",
         "--host", host, "--port", str(port)],
        cwd=str(ORDNER),
    )
    if not warten_auf_port(host, port, 20):
        prozess.terminate()
        abbrechen("Der Webserver ist nicht gestartet. Die Fehlermeldung steht oben.")
    return prozess


def main():
    print("=== Mathecookie ===")
    pruefe_einrichtung()
    server = server_starten()

    adresse = f"http://{einstellungen.SERVER_HOST}:{einstellungen.SERVER_PORT}/"
    print(f"\nMathecookie läuft: {adresse}")
    print("Beenden mit Strg+C.\n")
    webbrowser.open(adresse)

    try:
        server.wait()
    except KeyboardInterrupt:
        print("\nBeende Mathecookie ...")
    finally:
        server.terminate()


if __name__ == "__main__":
    main()
