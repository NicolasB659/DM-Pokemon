"""Agent Données : préparation du dataset Pokémon à partir de pokemon.csv.

Fournit preparer_dataset(chemin="pokemon.csv") qui renvoie un DataFrame
contenant les colonnes d'origine plus liste_types, liste_couleurs,
log_taille et log_poids.
"""

import numpy as np
import pandas as pd

try:
    from scripts.data_utils import parser_couleurs, separer_types
except ImportError:  # exécution directe depuis le dossier scripts/
    from data_utils import parser_couleurs, separer_types

COLONNES_ATTENDUES = [
    "numero",
    "nom",
    "type",
    "generation",
    "taille_m",
    "poids_kg",
    "image",
    "texte",
    "couleurs",
]


def preparer_dataset(chemin: str = "pokemon.csv") -> pd.DataFrame:
    """Charge le CSV Pokémon, vérifie les colonnes et ajoute les colonnes dérivées.

    Entrée : chemin du fichier CSV (défaut "pokemon.csv").
    Sortie : DataFrame pandas contenant toutes les colonnes d'origine plus :
      - liste_types : liste des types du Pokémon (ex. ["Grass", "Poison"]) ;
      - liste_couleurs : liste de triplets RGB (ex. [[143, 207, 179], ...]) ;
      - log_taille : log10 de taille_m ;
      - log_poids : log10 de poids_kg.
    Lève une ValueError si des colonnes attendues sont absentes du CSV.
    """
    df = pd.read_csv(chemin)
    manquantes = [c for c in COLONNES_ATTENDUES if c not in df.columns]
    if manquantes:
        raise ValueError(f"Colonnes attendues absentes de {chemin} : {manquantes}")

    df["liste_types"] = df["type"].apply(separer_types)
    df["liste_couleurs"] = df["couleurs"].apply(parser_couleurs)
    df["log_taille"] = np.log10(df["taille_m"])
    df["log_poids"] = np.log10(df["poids_kg"])
    return df
