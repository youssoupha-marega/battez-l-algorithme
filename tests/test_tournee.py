import json
import random

import pytest
from fastapi.testclient import TestClient

from tournee import api
from tournee.regles import (
    TourneeInvalide,
    appliquer,
    duree,
    rejouer,
    verifier,
    voisinage,
)

client = TestClient(api.app)
TEMPS = [[0, 60, 600], [60, 0, 600], [600, 600, 0]]
VOISINS = voisinage(TEMPS)
CAPACITES = [2, 2, 2]


def test_depart_sans_velo_annule_le_retour():
    r = rejouer([(0, -1, 0, 7), (5, 1, 1, 7)], [0, 0, 0], CAPACITES, VOISINS)
    assert r["echecs"] == 1
    assert r["stock"] == [0, 0, 0]


def test_station_pleine_deborde_chez_la_voisine():
    r = rejouer([(5, 1, 0, 1)], [2, 1, 0], CAPACITES, VOISINS)
    assert r["sans_place"] == [1, 0, 0]
    assert r["stock"] == [2, 2, 0]


def test_aucun_velo_ne_disparait():
    alea = random.Random(0)
    for _ in range(200):
        evenements = [(t, alea.choice((-1, 1)), alea.randrange(3), t) for t in range(30)]
        depart = [alea.randint(0, 2) for _ in range(3)]
        r = rejouer(evenements, depart, CAPACITES, VOISINS)
        assert sum(r["stock"]) == sum(depart) - r["sortis"] + r["entres"]
        assert all(0 <= s <= 2 for s in r["stock"])


@pytest.mark.parametrize(
    ("tournee", "message"),
    [
        ([(0, 2)], "finir vide"),
        ([(0, 3), (1, -3)], "assez de vélos"),
        ([(0, 2), (1, -2)], "assez de places"),
        ([(1, -1), (0, 1)], "Le camion porte"),
        ([(0, 1), (0, -1)], "qu'une fois"),
        ([(5, 1)], "inconnue"),
    ],
)
def test_tournees_refusees(tournee, message):
    with pytest.raises(TourneeInvalide, match=message):
        verifier(tournee, [2, 1, 0], CAPACITES, TEMPS)


def test_duree():
    # Deux arrêts de 3 min, 4 mouvements de 30 s, 10 min de route.
    assert duree([(0, 2), (2, -2)], TEMPS) == 2 * 180 + 4 * 30 + 600
    long = [[0, 9000], [9000, 0]]
    with pytest.raises(TourneeInvalide, match="deux heures"):
        verifier([(0, 1), (1, -1)], [1, 0], [2, 2], long)


def test_le_camion_fait_ce_qu_il_peut_si_le_stock_differe():
    assert appliquer([(0, 2), (2, -2)], [1, 0, 0], CAPACITES) == [0, 0, 1]


def test_toutes_les_parties_redonnent_le_resultat_publie():
    """Le jeu et le test publié doivent compter pareil, pour chaque matinée."""
    for jour, partie in api.donnees()["parties"].items():
        r = api.adversaires(jour)
        attendu = partie["attendu"]
        assert r["rien"]["echecs"] == attendu["rien"]
        assert r["simple"]["echecs"] == attendu["simple"]
        assert r["algorithme"]["echecs"] == attendu["algo_a"]


def test_jouer():
    jour = client.get("/api/parties").json()[0]
    assert "algorithme" not in client.get(f"/api/parties/{jour}").json()
    vide = client.post(f"/api/parties/{jour}/jouer", json={"arrets": []}).json()
    assert vide["vous"]["evites"] == 0
    assert vide["vous"]["echecs"] == vide["rien"]["echecs"]
    assert len(vide["vous"]["images"]) == 25
    copie = client.post(
        f"/api/parties/{jour}/jouer", json={"arrets": vide["algorithme"]["arrets"]}
    ).json()
    assert copie["vous"] == copie["algorithme"]


def test_erreurs_claires():
    jour = client.get("/api/parties").json()[0]
    r = client.post(f"/api/parties/{jour}/jouer", json={"arrets": [{"station": 0, "velos": 5}]})
    assert (r.status_code, r.json()["detail"]) == (422, "Le camion doit finir vide.")
    assert client.get("/api/parties/2026-01-01").status_code == 404


def test_le_resume_correspond_aux_journees():
    e = client.get("/api/evaluation").json()
    jours = e["evites_par_jour"]
    assert len(jours) == e["jours"]
    a, s = (sum(j[n] for j in jours) for n in ("algo_a", "simple"))
    assert a / s - 1 == pytest.approx(e["algo_a_contre_simple"]["gain"], abs=1e-3)
    gagnes = sum(j["algo_a"] > j["simple"] for j in jours)
    assert gagnes == e["algo_a_contre_simple"]["jours_gagnes"]
    assert json.dumps(e)
