# Battez l'algorithme

**La question :** avant 6 h, où envoyer un camion pour que les gens trouvent un vélo le matin, et une place à l'arrivée ?

À Montréal, les vélos partagés quittent le Plateau le matin et s'entassent au centre-ville. Le jeu vous donne un camion, huit arrêts et deux heures. Les vrais trajets de la journée passent ensuite, un par un.

[Jouer](/){ .md-button }

!!! warning "Projet indépendant"
    Sans lien avec BIXI Montréal. Tous les résultats viennent d'une simulation.

## En une minute

- **Ce qu'on sait la veille :** les 20 derniers matins ouvrés.
- **Ce qu'on décide :** les stations, leur ordre et le nombre de vélos.
- **Ce qu'on mesure :** les échecs évités. Un échec, c'est un départ sans vélo ou un retour sans place.
- **Résultat :** sur 85 matinées jamais vues, l'algorithme évite 95 échecs par matin sur 532. Une règle simple, adversaire assez faible, en évite 39. [Voir le contrôle](resultats.md)

## Comment les pièces s'emboîtent

```mermaid
flowchart LR
  T[Trajets publics<br>2025 et 2026] --> P[Matinées de 40 stations]
  P --> O[Recherche de tournée<br>Python et Numba]
  O --> R[Résultats et 20 parties<br>fichiers JSON]
  R --> A[API<br>FastAPI]
  A --> W[Carte et jeu<br>React]
  W -->|votre tournée| A
```

Les calculs longs se font à part. Le serveur ne fait que rejouer une matinée, ce qui le garde petit et rapide.
