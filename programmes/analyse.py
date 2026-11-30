import pandas as pd
import matplotlib.pyplot as plt

# Chargement des donnees
clients = pd.read_csv("data/nettoyees/clients.csv")
commandes = pd.read_csv("data/nettoyees/commandes.csv")

# %%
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


# Analyse des invendus par client
volume_client = commandes.groupby("client_id")["volume_kg"].sum()
invendus_client = commandes.groupby("client_id")["invendu_kg"].sum()
taux_client = (invendus_client / volume_client) * 100

print("\nLES 10 CLIENTS AVEC LE PLUS D'INVENDUS:")
print(invendus_client.sort_values(ascending=False).head(10))
print("\nLES 10 CLIENTS AVEC LE TAUX D'INVENDUS LE PLUS ELEVE:")
print(taux_client.sort_values(ascending=False).head(10))


# Nombre de commandes des clients aux taux les plus eleves
top10_taux = taux_client.sort_values(ascending=False).head(10)
nb_commandes = commandes.groupby("client_id")["commande_id"].count()

print("\nNOMBRE DE COMMANDES DES CLIENTS AUX TAUX LES PLUS ELEVES:")
print(nb_commandes[top10_taux.index])


# Part des invendus des 10 premiers clients par rapport au total
invendus_top10 = invendus_client.sort_values(ascending=False).head(10).sum()
part_top10 = (invendus_top10 / invendus_total) * 100

print("\nInvendus des 10 premiers clients :", invendus_top10, "kg")
print("Part des invendus des 10 premiers clients :", part_top10, "%")


# Volume de commande par les 10 clients ayant le plus d'invendus
top10 = invendus_client.sort_values(ascending=False).head(10)
commandes_top10 = commandes[commandes["client_id"].isin(top10.index)]
volume_top10 = commandes_top10["volume_kg"].sum()
part_volume_top10 = (volume_top10 / volume_total) * 100

print("\nPart du volume commande par les 10 clients :", part_volume_top10, "%")
print("Part des invendus des 10 clients :", part_top10, "%")


# Jointure entre les commandes et les clients
donnees = commandes.merge(clients, on="client_id")

# Analyse des invendus par type de client
volume_type = donnees.groupby("type_client")["volume_kg"].sum()
invendus_type = donnees.groupby("type_client")["invendu_kg"].sum()
taux_type = (invendus_type / volume_type) * 100

print("\nTAUX D'INVENDUS PAR TYPE DE CLIENT:")
print(taux_type)


# Graphique des invendus par type de client
plt.bar(taux_type.index, taux_type)
plt.title("Taux d'invendus par type de client")
plt.xlabel("Type de client")
plt.ylabel("Taux d'invendus (%)")
plt.show()


# Ecart entre les taux d'invendus des clients
minimum_client = taux_client.min()
maximum_client = taux_client.max()
ecart_client = maximum_client - minimum_client

print("\nTaux minimum :", minimum_client, "%")
print("Taux maximum :", maximum_client, "%")
print("Ecart :", ecart_client, "points de pourcentage")


# Comparaison des 10 meilleurs et des 10 pires taux
moyenne_top10 = taux_client.sort_values(ascending=False).head(10).mean()
moyenne_bas10 = taux_client.sort_values(ascending=True).head(10).mean()

print("\nMoyenne des 10 taux les plus eleves :", moyenne_top10, "%")
print("Moyenne des 10 taux les plus faibles :", moyenne_bas10, "%")


# Graphique comparatif
plt.bar(["10 taux les plus faibles", "10 taux les plus eleves"],[moyenne_bas10, moyenne_top10])
plt.title("Comparaison des taux d'invendus par client")
plt.ylabel("Taux moyen d'invendus (%)")
plt.show()









# Question 2:
clients_valides = pd.read_csv("data/nettoyees/clients_valides.csv")

clients_valides["ca_semaine"] = clients_valides["panier_moyen_eur"] * clients_valides["commandes_par_semaine"]

print("\nCHIFFRE D'AFFAIRES HEBDOMADAIRE:")
print(clients_valides["ca_semaine"].describe())


# Separation des clients
P25 = clients_valides["ca_semaine"].quantile(0.25)
P75 = clients_valides["ca_semaine"].quantile(0.75)
petits_clients = clients_valides[clients_valides["ca_semaine"] <= P25]
gros_clients = clients_valides[clients_valides["ca_semaine"] >= P75]

print("\nNombre de petits clients :", petits_clients.shape[0])
print("Nombre de gros clients :", gros_clients.shape[0])


# Clients sans commandes
clients_sans_commandes = clients_valides[clients_valides["commandes_par_semaine"] == 0]

print("\nNombre de clients sans commandes :", clients_sans_commandes.shape[0])
print(clients_sans_commandes[["client_id", "a_arrete"]])


# Conservation des clients actifs qui passent des commandes
clients_actifs = clients_valides[clients_valides["commandes_par_semaine"] > 0]
clients_actifs = clients_actifs[clients_actifs["a_arrete"] == "non"]

# Separation des clients
P25 = clients_actifs["ca_semaine"].quantile(0.25)
P75 = clients_actifs["ca_semaine"].quantile(0.75)
petits_clients = clients_actifs[clients_actifs["ca_semaine"] <= P25]
gros_clients = clients_actifs[clients_actifs["ca_semaine"] >= P75]

print("\nNombre de petits clients :", petits_clients.shape[0])
print("Nombre de gros clients :", gros_clients.shape[0])


# Comparaison des petits et des gros clients
colonnes = ["panier_moyen_eur", "ca_semaine", "commandes_par_semaine", "distance_livraison_km"]
 
print("\nSTATISTIQUES DES PETITS CLIENTS:")
print(petits_clients[colonnes].mean())
print("\nSTATISTIQUES DES GROS CLIENTS:")
print(gros_clients[colonnes].mean())


# Estimation des distances hebdomadaires
distance_petits = (petits_clients["distance_livraison_km"] * petits_clients["commandes_par_semaine"]).sum()
distance_gros = (gros_clients["distance_livraison_km"] * gros_clients["commandes_par_semaine"]).sum()

# Calcul du chiffre d'affaires par kilometre
ca_km_petits = petits_clients["ca_semaine"].sum() / distance_petits
ca_km_gros = gros_clients["ca_semaine"].sum() / distance_gros

print("\nCA par km des petits clients :", ca_km_petits, "euros/km")
print("CA par km des gros clients :", ca_km_gros, "euros/km")


# Comparaison du chiffre d'affaires par kilometre
plt.bar(["Petits clients", "Gros clients"], [ca_km_petits, ca_km_gros])
plt.title("Comparaison du chiffre d'affaires par kilometre")
plt.ylabel("Chiffre d'affaires (euros/km)")
plt.show()