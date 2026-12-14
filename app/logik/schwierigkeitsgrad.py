"""Ein Schwierigkeitsgrad (eine Stufe) und die Auswahl der passenden Stufe."""

from dataclasses import dataclass

import einstellungen


@dataclass(frozen=True)
class Schwierigkeitsgrad:
    """Legt fest, wie eine Rechenaufgabe einer Stufe aussehen darf."""

    nummer: int
    ab_geloest: int
    zahlen_von: int
    zahlen_bis: int
    operationen: tuple
    anzahl_zahlen: int

    @property
    def negativ_erlaubt(self) -> bool:
        return self.nummer >= einstellungen.NEGATIV_AB_STUFE

    @property
    def komma_erlaubt(self) -> bool:
        return self.nummer >= einstellungen.KOMMA_AB_STUFE


class Stufenliste:
    """Alle Stufen (aus der Tabelle stufe). Wählt die Stufe passend zu den gelösten Aufgaben."""

    def __init__(self, stufen_daten=None):
        if stufen_daten is None:   # ohne Angabe (z. B. in Tests): die Startwerte der Datenbank
            from app.datenbank.standardwerte import STANDARD_STUFEN
            stufen_daten = STANDARD_STUFEN
        self._stufen = [
            Schwierigkeitsgrad(
                nummer=index + 1,
                ab_geloest=eintrag["ab_geloest"],
                zahlen_von=eintrag["zahlen_von"],
                zahlen_bis=eintrag["zahlen_bis"],
                operationen=tuple(eintrag["operationen"]),
                anzahl_zahlen=eintrag["anzahl_zahlen"],
            )
            for index, eintrag in enumerate(stufen_daten)
        ]
        self._pruefen(stufen_daten)

    def _pruefen(self, stufen_daten):
        """Fehler in der Tabelle stufe gleich beim Start melden statt mitten im Spiel."""
        if not self._stufen:
            raise ValueError("Die Tabelle stufe ist leer. Bitte  python einrichten.py  ausführen.")
        if self._stufen[0].ab_geloest != 0:
            raise ValueError("Tabelle stufe: Stufe 1 muss ab_geloest = 0 haben.")
        for index, eintrag in enumerate(stufen_daten):
            if eintrag.get("nummer", index + 1) != index + 1:
                raise ValueError(f"Tabelle stufe: Die Nummern müssen 1, 2, 3 ... ohne Lücke sein (bei {eintrag.get('nummer')}).")
        for vorher, stufe in zip(self._stufen, self._stufen[1:]):
            if stufe.ab_geloest <= vorher.ab_geloest:
                raise ValueError(f"Tabelle stufe: ab_geloest muss steigen (Stufe {stufe.nummer}).")
        for stufe in self._stufen:
            if not stufe.operationen:
                raise ValueError(f"Tabelle stufe: Stufe {stufe.nummer} hat keine Rechenzeichen (+ - * /).")

    @property
    def anzahl(self) -> int:
        return len(self._stufen)

    def stufe_fuer(self, geloeste_aufgaben: int) -> Schwierigkeitsgrad:
        """Höchste Stufe, deren Schwelle schon erreicht ist."""
        passende = self._stufen[0]
        for stufe in self._stufen:
            if geloeste_aufgaben >= stufe.ab_geloest:
                passende = stufe
        return passende

    def naechste_stufe(self, stufe: Schwierigkeitsgrad):
        """Die Stufe nach der angegebenen oder None, wenn es die höchste ist."""
        if stufe.nummer < len(self._stufen):
            return self._stufen[stufe.nummer]
        return None
