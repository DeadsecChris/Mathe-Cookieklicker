"""Liest die Rangnamen aus der Tabelle rang.

Die Namen kann man direkt in der Datenbank ändern (z. B. mit "DB Browser for SQLite").
Danach Mathecookie neu starten, die Namen werden beim Start einmal geladen.
"""

from contextlib import closing

from app.datenbank.datenbank import lokale_datei, verbinden
from app.datenbank.standardwerte import STANDARD_RAENGE

class RangRepository:
    def __init__(self, datei):
        self.datei = datei

    @classmethod
    def mit_lokaler_datenbank(cls) -> "RangRepository":
        return cls(lokale_datei())

    def alle(self) -> dict:
        """{Stufennummer: Rangname} für alle Einträge der Tabelle."""
        with closing(verbinden(self.datei)) as verbindung:
            zeilen = verbindung.execute("SELECT stufe, name FROM rang ORDER BY stufe").fetchall()
        return {zeile["stufe"]: zeile["name"] for zeile in zeilen}

    def standardnamen_eintragen(self):
        """Fehlende Stufen mit den Standardnamen füllen. Selbst geänderte Namen bleiben (INSERT OR IGNORE)."""
        with closing(verbinden(self.datei)) as verbindung:
            with verbindung:
                verbindung.executemany(
                    "INSERT OR IGNORE INTO rang (stufe, name) VALUES (?, ?)",
                    STANDARD_RAENGE.items(),
                )
