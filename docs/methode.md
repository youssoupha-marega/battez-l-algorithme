# La méthode

## Le rejeu

On suppose chaque station à moitié pleine à 6 h. Les vrais trajets passent ensuite dans l'ordre.

- Un départ sans vélo est un échec, et le retour de ce trajet disparaît.
- Un retour sans place est un échec. Le vélo va à la station libre la plus proche.

## La recherche de tournée

1. Les 20 derniers matins ouvrés servent de 20 versions possibles de demain.
2. Pour chaque station, on calcule les échecs moyens selon le nombre de vélos au départ.
3. Une première recherche change l'ordre des arrêts. Pour chaque ordre, un calcul exact (programmation dynamique) choisit les vélos à charger et à déposer.
4. Une seconde recherche fait 6 000 petites modifications et rejoue à chaque fois les 20 matins complets.

La seconde recherche est venue pendant le réglage. La première ignorait qu'une station pleine déborde sur ses voisines : même en connaissant la journée, elle faisait parfois moins bien.

## Les adversaires

- **La règle simple** va du plus gros surplus prévu vers un gros manque proche. Deux versions ont été essayées ; la plus forte est gardée.
- **Le plafond** est la même recherche, mais en connaissant la journée. C'est un repère, pas un maximum prouvé : l'algorithme le dépasse 7 fois sur 85.
