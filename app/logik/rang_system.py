"""Ränge: Jede Stufe (Tabelle stufe) ist ein Rang.

Ab wann eine Stufe erreicht ist, steht in der Tabelle stufe (ab_geloest).
Die Namen der Ränge kommen aus der Tabelle rang und werden
beim Start als Wörterbuch {Stufennummer: Name} übergeben. So bleibt diese
Klasse ohne Datenbank testbar.

Man steigt mit richtig gelösten Aufgaben auf. Gelöste Aufgaben werden nie
weniger, deshalb sinkt der Rang nie (außer beim Zurücksetzen).
"""

from app.logik.schwierigkeitsgrad import Schwierigkeitsgrad, Stufenliste


class RangSystem:
    def __init__(self, stufenliste: Stufenliste = None, rangnamen: dict = None):
        self.stufenliste = stufenliste or Stufenliste()
        self.rangnamen = rangnamen or {}

    def name(self, stufe: Schwierigkeitsgrad) -> str:
        return self.rangnamen.get(stufe.nummer, f"Stufe {stufe.nummer}")

    def rang(self, geloeste_aufgaben: int) -> str:
        return self.name(self.stufenliste.stufe_fuer(geloeste_aufgaben))

    def naechster(self, geloeste_aufgaben: int):
        """(Rangname, ab wie vielen gelösten Aufgaben) des nächsten Rangs oder None."""
        stufe = self.stufenliste.stufe_fuer(geloeste_aufgaben)
        naechste = self.stufenliste.naechste_stufe(stufe)
        if naechste is None:
            return None
        return self.name(naechste), naechste.ab_geloest
