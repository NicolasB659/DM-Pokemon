"""Orchestrateur : pipeline complet de l'application comparateur.py.

pipeline() enchaîne les trois agents (AGENTS.md, section Pipeline) :
  1. df = preparer_dataset() ;
  2. criteres = formulaire_criteres(df) — message et arrêt si vide ;
  3. resultats = score_global(df, criteres) ;
  4. afficher_resultats(resultats, n), n choisi par un curseur (5 par défaut).
"""

import streamlit as st

try:
    from scripts.donnees import preparer_dataset
    from scripts.matching import score_global
    from scripts.visualisation import afficher_resultats, formulaire_criteres
except ImportError:  # exécution directe depuis le dossier scripts/
    from donnees import preparer_dataset
    from matching import score_global
    from visualisation import afficher_resultats, formulaire_criteres


def pipeline() -> None:
    """Exécute le pipeline complet de l'application Streamlit.

    Entrées : aucune. Sortie : aucune (affichage Streamlit).
    Étapes :
      1. charge le dataset avec preparer_dataset() ;
      2. affiche le formulaire et récupère les critères renseignés — si aucun
         critère n'est renseigné, affiche un message et s'arrête ;
      3. calcule le classement avec score_global(df, criteres) ;
      4. affiche les n plus proches avec afficher_resultats(resultats, n),
         n étant choisi par un curseur (5 par défaut).
    """
    st.set_page_config(page_title="Comparateur de Pokémon", page_icon="🔎", layout="wide")
    st.title("🔎 Comparateur de Pokémon")
    st.caption(
        "Retrouvez les Pokémon les plus proches d'une recherche par "
        "caractéristiques (types, génération, taille, poids, couleur, mot-clé)."
    )

    # 1. Données
    df = preparer_dataset()

    # 2. Critères de recherche (formulaire Streamlit)
    criteres = formulaire_criteres(df)
    if not criteres:
        st.info(
            "Aucun critère renseigné : cochez une case ou remplissez un champ "
            "dans « Critères de recherche » pour lancer la comparaison."
        )
        return

    # 3. Classement par distance croissante
    resultats = score_global(df, criteres)

    # 4. Affichage des n plus proches (n au curseur, 5 par défaut)
    n = st.slider(
        "Nombre de Pokémon affichés",
        min_value=1,
        max_value=min(20, len(resultats)),
        value=min(5, min(20, len(resultats))),
    )
    afficher_resultats(resultats, n)
