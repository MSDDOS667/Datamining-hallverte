import pandas as pd
import matplotlib.pyplot as plt

# Chargement des donnees
clients = pd.read_csv("data/nettoyees/clients.csv")
commandes = pd.read_csv("data/nettoyees/commandes.csv")


# Question 1
volume_total = commandes["volume_kg"].sum()
invendus_total = commandes["invendu_kg"].sum()
taux_invendus = (invendus_total / volume_total) * 100
print("Volume total commande :", volume_total, "kg")
print("Volume total invendu :", invendus_total, "kg")
print("Taux global d'invendus :", taux_invendus, "%")


# Analyse des invendus par mois
volume_mois = commandes.groupby("mois")["volume_kg"].sum()
invendus_mois = commandes.groupby("mois")["invendu_kg"].sum()
taux_mois = (invendus_mois / volume_mois) * 100

print("\nTAUX D'INVENDUS PAR MOIS:")
print(taux_mois)


# Graphique du taux d'invendus par mois
plt.bar(taux_mois.index, taux_mois)
plt.title("Taux d'invendus par mois")
plt.xlabel("Mois")
plt.ylabel("Taux d'invendus (%)")
plt.xticks(range(1, 13))
plt.show()


# Analyse des invendus par produit
volume_produit = commandes.groupby("produit")["volume_kg"].sum()
invendus_produit = commandes.groupby("produit")["invendu_kg"].sum()
taux_produit = (invendus_produit / volume_produit) * 100
print("\nTAUX D'INVENDUS PAR PRODUIT:")
print(taux_produit)


# Graphique du taux d'invendus par produit
plt.bar(taux_produit.index, taux_produit)
plt.title("Taux d'invendus par produit")
plt.xlabel("Produit")
plt.ylabel("Taux d'invendus (%)")
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()