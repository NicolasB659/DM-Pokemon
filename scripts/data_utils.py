"""Skill data-utils : fonctions partagées de lecture des données Pokémon.

Fonctions pures : aucun accès réseau, aucun fichier modifié, aucun code Streamlit.
"""

import json


def parser_couleurs(chaine: str) -> list[list[int]]:
    """Lit une chaîne JSON de couleurs RGB.

    Entrée : chaîne JSON du type "[[143, 207, 179], [66, 111, 91]]".
    Sortie : liste de triplets d'entiers, ex. [[143, 207, 179], [66, 111, 91]].
    Lève une ValueError si la chaîne n'est pas une liste de triplets
    d'entiers compris entre 0 et 255.
    """
    couleurs = json.loads(chaine)
    if not isinstance(couleurs, list) or not couleurs:
        raise ValueError(f"Couleurs invalides : {chaine!r}")
    for couleur in couleurs:
        if (
            not isinstance(couleur, list)
            or len(couleur) != 3
            or not all(isinstance(v, int) and not isinstance(v, bool) for v in couleur)
            or not all(0 <= v <= 255 for v in couleur)
        ):
            raise ValueError(f"Couleur invalide (3 entiers entre 0 et 255 attendus) : {couleur!r}")
    return couleurs


def separer_types(chaine: str) -> list[str]:
    """Sépare une chaîne de types séparés par "/".

    Entrée : "Grass/Poison". Sortie : ["Grass", "Poison"].
    """
    return [t.strip() for t in chaine.split("/") if t.strip()]


def hex_vers_rgb(code: str) -> list[int]:
    """Convertit un code hexadécimal en triplet RGB.

    Entrée : code hexadécimal du type "#FF8000" (avec ou sans "#").
    Sortie : [255, 128, 0].
    Lève une ValueError si le code est invalide.
    """
    if not isinstance(code, str):
        raise ValueError(f"Code hexadécimal invalide : {code!r}")
    h = code.lstrip("#")
    if len(h) != 6 or any(c not in "0123456789abcdefABCDEF" for c in h):
        raise ValueError(f"Code hexadécimal invalide : {code!r}")
    return [int(h[i : i + 2], 16) for i in (0, 2, 4)]
