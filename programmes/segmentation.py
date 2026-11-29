import pandas as pd
import matplotlib.pyplot as plt
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score



clients = pd.read_csv("data/nettoyees/clients_valides.csv")
colonnes = ["panier_moyen_eur", "commandes_par_semaine", "distance_livraison_km", "retards_paiement"]
X = clients[colonnes]
print(X.describe())


# Standardisation des donnees
X_standard = StandardScaler().fit_transform(X)


# Methode du coude
for k in range(1, 9):
    modele = KMeans(n_clusters=k, n_init=10, random_state=42)
    modele.fit(X_standard)
    print("k =", k, ": Inertie =", modele.inertia_)



# Score de silhouette
for k in range(2, 9):
    modele = KMeans(n_clusters=k, n_init=10, random_state=42)
    modele.fit(X_standard)
    score = silhouette_score(X_standard, modele.labels_)
    print("k =", k, ": Silhouette =", score)


# Segmentation des clients en 5 clusters
modele = KMeans(n_clusters=5, n_init=10, random_state=42)
clients["cluster"] = modele.fit_predict(X_standard)
print("\nNombre de clients par cluster :")
print(clients["cluster"].value_counts().sort_index())



# Caracteristiques des clusters
profils = clients.groupby("cluster")[colonnes].mean()
print("\nCARACTERISTIQUES DES CLUSTERS:")
print(profils)






# Question 8: 
clients["ca_semaine"] = clients["panier_moyen_eur"] * clients["commandes_par_semaine"]
clients["depart"] = (clients["a_arrete"] == "oui").astype(int)
print("\nCHIFFRE D'AFFAIRES HEBDOMADAIRE MOYEN PAR CLUSTER:")
print(clients.groupby("cluster")["ca_semaine"].mean())
print("\nTAUX DE DEPART PAR CLUSTER (%):")
print(clients.groupby("cluster")["depart"].mean() * 100)