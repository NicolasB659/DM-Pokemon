"""Agent Visualisation : interface Streamlit et graphique en loi normale.

Fournit :
  - formulaire_criteres(df) -> dict : champs Streamlit, ne renvoie que les
    critères renseignés ;
  - graphique_normal(resultats, n) -> fig : courbe de la loi normale centrée
    réduite, la recherche au centre (x = 0) et les Pokémon projetés selon
    leur distance via positions_normales (scripts/distances.py) ;
  - afficher_resultats(resultats, n) : les n plus proches (image, nom, types,
    génération, taille, poids, couleurs, distance) puis le graphique.

Toute l'interface passe exclusivement par Streamlit (st.*), la figure est
affichée via st.pyplot. Aucun autre framework d'interface n'est utilisé.
Les distances ne sont pas recalculées ici : on lit la colonne "distance"
produite par l'agent Matching.
"""

import matplotlib

matplotlib.use("Agg")  # backend sans affichage, compatible Streamlit/headless

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

try:
    from scripts.distances import positions_normales
except ImportError:  # exécution directe depuis le dossier scripts/
    from distances import positions_normales

# Couleurs du graphique
COULEUR_COURBE = "#4C72B0"      # courbe de la loi normale
COULEUR_RECHERCHE = "#C44E52"    # étoile de la recherche au centre
COULEUR_POINTS = "#BBBBBB"       # tous les Pokémon
COULEUR_TOP = "#DD8452"          # n plus proches

# Note affichée sous le graphique (AGENTS.md)
NOTE_SOUS_GRAPHIQUE = (
    "Lecture du graphique : seul l'éloignement au centre (x = 0) a un sens, "
    "pas le côté (droite ou gauche) choisi pour désencombrer la figure. "
    "La courbe de la loi normale sert uniquement à la représentation : "
    "elle ne prouve pas que les distances suivent une loi normale."
)


def _tous_les_types(df: pd.DataFrame) -> list[str]:
    """Renvoie la liste triée de tous les types présents dans le DataFrame.

    Entrée : DataFrame préparé par preparer_dataset (colonne liste_types).
    Sortie : liste triée de types, ex. ["Bug", "Dark", ...].
    """
    return sorted({t for lt in df["liste_types"] for t in lt})


def formulaire_criteres(df: pd.DataFrame) -> dict:
    """Affiche les champs Streamlit des critères de recherche.

    Entrée : DataFrame préparé par preparer_dataset.
    Sortie : dictionnaire ne contenant que les critères renseignés :
      "types" (liste), "generation", "taille_m", "poids_kg", "couleur"
      (code hexadécimal) et/ou "mot_cle" (chaîne). Un critère laissé vide
      (case non cochée, champ vide) n'apparaît pas dans le dictionnaire.
    """
    st.subheader("🔎 Critères de recherche")
    st.caption(
        "Tous les critères sont facultatifs : au moins un doit être renseigné. "
        "Cochez une case ou remplissez un champ pour activer le critère."
    )

    criteres: dict = {}

    types = st.multiselect("Types du Pokémon", options=_tous_les_types(df))
    if types:
        criteres["types"] = list(types)

    if st.checkbox("Préciser une génération"):
        generation = st.number_input(
            "Génération",
            min_value=int(df["generation"].min()),
            max_value=int(df["generation"].max()),
            value=int(df["generation"].min()),
            step=1,
        )
        criteres["generation"] = int(generation)

    if st.checkbox("Préciser une taille"):
        taille = st.slider(
            "Taille (m)",
            min_value=float(df["taille_m"].min()),
            max_value=float(df["taille_m"].max()),
            value=float(df["taille_m"].min()),
            format="%.2f",
        )
        criteres["taille_m"] = float(taille)

    if st.checkbox("Préciser un poids"):
        poids = st.slider(
            "Poids (kg)",
            min_value=float(df["poids_kg"].min()),
            max_value=float(df["poids_kg"].max()),
            value=float(df["poids_kg"].min()),
            format="%.1f",
        )
        criteres["poids_kg"] = float(poids)

    if st.checkbox("Rechercher par couleur"):
        criteres["couleur"] = st.color_picker("Couleur recherchée", "#FF8000")

    mot_cle = st.text_input("Mot-clé (cherché dans le texte anglais du Pokémon)")
    if mot_cle.strip():
        criteres["mot_cle"] = mot_cle.strip()

    return criteres


def graphique_normal(resultats: pd.DataFrame, n: int) -> plt.Figure:
    """Construit la figure de la loi normale centrée réduite.

    Entrées :
      - resultats : DataFrame de l'agent Matching, trié par distance
        croissante, avec une colonne "distance" ;
      - n : nombre de Pokémon les plus proches à mettre en évidence.
    Sortie : figure matplotlib (plt.Figure).

    Construction (AGENTS.md + skill distances) :
      - la recherche est au centre, x = 0 (étoile rouge) ;
      - pour le Pokémon de rang i, x = ±d_i / σ avec σ = sqrt(moyenne(d²))
        (1 si σ = 0), en alternant droite (+) et gauche (−) selon le rang,
        et y = densité de la loi normale centrée réduite en x ;
      - les n plus proches sont mis en évidence et nommés.
    """
    # Tri défensif par distance croissante (copie : resultats n'est pas modifié)
    resultats = resultats.sort_values("distance", kind="mergesort")
    distances = resultats["distance"].to_numpy(dtype=float)
    x, y = positions_normales(distances)
    n_top = max(0, min(int(n), len(resultats)))

    fig, ax = plt.subplots(figsize=(10, 5.5))

    # Courbe de la loi normale centrée réduite sur le domaine utile
    xmax = max(4.0, float(np.max(np.abs(x))) * 1.15) if x.size else 4.0
    xs = np.linspace(-xmax, xmax, 400)
    densite = np.exp(-(xs**2) / 2) / np.sqrt(2 * np.pi)
    ax.plot(xs, densite, color=COULEUR_COURBE, linewidth=2,
            label="Loi normale centrée réduite")

    # La recherche au centre (x = 0)
    ax.axvline(0, color=COULEUR_RECHERCHE, linestyle="--", linewidth=1, alpha=0.7)
    ax.scatter([0.0], [1.0 / np.sqrt(2 * np.pi)], marker="*", s=300,
               color=COULEUR_RECHERCHE, zorder=5, label="Recherche (x = 0)")

    # Tous les Pokémon projetés selon leur distance (x, y de positions_normales)
    ax.scatter(x, y, s=28, color=COULEUR_POINTS, zorder=3,
               label="Tous les Pokémon")

    # Les n plus proches : mis en évidence et nommés
    if n_top:
        ax.scatter(x[:n_top], y[:n_top], s=70, color=COULEUR_TOP,
                   edgecolors="black", linewidths=0.6, zorder=4,
                   label=f"Les {n_top} plus proches")
        for i in range(n_top):
            nom = str(resultats.iloc[i]["nom"])
            ax.annotate(nom, (x[i], y[i]), textcoords="offset points",
                        xytext=(7, 7), fontsize=9, fontweight="bold",
                        color="#8C4A1F")

    ax.set_xlabel(
        "Écart à la recherche en unités normalisées (|x| = distance / σ) — "
        "le côté (gauche/droite) n'a pas de sens"
    )
    ax.set_ylabel("Densité de la loi normale centrée réduite")
    ax.set_title("Position des Pokémon autour de la recherche (centre x = 0)")
    ax.legend(loc="upper right")
    fig.tight_layout()
    return fig


def _pastilles_couleurs(liste_couleurs) -> str:
    """Construit le HTML de pastilles colorées pour une liste de triplets RGB.

    Entrée : liste de triplets RGB, ex. [[255, 128, 0], ...].
    Sortie : chaîne HTML affichant une pastille par couleur.
    """
    return " ".join(
        f'<span title="rgb({c[0]}, {c[1]}, {c[2]})" '
        f'style="display:inline-block;width:16px;height:16px;border-radius:50%;'
        f'background-color:rgb({c[0]},{c[1]},{c[2]});border:1px solid #555;'
        f'margin-right:4px;vertical-align:middle;"></span>'
        for c in liste_couleurs
    )


def afficher_resultats(resultats: pd.DataFrame, n: int) -> None:
    """Affiche les n plus proches résultats puis le graphique normal.

    Entrées :
      - resultats : DataFrame de l'agent Matching, trié par distance
        croissante, avec une colonne "distance" ;
      - n : nombre de Pokémon à afficher.
    Sortie : aucune (affichage Streamlit : pour chaque Pokémon du top n,
    image, nom, types, génération, taille, poids, couleurs et distance,
    puis la figure via st.pyplot et la note de lecture sous le graphique).
    """
    # Tri défensif par distance croissante (copie : resultats n'est pas modifié)
    resultats = resultats.sort_values("distance", kind="mergesort")
    top = resultats.head(int(n))
    st.subheader(f"🏆 Les {len(top)} Pokémon les plus proches de la recherche")

    for rang, (_, poke) in enumerate(top.iterrows(), start=1):
        cols = st.columns([1, 4])
        with cols[0]:
            st.image(poke["image"], width=140)
        with cols[1]:
            st.markdown(
                f"**{rang}. {poke['nom']}** (n°{poke['numero']}) — "
                f"distance : **{float(poke['distance']):.4f}**"
            )
            st.write(
                f"Types : {' / '.join(poke['liste_types'])} — "
                f"Génération : {poke['generation']}"
            )
            st.write(f"Taille : {poke['taille_m']} m — Poids : {poke['poids_kg']} kg")
            st.markdown(
                f"Couleurs : {_pastilles_couleurs(poke['liste_couleurs'])}",
                unsafe_allow_html=True,
            )
        st.divider()

    fig = graphique_normal(resultats, n)
    st.pyplot(fig)
    st.caption(NOTE_SOUS_GRAPHIQUE)
