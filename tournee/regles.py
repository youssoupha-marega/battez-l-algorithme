"""Les règles du jeu : temps, camion, tournée et rejeu d'une vraie matinée."""

from math import asin, cos, radians, sin, sqrt

CAMION = 30  # vélos
ARRETS = 8
TEMPS = 120 * 60  # secondes
ARRET = 3 * 60
PAR_VELO = 30
VITESSE = 20 / 3.6  # m/s
DETOUR = 1.4
REMPLISSAGE = 0.5
DEBUT, FIN = 6 * 3600, 10 * 3600


class TourneeInvalide(ValueError):
    pass


def distance(a: dict, b: dict) -> float:
    """Mètres à vol d'oiseau."""
    la, lb = radians(a["lat"]), radians(b["lat"])
    h = sin((lb - la) / 2) ** 2
    h += cos(la) * cos(lb) * sin(radians(b["lon"] - a["lon"]) / 2) ** 2
    return 2 * 6_371_000 * asin(sqrt(h))


def trajets(stations: list[dict]) -> list[list[int]]:
    """Secondes de camion entre chaque paire de stations."""
    return [[round(distance(a, b) * DETOUR / VITESSE) for b in stations] for a in stations]


def stock_depart(stations: list[dict], part: float = REMPLISSAGE) -> list[int]:
    return [int(s["capacite"] * part) for s in stations]


def duree(tournee: list[tuple[int, int]], temps: list[list[int]]) -> int:
    total = sum(ARRET + PAR_VELO * abs(velos) for _, velos in tournee)
    return total + sum(temps[a][b] for (a, _), (b, _) in zip(tournee, tournee[1:], strict=False))


def verifier(tournee, stock: list[int], capacites: list[int], temps) -> None:
    """Une tournée est une suite (station, vélos) : positif = chargés, négatif = déposés."""
    if len(tournee) > ARRETS:
        raise TourneeInvalide(f"Au plus {ARRETS} arrêts.")
    if len({s for s, _ in tournee}) != len(tournee):
        raise TourneeInvalide("Une station ne se visite qu'une fois.")
    charge = 0
    for station, velos in tournee:
        if not 0 <= station < len(stock):
            raise TourneeInvalide("Station inconnue.")
        if velos > stock[station]:
            raise TourneeInvalide("Il n'y a pas assez de vélos à cette station.")
        if stock[station] - velos > capacites[station]:
            raise TourneeInvalide("Il n'y a pas assez de places à cette station.")
        charge += velos
        if not 0 <= charge <= CAMION:
            raise TourneeInvalide(f"Le camion porte de 0 à {CAMION} vélos.")
    if charge:
        raise TourneeInvalide("Le camion doit finir vide.")
    if duree(tournee, temps) > TEMPS:
        raise TourneeInvalide("La tournée dépasse deux heures.")


def appliquer(tournee, stock: list[int], capacites: list[int]) -> list[int]:
    """Stock après la tournée. Si la réalité diffère du plan, le camion fait ce qu'il peut."""
    stock, charge = list(stock), 0
    for station, velos in tournee:
        if velos > 0:
            velos = min(velos, stock[station], CAMION - charge)
        else:
            velos = -min(-velos, charge, capacites[station] - stock[station])
        stock[station] -= velos
        charge += velos
    return stock


def rejouer(evenements, stock: list[int], capacites: list[int], voisins, pas: int = 0) -> dict:
    """Rejoue les vrais trajets dans l'ordre.

    `evenements` : (seconde, sens, station, trajet), avec sens = -1 au départ et 1 au retour.
    `pas` : si donné, garde aussi une image des stations toutes les `pas` secondes.
    """
    stock, refuses = list(stock), set()
    sans_velo, sans_place = [0] * len(stock), [0] * len(stock)
    sortis = entres = 0
    images, suivante = [], DEBUT
    for seconde, sens, station, trajet in evenements:
        while pas and seconde >= suivante:
            images.append({"stock": list(stock), "echecs": sum(sans_velo) + sum(sans_place)})
            suivante += pas
        if sens < 0:
            if stock[station]:
                stock[station] -= 1
                sortis += 1
            else:
                sans_velo[station] += 1
                refuses.add(trajet)
        elif trajet not in refuses:
            if stock[station] >= capacites[station]:
                sans_place[station] += 1
                station = next((v for v in voisins[station] if stock[v] < capacites[v]), None)
                if station is None:
                    continue
            stock[station] += 1
            entres += 1
    while pas and suivante <= FIN:
        images.append({"stock": list(stock), "echecs": sum(sans_velo) + sum(sans_place)})
        suivante += pas
    return {
        "images": images,
        "echecs": sum(sans_velo) + sum(sans_place),
        "sans_velo": sans_velo,
        "sans_place": sans_place,
        "stock": stock,
        "sortis": sortis,
        "entres": entres,
    }


def voisinage(temps: list[list[int]]) -> list[list[int]]:
    n = len(temps)
    return [sorted((j for j in range(n) if j != i), key=lambda j: temps[i][j]) for i in range(n)]
