"""Applique docs/protocole.md : python -m tournee.evaluer reglage | test"""

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from datetime import date

import numpy as np
import pandas as pd

from tournee.optimiser import optimiser, regle_simple
from tournee.predire import HISTOIRE, ajuster, entrainer, meteo, totaux, variables
from tournee.preparer import BRUT, DONNEES, RACINE, ouvres
from tournee.regles import appliquer, rejouer, stock_depart, trajets, verifier, voisinage

PERIODES = {
    "reglage": (date(2026, 5, 1), date(2026, 6, 30)),
    "test": (date(2026, 7, 1), date(2026, 10, 31)),
}
JOUEURS = ["rien", "simple", "simple_debordement", "algo_a", "algo_b", "plafond"]
STOCKS = ["50 %", "35 %", "65 %", "au hasard"]


def stock_reel(nom: str, stations: list[dict], graine: int) -> list[int]:
    if nom == "au hasard":
        parts = np.random.default_rng(graine).uniform(0.2, 0.8, len(stations))
        return [int(s["capacite"] * p) for s, p in zip(stations, parts, strict=True)]
    return stock_depart(stations, int(nom.split()[0]) / 100)


def jouer(tache) -> dict:
    jour, stations, scenarios, prevu, evenements = tache
    graine = int(jour.strftime("%Y%m%d"))
    capacites = [s["capacite"] for s in stations]
    temps = trajets(stations)
    voisins, stock = voisinage(temps), stock_depart(stations)
    n = len(stations)
    reel = {
        c: np.array([e[k] for e in evenements])
        for c, k in (("sens", 1), ("station", 2), ("trajet", 3))
    }
    net = [
        float(np.mean([m["sens"][m["station"] == i].sum() for m in scenarios])) for i in range(n)
    ]

    def chercher(liste, essais=6000):
        return optimiser(liste, stock, capacites, temps, voisins, graine, essais)

    tournees = {
        "rien": [],
        "simple": regle_simple(net, stock, capacites, temps),
        "simple_debordement": regle_simple(net, stock, capacites, temps, "debordement"),
        "algo_a": chercher(scenarios),
        "algo_b": chercher(ajuster(scenarios, prevu, graine)),
        "plafond": chercher([reel], 60_000),
    }
    ligne = {
        "jour": f"{jour:%Y-%m-%d}",
        "tournees": tournees,
        "echecs": {},
        "velos": len(evenements),
    }
    for nom in STOCKS:
        depart = stock_reel(nom, stations, graine)
        ligne["echecs"][nom] = {}
        for joueur, tournee in tournees.items():
            verifier(tournee, stock, capacites, temps)
            r = rejouer(evenements, appliquer(tournee, depart, capacites), capacites, voisins)
            ligne["echecs"][nom][joueur] = r["echecs"]
    return ligne


def taches(periode: str) -> list:
    stations = json.loads((DONNEES / "stations.json").read_text(encoding="utf-8"))["stations"]
    n = len(stations)
    e = pd.read_pickle(BRUT / "matinees.pkl")
    if periode == "reglage":
        e = e[e["jour"] <= "2026-06-30"]
    jours = pd.DatetimeIndex(sorted(e["jour"].unique()))
    t, m = totaux(e, jours, n), meteo()
    modele = entrainer(t, jours, m)
    par_jour = {
        j: list(zip(g["seconde"], g["sens"], g["station"], g["trajet"], strict=True))
        for j, g in e.groupby("jour")
    }

    matinees = {
        j: {c: g[c].to_numpy() for c in ("sens", "station", "trajet")} for j, g in e.groupby("jour")
    }
    liste = []
    for jour in ouvres(*PERIODES[periode]):
        d = jours.get_loc(pd.Timestamp(jour))
        prevu = modele.predict(variables(t, jours, m, d))
        scenarios = [matinees[j] for j in jours[d - HISTOIRE : d]]
        liste.append((jours[d], stations, scenarios, prevu, par_jour[jours[d]]))
    return liste


def comparer(lignes: list[dict], a: str, b: str, tirages: int = 5000) -> dict:
    """Échecs évités par `a` par rapport à ceux évités par `b`."""
    d = pd.DataFrame([x["echecs"]["50 %"] for x in lignes])
    evites = pd.DataFrame({"a": d["rien"] - d[a], "b": d["rien"] - d[b]})
    jours = pd.to_datetime([x["jour"] for x in lignes])
    semaines = evites.groupby(jours.strftime("%G-%V")).sum().to_numpy()
    choix = np.random.default_rng(0).integers(len(semaines), size=(tirages, len(semaines)))
    ta, tb = semaines[choix].sum(axis=1).T
    bas, haut = np.percentile(ta / tb - 1, [2.5, 97.5])
    mois = evites.groupby(jours.month).sum()
    stocks = {}
    for nom in STOCKS[1:]:
        s = pd.DataFrame([x["echecs"][nom] for x in lignes])
        stocks[nom] = round(float((s[b] - s[a]).mean()), 2)
    return {
        "gain": round(float(evites["a"].sum() / evites["b"].sum() - 1), 4),
        "bas": round(float(bas), 4),
        "haut": round(float(haut), 4),
        "mois_gagnes": int((mois["a"] > mois["b"]).sum()),
        "mois": len(mois),
        "jours_gagnes": int((evites["a"] > evites["b"]).sum()),
        "jours_egaux": int((evites["a"] == evites["b"]).sum()),
        "jours": len(lignes),
        "avantage_par_jour_selon_stock": stocks,
    }


def resumer(lignes: list[dict]) -> dict:
    echecs = {
        nom: {j: round(float(np.mean([x["echecs"][nom][j] for x in lignes])), 2) for j in JOUEURS}
        for nom in STOCKS
    }
    a, b = comparer(lignes, "algo_a", "simple"), comparer(lignes, "algo_b", "algo_a")
    a_gagne = a["gain"] >= 0.10 and a["bas"] > 0 and a["mois_gagnes"] >= 0.75 * a["mois"]
    a_gagne = a_gagne and min(a["avantage_par_jour_selon_stock"].values()) > 0
    b_gagne = b["gain"] >= 0.05 and b["bas"] > 0
    return {
        "jours": len(lignes),
        "echecs_par_jour": echecs,
        "algo_a_contre_simple": a | {"accepte": bool(a_gagne)},
        "algo_b_contre_algo_a": b | {"accepte": bool(b_gagne)},
        "retenu": ("algo_b" if b_gagne else "algo_a") if a_gagne else "simple",
    }


if __name__ == "__main__":
    periode = sys.argv[1]
    liste = taches(periode)
    with ProcessPoolExecutor(8) as groupe:
        lignes = list(groupe.map(jouer, liste))
    resume = resumer(lignes)
    dossier = RACINE / "resultats"
    (dossier / f"{periode}.json").write_text(
        json.dumps(resume, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )
    (dossier / f"{periode}_jours.json").write_text(
        json.dumps(lignes, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps(resume, ensure_ascii=False, indent=1))
