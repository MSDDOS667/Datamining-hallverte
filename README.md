# Datamining-hallverte

## Présentation du dujet
Halle verte est une entrepise qui se charge de la vente en gros des fruits et légumes depuis un entrpot a Rungis pour 420 revendeurs.

Elle rencontre 2 problèmes majeurs:
- 12% de marchandise jeté
- irrégularité des commandes rend difficile la gestion du volume d'achat

Objectif:
Exploiter les données pour répondre au questions

Nous avons utilisé differentes méthode pour:
- Comprendre l'origine des invendus
- Etudier la rentabilité des clients
- Estimer les volumes des prochaines commandes
- Identifier les clients susceptibles d'arrêter de commander
- Déterminer les différents profils de revendeurs
- Détecter les commandes atypiques

A partir de nos résultats, nous donnerons des recommendations commerciales permettant à l'entreprise d'améliorer sa gestion des achats, de fidéliser ses clients et de réduire ses pertes



## Présentation des données
Nous avons 2 fichiers CSV:
- HalleVerte_clients.csv: 265 lignes, informations sur les clitents (type de commerce, ancienneté, fréquence de commande, panier moyen, retards de payement, litiges, distance de livraison et arret des commandes)
- HalleVerte_commandes.csv: 780 lignes, informations sur les commandes (client, produit, mois, prix au kg, volume commandé, invendus et délai de livraison)



## Nettoyage des données
Nous avons vérifié et nettoyé les données a l'aide de la bibliothèque pandas.

### Doublons
Nous avons trouvé et supprimé 5 doublons dans le fichier client et 80 dans le fichier commandes afin de ne pas compter les memes informations plusieurs fois

### Valeurs manquantes
- 7 types de clients manquants
- 7 paniers moyens manquants
- 14 délais de livraison manquants

On a choisi de conserver ces lignes quand les informations manquantes ne sont pas nécessaires a l'analyse pour ne pas perdre des données

### Valeurs anormales
- 3 paniers moyens négatifs
- 3 prix négatifs ou nuls
- 3 volumes négatifs ou nuls
- 3 invendus supérieurs au volume commandé

On a écarté ces lignes des analyses necessitant ces informations

### Vérification des unités
oN a étudié les statistiques descriptives des prix et volumes pour chaque produit, de l'ancienneté, fréquence des commandes et distance de livraison.
Certaines valeurs sont très éloignées mais nous n'avons pas pu confirmer une erreur d'unité. On les a donc gardé plutot que de modifier sans justification

### Vérification des identifiants
Plus aucun identifiant client ou commande en double et que chaque commande correspond à un client.

### Résultats du nettoyage
clients.csv : 260 lignes
clients_valides.csv : 250 lignes
clients_types.csv : 253 lignes
commandes.csv : 694 lignes
commandes_delais.csv : 680 lignes

on a conservé les fichiers d'origine dans le dossier raw et le fichiers nettoyés dans nottoyees