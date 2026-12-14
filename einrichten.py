"""
Mathecookie einrichten (einmalig bzw. nach Änderungen an requirements.txt).

    python einrichten.py

Macht:
  1. virtuelle Umgebung .venv anlegen (falls noch nicht da)
  2. Pakete aus requirements.txt installieren
  3. altes Paket pymongo entfernen (stammt aus der Zeit mit MongoDB)
  4. SQLite-Datenbank daten/mathecookie.db mit den Tabellen spieler, spielstand,
     stufe, rang und verlauf anlegen und Stufen und Rangnamen eintragen
     (vorhandene Tabellen, Spielstände und selbst geänderte Werte bleiben erhalten)

SQLite muss nicht installiert werden, das Modul sqlite3 gehört zu Python.
"""

import os
import subprocess
import sys
import venv
from pathlib import Path

import einstellungen
from app.datenbank.datenbank import tabellen_anlegen

ORDNER = Path(__file__).resolve().parent
VENV = ORDNER / ".venv"


def venv_python() -> Path:
    if os.name == "nt":
        return VENV / "Scripts" / "python.exe"
    return VENV / "bin" / "python"


def main():
    if sys.version_info < (3, 10):
        sys.exit("Mathecookie braucht Python 3.10 oder neuer.")

    if not venv_python().exists():
        print("1/4  Lege virtuelle Umgebung .venv an ...")
        venv.create(VENV, with_pip=True)
    else:
        print("1/4  Virtuelle Umgebung .venv ist schon da.")

    print("2/4  Installiere Pakete aus requirements.txt ...")
    subprocess.check_call([str(venv_python()), "-m", "pip", "install", "--upgrade", "pip", "-q"])
    subprocess.check_call([str(venv_python()), "-m", "pip", "install", "-r", str(ORDNER / "requirements.txt")])

    print("3/4  Entferne altes Paket pymongo (falls noch vorhanden) ...")
    subprocess.run([str(venv_python()), "-m", "pip", "uninstall", "-y", "-q", "pymongo", "dnspython"],
                   capture_output=True)

    datei = ORDNER / einstellungen.DATENBANK_DATEI
    print(f"4/4  Lege SQLite-Datenbank an: {datei}")
    tabellen_anlegen(datei)

    print("\nFertig. Starten mit:  python start.py")


if __name__ == "__main__":
    main()
