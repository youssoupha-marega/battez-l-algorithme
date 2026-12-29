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

!!! warning "Un adversaire faible"
    Notre règle simple est un adversaire faible. Après le test, une règle plus forte a été essayée sur mai et juin seulement : l'avantage de l'algorithme y tombe de 123 % à 41 %. Elle n'a pas été jouée sur le test et ne change pas la décision.

**L'algorithme est retenu.** Il gagne 83 matinées sur 85. Il perd de peu le 3 juillet et le 17 août.

## Le contrôle après le test

| Mai et juin 2026, 41 matinées | Échecs évités par matin |
|---|---|
| Règle simple | 37 |
| Règle gloutonne : la paire d'arrêts qui évite le plus d'échecs par minute | 58 |
| Algorithme | 82 |

La règle gloutonne sera l'adversaire officiel sur les prochains mois publiés.

## Ce qui n'a pas marché

La météo et des arbres de décision devaient améliorer la prévision. Le gain est de 2 %, avec un intervalle de −3 % à 7 %. Rien ne prouve que ce soit mieux : la version simple est gardée.

## Les limites

- **Un seul camion ne règle pas le problème.** Il reste 437 échecs sur 532.
- **Le stock de 6 h est supposé.** Les autres tests rassurent, sans le remplacer.
- **Des vélos restent parfois dans le camion.** Quand le vrai stock diffère de l'hypothèse, des places manquent. Avec 65 % de stock, environ 7 vélos par matin sortent ainsi du rejeu, pour les deux joueurs.
- **404 noms de stations sur 518 sont écartés**, faute de capacité connue.
- **Les vrais camions sont invisibles.** On ne peut rien dire sur la qualité du travail de BIXI Montréal.
- **La demande perdue est invisible.** Une personne repartie sans vélo ne laisse aucun trajet.
- **Les capacités datent de décembre 2026.** Elles ont pu changer depuis l'été.
- **Les trajets sont publiés après plusieurs mois.** Pour un vrai usage, il faudrait un accès direct.
