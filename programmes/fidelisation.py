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
