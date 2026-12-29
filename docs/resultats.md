# Les résultats

Test ouvert une seule fois, sur 85 matinées ouvrées de juillet à octobre 2026.

| Stock à 6 h | Ne rien faire | Règle simple | Algorithme | Plafond |
|---|---|---|---|---|
| 50 % (hypothèse du jeu) | 532 | 492 | **437** | 411 |
| 35 % | 461 | 412 | **382** | 368 |
| 65 % | 649 | 618 | **574** | 563 |
| Au hasard, 20 à 80 % | 560 | 519 | **478** | 464 |

*Échecs moyens par matin, pour environ 2 130 vélos pris ou rendus.*

## La décision

| Critère écrit avant le test | Résultat |
|---|---|
| Au moins 10 % d'échecs évités de plus que la règle simple | 140 % de plus |
| Intervalle à 95 % au-dessus de zéro | de 113 % à 171 % |
| Au moins 3 mois gagnés sur 4 | 4 sur 4 |
| Avantage gardé avec d'autres stocks | oui, 31 à 44 échecs par matin |

**L'algorithme est retenu.** Il gagne 83 matinées sur 85. Il perd de peu le 3 juillet et le 17 août.

## Ce qui n'a pas marché

La météo et des arbres de décision devaient améliorer la prévision. Le gain est de 2 %, avec un intervalle de −3 % à 7 %. Rien ne prouve que ce soit mieux : la version simple est gardée.

## Les limites

- **Un seul camion ne règle pas le problème.** Il reste 437 échecs sur 532.
- **Le stock de 6 h est supposé.** Les autres tests rassurent, sans le remplacer.
- **Les vrais camions sont invisibles.** On ne peut rien dire sur la qualité du travail de BIXI Montréal.
- **La demande perdue est invisible.** Une personne repartie sans vélo ne laisse aucun trajet.
- **Les capacités datent de décembre 2026.** Elles ont pu changer depuis l'été.
- **Les trajets sont publiés après plusieurs mois.** Pour un vrai usage, il faudrait un accès direct.
