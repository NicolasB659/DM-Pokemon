---
name: data-utils
description: "Fonctions partagées de lecture des données Pokémon (couleurs, types, codes hexadécimaux). À utiliser pour écrire ou utiliser scripts/data_utils.py. Ne sert pas au calcul des distances."
---

# Skill data-utils

Code à placer dans `scripts/data_utils.py`. Utilisé par les agents Données, Matching et Visualisation.

## Fonctions

- `parser_couleurs(chaine: str) -> list[list[int]]` : lit la chaîne JSON avec `json.loads` (jamais `eval`). Vérifie que chaque couleur a 3 entiers entre 0 et 255, sinon lève une `ValueError`.
- `separer_types(chaine: str) -> list[str]` : `"Grass/Poison"` donne `["Grass", "Poison"]`.
- `hex_vers_rgb(code: str) -> list[int]` : `"#FF8000"` donne `[255, 128, 0]`. Lève une `ValueError` si le code est invalide.

## Règles
- Fonctions pures : aucun accès au réseau, aucun fichier modifié, aucun code Streamlit.
- Une docstring en français par fonction.
- Si la fonction existe déjà, l'importer sans la réécrire : `from scripts.data_utils import parser_couleurs`.

## Vérification
Tester les exemples ci-dessus avec `uv run python` et lire la sortie avant de terminer.
