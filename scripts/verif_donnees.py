"""Vérification de l'agent Données (scripts/verif_donnees.py).

Lance preparer_dataset() puis les contrôles exigés par AGENTS.md :
  1. colonnes attendues présentes et colonnes d'origine conservées ;
  2. même nombre de lignes que le CSV ;
  3. aucune valeur manquante ;
  4. numéros uniques ;
  5. composantes RGB entre 0 et 255 ;
  6. toutes les images existent.

Lancer depuis la racine du projet : uv run python scripts/verif_donnees.py
Code de sortie : 0 si tout passe, 1 sinon.
"""

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts.donnees import COLONNES_ATTENDUES, preparer_dataset

CHEMIN_CSV = "pokemon.csv"
COLONNES_DERIVEES = ["liste_types", "liste_couleurs", "log_taille", "log_poids"]


def main() -> int:
    """Exécute toutes les vérifications et affiche le détail de chaque contrôle."""
    racine = Path(CHEMIN_CSV).resolve().parent
    df = preparer_dataset(CHEMIN_CSV)
    brut = pd.read_csv(CHEMIN_CSV)
    echecs = []

    # 1. Colonnes attendues présentes et colonnes d'origine conservées
    manquantes = [c for c in COLONNES_ATTENDUES + COLONNES_DERIVEES if c not in df.columns]
    if manquantes:
        echecs.append(f"colonnes absentes du DataFrame : {manquantes}")
    else:
        print(f"OK  colonnes présentes ({len(df.columns)} au total, dont {COLONNES_DERIVEES})")

    # 2. Même nombre de lignes que le CSV
    if len(df) == len(brut):
        print(f"OK  nombre de lignes identique au CSV ({len(df)})")
    else:
        echecs.append(f"nombre de lignes {len(df)} != lignes du CSV {len(brut)}")

    # 3. Aucune valeur manquante
    n_manquantes = int(df.isna().sum().sum())
    if n_manquantes == 0:
        print("OK  aucune valeur manquante")
    else:
        echecs.append(f"{n_manquantes} valeur(s) manquante(s) : {df.isna().sum()[df.isna().sum() > 0].to_dict()}")

    # 4. Numéros uniques
    if df["numero"].is_unique:
        print(f"OK  numéros uniques ({df['numero'].nunique()} valeurs)")
    else:
        doublons = df["numero"][df["numero"].duplicated()].tolist()
        echecs.append(f"numéros en double : {doublons}")

    # 5. Composantes RGB entre 0 et 255
    hors_bornes = [
        (nom, c)
        for nom, couleurs in zip(df["nom"], df["liste_couleurs"])
        for c in couleurs
        if any((not isinstance(v, int)) or v < 0 or v > 255 for v in c)
    ]
    if not hors_bornes:
        print("OK  toutes les composantes RGB sont des entiers entre 0 et 255")
    else:
        echecs.append(f"composantes RGB hors [0, 255] : {hors_bornes}")

    # 6. Toutes les images existent
    manquantes_img = [img for img in df["image"] if not (racine / img).is_file()]
    if not manquantes_img:
        print(f"OK  toutes les images existent ({len(df)} fichiers trouvés dans images/)")
    else:
        echecs.append(f"images introuvables : {manquantes_img}")

    print("-" * 60)
    if echecs:
        print("ÉCHEC de la vérification :")
        for e in echecs:
            print(f"  - {e}")
        return 1
    print(f"SUCCÈS : toutes les vérifications passent ({len(df)} Pokémon, {len(df.columns)} colonnes).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
