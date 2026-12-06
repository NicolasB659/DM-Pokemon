# Comparateur de Pokémon

Pour la structure agentique j'ai décidé de mettre en place une application Streamlit qui retrouve les Pokémon les plus proches d'une recherche par caractéristiques (types, génération, taille, poids, couleur, mot-clé).
On peut choisir n pokémons les plus proches de notre recherche puis l'application fait une visualisation sous forme d'une loi normale. Le centre est le pokémon le plus proche de notre recherche puis des plus proches ou plus éloignées quand on prend de la distance avec le centre. 

On demande à l'orchestrateur d'écrire un bilan sur le fonctionnement dans le readme qui sert de base pour répondre aux demandes formulées par l'exercice. 

## Lancement

Depuis la racine du projet :

```bash
uv run streamlit run comparateur.py
```

L'application charge `pokemon.csv`, affiche un formulaire de critères, puis le
classement des Pokémon les plus proches et un graphique en loi normale.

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

### Skills partagés (code Python exécuté, pas de LLM à l'exécution)

- **Skill `data-utils`** (`scripts/data_utils.py`) : `parser_couleurs(chaine)`,
  `separer_types(chaine)`, `hex_vers_rgb(code)`. Justification : la lecture des
  couleurs JSON, des types séparés par `/` et des codes hexadécimaux est
  nécessaire aux trois agents ; la centraliser évite trois implémentations
  divergentes et garantit la validation (JSON lu avec `json.loads`, jamais
  `eval` ; composantes RGB entières entre 0 et 255).
- **Skill `distances`** (`scripts/distances.py`) : `distance_rgb(c1, c2)`
  (distance euclidienne normalisée entre 0 et 1) et
  `positions_normales(distances)` (projection sur la courbe normale centrée
  réduite). Justification : le Matching a besoin de la distance couleur, la
  Visualisation de la projection sur la loi normale ; partager le code garantit
  que les deux agents utilisent exactement la même définition.

### Agents

- **Agent Données** (`scripts/donnees.py`, config `.vibe/agents/donnees.toml`) :
  `preparer_dataset(chemin="pokemon.csv")` vérifie les colonnes du CSV et
  ajoute `liste_types`, `liste_couleurs`, `log_taille`, `log_poids`
  (`np.log10`) en conservant les colonnes d'origine. Justification : fournir un
  tableau propre et comparable aux deux agents suivants, une seule fois.
- **Agent Matching** (`scripts/matching.py`, config `.vibe/agents/matching.toml`) :
  `score_global(df, criteres)` renvoie une copie de `df` avec une colonne
  `distance`, triée par ordre croissant. Critères facultatifs : `types`,
  `generation`, `taille_m`, `poids_kg`, `couleur` (hex), `mot_cle` (dans
  `texte`, insensible à la casse). Chaque distance est entre 0 et 1 ;
  `distance` est la moyenne des seuls critères renseignés (`ValueError` s'il
  n'y en a aucun). Justification : mesurer de façon unique et reproductible
  l'écart entre chaque Pokémon et la recherche.
- **Agent Visualisation** (`scripts/visualisation.py`, config
  `.vibe/agents/visualisation.toml`) : `formulaire_criteres(df)` (champs
  Streamlit, ne renvoie que les critères renseignés), `graphique_normal(resultats, n)`
  (courbe de la loi normale centrée réduite, recherche au centre x = 0, les
  Pokémon projetés à x = ±d/σ en alternant droite/gauche, les `n` plus proches
  mis en évidence et nommés) et `afficher_resultats(resultats, n)` (les `n`
  plus proches avec image, nom, types, génération, taille, poids, couleurs et
  distance, puis le graphique via `st.pyplot`). Toute l'interface passe
  exclusivement par Streamlit. Sous le graphique, une note précise que seul
  l'éloignement du centre a un sens (pas le côté) et que la courbe sert à la
  représentation : elle ne prouve pas que les distances suivent une loi normale.

### Orchestrateur

`pipeline()` dans `scripts/orchestrateur.py` enchaîne : `preparer_dataset()` →
`formulaire_criteres(df)` (message et arrêt si vide) →
`score_global(df, criteres)` → `afficher_resultats(resultats, n)` avec `n`
choisi par un curseur (5 par défaut). `comparateur.py` à la racine importe
`pipeline` et l'appelle.

## Scripts de vérification

```bash
uv run python scripts/verif_donnees.py       # données : lignes, colonnes, unicité, RGB 0-255, images existantes
uv run python scripts/verif_matching.py      # matching : distance 0 pour un Pokémon exact, distances dans [0, 1], tri croissant
uv run python scripts/verif_visualisation.py # visualisation : figure, |x| croissant, x = 0 si d = 0, AppTest sur comparateur.py
```

Chaque script affiche `OK ...` par contrôle et termine par `SUCCÈS` (code de
retour 0) ; en cas d'échec, c'est le code qui est corrigé, jamais les données ni
le test.

## Prompts utilisés

Le projet a été construit par un orchestrateur qui délègue à trois sous-agents
configurés par `.vibe/agents/*.toml` :

1. orchestrateur → skills : écriture de `scripts/data_utils.py` et
   `scripts/distances.py` à partir des skills `data-utils` et `distances`,
   puis vérification par `uv run python` (exemples des SKILL.md) ;
2. spawn de l'agent `donnees` (`config_name="donnees"`) : « écris
   `scripts/donnees.py` (`preparer_dataset`) et `scripts/verif_donnees.py`
   selon AGENTS.md, exécute `uv run python scripts/verif_donnees.py` et
   rapporte la sortie » ;
3. spawn de l'agent `matching` (`config_name="matching"`) : « écris
   `scripts/matching.py` (`score_global`) et `scripts/verif_matching.py`,
   exécute `uv run python scripts/verif_matching.py` et rapporte la sortie » ;
4. spawn de l'agent `visualisation` (`config_name="visualisation"`) : « écris
   `scripts/visualisation.py`, `scripts/orchestrateur.py` et `comparateur.py`,
   puis `scripts/verif_visualisation.py`, exécute
   `uv run python scripts/verif_visualisation.py` et rapporte la sortie » ;
5. l'orchestrateur relance lui-même les trois vérifications avant de mettre à
   jour ce README.

## Résultats et Limites 

Les agents ont bien créé l'application streamlit qui fonctionne bien, il semble bien répondre aux demandes formulées.
Cependant, ils ont créé plus de fichier python que ce qui était prévu notamment `orchestrateur.py`. 

Il a été difficile pour moi de savoir à quel point je devais être précis pour dire ce que souhaitait dans le site. J'ai demandé à Vibe et Claude de m'aider dans cette formulation. Il me semblait effectivement y avoir un double enjeux :
- trop peu d'information sur la structure du site risquaient de donner trop de liberté 
- trop d'information risquaient de surcharger le contexte et donc l'efficacité de l'IA.



