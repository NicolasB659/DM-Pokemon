---
name: distances
description: "Calculs partagés de distance entre couleurs et de position sur la courbe normale. À utiliser pour écrire ou utiliser scripts/distances.py. Ne sert pas au chargement des données."
---

# Skill distances

Code à placer dans `scripts/distances.py`. Utilisé par les agents Matching et Visualisation.

## Fonctions

- `distance_rgb(c1, c2) -> float` : distance euclidienne entre deux couleurs RGB, divisée par `sqrt(3 * 255**2)`. Résultat entre 0 et 1. Convertir en `float` avant la soustraction pour éviter les erreurs avec `uint8`.
- `positions_normales(distances) -> tuple[np.ndarray, np.ndarray]` : reçoit les distances triées par ordre croissant et renvoie `x` et `y`.
  - `σ = sqrt(moyenne(d²))`, ou 1 si σ vaut 0 ;
  - `x = ±d / σ`, en alternant droite et gauche selon le rang ;
  - `y = exp(-x² / 2) / sqrt(2π)`.

## Règles
- Utiliser numpy ; aucun code Streamlit ni graphique.
- Une docstring en français par fonction.
- Si la fonction existe déjà, l'importer sans la réécrire : `from scripts.distances import distance_rgb`.

## Vérification
Avec `uv run python` : noir et blanc donnent 1, deux couleurs identiques donnent 0, une distance nulle donne `x = 0`, et `|x|` croît avec la distance.
