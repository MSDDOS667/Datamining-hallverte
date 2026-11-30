from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.cluster import DBSCAN
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import StandardScaler

# 1. Chargement des commandes nettoyees (694 commandes sur 12 mois)
chemin_fichier = "data/nettoyees/commandes.csv"
df = pd.read_csv(chemin_fichier)

# Variables connues AVANT preparation de la palette (pas de fuite sur invendu_kg)
features = ["prix_kg_eur", "volume_kg"]
X = df[features]

# 2. Standardisation obligatoire (unites differentes : EUR/kg vs kg)
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# 3. Methode du coude (distance au min_samples-ieme voisin) pour choisir eps
# Avec d = 2 variables connues avant preparation de palette, min_samples = 2 * d = 4
min_samples = 4
voisins = NearestNeighbors(n_neighbors=min_samples)
voisins.fit(X_scaled)
distances, _ = voisins.kneighbors(X_scaled)
k_distances = np.sort(distances[:, -1])

print("Quantiles des distances au 4e voisin (donnees standardisees, 2 variables) :")
for q, val in zip(
    [0.50, 0.85, 0.90, 0.95, 0.98],
    np.quantile(k_distances, [0.50, 0.85, 0.90, 0.95, 0.98]),
):
    print(f"  Quantile {int(q * 100):2d}% : {val:.3f}")

# 4. Sensibilite de DBSCAN selon eps
# Hypothese des 52 semaines : le jeu de donnees couvre 1 an (12 mois), soit
# 52 semaines calendaires, ce qui permet de convertir les anomalies annuelles
# en charge hebdomadaire d'appels clients avant preparation de palette.
nb_semaines = 52
print("\n--- Sensibilite de DBSCAN selon eps (min_samples=4, sans invendu_kg) ---")
for eps in [0.5, 0.6, 0.7, 0.8, 1.0, 1.2]:
    labels = DBSCAN(eps=eps, min_samples=min_samples).fit_predict(X_scaled)
    nb_clusters = len(set(labels) - {-1})
    nb_anomalies = int((labels == -1).sum())
    appels_semaine = nb_anomalies / nb_semaines
    print(
        f"eps={eps:.1f} | clusters={nb_clusters} | anomalies={nb_anomalies:2d} "
        f"({nb_anomalies / len(df) * 100:.1f}%) | appels/semaine={appels_semaine:.2f}"
    )

# 5. Choix de eps et analyse des commandes atypiques (cluster -1)
# Ajuster eps_choisi selon le coude observe sur la courbe des distances au 4e voisin
eps_choisi = 0.7
df["cluster_dbscan"] = DBSCAN(eps=eps_choisi, min_samples=min_samples).fit_predict(X_scaled)

anomalies = df[df["cluster_dbscan"] == -1].copy()
normales = df[df["cluster_dbscan"] != -1].copy()

print(f"\n--- Q9 : Profil des {len(anomalies)} commandes atypiques (eps={eps_choisi}, min_samples={min_samples}) ---")
print("Moyennes des commandes normales (variables d'entree) :")
print(normales[features].mean().round(2))
print("\nMoyennes des commandes atypiques (variables d'entree) :")
print(anomalies[features].mean().round(2))

# Verification a posteriori (hors modele) de invendu_kg et delai_livraison_h si presents
cols_suivi_posteriori = [c for c in ["invendu_kg", "delai_livraison_h"] if c in df.columns]
if cols_suivi_posteriori:
    print("\nSuivi a posteriori (hors variables d'entree) :")
    print("  Normales :", normales[cols_suivi_posteriori].mean().round(2).to_dict())
    print("  Atypiques:", anomalies[cols_suivi_posteriori].mean().round(2).to_dict())

cols_affichage = [c for c in ["commande_id", "client_id", "produit", "mois", "prix_kg_eur", "volume_kg"] if c in df.columns]
print("\nListe des commandes atypiques detectees :")
print(anomalies[cols_affichage].to_string(index=False))

print(
    f"\nCharge de rappel estimee (base {nb_semaines} semaines / 12 mois) : "
    f"{len(anomalies)} commandes atypiques/an, soit {len(anomalies) / nb_semaines:.2f} appel/semaine."
)

# 6. Graphique pour le rapport / la soutenance
fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))

axes[0].plot(k_distances, color="#1b5e20", linewidth=2)
axes[0].axhline(eps_choisi, color="#d32f2f", linestyle="--", label=f"eps retenu = {eps_choisi}")
axes[0].set_title("Courbe des distances au 4e voisin (DBSCAN)")
axes[0].set_xlabel("Commandes triees")
axes[0].set_ylabel("Distance euclidienne standardisee")
axes[0].legend()
axes[0].grid(alpha=0.3)

axes[1].scatter(
    normales["volume_kg"],
    normales["prix_kg_eur"],
    c="#2e7d32",
    alpha=0.5,
    label="Normales (clusters >= 0)",
)
axes[1].scatter(
    anomalies["volume_kg"],
    anomalies["prix_kg_eur"],
    c="#d32f2f",
    s=70,
    marker="X",
    label="Atypiques (bruit -1)",
)
axes[1].set_title("Volume vs Prix/kg (avant preparation palette)")
axes[1].set_xlabel("Volume commande (kg)")
axes[1].set_ylabel("Prix au kg (EUR/kg)")
axes[1].legend()
axes[1].grid(alpha=0.3)

dossier_sortie = Path("programmes")
dossier_sortie.mkdir(parents=True, exist_ok=True)
plt.tight_layout()
plt.savefig(dossier_sortie / "q9_dbscan_anomalies.png", dpi=150)
plt.close()
