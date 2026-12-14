"""Liest und schreibt Spieler in den Tabellen spieler und spielstand (siehe datenbank.py)."""

import json
import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Optional

from app.datenbank.datenbank import lokale_datei, verbinden
from app.logik.spieler import Spieler


class SpielerRepository:
    def __init__(self, datei):
        self.datei = Path(datei)

    @classmethod
    def mit_lokaler_datenbank(cls) -> "SpielerRepository":
        return cls(lokale_datei())

    def _verbinden(self) -> sqlite3.Connection:
        return verbinden(self.datei)

    # ------------------------------------------------------------------ Lesen

    def laden(self, benutzername: str) -> Optional[Spieler]:
        with closing(self._verbinden()) as verbindung:
            zeile = verbindung.execute(
                """
                SELECT spieler.benutzername, spieler.passwort_hash, spielstand.*
                FROM spieler
                JOIN spielstand ON spielstand.spieler_id = spieler.id
                WHERE spieler.benutzername = ?
                """,
                (benutzername,),
            ).fetchone()
        return self._spieler_aus_zeile(zeile) if zeile else None

    # ------------------------------------------------------------------ Schreiben

    def neu_anlegen(self, spieler: Spieler):
        with closing(self._verbinden()) as verbindung:
            with verbindung:   # Transaktion: beide INSERTs oder keiner (commit bzw. rollback)
                cursor = verbindung.execute(
                    "INSERT INTO spieler (benutzername, passwort_hash) VALUES (?, ?)",
                    (spieler.benutzername, spieler.passwort_hash),
                )
                verbindung.execute(
                    """
                    INSERT INTO spielstand (cookies, cookies_pro_klick, geloeste_aufgaben, erleuchtet,
                                            aufgabe_zahlen, aufgabe_operationen, aufgabe_loesung, aufgabe_stufe,
                                            spieler_id)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (*self._spielstand_werte(spieler), cursor.lastrowid),
                )

    def speichern(self, spieler: Spieler):
        with closing(self._verbinden()) as verbindung:
            with verbindung:
                verbindung.execute(
                    """
                    UPDATE spielstand
                    SET cookies = ?, cookies_pro_klick = ?, geloeste_aufgaben = ?, erleuchtet = ?,
                        aufgabe_zahlen = ?, aufgabe_operationen = ?, aufgabe_loesung = ?, aufgabe_stufe = ?
                    WHERE spieler_id = (SELECT id FROM spieler WHERE benutzername = ?)
                    """,
                    (*self._spielstand_werte(spieler), spieler.benutzername),
                )

    # ------------------------------------------------------------------ Umwandeln Spieler <-> Tabellenzeile

    @staticmethod
    def _spielstand_werte(spieler: Spieler) -> tuple:
        """Die Spalten von spielstand (ohne spieler_id) in der Reihenfolge der SQL-Befehle oben."""
        daten = spieler.als_dict()
        aufgabe = daten["offene_aufgabe"]
        return (
            daten["cookies"],
            daten["cookies_pro_klick"],
            daten["geloeste_aufgaben"],
            int(daten["erleuchtet"]),
            json.dumps(aufgabe["zahlen"]) if aufgabe else None,
            json.dumps(aufgabe["operationen"]) if aufgabe else None,
            aufgabe["loesung"] if aufgabe else None,
            aufgabe["stufe"] if aufgabe else None,
        )

    @staticmethod
    def _spieler_aus_zeile(zeile: sqlite3.Row) -> Spieler:
        offene_aufgabe = None
        if zeile["aufgabe_loesung"] is not None:
            offene_aufgabe = {
                "zahlen": json.loads(zeile["aufgabe_zahlen"]),
                "operationen": json.loads(zeile["aufgabe_operationen"]),
                "loesung": zeile["aufgabe_loesung"],
                "stufe": zeile["aufgabe_stufe"],
            }
        return Spieler.aus_dict({
            "benutzername": zeile["benutzername"],
            "passwort_hash": zeile["passwort_hash"],
            "cookies": zeile["cookies"],
            "cookies_pro_klick": zeile["cookies_pro_klick"],
            "geloeste_aufgaben": zeile["geloeste_aufgaben"],
            "offene_aufgabe": offene_aufgabe,
            "erleuchtet": bool(zeile["erleuchtet"]),
        })
