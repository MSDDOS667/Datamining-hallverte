import pandas as pd
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score




# Question 3:
clients = pd.read_csv("data/nettoyees/clients_valides.csv")
commandes = pd.read_csv("data/nettoyees/commandes.csv")
print(clients.head())
print (commandes.head(), "\n")


# Joindre les deux fichiers
donnees = commandes.merge(clients, on="client_id")
print(donnees.head())


# Separation des donnees completes
donnees_tr, donnees_te = train_test_split(donnees, test_size=0.3, random_state=42)


# Correlations sur les donnees d'entrainement
colonnes = ["panier_moyen_eur", "commandes_par_semaine", "prix_kg_eur", "anciennete_mois", "distance_livraison_km", "volume_kg"]
print("\nCORRELATIONS AVEC LE VOLUME COMMANDE:")
print(donnees_tr[colonnes].corr()["volume_kg"])


# Definition des variables explicatives et de la cible
X_tr = donnees_tr[["panier_moyen_eur", "commandes_par_semaine", "prix_kg_eur"]]
X_te = donnees_te[["panier_moyen_eur", "commandes_par_semaine", "prix_kg_eur"]]
y_tr = donnees_tr["volume_kg"]
y_te = donnees_te["volume_kg"]


# Modele de reference
y_moyenne = [y_tr.mean()] * len(y_te)
rmse_moyenne = mean_squared_error(y_te, y_moyenne) ** 0.5
print("\nRMSE du modele de reference :", rmse_moyenne, "kg")


# Entrainement du modele
modele = LinearRegression()
modele.fit(X_tr, y_tr)

# Prediction sur les donnees de test
y_pred = modele.predict(X_te)

# Calcul de la RMSE
rmse_modele = mean_squared_error(y_te, y_pred) ** 0.5
print("\nRMSE de la regression lineaire :", rmse_modele, "kg")


# Calcul du coefficient de determination
r2 = r2_score(y_te, y_pred)
print("Coefficient de determination R2 :", r2)



# Creation des modeles par produit
modeles = {}

for produit in donnees_tr["produit"].unique():
    donnees_produit = donnees_tr[donnees_tr["produit"] == produit]
    X_produit = donnees_produit[["panier_moyen_eur", "commandes_par_semaine", "prix_kg_eur"]]
    y_produit = donnees_produit["volume_kg"]
    modele_produit = LinearRegression()
    modele_produit.fit(X_produit, y_produit)
    modeles[produit] = modele_produit
    print("Modele entraine pour :", produit)


# Predictions par produit
predictions = pd.Series(index=donnees_te.index, dtype=float)

for produit in donnees_te["produit"].unique():
    test_produit = donnees_te[donnees_te["produit"] == produit]
    X_test_produit = test_produit[["panier_moyen_eur", "commandes_par_semaine", "prix_kg_eur"]]
    predictions.loc[test_produit.index] = modeles[produit].predict(X_test_produit)

predictions = predictions.clip(lower=0)

# Evaluation globale
rmse_produits = mean_squared_error(y_te, predictions) ** 0.5
r2_produits = r2_score(y_te, predictions)
print("\nRMSE des modeles par produit :", rmse_produits, "kg")
print("R2 des modeles par produit :", r2_produits)


# Fonction de prediction du volume commande
def predire_volume(client_id, produit, prix):

    client = clients[clients["client_id"] == client_id]
    if client.shape[0] == 0 or produit not in modeles or prix <= 0:
        return "Informations invalides"
    X_client = client[["panier_moyen_eur", "commandes_par_semaine"]].copy()
    X_client["prix_kg_eur"] = prix
    volume = modeles[produit].predict(X_client)
    return max(0, volume[0])

# Prediction pour tous les produits d'un client
client_id = input("Identifiant du client : ")
client = clients[clients["client_id"] == client_id]

if client.shape[0] == 0:
    print("Client introuvable")
elif client["a_arrete"].iloc[0] == "oui":
    print("Ce client a arrete de commander")
else:
    for produit in modeles:
     prix = donnees_tr[donnees_tr["produit"] == produit]["prix_kg_eur"].median()
     volume = predire_volume(client_id, produit, prix)
     print(produit, ":", volume, "kg")




# QUESTION 4: 
# Evaluation des predictions par produit

produits = []
rmse_relatives = []
for produit in donnees_te["produit"].unique():
    test_produit = donnees_te[donnees_te["produit"] == produit]
    y_reel = test_produit["volume_kg"]
    y_estime = predictions.loc[test_produit.index]
    rmse = mean_squared_error(y_reel, y_estime) ** 0.5
    rmse_relative = (rmse / y_reel.mean()) * 100
    erreur_moyenne = (y_estime - y_reel).mean()
    produits.append(produit)
    rmse_relatives.append(rmse_relative)
    print("\nProduit :", produit)
    print("RMSE :", rmse, "kg")
    print("RMSE relative :", rmse_relative, "%")
    print("Erreur moyenne :", erreur_moyenne, "kg")

# Graphique de la fiabilite par produit
plt.bar(produits, rmse_relatives)
plt.title("RMSE relative par produit")
plt.xlabel("Produit")
plt.ylabel("RMSE relative (%)")
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()