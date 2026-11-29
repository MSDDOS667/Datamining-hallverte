from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.cluster import DBSCAN
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import StandardScaler


# Chargement des commandes nettoyees
racine_projet = Path(__file__).resolve().parent.parent
chemin_fichier = "data/nettoyees/commandes.csv"
df = pd.read_csv(chemin_fichier)

features = ["prix_kg_eur", "volume_kg", "invendu_kg"]
X = df[features]
