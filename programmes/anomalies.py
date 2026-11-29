from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.cluster import DBSCAN
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import StandardScaler

# 1. Chargement des commandes nettoyees (694 commandes sur 12 mois, 0 NaN sur les 3 variables)
racine_projet = Path(__file__).resolve().parent.parent
chemin_fichier = "data/nettoyees/commandes.csv"
df = pd.read_csv(chemin_fichier)

features = ["prix_kg_eur", "volume_kg", "invendu_kg"]
X = df[features]

# 2. Standardisation obligatoire (unites differentes : EUR/kg vs kg)
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# 3. Methode du coude (distance au min_samples-ieme voisin) pour choisir eps
min_samples = 6  # regle pratique : 2 * nombre de variables (2 * 3 = 6)
voisins = NearestNeighbors(n_neighbors=min_samples)
voisins.fit(X_scaled)
distances, _ = voisins.kneighbors(X_scaled)
k_distances = np.sort(distances[:, -1])

print("Quantiles des distances au 6e voisin (donnees standardisees) :")
for q, val in zip([0.50, 0.85, 0.90, 0.95, 0.98], np.quantile(k_distances, [0.50, 0.85, 0.90, 0.95, 0.98])):
    print(f"  Quantile {int(q*100):2d}% : {val:.3f}")

# 4. Sensibilite de DBSCAN selon eps (sur une base de 52 semaines / 12 mois)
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

# 5. Modele retenu (eps=1.0, plateau stable entre 1.0 et 1.2)
eps_choisi = 1.0
df["cluster_dbscan"] = DBSCAN(eps=eps_choisi, min_samples=min_samples).fit_predict(X_scaled)

anomalies = df[df["cluster_dbscan"] == -1].copy()
normales = df[df["cluster_dbscan"] != -1].copy()

print(f"\n--- Q9 : Profil des {len(anomalies)} commandes atypiques (eps={eps_choisi}) ---")
print("Moyennes des commandes normales :")
print(normales[features + ["delai_livraison_h"]].mean().round(2))
print("\nMoyennes des commandes atypiques :")
print(anomalies[features + ["delai_livraison_h"]].mean().round(2))

print("\nListe des commandes atypiques detectees :")
print(
    anomalies[
        ["commande_id", "produit", "mois", "prix_kg_eur", "volume_kg", "invendu_kg"]
    ].to_string(index=False)
)

print(
    f"\nCharge de rappel estimee (sur {nb_semaines} semaines) : "
    f"{len(anomalies)} commandes atypiques/an, soit environ {len(anomalies) / nb_semaines:.2f} appel/semaine "
    f"(~1 appel toutes les 4 semaines)."
)

# 6. Graphique pour le rapport / les slides (courbe k-distance + nuage volume vs invendu)
fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))

axes[0].plot(k_distances, color="#1b5e20", linewidth=2)
axes[0].axhline(eps_choisi, color="#d32f2f", linestyle="--", label=f"eps retenu = {eps_choisi}")
axes[0].set_title("Courbe des distances au 6e voisin (DBSCAN)")
axes[0].set_xlabel("Commandes triees")
axes[0].set_ylabel("Distance euclidienne standardisee")
axes[0].legend()
axes[0].grid(alpha=0.3)

axes[1].scatter(normales["volume_kg"], normales["invendu_kg"], c="#2e7d32", alpha=0.5, label="Normales (cluster 0)")
axes[1].scatter(anomalies["volume_kg"], anomalies["invendu_kg"], c="#d32f2f", s=70, marker="X", label="Atypiques (bruit -1)")
axes[1].set_title("Commandes normales vs atypiques (DBSCAN)")
axes[1].set_xlabel("Volume commande (kg)")
axes[1].set_ylabel("Invendu (kg)")
axes[1].legend()
axes[1].grid(alpha=0.3)

plt.tight_layout()
plt.savefig(racine_projet / "programmes" / "q9_dbscan_anomalies.png", dpi=150)
plt.close()
