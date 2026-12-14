"""FastAPI-Anwendung: baut alle Teile zusammen.

Start über start.py (oder direkt: python -m uvicorn app.main:erstelle_app --factory).
"""

from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.datenbank.rang_repository import RangRepository
from app.datenbank.spieler_repository import SpielerRepository
from app.datenbank.stufen_repository import StufenRepository
from app.logik.spiel import Spiel
from app.routen import konto, seiten, spiel
from app.sitzungen import Sitzungsverwaltung

STATIC = Path(__file__).resolve().parent.parent / "static"


def erstelle_app(repository: SpielerRepository = None, rangnamen: dict = None, stufen: list = None) -> FastAPI:
    app = FastAPI(title="Mathecookie")
    app.state.repository = repository or SpielerRepository.mit_lokaler_datenbank()
    if rangnamen is None:   # Rangnamen einmal beim Start aus der Tabelle rang laden
        rangnamen = RangRepository.mit_lokaler_datenbank().alle()
    if stufen is None:      # Stufen einmal beim Start aus der Tabelle stufe laden
        stufen = StufenRepository.mit_lokaler_datenbank().alle()
    app.state.spiel = Spiel(app.state.repository, rangnamen, stufen)
    app.state.sitzungen = Sitzungsverwaltung()

    app.include_router(seiten.router)
    app.include_router(konto.router)
    app.include_router(spiel.router)
    app.mount("/static", StaticFiles(directory=STATIC), name="static")
    return app

