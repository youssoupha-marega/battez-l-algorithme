"""Cherche une bonne tournée.

Chaque station a sa courbe : le nombre d'échecs moyen, sur les scénarios, pour chaque stock de
départ. Pour un ordre d'arrêts donné, un calcul exact choisit les vélos à charger et à déposer.
Une recherche locale améliore ensuite l'ordre et le choix des stations.

Ces courbes ignorent qu'une station pleine déborde sur ses voisines. Une seconde recherche part
donc de ce résultat et l'améliore avec le rejeu complet des scénarios.
"""

import numpy as np
from numba import njit

from tournee.regles import ARRET, ARRETS, CAMION, PAR_VELO, TEMPS

INFINI = 1e18


@njit(cache=True)
def courbe(sens: np.ndarray, capacite: int, sortie: np.ndarray) -> None:
    """Ajoute à `sortie[s]` les échecs d'une matinée commencée avec s vélos."""
    for depart in range(capacite + 1):
        s = depart
        for x in sens:
            if x < 0:
                if s:
                    s -= 1
                else:
                    sortie[depart] += 1
            elif s < capacite:
                s += 1
            else:
                sortie[depart] += 1


def courbes(scenarios, capacites: list[int]) -> np.ndarray:
    """`scenarios` : liste de matinées ; chaque matinée donne la suite des sens par station."""
    c = np.full((len(capacites), max(capacites) + 1), INFINI)
    for i, capacite in enumerate(capacites):
        ligne = np.zeros(capacite + 1)
        for matinee in scenarios:
            courbe(matinee[i], capacite, ligne)
        c[i, : capacite + 1] = ligne / len(scenarios)
    return c


@njit(cache=True)
def charger(ordre, k, couts, stock, capacites, temps, plan):
    """Meilleurs chargements pour un ordre fixé. Renvoie le gain ; écrit le plan."""
    reste = TEMPS - k * ARRET
    for a in range(k - 1):
        reste -= temps[ordre[a], ordre[a + 1]]
    if reste < 0:
        return -INFINI
    budget = min(reste // (2 * PAR_VELO), CAMION * (k // 2))  # vélos chargés en tout
    v = np.full((k + 1, CAMION + 1, budget + 1), -INFINI)
    choix = np.zeros((k + 1, CAMION + 1, budget + 1), np.int16)
    v[0, 0, 0] = 0.0
    for e in range(k):
        i = ordre[e]
        base = couts[i, stock[i]]
        for charge in range(CAMION + 1):
            haut = min(stock[i], CAMION - charge)
            bas = -min(charge, capacites[i] - stock[i])
            for pris in range(budget + 1):
                actuel = v[e, charge, pris]
                if actuel <= -INFINI:
                    continue
                for x in range(bas, haut + 1):
                    p = pris + max(x, 0)
                    if p > budget:
                        break
                    g = actuel + base - couts[i, stock[i] - x]
                    if g > v[e + 1, charge + x, p]:
                        v[e + 1, charge + x, p] = g
                        choix[e + 1, charge + x, p] = x
    p = 0
    for q in range(budget + 1):
        if v[k, 0, q] > v[k, 0, p]:
            p = q
    gain = v[k, 0, p]
    charge = 0
    for e in range(k, 0, -1):
        x = choix[e, charge, p]
        plan[e - 1] = x
        charge -= x
        p -= max(x, 0)
    return gain


@njit(cache=True, nogil=True)
def chercher(couts, stock, capacites, temps, essais, graine):
    np.random.seed(graine)
    n = len(stock)
    plan = np.zeros(ARRETS, np.int64)
    meilleur, meilleur_k, meilleur_gain = np.zeros(ARRETS, np.int64), 0, 0.0
    for _ in range(3):  # trois départs différents
        ordre, k, gain = np.zeros(ARRETS, np.int64), 0, 0.0
        for _ in range(essais):
            essai, m = ordre.copy(), k
            sorte = np.random.randint(0, 5)
            if k < 2 or (sorte == 0 and k + 2 <= ARRETS):  # ajouter deux arrêts
                for _ in range(2):
                    s = np.random.randint(0, n)
                    if (essai[:m] == s).any():
                        continue
                    a = np.random.randint(0, m + 1)
                    essai[a + 1 : m + 1] = essai[a:m].copy()
                    essai[a] = s
                    m += 1
            elif sorte == 1 and k < ARRETS:
                s, a = np.random.randint(0, n), np.random.randint(0, k + 1)
                if (essai[:k] == s).any():
                    continue
                essai[a + 1 : k + 1] = essai[a:k].copy()
                essai[a] = s
                m += 1
            elif sorte == 2:
                s = np.random.randint(0, n)
                if (essai[:k] == s).any():
                    continue
                essai[np.random.randint(0, k)] = s
            elif sorte == 3:
                a, b = np.random.randint(0, k), np.random.randint(0, k)
                essai[a], essai[b] = essai[b], essai[a]
            else:
                a, b = np.random.randint(0, k), np.random.randint(0, k)
                a, b = min(a, b), max(a, b)
                essai[a : b + 1] = essai[a : b + 1][::-1].copy()
            if m < 2:
                continue
            g = charger(essai, m, couts, stock, capacites, temps, plan)
            if g >= gain:
                ordre, k, gain = essai, m, g
        if gain > meilleur_gain + 1e-9:
            meilleur, meilleur_k, meilleur_gain = ordre, k, gain
    return meilleur, meilleur_k, meilleur_gain


@njit(cache=True)
def echecs(sens, station, lien, bornes, depart, capacites, voisins, refuse, stock):
    """Même rejeu que `regles.rejouer`, sur plusieurs matinées à la suite."""
    total = 0
    n = len(depart)
    for m in range(len(bornes) - 1):
        stock[:] = depart
        for e in range(bornes[m], bornes[m + 1]):
            i = station[e]
            if sens[e] < 0:
                if stock[i]:
                    stock[i] -= 1
                    refuse[e] = False
                else:
                    total += 1
                    refuse[e] = True
            else:
                if lien[e] >= 0 and refuse[lien[e]]:
                    continue
                if stock[i] >= capacites[i]:
                    total += 1
                    for v in range(n - 1):
                        j = voisins[i, v]
                        if stock[j] < capacites[j]:
                            stock[j] += 1
                            break
                else:
                    stock[i] += 1
    return total


@njit(cache=True)
def permise(ordre, plan, k, stock, capacites, temps):
    charge, secondes = 0, 0
    for a in range(k):
        i, x = ordre[a], plan[a]
        for b in range(a):
            if ordre[b] == i:
                return False
        if x > stock[i] or stock[i] - x > capacites[i]:
            return False
        charge += x
        if charge < 0 or charge > CAMION:
            return False
        secondes += ARRET + PAR_VELO * abs(x)
        if a:
            secondes += temps[ordre[a - 1], i]
    return charge == 0 and secondes <= TEMPS


@njit(cache=True, nogil=True)
def affiner(
    ordre, plan, k, sens, station, lien, bornes, stock, capacites, voisins, temps, essais, graine
):
    np.random.seed(graine)
    n = len(stock)
    refuse = np.zeros(len(sens), np.bool_)
    travail = np.zeros(n, np.int64)

    def score(o, q, m):
        depart = stock.copy()
        for a in range(m):
            depart[o[a]] -= q[a]
        return echecs(sens, station, lien, bornes, depart, capacites, voisins, refuse, travail)

    actuel = score(ordre, plan, k)
    for _ in range(essais):
        o, q, m = ordre.copy(), plan.copy(), k
        sorte = np.random.randint(0, 6)
        if m < 2 or (sorte == 0 and m + 2 <= ARRETS):  # une paire de plus
            x = np.random.randint(1, CAMION + 1)
            a = np.random.randint(0, m + 1)
            b = np.random.randint(a, m + 1)
            o[b + 1 : m + 1] = o[b:m].copy()
            q[b + 1 : m + 1] = q[b:m].copy()
            o[b], q[b] = np.random.randint(0, n), -x
            m += 1
            o[a + 1 : m + 1] = o[a:m].copy()
            q[a + 1 : m + 1] = q[a:m].copy()
            o[a], q[a] = np.random.randint(0, n), x
            m += 1
        elif sorte <= 2:  # déplacer des vélos d'un arrêt à un autre
            a, b = np.random.randint(0, m), np.random.randint(0, m)
            x = np.random.randint(1, 7)
            q[a] += x
            q[b] -= x
        elif sorte == 3:  # changer de station
            o[np.random.randint(0, m)] = np.random.randint(0, n)
        elif sorte == 4:  # changer l'ordre
            a, b = np.random.randint(0, m), np.random.randint(0, m)
            o[a], o[b] = o[b], o[a]
            q[a], q[b] = q[b], q[a]
        else:  # retirer un arrêt et donner ses vélos à un autre
            a = np.random.randint(0, m)
            x = q[a]
            o[a : m - 1] = o[a + 1 : m].copy()
            q[a : m - 1] = q[a + 1 : m].copy()
            m -= 1
            q[np.random.randint(0, m)] += x
        if not permise(o, q, m, stock, capacites, temps):
            continue
        s = score(o, q, m)
        if s <= actuel:
            ordre, plan, k, actuel = o, q, m, s
    return ordre, plan, k


def assembler(scenarios):
    """Met les matinées bout à bout et relie chaque retour à son départ."""
    sens = np.concatenate([m["sens"] for m in scenarios]).astype(np.int64)
    station = np.concatenate([m["station"] for m in scenarios]).astype(np.int64)
    lien, bornes = [], [0]
    for m in scenarios:
        debut, departs = bornes[-1], {}
        for e, (s, trajet) in enumerate(zip(m["sens"], m["trajet"], strict=True)):
            if s < 0:
                departs[trajet] = debut + e
            lien.append(departs.get(trajet, -1) if s > 0 else -1)
        bornes.append(debut + len(m["sens"]))
    return sens, station, np.array(lien, np.int64), np.array(bornes, np.int64)


def par_station(scenarios, n: int):
    return [[m["sens"][m["station"] == i] for i in range(n)] for m in scenarios]


def optimiser(scenarios, stock, capacites, temps, voisins, graine=0, essais=6000):
    """La meilleure tournée trouvée pour ces scénarios : une liste (station, vélos)."""
    couts = courbes(par_station(scenarios, len(stock)), capacites)
    stock, capacites = np.array(stock), np.array(capacites)
    temps, voisins = np.array(temps), np.array(voisins)
    ordre, k, _ = chercher(couts, stock, capacites, temps, 600, graine)
    plan = np.zeros(ARRETS, np.int64)
    if k >= 2:
        charger(ordre, k, couts, stock, capacites, temps, plan)
    donnees = assembler(scenarios)
    ordre, plan, k = affiner(
        ordre, plan, k, *donnees, stock, capacites, voisins, temps, essais, graine
    )
    return [(int(s), int(x)) for s, x in zip(ordre[:k], plan[:k], strict=True) if x]


def regle_simple(net, stock, capacites, temps, selon="mouvement") -> list[tuple[int, int]]:
    """Du plus gros surplus prévu vers un gros manque proche, tant qu'il reste du temps.

    `mouvement` compte tous les vélos gagnés ou perdus dans la matinée ; `debordement` seulement
    ceux qui dépassent la capacité ou le stock. Le réglage garde la plus forte des deux.
    """
    n = range(len(stock))
    if selon == "mouvement":
        trop, moins = {i: net[i] for i in n}, {i: -net[i] for i in n}
    else:
        trop = {i: stock[i] + net[i] - capacites[i] for i in n}
        moins = {i: -stock[i] - net[i] for i in n}
    surplus = {i: min(round(x), stock[i]) for i, x in trop.items() if round(x) > 0}
    manque = {i: min(round(x), capacites[i] - stock[i]) for i, x in moins.items() if round(x) > 0}
    tournee, ecoule, ici = [], 0, None
    while surplus and manque and len(tournee) + 2 <= ARRETS:
        a = max(surplus, key=surplus.get)
        gros = sorted(manque, key=manque.get, reverse=True)[:5]
        b = min(gros, key=lambda j: temps[a][j])
        route = (temps[ici][a] if ici is not None else 0) + temps[a][b] + 2 * ARRET
        velos = min(surplus[a], manque[b], CAMION, (TEMPS - ecoule - route) // (2 * PAR_VELO))
        if velos <= 0:
            break
        tournee += [(a, velos), (b, -velos)]
        ecoule += route + 2 * PAR_VELO * velos
        ici = b
        del surplus[a], manque[b]
    return tournee
