"""comparateur.py — application Streamlit du comparateur de Pokémon.

Lancer depuis la racine du projet avec :
    uv run streamlit run comparateur.py

Ce fichier se contente d'importer pipeline() (scripts/orchestrateur.py) et de
l'appeler : toute l'interface passe exclusivement par Streamlit.
"""

import sys
from pathlib import Path

# Rend l'import du package scripts/ robuste quel que soit le dossier de lancement
try:
    _RACINE = Path(__file__).resolve().parent
except NameError:  # __file__ indisponible : on se rabat sur le dossier courant
    _RACINE = Path.cwd()
if str(_RACINE) not in sys.path:
    sys.path.insert(0, str(_RACINE))

from scripts.orchestrateur import pipeline

pipeline()
