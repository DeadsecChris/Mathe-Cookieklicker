"""Die SQLite-Datei: Verbindung öffnen und alle Tabellen anlegen.

Fünf Tabellen:
  spieler     wer darf sich anmelden (Benutzername, Passwort-Hash)
  spielstand  der Spielstand dazu, über spieler_id mit spieler verknüpft (1:1)
  stufe       die Schwierigkeitsgrade: ab wie vielen gelösten Aufgaben, Zahlenbereich, Rechenzeichen
  rang        der Rangname je Stufe, über stufe mit stufe verknüpft (1:1)
  verlauf     für beantwortete Aufgaben eines Spielers (1:n). Vom Lehrer verlangt,
              bleibt aber leer: das Spiel schreibt (noch) nichts hinein.

Für jeden Zugriff wird eine eigene Verbindung geöffnet und wieder geschlossen.
Das ist nötig, weil FastAPI die Anfragen in mehreren Threads bearbeitet und
eine sqlite3-Verbindung nur in dem Thread benutzt werden darf, der sie geöffnet hat.
"""

import sqlite3
from contextlib import closing
from pathlib import Path

import einstellungen

PROJEKTORDNER = Path(__file__).resolve().parent.parent.parent

TABELLEN = """
CREATE TABLE IF NOT EXISTS spieler (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    benutzername  TEXT    NOT NULL UNIQUE,
    passwort_hash TEXT    NOT NULL
);

CREATE TABLE IF NOT EXISTS spielstand (
    spieler_id          INTEGER PRIMARY KEY REFERENCES spieler(id) ON DELETE CASCADE,
    cookies             INTEGER NOT NULL DEFAULT 0,
    cookies_pro_klick   INTEGER NOT NULL,
    geloeste_aufgaben   INTEGER NOT NULL DEFAULT 0,
    erleuchtet          INTEGER NOT NULL DEFAULT 0,   -- 0 = nein, 1 = ja (SQLite kennt kein Boolean)
    aufgabe_zahlen      TEXT,      -- offene Aufgabe, z. B. '["12.5", "3.7"]'; alle vier leer = keine Aufgabe offen
    aufgabe_operationen TEXT,      -- z. B. '["+"]'
    aufgabe_loesung     TEXT,      -- z. B. '16.2' (als Text, damit Kommazahlen exakt bleiben)
    aufgabe_stufe       INTEGER REFERENCES stufe(nummer)
);

CREATE TABLE IF NOT EXISTS stufe (
    nummer        INTEGER PRIMARY KEY,         -- 1, 2, 3 ... ohne Lücke
    ab_geloest    INTEGER NOT NULL UNIQUE,     -- ab so vielen richtig gelösten Aufgaben (Stufe 1: 0)
    zahlen_von    INTEGER NOT NULL,
    zahlen_bis    INTEGER NOT NULL,
    operationen   TEXT    NOT NULL,            -- erlaubte Rechenzeichen, z. B. '+-*/'
    anzahl_zahlen INTEGER NOT NULL,
    CHECK (zahlen_von <= zahlen_bis),
    CHECK (anzahl_zahlen >= 2)
);

CREATE TABLE IF NOT EXISTS rang (
    stufe INTEGER PRIMARY KEY REFERENCES stufe(nummer) ON DELETE CASCADE,
    name  TEXT    NOT NULL
);

CREATE TABLE IF NOT EXISTS verlauf (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    spieler_id INTEGER NOT NULL REFERENCES spieler(id) ON DELETE CASCADE,
    stufe      INTEGER REFERENCES stufe(nummer),
    aufgabe    TEXT    NOT NULL,           -- wie angezeigt, z. B. '7 + 4 = ?'
    antwort    TEXT    NOT NULL,           -- was der Spieler eingegeben hat
    loesung    TEXT    NOT NULL,
    richtig    INTEGER NOT NULL,           -- 0 = falsch, 1 = richtig
    zeitpunkt  TEXT    NOT NULL DEFAULT (datetime('now', 'localtime'))
);
"""


def lokale_datei() -> Path:
    """Pfad der Datenbank aus den Einstellungen. Fehlt die Datei, Hinweis auf einrichten.py."""
    datei = PROJEKTORDNER / einstellungen.DATENBANK_DATEI
    if not datei.exists():
        # Nicht einfach eine leere Datei anlegen lassen, das macht einrichten.py.
        raise FileNotFoundError(f"Datenbank {datei} fehlt. Bitte zuerst ausführen:  python einrichten.py")
    return datei


def verbinden(datei) -> sqlite3.Connection:
    verbindung = sqlite3.connect(datei)
    verbindung.row_factory = sqlite3.Row             # Spalten über ihren Namen lesen: zeile["cookies"]
    verbindung.execute("PRAGMA foreign_keys = ON")   # Fremdschlüssel prüfen (bei SQLite sonst aus)
    return verbindung


def tabellen_anlegen(datei):
    """Wird nur von einrichten.py aufgerufen. Vorhandene Tabellen und Einträge bleiben unverändert."""
    from app.datenbank.rang_repository import RangRepository
    from app.datenbank.stufen_repository import StufenRepository

    datei = Path(datei)
    datei.parent.mkdir(parents=True, exist_ok=True)
    with closing(verbinden(datei)) as verbindung:
        verbindung.executescript(TABELLEN)
    StufenRepository(datei).standardwerte_eintragen()   # zuerst die Stufen, rang verweist darauf
    RangRepository(datei).standardnamen_eintragen()
