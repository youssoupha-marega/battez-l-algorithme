"""Méthode B : des arbres prévoient les totaux par station, avec la météo prévue la veille."""

import json
from datetime import date

import httpx
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor

from tournee.preparer import BRUT

HISTOIRE = 20  # jours ouvrés


def meteo() -> pd.DataFrame:
    """Température et pluie de 6 h à 10 h, telles que prévues un jour plus tôt."""
    fichier = BRUT / "meteo.json"
    if not fichier.exists():
        r = httpx.get(
            "https://previous-runs-api.open-meteo.com/v1/forecast",
            params={
                "latitude": 45.51,
                "longitude": -73.57,
                "start_date": "2025-04-01",
                "end_date": "2026-10-31",
                "hourly": "temperature_2m_previous_day1,precipitation_previous_day1",
                "timezone": "America/Toronto",
            },
            timeout=120,
        )
        r.raise_for_status()
        fichier.write_text(r.text)
    h = pd.DataFrame(json.loads(fichier.read_text())["hourly"])
    h["time"] = pd.to_datetime(h["time"])
    h = h[h["time"].dt.hour.between(6, 9)]
    m = h.groupby(h["time"].dt.normalize()).mean(numeric_only=True)
    return m.set_axis(["temperature", "pluie"], axis=1)


def totaux(e: pd.DataFrame, jours: pd.DatetimeIndex, n: int) -> np.ndarray:
    """Nombre par jour, station et sens (0 : départs, 1 : retours)."""
    t = np.zeros((len(jours), n, 2))
    rang = pd.Series(range(len(jours)), index=jours)
    np.add.at(t, (rang[e["jour"]].to_numpy(), e["station"], (e["sens"] > 0).astype(int)), 1)
    return t


def variables(t: np.ndarray, jours: pd.DatetimeIndex, m: pd.DataFrame, d: int) -> np.ndarray:
    """Seulement ce qui est connu la veille du jour `d`."""
    passe = t[d - HISTOIRE : d]
    n = t.shape[1]
    lignes = []
    for sens in (0, 1):
        ville = passe[:, :, sens].sum(1)
        lignes.append(
            np.column_stack(
                [
                    passe[:, :, sens].mean(0),
                    passe[-5:, :, sens].mean(0),
                    passe[-1, :, sens],
                    np.full(n, ville[-1] / max(ville.mean(), 1)),
                    np.full(n, jours[d].dayofweek),
                    np.full(n, jours[d].dayofyear),
                    np.full(n, m["temperature"].get(jours[d], np.nan)),
                    np.full(n, m["pluie"].get(jours[d], np.nan)),
                    np.full(n, sens),
                    np.arange(n),
                ]
            )
        )
    return np.concatenate(lignes)


def entrainer(t, jours, m):
    fin = jours.get_indexer([pd.Timestamp(date(2025, 10, 31))])[0]
    x = np.concatenate([variables(t, jours, m, d) for d in range(HISTOIRE, fin + 1)])
    y = np.concatenate([t[d].T.ravel() for d in range(HISTOIRE, fin + 1)])
    return HistGradientBoostingRegressor(
        loss="poisson", max_iter=200, learning_rate=0.06, min_samples_leaf=40, random_state=0
    ).fit(x, y)


def ajuster(scenarios, prevu: np.ndarray, graine: int):
    """Retire ou répète des vélos pour que la moyenne des scénarios suive la prévision."""
    alea = np.random.default_rng(graine)
    n = len(prevu) // 2
    moyenne = np.zeros((2, n))
    for m in scenarios:
        np.add.at(moyenne, ((m["sens"] > 0).astype(int), m["station"]), 1 / len(scenarios))
    part = np.clip(prevu.reshape(2, n) / np.maximum(moyenne, 0.5), 0.3, 3)
    sortie = []
    for m in scenarios:
        r = part[(m["sens"] > 0).astype(int), m["station"]]
        fois = (np.floor(r) + (alea.random(len(r)) < r % 1)).astype(int)
        nouvelle = {c: np.repeat(v, fois) for c, v in m.items()}
        # Une copie est un autre vélo : elle reçoit son propre numéro de trajet.
        copie = np.concatenate([np.arange(f) for f in fois]) if len(fois) else fois
        nouvelle["trajet"] = nouvelle["trajet"] * 10 + copie
        sortie.append(nouvelle)
    return sortie
