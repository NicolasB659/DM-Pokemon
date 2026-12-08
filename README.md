# Comparateur de Pokémon

Pour la structure agentique j'ai décidé de mettre en place une application Streamlit qui retrouve les Pokémons les plus proches d'une recherche par caractéristiques (types, génération, taille, poids, couleur, mot-clé).
On peut choisir n pokémons les plus proches de notre recherche puis l'application fait une visualisation sous forme d'une loi normale. Le centre est le pokémon le plus proche de notre recherche puis des plus proches ou plus éloignées quand on prend de la distance avec le centre. 

On demande à l'orchestrateur d'écrire un bilan sur le fonctionnemen, les agents et les skills dans le readme, qui sert de base pour répondre aux questions formulées par l'exercice. 

## Lancement

Depuis la racine du projet :

```bash
uv run streamlit run comparateur.py
```

L'application charge `pokemon.csv`, affiche un formulaire de critères, puis le
classement des Pokémon les plus proches et un graphique en loi normale.
La structure agentique a pris 14 minutes pour tourner et écrire les différents scripts. 

## Architecture

```
.
├── .vibe
│   ├── agents
│   │   ├── donnees.toml
│   │   ├── matching.toml
│   │   └── visualisation.toml
│   └── skills
│       ├── data-utils
│       │   └── SKILL.md
│       └── distances
│           └── SKILL.md
├── AGENTS.md
├── comparateur.py
├── dm_python_s1.ipynb
├── images
├── pokemon.csv
├── pyproject.toml
├── README.md
├── scripts
│   ├── __init__.py
│   ├── __pycache__
│   ├── data_utils.py
│   ├── distances.py
│   ├── donnees.py
│   ├── matching.py
│   ├── orchestrateur.py
│   ├── verif_donnees.py
│   ├── verif_matching.py
│   ├── verif_visualisation.py
│   └── visualisation.py
├── src
└── uv.lock
```

### Skills partagés

- **`data-utils`** (`scripts/data_utils.py`). Trois fonctions pures de lecture
  des données brutes, utilisées telles quelles par les trois agents :
  - `parser_couleurs(chaine)` : convertit la colonne `couleurs` (chaîne JSON de
    1 à 3 triplets RGB, ex. `"[[143, 207, 179], [66, 111, 91]]"`) en liste de
    triplets d'entiers, en validant que chaque composante est un entier entre
    0 et 255
  - `separer_types(chaine)` : découpe la colonne `type` séparée par `/`
    (`"Grass/Poison"` → `["Grass", "Poison"]`)
  - `hex_vers_rgb(code)` : convertit un code hexadécimal saisi par
    l'utilisateur (`"#FF8000"` → `[255, 128, 0]`)

  **Justification** : ces trois conversions sont nécessaires à plusieurs
  endroits du projet (lecture du CSV, calcul de la distance couleur, affichage
  des résultats). Les centraliser dans un seul module garantit qu'elles sont
  faites de la même façon partout. Sans ce partage, chaque agent risquerait de
  réimplémenter ces conversions différemment, avec des comportements incohérents
  et des failles de validation.

- **`distances`** (`scripts/distances.py`). Deux calculs partagés, utilisés
  tels quels par les agents Matching et Visualisation :
  - `distance_rgb(c1, c2)` : distance euclidienne entre deux couleurs RGB,
    divisée par la distance maximale possible `sqrt(3 * 255**2)`, pour obtenir
    un float entre 0 (couleurs identiques) et 1 (noir vs blanc) ;
  - `positions_normales(distances)` : projette une liste de distances triées
    par ordre croissant sur la courbe de la loi normale centrée réduite et
    renvoie les coordonnées `(x, y)` des points à tracer : `x = ±d / σ` avec
    `σ = sqrt(moyenne(d²))` (1 si σ = 0), en alternant droite et gauche selon
    le rang, et `y` = densité normale en `x`.

  **Justification** : le calcul de la distance couleur intervient dans le score
  de l'agent Matching, tandis que la projection sur la loi normale sert à
  l'agent Visualisation pour dessiner le graphique. Les regrouper dans un seul
  module garantit que les deux agents partagent exactement la même définition
  mathématique et que le graphique reflète fidèlement les distances réellement calculées.
  Un détail d'implémentation y est aussi centralisé : la conversion en `float`
  avant la soustraction, qui évite les erreurs de dépassement avec des `uint8`.

### Agents

- **Agent Données** (`scripts/donnees.py`) 
  `preparer_dataset(chemin="pokemon.csv")` charge le CSV, vérifie que les neuf
  colonnes attendues sont présentes (`numero`, `nom`, `type`, `generation`,
  `taille_m`, `poids_kg`, `image`, `texte`, `couleurs` ou `ValueError` sinon),
  puis ajoute quatre colonnes dérivées :
  - `liste_types` : `type` découpé en liste via `separer_types`
    (`"Grass/Poison"` → `["Grass", "Poison"]`) ;
  - `liste_couleurs` : `couleurs` parsé en liste de triplets RGB via
    `parser_couleurs` ;
  - `log_taille` et `log_poids`
  Les colonnes d'origine sont conservées telles quelles pour l'affichage.

  **Justification** : les agents Matching et Visualisation ont besoin de
  comparer les Pokémon, mais le CSV brut contient ces informations
  sous forme de chaînes. Cet agent fait cette mise en forme une seule fois, en
  amont, en s'appuyant sur le skill `data-utils` pour le parsing. Ainsi les
  deux agents suivants reçoivent un tableau propre, validé et directement
  comparable, sans avoir à retraiter les données brutes.


- **Agent Matching** (`scripts/matching.py`)
  `score_global(df, criteres)` renvoie une copie de `df` (l'original n'est
  pas modifié) augmentée d'une colonne `distance`, triée par distance
  croissante. Les critères sont tous facultatifs, mais au moins un doit être
  renseigné (`ValueError` sinon). Chaque critère produit une distance entre 0
  (identique) et 1 (totalement différent) :
  - `types` : part des types demandés que le Pokémon ne possède pas 
  - `generation` : écart absolu divisé par l'étendue des générations du tableau
  - `taille_m` / `poids_kg` : écart absolu entre les `log10`, divisé par
    l'étendue des `log10`, plafonné à 1
  - `couleur` : plus petite distance RGB normalisée (via `distance_rgb`) entre
    le code hex demandé et les couleurs du Pokémon
  - `mot_cle` : 0 si le mot est présent, 1 sinon.
  Donc `distance` est la moyenne des distances des critères renseignés

  **Justification** : c'est ici que la recherche de l'utilisateur devient un
  nombre comparable pour chaque Pokémon. Centraliser ce calcul dans un seul
  agent garantit que « la distance » a une définition unique et reproductible
  dans tout le projet et que le classement affiché par la Visualisation repose sur des distances
  calculées de façon cohérente, en s'appuyant sur les skills `data-utils`
  (conversion du code hex) et `distances` (distance RGB).

- **Agent Visualisation** (`scripts/visualisation.py`)
  Trois fonctions, et toute l'interface passe exclusivement par Streamlit :
  - `formulaire_criteres(df)` : affiche les champs de recherche et ne renvoie
    que les critères effectivement renseignés, prêts à passer à
    `score_global`
  - `graphique_normal(resultats, n)` : construit la figure matplotlib de la
    loi normale centrée réduite. La recherche est au centre chaque Pokémon 
    est projeté à `x = ±d/σ` avec `σ = sqrt(moyenne(d²))`, 
    en alternant droite et gauche selon son rang pour désencombrer la figure, 
    via `positions_normales` et les `n` plus proches sont mis en évidence et nommés
  - `afficher_resultats(resultats, n)` : affiche les `n` plus proches puis le graphique
    via `st.pyplot`.
  Sous le graphique, une note rappelle que seul l'éloignement du centre a un
  sens (pas le côté droite/gauche) et que la courbe sert uniquement à la
  représentation : elle ne prouve pas que les distances suivent une loi
  normale. 
  
  **Justification** : cet agent crée l'interface et traduit les distances calculées par Matching
  en résultats lisibles.

### Orchestrateur

Il enchaîne les trois agents dans l'ordre du traitement des données :

1. `df = preparer_dataset()`
2. `criteres = formulaire_criteres(df)` 
3. `resultats = score_global(df, criteres)` 
4. `afficher_resultats(resultats, n)` 

`comparateur.py`, placé à la racine du projet, ne fait qu'ajouter la racine,
importer `pipeline` et l'appeler.

## Scripts de vérification

```bash
uv run python scripts/verif_donnees.py       # données : lignes, colonnes, unicité, RGB 0-255, images existantes
uv run python scripts/verif_matching.py      # matching : distance 0 pour un Pokémon exact, distances dans [0, 1], tri croissant
uv run python scripts/verif_visualisation.py # visualisation : figure, |x| croissant, x = 0 si d = 0, AppTest sur comparateur.py
```

Chaque script affiche `OK ...` par contrôle et termine par `SUCCÈS` (code de
retour 0). En cas d'échec, c'est le code qui est corrigé, jamais les données ni
le test.

## Prompts utilisés

Le projet a été construit par un orchestrateur qui délègue à trois sous-agents :

1. orchestrateur → skills : écriture de `scripts/data_utils.py` et
   `scripts/distances.py` à partir des skills `data-utils` et `distances`,
   puis vérification par `uv run python` (exemples des SKILL.md) 
2. spawn de l'agent `donnees` (`config_name="donnees"`) : « écris
   `scripts/donnees.py` (`preparer_dataset`) et `scripts/verif_donnees.py`
   selon AGENTS.md, exécute `uv run python scripts/verif_donnees.py` et
   rapporte la sortie » 
3. spawn de l'agent `matching` (`config_name="matching"`) : « écris
   `scripts/matching.py` (`score_global`) et `scripts/verif_matching.py`,
   exécute `uv run python scripts/verif_matching.py` et rapporte la sortie »
4. spawn de l'agent `visualisation` (`config_name="visualisation"`) : « écris
   `scripts/visualisation.py`, `scripts/orchestrateur.py` et `comparateur.py`,
   puis `scripts/verif_visualisation.py`, exécute
   `uv run python scripts/verif_visualisation.py` et rapporte la sortie »
5. l'orchestrateur relance lui-même les trois vérifications avant de mettre à
   jour ce README.

## Résultats et Limites 

Les agents ont bien créé l'application streamlit et elle fonctionne bien. Il semble bien répondre aux demandes formulées.
Cependant, ils ont créé plus de fichier python que ce qui était prévu notamment `orchestrateur.py` qui est appelé en lançant `comparateur.py`. 

Les noms se superposent sur le graphique ce qui rend difficile sa lecture. Il faudrait améliorer l'agent de visualisation.

Il a été difficile pour moi de savoir à quel point je devais être précis pour dire ce que souhaitait dans le site. J'ai demandé à Vibe et Claude de m'aider dans cette formulation. Il me semblait effectivement y avoir un double enjeux :
- trop peu d'information sur la structure du site risquaient de donner trop de liberté 
- trop d'information risquaient de surcharger le contexte et donc l'efficacité de l'IA.



