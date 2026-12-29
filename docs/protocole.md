# Protocole de test

Écrit avant de lancer la moindre tournée. Seuls l'année 2025 et le mois de juin 2026 ont été regardés.

## La question

Avant 6 h, un camion déplace des vélos. Un algorithme choisit-il une meilleure tournée qu'une règle simple ?

## Le terrain

- Les 40 stations du Plateau-Mont-Royal et de Ville-Marie au plus fort déséquilibre moyen, de 6 h à 10 h, les jours ouvrés du 15 avril au 31 octobre 2025.
- Exclues : capacité inconnue, position qui a bougé de plus de 150 m, déséquilibre de plus de 1,5 fois la capacité.
- **Limite connue :** les capacités viennent du flux public de décembre 2026. Elles ont pu être différentes en été.

## Le départ

Le vrai stock de 6 h n'est pas publié. On suppose 50 % de la capacité partout, pour tous les joueurs. Trois autres tests : 35 %, 65 %, et 20 à 80 % tiré au hasard. Les tournées y sont décidées en croyant 50 %.

## Le rejeu

Les vrais trajets sont rejoués dans l'ordre, de 6 h à 10 h.

- Départ sans vélo : 1 échec, et l'arrivée du trajet est annulée.
- Retour sans place : 1 échec, et le vélo va à la station libre la plus proche de la zone.
- Le reste de la ville a un stock illimité ; ses échecs ne comptent pas.

**Le score** est le nombre d'échecs évités par rapport à « ne rien faire ».

On n'a pas le droit de parler de clients perdus, d'économies, ni de « mieux que BIXI » : les vrais camions et les demandes refusées sont invisibles. On dit « dans notre rejeu ».

## La tournée

- Un camion de 30 vélos, vide au départ et à la fin. Première station libre.
- Au plus 8 arrêts, une seule visite par station, 120 minutes.
- Trajet : vol d'oiseau × 1,4, à 20 km/h. Arrêt : 3 minutes. Chaque vélo chargé ou déposé : 30 secondes.

## Les joueurs

- **Ne rien faire.**
- **Règle simple :** du plus gros surplus prévu vers un gros manque proche.
- **Algorithme :** la tournée qui réduit le plus les échecs moyens sur les scénarios, par recherche locale.
- **Plafond :** la même recherche, en connaissant la journée. Personne ne peut le jouer ; il sert de repère.

## Les prévisions

- **A :** les 20 derniers jours ouvrés, pris comme 20 scénarios.
- **B :** ces scénarios ajustés aux totaux prévus par des arbres de décision (loi de Poisson), avec la météo prévue la veille.

Apprentissage de B : du 15 avril au 31 octobre 2025. Réglage : mai et juin 2026. **Test, ouvert une seule fois : juillet à octobre 2026.** Jours ouvrés non fériés.

## La décision

L'algorithme avec A est retenu si, face à la règle simple :

- il évite au moins 10 % d'échecs de plus ;
- l'intervalle à 95 % exclut zéro (tirage par blocs d'une semaine) ;
- il gagne au moins 3 mois sur 4 ;
- son avantage reste positif dans les trois autres tests de stock.

B remplace A seulement s'il évite 5 % d'échecs de plus, avec un intervalle qui exclut zéro.

Si l'algorithme perd, l'adversaire du jeu devient la règle simple, et tous les chiffres sont publiés quand même.

## Réglages, figés avant d'ouvrir le test

Faits sur mai et juin 2026 seulement (41 matinées) :

- La première recherche ignorait qu'une station pleine déborde sur ses voisines. L'algorithme optimise maintenant le rejeu complet des scénarios.
- Deux règles simples ont été essayées. L'adversaire est la plus forte : celle qui compte tous les vélos gagnés ou perdus dans la matinée (440 échecs par jour, contre 447 pour l'autre).
- Le plafond est une recherche, pas un maximum prouvé.
- L'intervalle porte sur le rapport des échecs évités, moins 1.

## Ajout après le test

Notre règle simple est un adversaire faible. Après le test, une règle plus forte a été essayée sur mai et juin seulement : l'avantage de l'algorithme y tombe de 123 % à 41 %. Elle n'a pas été jouée sur le test et ne change pas la décision. Elle devient l'adversaire officiel sur des mois nouveaux, dès leur publication.
