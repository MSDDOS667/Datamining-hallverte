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

# Standardisation obligatoire
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)
#  Methode du coude pour choisir eps 
min_samples = 6  # regle pratique : 2 * nombre de variables (2 * 3 = 6)
voisins = NearestNeighbors(n_neighbors=min_samples)
voisins.fit(X_scaled)
distances, _ = voisins.kneighbors(X_scaled)
k_distances = np.sort(distances[:, -1])
print("Quantiles des distances au 6e voisin (donnees standardisees) :")
for q, val in zip([0.50, 0.85, 0.90, 0.95, 0.98], np.quantile(k_distances, [0.50, 0.85, 0.90, 0.95, 0.98])):
    print(f"  Quantile {int(q*100):2d}% : {val:.3f}")
  #  Sensibilite de DBSCAN selon eps (sur une base de 52 semaines / 12 mois)
  nb_semaines = 52
print("\n--- Sensibilite de DBSCAN selon eps (min_samples=6) ---")
for eps in [0.7, 0.8, 0.9, 1.0, 1.2, 1.5]:
    labels = DBSCAN(eps=eps, min_samples=min_samples).fit_predict(X_scaled)
    nb_clusters = len(set(labels) - {-1})
    nb_anomalies = int((labels == -1).sum())
    appels_semaine = nb_anomalies / nb_semaines
    print(
        f"eps={eps:.1f} | clusters={nb_clusters} | anomalies={nb_anomalies:2d} "
        f"({nb_anomalies / len(df) * 100:.1f}%) | appels/semaine={appels_semaine:.2f}"
    )
  
