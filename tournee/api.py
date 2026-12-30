"""API et page web du jeu « Battez l'algorithme »."""

import json
from datetime import date
from functools import cache
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from tournee.protection import proteger
from tournee.regles import (
    ARRET,
    ARRETS,
    CAMION,
    PAR_VELO,
    TEMPS,
    TourneeInvalide,
    appliquer,
    duree,
    rejouer,
    stock_depart,
    trajets,
    verifier,
    voisinage,
)

RACINE = Path(__file__).parent.parent
PAS = 600


class Arret(BaseModel):
    station: int = Field(ge=0, lt=40)
    velos: int = Field(ge=-CAMION, le=CAMION, description="Positif : chargés. Négatif : déposés.")


class Tournee(BaseModel):
    arrets: list[Arret] = Field(max_length=ARRETS)


class Regles(BaseModel):
    camion: int
    arrets: int
    temps_s: int
    arret_s: int
    par_velo_s: int


class Station(BaseModel):
    nom: str
    lat: float
    lon: float
    capacite: int
    velos: int = Field(description="Vélos à 6 h : hypothèse de 50 % de la capacité")
    departs: float = Field(description="Départs moyens, 20 derniers matins ouvrés")
    retours: float = Field(description="Retours moyens, 20 derniers matins ouvrés")


class Partie(BaseModel):
    jour: date
    regles: Regles
    stations: list[Station]
    temps_s: list[list[int]] = Field(description="Secondes de camion entre deux stations")


class Image(BaseModel):
    stock: list[int]
    echecs: int


class Resultat(BaseModel):
    echecs: int
    evites: int = Field(description="Échecs évités par rapport à ne rien faire")
    duree_s: int
    arrets: list[Arret]
    sans_velo: list[int]
    sans_place: list[int]
    images: list[Image] = Field(description="Une image toutes les dix minutes, de 6 h à 10 h")


class Verdict(BaseModel):
    jour: date
    vous: Resultat
    algorithme: Resultat
    simple: Resultat
    rien: Resultat


class Sante(BaseModel):
    statut: str
    parties: int


@cache
def donnees() -> dict:
    stations = json.loads((RACINE / "donnees" / "stations.json").read_text(encoding="utf-8"))
    parties = json.loads((RACINE / "donnees" / "parties.json").read_text(encoding="utf-8"))
    s = stations["stations"]
    temps = trajets(s)
    return {
        "stations": s,
        "choix": stations["choix"],
        "capacites": [x["capacite"] for x in s],
        "stock": stock_depart(s),
        "temps": temps,
        "voisins": voisinage(temps),
        "parties": {p["jour"]: p for p in parties},
    }


def trouver(jour: date) -> dict:
    partie = donnees()["parties"].get(jour.isoformat())
    if partie is None:
        raise HTTPException(404, "Cette matinée ne fait pas partie du jeu.")
    return partie


def evaluer(partie: dict, tournee: list[tuple[int, int]]) -> dict:
    d = donnees()
    stock = appliquer(tournee, d["stock"], d["capacites"])
    r = rejouer(partie["evenements"], stock, d["capacites"], d["voisins"], PAS)
    return r | {
        "duree_s": duree(tournee, d["temps"]),
        "arrets": [{"station": s, "velos": v} for s, v in tournee],
    }


@cache
def adversaires(jour: str) -> dict:
    partie = donnees()["parties"][jour]
    noms = {"algorithme": partie["algorithme"], "simple": partie["simple"], "rien": []}
    return {n: evaluer(partie, [tuple(a) for a in t]) for n, t in noms.items()}


app = FastAPI(
    title="Battez l'algorithme",
    version="1.0.0",
    description=(
        "Un camion, huit arrêts, deux heures : quelle tournée évite le plus d'échecs ?\n\n"
        "**Projet indépendant, sans lien avec BIXI Montréal.** Rejeu simulé à partir de vrais "
        "trajets. Données : BIXI Montréal, CC BY 4.0."
    ),
    docs_url="/api/docs",
    redoc_url=None,
    openapi_url="/api/openapi.json",
)
app.add_middleware(GZipMiddleware, minimum_size=1000)
proteger(app)


@app.get("/api/parties", tags=["Jeu"], summary="Les matinées à jouer")
def parties() -> list[date]:
    return list(donnees()["parties"])


@app.get("/api/parties/{jour}", tags=["Jeu"], summary="Ce qu'on sait la veille au soir")
def partie(jour: date) -> Partie:
    p, d = trouver(jour), donnees()
    return Partie(
        jour=jour,
        regles=Regles(
            camion=CAMION, arrets=ARRETS, temps_s=TEMPS, arret_s=ARRET, par_velo_s=PAR_VELO
        ),
        stations=[
            Station(**s, velos=v, departs=a, retours=b)
            for s, v, a, b in zip(
                d["stations"], d["stock"], p["departs"], p["retours"], strict=True
            )
        ],
        temps_s=d["temps"],
    )


@app.post("/api/parties/{jour}/jouer", tags=["Jeu"], summary="Rejouer la vraie matinée")
def jouer(jour: date, tournee: Tournee) -> Verdict:
    p, d = trouver(jour), donnees()
    arrets = [(a.station, a.velos) for a in tournee.arrets]
    try:
        verifier(arrets, d["stock"], d["capacites"], d["temps"])
    except TourneeInvalide as erreur:
        raise HTTPException(422, str(erreur)) from erreur
    resultats = {"vous": evaluer(p, arrets)} | adversaires(jour.isoformat())
    base = resultats["rien"]["echecs"]
    return Verdict(
        jour=jour, **{n: r | {"evites": base - r["echecs"]} for n, r in resultats.items()}
    )


@app.get("/api/evaluation", tags=["Preuves"], summary="Le test, avec les défaites")
def evaluation(
    periode: Annotated[str, Query(pattern="^(test|reglage)$")] = "test",
) -> dict:
    resume = json.loads((RACINE / "resultats" / f"{periode}.json").read_text(encoding="utf-8"))
    lignes = json.loads(
        (RACINE / "resultats" / f"{periode}_jours.json").read_text(encoding="utf-8")
    )
    jours = []
    for x in lignes:
        e = x["echecs"]["50 %"]
        jours.append(
            {"jour": x["jour"]} | {j: e["rien"] - e[j] for j in ("simple", "algo_a", "plafond")}
        )
    return resume | {"evites_par_jour": jours, "stations": donnees()["choix"]}


@app.get("/api/sante", tags=["Service"], summary="État du service")
def sante() -> Sante:
    return Sante(statut="ok", parties=len(donnees()["parties"]))


for chemin, dossier in (("/guide", RACINE / "site"), ("/", RACINE / "interface" / "dist")):
    if dossier.exists():
        app.mount(chemin, StaticFiles(directory=dossier, html=True), name=dossier.name)
