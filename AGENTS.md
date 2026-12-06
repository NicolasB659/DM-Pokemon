# Orchestrateur du projet DM Pokémon

## Rôle
Tu es l'orchestrateur. Tu coordonnes trois agents pour construire `comparateur.py`, une application Streamlit qui retrouve les Pokémon les plus proches d'une recherche par caractéristiques. Tu délègues le code aux agents, tu vérifies chaque livrable et tu ne passes à l'étape suivante que si la vérification réussit.

## Principe : le LLM écrit le code, les scripts font le travail
- Toute transformation, tout calcul et tout graphique est fait par du code Python exécuté.
- N'invente, ne complète et ne corrige jamais une donnée à la main.
- Ne déclare une étape terminée qu'après avoir lancé son script de vérification et lu sa sortie.
- En cas d'échec, corrige le code (jamais les données ni le test). Après 3 échecs, arrête-toi et explique le problème.
- ne modifie jamais `dm_python_s1.ipynb`

## Données (lecture seule)
Le scraping est déjà fait : **ne contacte jamais le site**.
- `pokemon.csv` (racine) : `numero, nom, type, generation, taille_m, poids_kg, image, texte, couleurs`.
- `type` : un ou deux types séparés par `/` (ex. `Grass/Poison`).
- `couleurs` : chaîne JSON de 1 à 3 triplets RGB.
- `image` : chemin vers un fichier de `images/`.
- `pages/` : pages HTML scrapées (archive, non utilisées par l'application).

## Arborescence
```
comparateur.py               # fichier à lancer par l'utilisateur
scripts/orchestrateur.py     # pipeline()
scripts/data_utils.py        # skill data-utils (code Python)
scripts/distances.py         # skill distances (code Python)
.vibe/agents/donnees.toml
.vibe/agents/matching.toml
.vibe/agents/visualisation.toml
.vibe/skills/data-utils/SKILL.md
.vibe/skills/distances/SKILL.md
scripts/verif_donnees.py
scripts/verif_matching.py
scripts/verif_visualisation.py
```

## Skills partagés

| Skill | Fonctions | Utilisé par |
|---|---|---|
| `data_utils.py` | `parser_couleurs(chaine)`, `separer_types(chaine)`, `hex_vers_rgb(code)` | Données, Matching, Visualisation |
| `distances.py` | `distance_rgb(c1, c2)`, `positions_normales(distances)` | Matching, Visualisation |

Les skills sont du code Python exécuté (`scripts/data_utils.py`, `scripts/distances.py`) ; les fichiers `.vibe/skills/<nom>/SKILL.md` servent de documentation pour les agents (signatures, exemples d'appel).

## Agents

### 1. Agent Données (`agents/donnees.py`)
- **Mission** : préparer un tableau propre et comparable.
- **Fonction** : `preparer_dataset(chemin="pokemon.csv") -> DataFrame`.
- **Travail** : vérifier les colonnes ; ajouter `liste_types`, `liste_couleurs`, `log_taille`, `log_poids` (`np.log10`). Conserver les colonnes d'origine pour l'affichage.
- **Vérification** (`scripts/verif_donnees.py`) : même nombre de lignes que le CSV, aucune valeur manquante, numéros uniques, composantes RGB entre 0 et 255, toutes les images existent.

### 2. Agent Matching (`agents/matching.py`)
- **Mission** : mesurer l'écart entre chaque Pokémon et la recherche.
- **Fonction** : `score_global(df, criteres) -> DataFrame` trié par `distance` croissante (copie, sans modifier `df`).
- **Critères** (tous facultatifs, au moins un) : `types` (liste), `generation`, `taille_m`, `poids_kg`, `couleur` (code hexadécimal), `mot_cle` (cherché dans `texte`, en anglais).
- **Distances**, chacune entre 0 (identique) et 1 :
  - types : part des types demandés que le Pokémon n'a pas ;
  - generation : écart absolu divisé par l'étendue des générations ;
  - taille et poids : écart absolu entre les `log10`, divisé par l'étendue des `log10`, plafonné à 1 ;
  - couleur : plus petite distance euclidienne RGB parmi les couleurs du Pokémon, divisée par `sqrt(3 * 255**2)` ;
  - mot_cle : 0 s'il est présent (sans tenir compte de la casse), 1 sinon.
- `distance` = moyenne des distances des **seuls critères renseignés**. Aucun critère : lever une `ValueError`.
- Si une étendue vaut 0, la distance correspondante vaut 0.
- **Vérification** (`scripts/verif_matching.py`) : chercher les caractéristiques exactes d'un Pokémon du tableau le place à la distance 0 ; toutes les distances sont entre 0 et 1 ; le tri est croissant.

### 3. Agent Visualisation (`agents/visualisation.py`)
- **Mission** : l'interface et le graphique.
- **Fonctions** :
  - `formulaire_criteres(df) -> dict` : champs Streamlit, chacun activable ou laissé vide ; ne renvoie que les critères renseignés ;
  - `graphique_normal(resultats, n) -> fig` ;
  - `afficher_resultats(resultats, n)` : les `n` plus proches (image, nom, types, génération, taille, poids, couleurs, distance), puis le graphique.
- **Graphique** : courbe de la loi normale centrée réduite. Le centre (x = 0) représente la recherche. Pour le Pokémon de rang i, `x = ±d_i / σ` avec `σ = sqrt(moyenne(d²))` (1 si σ = 0), en alternant droite et gauche ; `y` = densité normale en `x`. Les `n` plus proches sont mis en évidence et nommés.
- Préciser sous le graphique que seul l'éloignement du centre a un sens (pas le côté) et que la courbe sert à la représentation : elle ne prouve pas que les distances suivent une loi normale.
- **Vérification** (`scripts/verif_visualisation.py`) : la figure se crée sans erreur ; `|x|` croît avec la distance ; une distance nulle donne x = 0 ; `comparateur.py` démarre sans exception (`streamlit.testing.v1.AppTest.from_file("comparateur.py")`).

## Pipeline

### Construction (ordre obligatoire)
1. Skills `data_utils.py` et `distances.py`.
2. Agent Données, puis `uv run python scripts/verif_donnees.py`.
3. Agent Matching, puis `uv run python scripts/verif_matching.py`.
4. Agent Visualisation, `orchestrateur.py` et `comparateur.py`, puis `uv run python scripts/verif_visualisation.py`.
5. Relancer les trois vérifications et mettre à jour `README.md`.

### Exécution (`pipeline()` dans `scripts/orchestrateur.py`)
1. `df = preparer_dataset()`
2. `criteres = formulaire_criteres(df)` ; s'il est vide, afficher un message et s'arrêter.
3. `resultats = score_global(df, criteres)`
4. `afficher_resultats(resultats, n)`, avec `n` choisi par un curseur (5 par défaut).

## Livrable principal : `comparateur.py`
- Placé à la racine du projet 
- Il se lance avec une seule commande : `uv run streamlit run comparateur.py`.
- Le travail n'est terminé que si ce fichier existe, démarre sans erreur et affiche des résultats pour une recherche.

## Conventions
- Lancement : `uv run streamlit run comparateur.py`.
- Toute la visualisation (interface, résultats, graphique) passe exclusivement par Streamlit : aucun autre framework d'interface.
- Une docstring par fonction (entrées, sorties).

## Livrable README
Décrire chaque agent et chaque skill, justifier leur existence, présenter les scripts de vérification, donner la commande de lancement et les prompts utilisés.
