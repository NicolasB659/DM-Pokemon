"""Skill distances : calculs partagés de distance entre couleurs et de
position sur la courbe normale.

Utilise numpy ; aucun code Streamlit ni graphique.
"""

import numpy as np


def distance_rgb(c1, c2) -> float:
    """Distance euclidienne normalisée entre deux couleurs RGB.

    Entrées : deux couleurs RGB (listes ou tableaux de 3 nombres).
    Sortie : float entre 0 (identiques) et 1 (noir vs blanc), obtenu en
    divisant la distance euclidienne par sqrt(3 * 255**2).
    Les valeurs sont converties en float avant la soustraction pour éviter
    les erreurs avec des uint8.
    """
    a = np.asarray(c1, dtype=float)
    b = np.asarray(c2, dtype=float)
    return float(np.sqrt(np.sum((a - b) ** 2)) / np.sqrt(3 * 255**2))


def positions_normales(distances) -> tuple[np.ndarray, np.ndarray]:
    """Projette des distances triées par ordre croissant sur la loi normale.

    Entrée : séquence de distances triées par ordre croissant.
    Sortie : tuple (x, y) de tableaux numpy.
      - sigma = sqrt(moyenne(d²)), ou 1 si sigma vaut 0 ;
      - x = ±d / sigma, en alternant droite (+) et gauche (-) selon le rang
        (rang pair à droite, rang impair à gauche) ;
      - y = densité de la loi normale centrée réduite en x,
        soit exp(-x² / 2) / sqrt(2π).
    """
    d = np.asarray(list(distances), dtype=float)
    sigma = float(np.sqrt(np.mean(d**2))) if d.size else 0.0
    if sigma == 0:
        sigma = 1.0
    signes = np.where(np.arange(d.size) % 2 == 0, 1.0, -1.0)
    x = signes * d / sigma
    y = np.exp(-(x**2) / 2) / np.sqrt(2 * np.pi)
    return x, y
