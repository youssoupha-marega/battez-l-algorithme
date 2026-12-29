"""Prépare les parties du jeu : python -m tournee.parties

Vingt matinées du test, tirées au hasard avec une graine fixe, défaites de l'algorithme comprises.
"""

import json

import numpy as np

from tournee.evaluer import taches
from tournee.preparer import RACINE

NOMBRE = 20


def preparer() -> list[dict]:
    toutes = taches("test")
    lignes = json.loads((RACINE / "resultats" / "test_jours.json").read_text(encoding="utf-8"))
    choisies = sorted(np.random.default_rng(2026).choice(len(toutes), NOMBRE, replace=False))
    parties = []
    for k in choisies:
        jour, stations, scenarios, _, evenements = toutes[k]
        assert lignes[k]["jour"] == f"{jour:%Y-%m-%d}"
        departs, retours = np.zeros(len(stations)), np.zeros(len(stations))
        for m in scenarios:
            np.add.at(departs, m["station"][m["sens"] < 0], 1 / len(scenarios))
            np.add.at(retours, m["station"][m["sens"] > 0], 1 / len(scenarios))
        # Les numéros de trajet sont remplacés : ils ne servent qu'à relier un retour à son départ.
        numeros = {}
        parties.append(
            {
                "jour": lignes[k]["jour"],
                "departs": [round(float(x), 1) for x in departs],
                "retours": [round(float(x), 1) for x in retours],
                "algorithme": lignes[k]["tournees"]["algo_a"],
                "simple": lignes[k]["tournees"]["simple"],
                "attendu": lignes[k]["echecs"]["50 %"],
                "evenements": [
                    # À la minute : le rejeu n'utilise que l'ordre et des pas de dix minutes.
                    [
                        int(s) // 60 * 60,
                        int(sens),
                        int(station),
                        numeros.setdefault(trajet, len(numeros)),
                    ]
                    for s, sens, station, trajet in evenements
                ],
            }
        )
    return parties


if __name__ == "__main__":
    parties = preparer()
    fichier = RACINE / "donnees" / "parties.json"
    fichier.write_text(json.dumps(parties, separators=(",", ":")) + "\n", encoding="utf-8")
    print(len(parties), "parties,", round(fichier.stat().st_size / 1e6, 1), "Mo")
