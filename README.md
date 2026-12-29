# Battez l'algorithme

**Avant 6 h, où envoyer un camion pour que les gens trouvent un vélo le matin ?** Tracez votre tournée sur la carte de Montréal, puis rejouez les vrais trajets de la journée contre un algorithme.

**[Jouer](https://battez-l-algorithme-8effd31bd166.herokuapp.com/)** · [Documentation](https://battez-l-algorithme-8effd31bd166.herokuapp.com/guide/) · [Essayer l'API](https://battez-l-algorithme-8effd31bd166.herokuapp.com/api/docs)

[![Le jeu : la carte des stations et la tournée](docs/images/jeu.png)](https://battez-l-algorithme-8effd31bd166.herokuapp.com/)

La première ouverture peut prendre quelques secondes : le petit serveur se réveille.

> Projet indépendant, sans lien avec BIXI Montréal. Tous les résultats viennent d'une simulation.

## Le problème et la solution

- **Le problème :** Le matin, les vélos partagés se vident dans certains quartiers et s'entassent dans d'autres. Des gens ne trouvent ni vélo ni place.
- **La solution :** Un algorithme trace la tournée d'un camion avant 6 h. Un jeu vous met face à lui.
- **Le résultat :** En simulation, il évite 95 départs ou retours ratés sur 532 par matin.

## Ce qu'on peut vérifier

- **85 matinées jamais vues.** L'algorithme évite 95 échecs par matin sur 532, contre 39 pour une règle simple. Un échec, c'est un départ sans vélo ou un retour sans place.
- **Un contrôle plus dur.** La règle simple est un adversaire faible. Face à une règle plus forte, essayée après le test sur mai et juin seulement, l'avantage tombe de 123 % à 41 %.
- **Les défaites.** Il perd 2 matinées sur 85, et l'une d'elles est dans le jeu.
- **La règle de décision** a été [enregistrée avant le test](docs/protocole.md).
- **Un essai qui n'a pas aidé.** Ajouter la météo et des arbres de décision n'apporte pas de gain prouvé.
- **Le même calcul partout.** Un test vérifie que le jeu redonne les chiffres publiés.

Un seul camion ne règle pas tout : il reste 437 échecs. [Toutes les limites](docs/resultats.md)

## Comment c'est fait

- **Recherche de tournée :** Python et Numba, programmation dynamique puis recherche locale sur 20 scénarios.
- **API :** FastAPI, avec sa page d'essai.
- **Interface :** React, TypeScript et Leaflet.
- **Documentation :** MkDocs, servie avec le site.
- **Automatisation :** GitHub Actions pour les tests et la mise en ligne.

Pour l'installer, suivez [Relancer chez soi](docs/relancer.md).

## Données et licences

Trajets et stations : [BIXI Montréal](https://bixi.com/fr/donnees-ouvertes/), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.fr), réduits à 40 stations et aux matins ouvrés. Météo : [Open-Meteo](https://open-meteo.com), CC BY 4.0. Carte : [OpenStreetMap](https://www.openstreetmap.org/copyright). Les fichiers de `donnees/` et `resultats/` en sont tirés et suivent ces licences. Seul le code est sous licence [MIT](LICENSE).

Réalisé par [Youssoupha Marega](https://www.youssouphamarega.com).
