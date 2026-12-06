"""Vérification de l'agent Matching (scripts/verif_matching.py).

Lance score_global() puis les contrôles exigés par AGENTS.md :
  1. chercher les caractéristiques exactes d'un Pokémon du tableau le place
     à la distance 0 (et en tête du classement) ;
  2. toutes les distances sont entre 0 et 1 ;
  3. le tri est croissant par distance ;
  4. le DataFrame d'entrée n'est pas modifié ;
  5. une ValueError est levée quand aucun critère n'est renseigné ;
  6. mêmes contrôles sur une recherche partielle (sous-ensemble de critères).

Lancer depuis la racine du projet : uv run python scripts/verif_matching.py
Code de sortie : 0 si tout passe, 1 sinon.
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts.donnees import preparer_dataset
from scripts.matching import score_global


def rgb_vers_hex(couleur) -> str:
    """Convertit un triplet RGB en code hexadécimal.

    Entrée : triplet RGB, ex. [255, 128, 0]. Sortie : "#FF8000".
    """
    return "#" + "".join(f"{int(v):02X}" for v in couleur)


def premier_mot_long(texte: str) -> str:
    """Renvoie le premier mot d'au moins 5 lettres du texte (pour mot_cle).

    Entrée : chaîne de caractères. Sortie : mot en minuscules présent dans
    le texte, afin que la distance mot_cle du Pokémon de référence soit 0.
    """
    mots = [m for m in re.findall(r"[A-Za-z]+", str(texte)) if len(m) >= 5]
    return mots[0].lower() if mots else str(texte).split()[0].lower()


def main() -> int:
    """Exécute toutes les vérifications et affiche le détail de chaque contrôle."""
    df = preparer_dataset("pokemon.csv")
    echecs = []

    # Pokémon de référence : le premier du tableau, avec ses caractéristiques exactes
    poke = df.iloc[0]
    criteres = {
        "types": list(poke["liste_types"]),
        "generation": int(poke["generation"]),
        "taille_m": float(poke["taille_m"]),
        "poids_kg": float(poke["poids_kg"]),
        "couleur": rgb_vers_hex(poke["liste_couleurs"][0]),
        "mot_cle": premier_mot_long(poke["texte"]),
    }
    print(f"Pokémon de référence : {poke['nom']} (n°{poke['numero']})")
    print(f"Critères exacts : {criteres}")

    res = score_global(df, criteres)

    # 1. Caractéristiques exactes -> distance 0 et première place
    d_ref = float(res.loc[res["numero"] == poke["numero"], "distance"].iloc[0])
    if abs(d_ref) < 1e-12:
        print(f"OK  les caractéristiques exactes de {poke['nom']} donnent la distance 0 ({d_ref})")
    else:
        echecs.append(f"{poke['nom']} devrait être à distance 0, distance obtenue : {d_ref}")
    if res.iloc[0]["numero"] == poke["numero"] and abs(float(res.iloc[0]["distance"])) < 1e-12:
        print(f"OK  {poke['nom']} est en tête du classement (distance 0)")
    else:
        echecs.append(
            f"tête du classement : {res.iloc[0]['nom']} (distance {res.iloc[0]['distance']}) "
            f"au lieu de {poke['nom']}"
        )

    # 2. Toutes les distances entre 0 et 1
    d = res["distance"].astype(float)
    if (d >= -1e-12).all() and (d <= 1 + 1e-12).all():
        print(f"OK  toutes les distances sont entre 0 et 1 (min {d.min():.6f}, max {d.max():.6f})")
    else:
        echecs.append(f"distances hors [0, 1] : min {d.min()}, max {d.max()}")

    # 3. Tri croissant par distance
    if res["distance"].is_monotonic_increasing:
        print("OK  le tri est croissant par distance")
    else:
        echecs.append("le tri par distance n'est pas croissant")

    # 4. Le DataFrame d'entrée n'est pas modifié
    if "distance" not in df.columns:
        print("OK  le DataFrame d'entrée n'est pas modifié (pas de colonne distance ajoutée)")
    else:
        echecs.append("le DataFrame d'entrée a été modifié (colonne distance présente)")

    # 5. ValueError si aucun critère renseigné
    for criteres_vides in ({}, {"types": [], "generation": None, "mot_cle": ""}):
        try:
            score_global(df, criteres_vides)
        except ValueError:
            print(f"OK  ValueError levée pour criteres={criteres_vides}")
        else:
            echecs.append(f"pas de ValueError levée pour criteres={criteres_vides}")

    # 6. Recherche partielle : distances dans [0, 1] et tri croissant
    res2 = score_global(df, {"generation": 3, "mot_cle": "dragon"})
    d2 = res2["distance"].astype(float)
    if (d2 >= -1e-12).all() and (d2 <= 1 + 1e-12).all() and res2["distance"].is_monotonic_increasing:
        print(
            f"OK  recherche partielle (generation=3, mot_cle='dragon') : distances dans [0, 1], "
            f"tri croissant, tête = {res2.iloc[0]['nom']} (distance {res2.iloc[0]['distance']:.6f})"
        )
    else:
        echecs.append("recherche partielle : distances hors [0, 1] ou tri non croissant")

    print("-" * 60)
    if echecs:
        print("ÉCHEC de la vérification :")
        for e in echecs:
            print(f"  - {e}")
        return 1
    print(f"SUCCÈS : toutes les vérifications passent ({len(res)} Pokémon classés).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
