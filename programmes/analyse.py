import pandas as pd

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