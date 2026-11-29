import pandas as pd

# Chargement des fichiers 
clients = pd.read_csv("data/raw/HalleVerte_clients.csv")
commandes = pd.read_csv("data/raw/HalleVerte_commandes.csv")


# 5 premieres lignes
print("CLIENTS:")
print(clients.head())
print("\nCOMMANDES:")
print(commandes.head())


# Dimensions
print("\nDimensions clients :", clients.shape)
print("Dimensions commandes :", commandes.shape)


# Detection des doublons
print("\nDOUBLONS:")
print("Doublons clients :", clients.duplicated().sum())
print("Doublons commandes :", commandes.duplicated().sum())


# Suppression des doublons
clients = clients.drop_duplicates()
commandes = commandes.drop_duplicates()


# Dimensions apres suppression des doublons
print("\nAPRES SUPPRESSION:")
print("Dimensions clients :", clients.shape)
print("Dimensions commandes :", commandes.shape)


# Verification des valeurs manquantes
print("\nVALEURS MANQUANTES:")
print("Clients :")
print(clients.isnull().sum())
print("\nCommandes :")
print(commandes.isnull().sum())


# Analyse des donnees
print("\nSTATISTIQUES POUR CLIENTS:")
print(clients.describe())
print("\nSTATISTIQUES POUR COMMANDES:")
print(commandes.describe())


# Valeurs anormales
print("\nVALEURS ANORMALES:")
print("Paniers négatifs:",
      (clients["panier_moyen_eur"] < 0).sum())
print("Prix neegatifs ou nuls:",
      (commandes["prix_kg_eur"] <= 0).sum())
print("Volumes négatifs ou nuls:",
      (commandes["volume_kg"] <= 0).sum())
print("Invendus supérieur au volume:",
      (commandes["invendu_kg"] > commandes["volume_kg"]).sum())


# Filtrer les commandes 
commandes = commandes[commandes["prix_kg_eur"] > 0]
commandes = commandes[commandes["volume_kg"] > 0]
commandes = commandes[commandes["invendu_kg"] <= commandes["volume_kg"]]
print("\nDimensions commandes apres suppression:", commandes.shape)


# Filtrer les paniers moyens valides
clients_valides = clients[clients["panier_moyen_eur"] > 0]
print("\nDimensions clients valides :", clients_valides.shape)


# Le type de client est renseigne
clients_types = clients[clients["type_client"].isnull() == False]


# Commandes avec un delai valide
commandes_delais = commandes[commandes["delai_livraison_h"] > 0]
print("\nDimensions clients avec type :", clients_types.shape)
print("Dimensions commandes avec delai :", commandes_delais.shape)


# Verification des unites par produit
print("\nVERIFICATION DES ECHELLES DE PRIX:")
print(commandes.groupby("produit")["prix_kg_eur"].describe())
print("\nVERIFICATION DES ECHELLES DE VOLUME:")
print(commandes.groupby("produit")["volume_kg"].describe())

# Verification des unites des clients
print("\nVERIFICATION DES UNITES CLIENTS:")
print(clients[["anciennete_mois", "commandes_par_semaine", "distance_livraison_km"]].describe())


# Verification des identifiants
print("\nVERIFICATION DES IDENTIFIANTS:")
print("Identifiants clients double :",
      clients.duplicated(subset=["client_id"]).sum())
print("Identifiants commandes double :",
      commandes.duplicated(subset=["commande_id"]).sum())


# Correspondance entre clients et commandes
print("\nVERIFICATION DE LA CORRESPONDANCE:")
print("Commandes sans client correspondant :",
      (commandes["client_id"].isin(clients["client_id"]) == False).sum())


# Donnees nettoyees
clients.to_csv("data/nettoyees/clients.csv", index=False)
commandes.to_csv("data/nettoyees/commandes.csv", index=False)

# Donnees filtrees
clients_valides.to_csv("data/nettoyees/clients_valides.csv", index=False)
clients_types.to_csv("data/nettoyees/clients_types.csv", index=False)
commandes_delais.to_csv("data/nettoyees/commandes_delais.csv", index=False)
