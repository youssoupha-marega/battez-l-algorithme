"""Contrôle après le test : un adversaire plus fort, sur le réglage seulement.

python -m tournee.audit
"""

import json
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from tournee.evaluer import RACINE, taches
from tournee.optimiser import courbes, par_station
from tournee.regles import (
    ARRET,
    ARRETS,
    CAMION,
    PAR_VELO,
    TEMPS,
    appliquer,
    rejouer,
    stock_depart,
    trajets,
    verifier,
    voisinage,
)


def gloutonne(scenarios, stock, capacites, temps) -> list[tuple[int, int]]:
    """Ajoute à chaque fois la paire d'arrêts qui évite le plus d'échecs par minute."""
    c = courbes(par_station(scenarios, len(stock)), capacites)
    tournee, ecoule, ici, prises = [], 0, None, set()
    while len(tournee) + 2 <= ARRETS:
        meilleure = None
        libres = [i for i in range(len(stock)) if i not in prises]
        for a in libres:
            for b in libres:
                if a == b:
                    continue
                route = (temps[ici][a] if ici is not None else 0) + temps[a][b] + 2 * ARRET
                for x in range(1, min(stock[a], capacites[b] - stock[b], CAMION) + 1):
                    duree = route + 2 * PAR_VELO * x
                    if ecoule + duree > TEMPS:
                        break
                    gain = c[a, stock[a]] - c[a, stock[a] - x] + c[b, stock[b]] - c[b, stock[b] + x]
                    if gain > 0 and (meilleure is None or gain / duree > meilleure[0]):
                        meilleure = (gain / duree, a, b, x, duree)
        if meilleure is None:
            break
        _, a, b, x, duree = meilleure
        tournee += [(a, x), (b, -x)]
        ecoule, ici = ecoule + duree, b
        prises |= {a, b}
    return tournee


def jouer(tache) -> int:
    _, stations, scenarios, _, evenements = tache
    capacites, stock = [s["capacite"] for s in stations], stock_depart(stations)
    temps = trajets(stations)
    tournee = gloutonne(scenarios, stock, capacites, temps)
    verifier(tournee, stock, capacites, temps)
    apres = appliquer(tournee, stock, capacites)
    return rejouer(evenements, apres, capacites, voisinage(temps))["echecs"]


if __name__ == "__main__":
    with ProcessPoolExecutor(8) as groupe:
        echecs = float(np.mean(list(groupe.map(jouer, taches("reglage")))))
    reglage = json.loads((RACINE / "resultats" / "reglage.json").read_text(encoding="utf-8"))
    base = reglage["echecs_par_jour"]["50 %"]
    evites = {
        "simple": base["rien"] - base["simple"],
        "gloutonne": base["rien"] - echecs,
        "algo_a": base["rien"] - base["algo_a"],
    }
    resume = {
        "periode": "reglage",
        "jours": reglage["jours"],
        "echecs_evites_par_jour": {k: round(v, 1) for k, v in evites.items()},
        "avantage_sur_simple": round(evites["algo_a"] / evites["simple"] - 1, 2),
        "avantage_sur_gloutonne": round(evites["algo_a"] / evites["gloutonne"] - 1, 2),
    }
    texte = json.dumps(resume, ensure_ascii=False, indent=1) + "\n"
    (RACINE / "resultats" / "audit.json").write_text(texte, encoding="utf-8")
    print(texte)
