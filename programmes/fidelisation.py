import numpy as np
import pandas as pd
from sklearn.metrics import precision_score, recall_score
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

chemin_fichier = "data/nettoyees/clients_valides.csv"
df = pd.read_csv(chemin_fichier)

features = [
    "anciennete_mois",
    "commandes_par_semaine",
    "panier_moyen_eur",
    "retards_paiement",
    "litiges_12m",
    "distance_livraison_km",
]
cible = "a_arrete"

X = df[features]
y = (df[cible] == "oui").astype(int)

print("Effectif total clients_valides :", len(df))
print("Repartition a_arrete (0=non, 1=oui) :", y.value_counts().to_dict())
print("\nMoyennes selon a_arrete :")
print(df.groupby(cible)[features].mean().round(2))

#question 5 evaluation par validation croisée stratifiée
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

print("\n--- Q5 : Recherche du meilleur k en validation croisee (5 plis) ---")
for k in [1, 3, 5, 7, 11, 15, 21, 31]:
    modele = make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=k))
    acc_scores = cross_val_score(modele, X, y, cv=cv, scoring="accuracy")
    rec_scores = cross_val_score(modele, X, y, cv=cv, scoring="recall")
    print(
        f"k={k:2d} | Exactitude moy={acc_scores.mean():.3f} (std={acc_scores.std():.3f}) "
        f"| Rappel (detection oui)={rec_scores.mean():.3f}"
    )

# choix d'un k equilibre 
k_choisi = 11
modele_final = make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=k_choisi))
modele_final.fit(X, y)
