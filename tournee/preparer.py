"""Réduit les fichiers de BIXI à la zone et aux matinées : python -m tournee.preparer"""

import json
import zipfile
from concurrent.futures import ProcessPoolExecutor
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from tournee.regles import DEBUT, FIN, distance

RACINE = Path(__file__).parent.parent
BRUT, DONNEES = RACINE / "donnees" / "brut", RACINE / "donnees"
ZONE = ["Le Plateau-Mont-Royal", "Ville-Marie"]
CONGES = {
    date(2025, 4, 18), date(2025, 4, 21), date(2025, 5, 19), date(2025, 6, 24), date(2025, 7, 1),
    date(2025, 9, 1), date(2025, 10, 13), date(2026, 4, 3), date(2026, 4, 6), date(2026, 5, 18),
    date(2026, 6, 24), date(2026, 7, 1), date(2026, 9, 7), date(2026, 10, 12),
}  # fmt: skip


def ouvres(debut: date, fin: date) -> list[date]:
    jours = [debut + timedelta(days=i) for i in range((fin - debut).days + 1)]
    return [j for j in jours if j.weekday() < 5 and j not in CONGES]


def lire(annee: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    trajets, stations = [], []
    with zipfile.ZipFile(BRUT / f"{annee}.zip") as z:
        nom = next(n for n in z.namelist() if n.endswith(".csv"))
        for lot in pd.read_csv(z.open(nom), chunksize=1_000_000):
            t0, t1 = (
                pd.to_datetime(lot[c], unit="ms", utc=True)
                .dt.tz_convert("America/Toronto")
                .dt.tz_localize(None)
                for c in ("STARTTIMEMS", "ENDTIMEMS")
            )
            for p in ("START", "END"):
                c = [f"{p}STATION{x}" for x in ("NAME", "ARRONDISSEMENT", "LATITUDE", "LONGITUDE")]
                s = lot[c].set_axis(["nom", "zone", "lat", "lon"], axis=1)
                stations.append(s.drop_duplicates())
            matin = t0.dt.hour.between(4, 9) | t1.dt.hour.between(6, 9)
            matin &= t0.dt.dayofweek < 5
            trajets.append(
                pd.DataFrame(
                    {
                        "dep": lot["STARTSTATIONNAME"],
                        "arr": lot["ENDSTATIONNAME"],
                        "t0": t0,
                        "t1": t1,
                    }
                )[matin]
            )
    return pd.concat(trajets, ignore_index=True), pd.concat(stations).drop_duplicates()


def choisir(trajets: pd.DataFrame, lieux: pd.DataFrame) -> tuple[list[dict], dict]:
    """Quarante stations, choisies avec l'année 2025 seulement."""
    jours = set(ouvres(date(2025, 4, 15), date(2025, 10, 31)))
    d = trajets[trajets["t0"].dt.date.isin(jours)]
    departs = d[d["t0"].dt.hour.between(6, 9)].groupby("dep").size()
    retours = d[d["t1"].dt.hour.between(6, 9)].groupby("arr").size()
    net = (retours.sub(departs, fill_value=0) / len(jours)).to_dict()
    flux = json.loads((BRUT / "info.json").read_text(encoding="utf-8"))["data"]["stations"]
    capacites = {s["name"].strip(): s for s in flux}
    bilan = {"dans_la_zone": 0, "sans_capacite": 0, "position_douteuse": 0, "trop_chargee": 0}
    gardees = []
    for nom, groupe in lieux[lieux["zone"].isin(ZONE)].dropna().groupby("nom"):
        bilan["dans_la_zone"] += 1
        station = capacites.get(nom.strip())
        if station is None:
            bilan["sans_capacite"] += 1
            continue
        if any(distance(station, r) > 150 for r in groupe.to_dict("records")):
            bilan["position_douteuse"] += 1
            continue
        if abs(net.get(nom, 0)) > 1.5 * station["capacity"]:
            bilan["trop_chargee"] += 1
            continue
        gardees.append(
            {
                "nom": nom,
                "lat": round(station["lat"], 5),
                "lon": round(station["lon"], 5),
                "capacite": station["capacity"],
                "desequilibre_2025": round(net.get(nom, 0), 1),
            }
        )
    gardees.sort(key=lambda s: -abs(s["desequilibre_2025"]))
    return gardees[:40], bilan | {"candidates": len(gardees), "retenues": 40}


def matinees(trajets: pd.DataFrame, noms: list[str]) -> pd.DataFrame:
    """Une ligne par vélo pris ou rendu dans la zone, de 6 h à 10 h."""
    rang = {n: i for i, n in enumerate(noms)}
    t = trajets.assign(i=trajets["dep"].map(rang), j=trajets["arr"].map(rang)).reset_index()
    morceaux = []
    for station, heure, sens in (("i", "t0", -1), ("j", "t1", 1)):
        e = t.dropna(subset=[station, heure])
        jour = e[heure].dt.normalize()
        seconde = (e[heure] - jour).dt.total_seconds()
        # Un retour compte le jour où le vélo est rendu, même s'il est parti avant 6 h.
        lignes = pd.DataFrame(
            {"jour": jour, "seconde": seconde.round(1), "sens": sens,
             "station": e[station].astype(int), "trajet": e["index"]}
        )  # fmt: skip
        morceaux.append(lignes[(seconde >= DEBUT) & (seconde < FIN)])
    return pd.concat(morceaux).sort_values(["jour", "seconde", "sens"], kind="stable")


if __name__ == "__main__":
    with ProcessPoolExecutor(2) as groupe:
        (t25, l25), (t26, l26) = groupe.map(lire, (2025, 2026))
    stations, bilan = choisir(t25, pd.concat([l25, l26]))
    (DONNEES / "stations.json").write_text(
        json.dumps({"choix": bilan, "stations": stations}, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )
    noms = [s["nom"] for s in stations]
    e = pd.concat([matinees(t25, noms), matinees(t26, noms)], ignore_index=True)
    e = e[e["jour"].dt.date.isin(ouvres(date(2025, 4, 15), date(2026, 10, 31)))]
    e.to_pickle(BRUT / "matinees.pkl")
    print(bilan, len(e), "vélos pris ou rendus,", e["jour"].nunique(), "jours")
    par_jour = e.groupby("jour").size()
    print("par jour :", np.percentile(par_jour, [0, 5, 50, 100]))
