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