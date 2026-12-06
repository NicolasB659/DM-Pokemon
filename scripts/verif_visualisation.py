"""Vérification de l'agent Visualisation (scripts/verif_visualisation.py).

Contrôles exigés par AGENTS.md :
  1. la figure se crée sans erreur (graphique_normal sur de vraies données) ;
  2. |x| croît avec la distance (points tracés dans la figure + positions_normales) ;
  3. une distance nulle donne x = 0 (figure + positions_normales, cas σ = 0) ;
  4. comparateur.py démarre sans exception
     (streamlit.testing.v1.AppTest.from_file("comparateur.py")), d'abord avec
     le formulaire vide, puis avec des critères renseignés (résultats affichés).

Contrôles supplémentaires :
  - formulaire_criteres ne renvoie que les critères renseignés (dict vide par défaut) ;
  - la figure utilise bien positions_normales de scripts/distances.py ;
  - les n plus proches sont mis en évidence et nommés dans la figure ;
  - la note de lecture est affichée sous le graphique dans l'application.

Lancer depuis la racine du projet : uv run python scripts/verif_visualisation.py
Code de sortie : 0 si tout passe, 1 sinon.
"""

import os
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))
os.chdir(RACINE)  # lancer depuis la racine : pokemon.csv et images/ y sont relatifs

import matplotlib.pyplot as plt
import numpy as np

from scripts.distances import positions_normales
from scripts.donnees import preparer_dataset
from scripts.matching import score_global
from scripts.visualisation import (
    NOTE_SOUS_GRAPHIQUE,
    afficher_resultats,
    formulaire_criteres,
    graphique_normal,
)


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


def verifier_positions_normales(echecs: list) -> None:
    """Contrôles 2 et 3 sur positions_normales (synthétiques).

    Ajoute un message dans echecs si |x| ne croît pas avec la distance,
    si une distance nulle ne donne pas x = 0, si les signes n'alternent pas
    ou si y n'est pas la densité normale en x.
    """
    d = np.array([0.0, 0.05, 0.2, 0.6, 1.0])
    x, y = positions_normales(d)
    if np.all(np.diff(np.abs(x)) >= -1e-12):
        print(f"OK  positions_normales : |x| croît avec la distance (x = {np.round(x, 4)})")
    else:
        echecs.append(f"positions_normales : |x| ne croît pas avec la distance : {x}")
    if abs(x[0]) < 1e-12:
        print("OK  positions_normales : une distance nulle donne x = 0")
    else:
        echecs.append(f"positions_normales : distance nulle mais x[0] = {x[0]}")
    signes_attendus = np.where(np.arange(d.size) % 2 == 0, 1.0, -1.0)
    if np.all(x[1:] * signes_attendus[1:] > 0):
        print("OK  positions_normales : alternance droite/gauche selon le rang")
    else:
        echecs.append(f"positions_normales : signes non alternés : {x}")
    y_attendu = np.exp(-(x**2) / 2) / np.sqrt(2 * np.pi)
    if np.allclose(y, y_attendu):
        print("OK  positions_normales : y = densité de la loi normale centrée réduite en x")
    else:
        echecs.append("positions_normales : y n'est pas la densité normale en x")

    # Cas σ = 0 (toutes les distances nulles) : σ remplacé par 1, x = 0 partout
    x0, y0 = positions_normales([0.0, 0.0, 0.0])
    if np.allclose(x0, 0.0) and np.allclose(y0, 1.0 / np.sqrt(2 * np.pi)):
        print("OK  positions_normales : σ = 0 remplacé par 1, toutes les distances nulles donnent x = 0")
    else:
        echecs.append(f"positions_normales : cas σ = 0 incorrect (x = {x0})")


def verifier_figure(res, n: int, echecs: list) -> None:
    """Contrôles 1, 2 et 3 à travers la figure produite par graphique_normal.

    Entrées : res (DataFrame trié par distance croissante, avec une distance
    nulle en tête), n (nombre de Pokémon soulignés), echecs (liste à remplir).
    """
    # 1. La figure se crée sans erreur
    try:
        fig = graphique_normal(res, n)
    except Exception as exc:  # noqa: BLE001
        echecs.append(f"graphique_normal a levé une exception : {exc!r}")
        print(f"ÉCHEC  graphique_normal a levé une exception : {exc!r}")
        return
    if not isinstance(fig, plt.Figure) or not fig.axes:
        echecs.append("graphique_normal n'a pas renvoyé une figure matplotlib avec un axe")
        print("ÉCHEC  graphique_normal n'a pas renvoyé une figure matplotlib valide")
        return
    print(f"OK  la figure se crée sans erreur ({type(fig).__name__}, {len(fig.axes)} axe(s))")

    ax = fig.axes[0]
    d = res["distance"].to_numpy(dtype=float)

    # La figure projette les distances avec positions_normales
    x_attendu, _ = positions_normales(d)
    collections = [c for c in ax.collections if len(c.get_offsets()) == len(d)]
    if not collections:
        echecs.append("aucun nuage de points de la taille de resultats dans la figure")
        print("ÉCHEC  nuage de tous les Pokémon introuvable dans la figure")
        return
    xs = collections[0].get_offsets()[:, 0]
    if np.allclose(xs, x_attendu):
        print("OK  la figure utilise positions_normales(distances) de scripts/distances.py")
    else:
        echecs.append("les x tracés ne correspondent pas à positions_normales(distances)")

    # 2. |x| croît avec la distance (res est trié par distance croissante)
    if np.all(np.diff(np.abs(xs)) >= -1e-12):
        print(f"OK  dans la figure, |x| croît avec la distance (min {np.abs(xs).min():.4f}, "
              f"max {np.abs(xs).max():.4f})")
    else:
        echecs.append("dans la figure, |x| ne croît pas avec la distance")

    # 3. Une distance nulle donne x = 0
    if abs(d[0]) < 1e-12 and abs(xs[0]) < 1e-12:
        print("OK  dans la figure, la distance nulle (recherche exacte) donne x = 0")
    else:
        echecs.append(f"dans la figure, distance nulle d[0]={d[0]} mais x[0]={xs[0]}")

    # Les n plus proches sont mis en évidence et nommés
    top_collections = [c for c in ax.collections if len(c.get_offsets()) == min(n, len(d))]
    if top_collections and len(ax.texts) >= min(n, len(d)):
        noms = [t.get_text() for t in ax.texts]
        print(f"OK  les {min(n, len(d))} plus proches sont mis en évidence et nommés : {noms}")
    else:
        echecs.append("les n plus proches ne sont pas tous nommés/soulignés dans la figure")
    plt.close(fig)


def verifier_formulaire(df, echecs: list) -> None:
    """formulaire_criteres ne renvoie que les critères renseignés.

    En exécution « bare » (hors AppTest), tous les champs ont leur valeur par
    défaut (vides) : le dictionnaire renvoyé doit être vide.
    """
    try:
        criteres = formulaire_criteres(df)
    except Exception as exc:  # noqa: BLE001
        echecs.append(f"formulaire_criteres a levé une exception : {exc!r}")
        print(f"ÉCHEC  formulaire_criteres a levé une exception : {exc!r}")
        return
    if isinstance(criteres, dict) and not criteres:
        print("OK  formulaire_criteres renvoie un dict vide quand aucun critère n'est renseigné")
    else:
        echecs.append(f"formulaire_criteres devrait renvoyer {{}} par défaut, reçu : {criteres!r}")


def verifier_comparateur(echecs: list) -> None:
    """Contrôle 4 : comparateur.py démarre sans exception via AppTest.

    AGENTS.md demande AppTest.from_file("comparateur.py") : AppTest résout les
    chemins relatifs par rapport au fichier appelant (scripts/), on passe donc
    le chemin absolu vers comparateur.py à la racine du projet.
    """
    from streamlit.testing.v1 import AppTest

    chemin_comparateur = str(RACINE / "comparateur.py")
    at = AppTest.from_file(chemin_comparateur, default_timeout=120)

    # Premier lancement : formulaire vide -> message, pas d'exception
    at.run(timeout=120)
    if at.exception:
        echecs.append(f"comparateur.py a levé une exception au lancement : "
                      f"{[e.value for e in at.exception]}")
        print(f"ÉCHEC  comparateur.py a levé une exception : {[e.value for e in at.exception]}")
        return
    print("OK  comparateur.py démarre sans exception (AppTest.from_file('comparateur.py'))")
    if at.info and any("Aucun critère" in i.value for i in at.info):
        print("OK  sans critère renseigné, un message est affiché et le pipeline s'arrête")
    else:
        echecs.append("sans critère, le message d'attente n'est pas affiché")

    # Deuxième lancement : on renseigne des critères via les widgets
    at.multiselect[0].set_value(["Grass"])          # types
    at.checkbox[0].set_value(True)                  # génération
    at.text_input[0].set_value("dragon")            # mot-clé
    at.run(timeout=120)
    if at.exception:
        echecs.append(f"comparateur.py a levé une exception avec des critères : "
                      f"{[e.value for e in at.exception]}")
        print(f"ÉCHEC  comparateur.py a levé une exception avec des critères : "
              f"{[e.value for e in at.exception]}")
        return
    print("OK  comparateur.py tourne sans exception avec des critères renseignés "
          "(types=['Grass'], génération cochée, mot-clé='dragon')")

    sous_titres = [s.value for s in at.subheader]
    if any("plus proches" in s for s in sous_titres):
        print(f"OK  les résultats s'affichent : {sous_titres}")
    else:
        echecs.append(f"aucun sous-titre de résultats affiché : {sous_titres}")

    n_images = len(at.image)
    if n_images >= 5:  # 5 images de Pokémon + la figure rendue en image par st.pyplot
        print(f"OK  les images des Pokémon et la figure sont affichées ({n_images} éléments image)")
    else:
        echecs.append(f"pas assez d'images affichées : {n_images}")

    if at.slider and at.slider[0].value == 5:
        print("OK  le curseur 'Nombre de Pokémon affichés' vaut 5 par défaut")
    else:
        echecs.append(f"curseur par défaut incorrect : {[s.value for s in at.slider]}")

    # Le curseur change le nombre de résultats affichés
    at.slider[0].set_value(3)
    at.run(timeout=120)
    if at.exception:
        echecs.append(f"comparateur.py a levé une exception après changement du curseur : "
                      f"{[e.value for e in at.exception]}")
    else:
        sous_titres = [s.value for s in at.subheader]
        if any("Les 3 Pokémon" in s for s in sous_titres):
            print(f"OK  le curseur à 3 affiche bien 3 résultats : {sous_titres}")
        else:
            echecs.append(f"le curseur à 3 n'a pas changé l'affichage : {sous_titres}")

    # Note de lecture affichée sous le graphique
    captions = [c.value for c in at.caption]
    if any("éloignement" in c and "ne prouve pas" in c for c in captions):
        print("OK  la note de lecture est affichée sous le graphique "
              "(éloignement seul signifiant, la courbe ne prouve pas une loi normale)")
    else:
        echecs.append(f"note de lecture manquante sous le graphique : {captions}")
    if NOTE_SOUS_GRAPHIQUE and "loi normale" in NOTE_SOUS_GRAPHIQUE:
        print("OK  la constante NOTE_SOUS_GRAPHIQUE est définie dans scripts/visualisation.py")


def main() -> int:
    """Exécute toutes les vérifications et affiche le détail de chaque contrôle."""
    df = preparer_dataset("pokemon.csv")
    echecs: list = []

    # Recherche avec les caractéristiques exactes d'un Pokémon : distance 0 en tête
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
    res = score_global(df, criteres)
    print(f"Tête du classement : {res.iloc[0]['nom']} (distance {res.iloc[0]['distance']:.6f})")

    n = 5
    for nom, fonction, args in (
        ("positions_normales", verifier_positions_normales, ()),
        ("figure", verifier_figure, (res, n)),
        ("formulaire", verifier_formulaire, (df,)),
        ("comparateur (AppTest)", verifier_comparateur, ()),
    ):
        try:
            fonction(*args, echecs)
        except Exception as exc:  # noqa: BLE001
            echecs.append(f"{nom} : exception inattendue {exc!r}")
            print(f"ÉCHEC  {nom} : exception inattendue {exc!r}")

    print("-" * 60)
    if echecs:
        print("ÉCHEC de la vérification :")
        for e in echecs:
            print(f"  - {e}")
        return 1
    print("SUCCÈS : toutes les vérifications de l'agent Visualisation passent.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
