# Mathecookie

Cookie-Clicker mit Matheaufgaben (Schul-Miniprojekt Programmieren).
Klick auf den Cookie, kauf dir Rechenaufgaben und bekomm für richtige Antworten mehr Cookies pro Klick.

Spiellogik und Entscheidungen: `Obsidian_Vault/Schule/Programmieren/Programmieren_Miniprojekt/Spiellogik.md` im Unibrain.

## Schnellstart für neue Spieler

1. **Python installieren** (3.10 oder neuer): https://www.python.org/downloads/
   Unter Windows beim Installieren den Haken bei „Add Python to PATH“ setzen.
2. **Projekt herunterladen**: oben auf GitHub „Code“ → „Download ZIP“ und entpacken
   (oder `git clone https://github.com/DeadsecChris/Mathe-Cookieklicker.git`).
3. **Ordner in VS Code öffnen** (Datei → Ordner öffnen) und im Terminal einmalig ausführen:
   ```
   python einrichten.py
   ```
   Am Ende sollte „Fertig.“ stehen. Die Datenbank (SQLite) muss nicht extra installiert werden, sie ist in Python eingebaut.
4. **Spiel starten**:
   ```
   python start.py
   ```
   Der Browser öffnet sich mit http://127.0.0.1:8000. Dort ein Konto registrieren und losklicken.
   Beenden mit Strg+C im Terminal.

Ohne VS Code geht es genauso in einer Eingabeaufforderung, die im Projektordner geöffnet ist.

## Voraussetzungen

- Python 3.10 oder neuer (bringt SQLite schon mit)
- optional zum Hineinschauen in die Datenbank: „DB Browser for SQLite“ (https://sqlitebrowser.org)

## Einrichten (einmalig)

```
python einrichten.py
```

Legt `.venv` an, installiert die Pakete aus `requirements.txt` und legt die SQLite-Datenbank `daten/mathecookie.db` mit den Tabellen `spieler`, `spielstand`, `stufe`, `rang` und `verlauf` an.

## Starten

```
python start.py
```

Startet den Webserver und öffnet http://127.0.0.1:8000 im Browser.
Beenden mit Strg+C.

## Werte anpassen

Die meisten Spielwerte (Preise, Zuwachs, Komma/Negativ-Regeln, Passwort-Regel, Klickschutz) stehen in **`einstellungen.py`**.
Die **Stufen** (ab wie vielen gelösten Aufgaben, Zahlenbereich, Rechenzeichen) und die **Rangnamen** stehen in der Datenbank,
Tabellen `stufe` und `rang` (z. B. mit „DB Browser for SQLite“ ändern, danach neu starten).
Wert ändern, speichern, `start.py` neu starten.

## Aufbau

```
start.py                  startet alles (richtet nichts ein)
einrichten.py             einmalige Einrichtung
einstellungen.py          alle einstellbaren Werte
app/
  main.py                 FastAPI-App, baut alles zusammen
  sitzungen.py            wer ist angemeldet
  abhaengigkeiten.py      angemeldeten Spieler für die Routen laden
  routen/                 dünne Routen: seiten.py, konto.py, spiel.py
  logik/                  Spiellogik in Klassen
    spieler.py            Spielstand (Klasse Spieler)
    rechenaufgabe.py      eine Aufgabe, Antwort prüfen
    schwierigkeitsgrad.py Stufen
    aufgaben_generator.py zufällige Aufgaben je Stufe
    shop.py               Kaufpreis
    rang_system.py        Ränge (bleiben, wenn einmal erreicht)
    erleuchtung.py        Easteregg: Zahl der Erleuchtung
    klick_pruefer.py      Schutz gegen Auto-Klicker
    benutzerverwaltung.py Registrieren, Anmelden, Passwort-Hash
    spiel.py              Spielablauf (verbindet alles)
  datenbank/
    datenbank.py          Verbindung und alle Tabellen (spieler, spielstand, stufe, rang, verlauf)
    standardwerte.py      Startwerte für die Tabellen stufe und rang
    spieler_repository.py Spieler laden und speichern, Verlauf
    stufen_repository.py  Stufen laden
    rang_repository.py    Rangnamen laden
daten/mathecookie.db      die Datenbank (wird von einrichten.py angelegt)
static/                   HTML, CSS, JavaScript, Cookie-Bild
tests/                    python -m unittest
```
