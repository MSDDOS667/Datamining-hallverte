import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error




clients = pd.read_csv("data/nettoyees/clients_valides.csv")
commandes = pd.read_csv("data/nettoyees/commandes.csv")

print(clients.head())
print (commandes.head(), "\n")


# Joindre les deux fichiers
donnees = commandes.merge(clients, on="client_id")

print(donnees.head())


# Correlations
colonnes = ["panier_moyen_eur", "commandes_par_semaine", "prix_kg_eur", "anciennete_mois", "distance_livraison_km", "volume_kg"]

print("\nCORRELATIONS AVEC LE VOLUME COMMANDE:")
print(donnees[colonnes].corr()["volume_kg"])


# Definition des variables explicatives et de la cible
X = donnees[["panier_moyen_eur", "commandes_par_semaine", "prix_kg_eur"]]
y = donnees["volume_kg"]

# Separation des donnees
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.3, random_state=42)


# Modele de reference
y_moyenne = [y_tr.mean()] * len(y_te)
rmse_moyenne = mean_squared_error(y_te, y_moyenne) ** 0.5

print("\nRMSE du modele de reference :", rmse_moyenne, "kg")
