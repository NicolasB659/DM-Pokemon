"""Agent Matching : mesure l'écart entre chaque Pokémon et une recherche.

Fournit score_global(df, criteres) qui renvoie une copie du DataFrame
avec une colonne "distance", triée par distance croissante.

Aucun code Streamlit ni graphique ici.
"""

import numpy as np
import pandas as pd

try:
    from scripts.data_utils import hex_vers_rgb
    from scripts.distances import distance_rgb
except ImportError:  # exécution directe depuis le dossier scripts/
    from data_utils import hex_vers_rgb
    from distances import distance_rgb


def _est_renseigne(valeur) -> bool:
    """Indique si un critère est renseigné (ni None ni conteneur vide).

    Entrée : valeur quelconque d'un critère.
    Sortie : True si le critère participe au calcul, False sinon.
    """
    if valeur is None:
        return False
    if isinstance(valeur, (str, list, tuple, set, dict)) and len(valeur) == 0:
        return False
    return True


def _distance_types(liste_types, demandes) -> float:
    """Part des types demandés que le Pokémon ne possède pas.

    Entrées : liste des types du Pokémon, liste des types demandés.
    Sortie : float entre 0 (tous les types demandés sont présents) et 1
    (aucun type demandé présent), égal à manquants / nombre de demandes.
    """
    demandes = [str(t).strip() for t in demandes]
    manquants = sum(1 for t in demandes if t not in liste_types)
    return manquants / len(demandes)


def score_global(df: pd.DataFrame, criteres: dict) -> pd.DataFrame:
    """Calcule la distance globale entre chaque Pokémon et les critères.

    Entrées :
      - df : DataFrame préparé par preparer_dataset (avec liste_types,
        liste_couleurs, log_taille et log_poids) ;
      - criteres : dictionnaire dont les clés facultatives sont "types"
        (liste de types), "generation", "taille_m", "poids_kg", "couleur"
        (code hexadécimal) et "mot_cle" (chaîne cherchée dans "texte",
        sans tenir compte de la casse). Seuls les critères renseignés
        participent au calcul.
    Sortie : copie de df avec une colonne "distance" — moyenne des
      distances des seuls critères renseignés, chaque distance étant entre
      0 (identique) et 1 — triée par distance croissante. Le DataFrame
      d'entrée n'est pas modifié.
    Lève une ValueError si aucun critère n'est renseigné.

    Formules (AGENTS.md) :
      - types : part des types demandés que le Pokémon n'a pas ;
      - generation : écart absolu divisé par l'étendue des générations ;
      - taille_m / poids_kg : écart absolu entre les log10 divisé par
        l'étendue des log10, plafonné à 1 ;
      - couleur : plus petite distance RGB (normalisée) entre le code
        hexadécimal demandé et les couleurs du Pokémon ;
      - mot_cle : 0 si le mot est présent dans "texte" (casse ignorée),
        1 sinon.
      Si une étendue vaut 0, la distance correspondante vaut 0.
    """
    if not isinstance(criteres, dict):
        raise ValueError("criteres doit être un dictionnaire de critères.")

    res = df.copy()
    morceaux = {}

    if _est_renseigne(criteres.get("types")):
        demandes = list(criteres["types"])
        morceaux["types"] = res["liste_types"].apply(
            lambda lt: _distance_types(lt, demandes)
        )

    if _est_renseigne(criteres.get("generation")):
        cible = float(criteres["generation"])
        etendue = float(res["generation"].max() - res["generation"].min())
        if etendue == 0:
            morceaux["generation"] = pd.Series(0.0, index=res.index)
        else:
            morceaux["generation"] = (
                (res["generation"].astype(float) - cible).abs() / etendue
            )

    if _est_renseigne(criteres.get("taille_m")):
        cible = float(np.log10(float(criteres["taille_m"])))
        etendue = float(res["log_taille"].max() - res["log_taille"].min())
        if etendue == 0:
            morceaux["taille_m"] = pd.Series(0.0, index=res.index)
        else:
            morceaux["taille_m"] = (
                (res["log_taille"] - cible).abs() / etendue
            ).clip(upper=1.0)

    if _est_renseigne(criteres.get("poids_kg")):
        cible = float(np.log10(float(criteres["poids_kg"])))
        etendue = float(res["log_poids"].max() - res["log_poids"].min())
        if etendue == 0:
            morceaux["poids_kg"] = pd.Series(0.0, index=res.index)
        else:
            morceaux["poids_kg"] = (
                (res["log_poids"] - cible).abs() / etendue
            ).clip(upper=1.0)

    if _est_renseigne(criteres.get("couleur")):
        cible = hex_vers_rgb(criteres["couleur"])
        morceaux["couleur"] = res["liste_couleurs"].apply(
            lambda couleurs: min(distance_rgb(c, cible) for c in couleurs)
        )

    if _est_renseigne(criteres.get("mot_cle")):
        mot = str(criteres["mot_cle"]).lower()
        morceaux["mot_cle"] = res["texte"].apply(
            lambda texte: 0.0 if mot in str(texte).lower() else 1.0
        )

    if not morceaux:
        raise ValueError("Aucun critère de recherche renseigné.")

    res["distance"] = pd.concat(morceaux.values(), axis=1).mean(axis=1)
    return res.sort_values("distance", kind="mergesort")
