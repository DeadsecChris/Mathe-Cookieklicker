"""Liest die Stufen (Schwierigkeitsgrade) aus der Tabelle stufe.

Die Werte kann man direkt in der Datenbank ändern (z. B. mit "DB Browser for SQLite").
Danach Mathecookie neu starten, die Stufen werden beim Start einmal geladen.
"""

from contextlib import closing

from app.datenbank.datenbank import lokale_datei, verbinden
from app.datenbank.standardwerte import STANDARD_STUFEN


class StufenRepository:
    def __init__(self, datei):
        self.datei = datei

    @classmethod
    def mit_lokaler_datenbank(cls) -> "StufenRepository":
        return cls(lokale_datei())

    def alle(self) -> list:
        """Alle Stufen nach Nummer sortiert, im selben Format wie STANDARD_STUFEN."""
        with closing(verbinden(self.datei)) as verbindung:
            zeilen = verbindung.execute(
                "SELECT nummer, ab_geloest, zahlen_von, zahlen_bis, operationen, anzahl_zahlen "
                "FROM stufe ORDER BY nummer"
            ).fetchall()
        stufen = []
        for zeile in zeilen:
            stufe = dict(zeile)
            stufe["operationen"] = [zeichen for zeichen in stufe["operationen"] if zeichen in "+-*/"]   # "+-*" -> ["+", "-", "*"]
            stufen.append(stufe)
        return stufen

    def standardwerte_eintragen(self):
        """Fehlende Stufen mit den Standardwerten füllen. Selbst geänderte Werte bleiben (INSERT OR IGNORE)."""
        with closing(verbinden(self.datei)) as verbindung:
            with verbindung:
                verbindung.executemany(
                    "INSERT OR IGNORE INTO stufe (nummer, ab_geloest, zahlen_von, zahlen_bis, operationen, anzahl_zahlen) "
                    "VALUES (?, ?, ?, ?, ?, ?)",
                    [
                        (s["nummer"], s["ab_geloest"], s["zahlen_von"], s["zahlen_bis"],
                         "".join(s["operationen"]), s["anzahl_zahlen"])
                        for s in STANDARD_STUFEN
                    ],
                )
