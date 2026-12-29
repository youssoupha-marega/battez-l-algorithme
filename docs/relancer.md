# Relancer chez soi

Il faut Python 3.12 et Node 22.

```bash
git clone https://github.com/youssoupha-marega/battez-l-algorithme
cd battez-l-algorithme
pip install -r requirements-dev.txt
npm --prefix interface ci && npm --prefix interface run build
mkdocs build
uvicorn tournee.api:app        # http://localhost:8000
```

## Refaire les calculs

Téléchargez dans `donnees/brut/` :

- `2025.zip` et `2026.zip`, depuis [les données ouvertes de BIXI](https://bixi.com/fr/donnees-ouvertes/) ;
- `info.json`, depuis [le flux des stations](https://gbfs.velobixi.com/gbfs/fr/station_information.json).

Ce flux change avec les saisons. Pour garder les 40 mêmes stations, conservez `donnees/stations.json`.

```bash
pip install -r requirements-calcul.txt
python -m tournee.preparer
python -m tournee.evaluer reglage
python -m tournee.evaluer test
python -m tournee.parties
python -m tournee.audit
```

## Vérifier le code

```bash
pytest
npm --prefix interface test
```
