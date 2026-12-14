"""Startwerte für eine neue Datenbank. einrichten.py trägt sie in die Tabellen stufe und rang ein.

Danach gelten die Werte in der Datenbank. Ändern geht z. B. mit "DB Browser for SQLite"
(danach start.py neu starten). Was hier steht, wird nur für fehlende Einträge benutzt,
selbst geänderte Werte in der Datenbank überschreibt einrichten.py nicht.
"""

# Tabelle stufe
#  nummer         : 1, 2, 3 ... ohne Lücke
#  ab_geloest     : ab so vielen RICHTIG gelösten Aufgaben gilt diese Stufe (erste Stufe: 0, dann aufsteigend)
#  zahlen_von/bis : Bereich der Zufallszahlen (beide Grenzen inklusive)
#  operationen    : erlaubte Rechenzeichen "+", "-", "*", "/" (in der Tabelle als Text, z. B. "+-*/")
#                   Geteilt-Aufgaben gehen IMMER glatt auf (keine Kommazahlen).
#  anzahl_zahlen  : wie viele Zahlen in einer Aufgabe vorkommen
STANDARD_STUFEN = [
    {"nummer": 1,  "ab_geloest": 0,  "zahlen_von": 1,    "zahlen_bis": 10,   "operationen": ["+"],                "anzahl_zahlen": 2},
    {"nummer": 2,  "ab_geloest": 5,  "zahlen_von": 1,    "zahlen_bis": 50,   "operationen": ["+", "-"],           "anzahl_zahlen": 2},
    {"nummer": 3,  "ab_geloest": 10, "zahlen_von": 1,    "zahlen_bis": 10,   "operationen": ["*"],                "anzahl_zahlen": 2},
    {"nummer": 4,  "ab_geloest": 20, "zahlen_von": 1,    "zahlen_bis": 20,   "operationen": ["*", "/"],           "anzahl_zahlen": 2},
    {"nummer": 5,  "ab_geloest": 30, "zahlen_von": -100, "zahlen_bis": 100,  "operationen": ["+", "-", "*"],      "anzahl_zahlen": 2},
    {"nummer": 6,  "ab_geloest": 40, "zahlen_von": -100, "zahlen_bis": 200,  "operationen": ["+", "-", "*", "/"], "anzahl_zahlen": 2},
    {"nummer": 7,  "ab_geloest": 50, "zahlen_von": -100, "zahlen_bis": 200,  "operationen": ["+", "-", "*", "/"], "anzahl_zahlen": 3},
    {"nummer": 8,  "ab_geloest": 60, "zahlen_von": -100, "zahlen_bis": 1000, "operationen": ["+", "-", "*", "/"], "anzahl_zahlen": 3},
    {"nummer": 9,  "ab_geloest": 70, "zahlen_von": -100, "zahlen_bis": 1000, "operationen": ["+", "-", "*", "/"], "anzahl_zahlen": 4},
    {"nummer": 10, "ab_geloest": 80, "zahlen_von": -100, "zahlen_bis": 1000, "operationen": ["+", "-", "*", "/"], "anzahl_zahlen": 4},
]

# Tabelle rang: {Stufennummer: Rangname}
STANDARD_RAENGE = {
    1: "Lehrling",
    2: "Krümelmonster",
    3: "Cookie-Schubser",
    4: "Cookie-Gelehrter",
    5: "Halbprofi",
    6: "Vollprofi",
    7: "Cookie-Meister",
    8: "Cookie-Großmeister",
    9: "Cookie-König",
    10: "Erleuchteter Cookie-Herrscher",
}
