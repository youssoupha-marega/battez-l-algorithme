# Utiliser l'API

Tout s'essaie dans le navigateur : [ouvrir l'API interactive](/api/docs).

| Adresse | Réponse |
|---|---|
| `GET /api/parties` | Les 20 matinées à jouer |
| `GET /api/parties/{jour}` | Ce qu'on sait la veille : stations, vélos, prévisions, temps de trajet |
| `POST /api/parties/{jour}/jouer` | Rejoue la matinée avec votre tournée, puis montre celles des adversaires |
| `GET /api/evaluation` | Le test complet, défaites comprises |

Un nombre positif charge des vélos, un nombre négatif les dépose.

```python
import httpx

site = "https://battez-l-algorithme-8effd31bd166.herokuapp.com"
jour = httpx.get(f"{site}/api/parties").json()[0]
tournee = {"arrets": [{"station": 0, "velos": 10}, {"station": 14, "velos": -10}]}
verdict = httpx.post(f"{site}/api/parties/{jour}/jouer", json=tournee).json()
print(verdict["vous"]["evites"], "contre", verdict["algorithme"]["evites"])
```

Une tournée impossible reçoit le code 422 et une phrase qui explique pourquoi.
