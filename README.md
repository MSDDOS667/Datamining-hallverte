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



## Réponses aux questions


### Question 1: D'où viennent les invendus?

On cherche a savoir si les invendus sont liés a la saisonnalité ou aux clients.

On a utilisé une analyse descriptive avec pandas pour comparer les taux d'invendus par mois, produit, client et type de client. On a comparé les taux plutot que les quantités car les volumes commandés ne sont pas les memes.

Résultats:
- Volume total commandé: 98 721,7 kg
- Volume total invendu: 12 153,7 kg
- Taux d'invendus: 12,31%
- Par mois: entre 10,72% et 14,89%
- Par produit: entre 11,04% et 14,91%
- Par type de client: entre 11,75% et 12,81%
- Par client: entre 0% et 43,01%

On a vérifié que les 10 clients ayant le plus d'invendus représentent 20,26% des invendus pour 16,29% du volume commandé.

Les résultats soutiennent plutot l'hypothèse du commercial mais les clients ayant les taux les plus élevés ont seulement entre 1 et 3 commandes. On ne peut donc pas affirmer qu'ils commandent mal.

On recommande de surveiller les clients qui génèrent le plus d'invendus.



### Question 2: Les petits clients coutent-ils plus cher qu'ils ne rapportent?

On a calculé le CA hebdomadaire de chaque client (panier moyen * commandes par semaine) puis utilisé les quartiles pour séparer les 25% des clients ayant le CA le plus faible et les 25% ayant le CA le plus élevé.

On a choisi cette méthode pour ne pas fixer un seuil arbitraire. On a exclu les clients ayant arreté de commander et ceux qui ne passent aucune commande.

Résultats:
- 43 petits clients et 43 gros clients
- CA moyen par semaine: 398,06€ contre 2336,60€
- Distance moyenne: 21,45 km contre 16,15 km
- CA par km: 9,73€ contre 35,92€

En supposant qu'une commande correspond a une livraison, les gros clients génèrent environ 3,7 fois plus de CA par km.

On recommande de regrouper les livraisons des petits clients. Cependant on ne connait pas les couts de livraison ni les marges donc on ne peut pas confirmer qu'ils font perdre de l'argent.



### Question 3: Comment estimer les volumes des prochaines commandes?

On a joint les 2 fichiers CSV grace a l'identifiant client et séparé les données en 70% pour l'entrainement et 30% pour le test.

On a retenu les variables ayant les corrélations les plus importantes avec le volume sur les données d'entrainement:
- Panier moyen
- Commandes par semaine
- Prix au kg

On a choisi la régression linéaire car on cherche a prédire une valeur numérique. On a comparé un modèle général et des modèles par produit avec un modèle de référence qui prédit la moyenne.

Résultats sur les données de test:
- Modèle de référence: RMSE de 140,32 kg
- Modèle général: RMSE de 92,01 kg et R2 de 0,570
- Modèles par produit: RMSE de 68,14 kg et R2 de 0,764

On a gardé les modèles par produit car ils réduisent la RMSE de 51% par rapport au modèle de référence.

Le programme estime les volumes pour un client actif en utilisant le prix médian de chaque produit calculé sur les données d'entrainement. Il ne permet pas de savoir si le client va réellement commander le lendemain.



### Question 4: Les estimations sont-elles fiables pour tous les produits?

On a calculé la RMSE relative et l'erreur moyenne de chaque produit sur les données de test.

On a choisi la RMSE relative car les volumes sont différents selon les produits et l'erreur moyenne pour savoir si le modèle surestime ou sous estime les volumes.

Résultats (RMSE relative et erreur moyenne):
- Carotte: 25,55% et -0,47 kg
- Pomme de terre: 41,55% et -4 kg
- Salade: 44,60% et +10,02 kg
- Tomate: 49,46% et +7,77 kg
- Courgette: 54,65% et -27,86 kg
- Pomme: 63,91% et +11,34 kg
- Fraise: 72,64% et +1,75 kg

Le modèle est plus fiable pour les carottes et moins fiable pour les fraises et les pommes. Il sous estime aussi les courgettes d'environ 28 kg en moyenne.

On recommande de vérifier les prédictions des produits ayant les erreurs les plus importantes avant de faire les achats.



### Question 5: Comment repérer les clients a risque?

On a choisi KNN car on connait déja les clients ayant arreté de commander et on cherche a identifier les clients ayant des caractéristiques similaires.

On a utilisé l'ancienneté, le panier moyen, la fréquence des commandes, les retards de paiement, les litiges et la distance de livraison.

On a standardisé les données dans un pipeline et utilisé une validation croisée stratifiée en 5 plis pour comparer plusieurs valeurs de k.

Résultats pour k = 3:
- Exactitude: 68,4%
- Précision: 51,6%
- Rappel: 46,1%
- Précision du Top 30: 50%

On a choisi k = 3 car il possède le meilleur rappel et une des meilleures précisions du Top 30.

Son exactitude est légèrement inférieure a celle du modèle de référence (68,8%) mais contrairement a ce dernier il permet de repérer une partie des clients partis.

On peut donc identifier des profils a risque mais on ne peut pas confirmer les départs futurs sans historique temporel.



### Question 6: Quels sont les 30 clients a rappeler chaque mois?

On a repris le modèle de la question 5 avec k = 3 et calculé les scores de risque hors entrainement avec cross_val_predict.

On a gardé les clients actifs et on les a classé par score de risque décroissant puis par panier moyen décroissant en cas d'égalité.

On a vérifié la précision du Top 30 historique avec le meme classement.
Sur les 30 clients les mieux classés pendant l'évaluation, 15 avaient réellement arreté de commander. Cela ne garantit pas les départs futurs.

Résultats:
- 172 clients actifs
- 30 clients sélectionnés
- Précision historique du Top 30: 50%
- Score moyen: 73,3%
- Panier moyen: 458,60€

Clients avec un score de 100%: CL4010, CL4226, CL4029, CL4190, CL4235, CL4182

Clients avec un score de 66,7%: CL4009, CL4221, CL4047, CL4122, CL4076, CL4244, CL4183, CL4179, CL4200, CL4126, CL4231, CL4189, CL4199, CL4064, CL4099, CL4086, CL4246, CL4026, CL4082, CL4232, CL4027, CL4019, CL4088, CL4087

On recommande de rappeler ces 30 clients en commençant par les 6 premiers et d'actualiser le classement chaque mois.

Un score de 100% signifie que les 3 voisins du client ont arreté de commander et non que son départ est certain.



### Question 7: Combien de profils de revendeurs existe-t-il?

On a choisi K-means car on cherche a regrouper les clients sans connaitre les profils a l'avance.

On a standardisé le panier moyen, les commandes par semaine, la distance de livraison et les retards de paiement.

On a utilisé la méthode du coude et le score de silhouette pour déterminer le nombre de clusters.

Résultats:
- Cluster 0: 33 clients avec des retards de paiement (2,52 retards en moyenne)
- Cluster 1: 73 petits clients occasionnels (1,50 commande par semaine)
- Cluster 2: 32 clients éloignés (50,17 km en moyenne)
- Cluster 3: 27 gros clients (panier moyen de 1010,26€)
- Cluster 4: 85 clients réguliers (4,01 commandes par semaine)

Les 5 profils ont été obtenus sur les 250 clients, y compris ceux ayant arreté de commander.
On a retenu 5 profils car les 2 méthodes soutiennent le choix de k = 5. Cependant le score de silhouette de 0,2635 montre que les groupes sont assez peu séparés.



### Question 8: Quelle politique commerciale pour chaque profil?

On a repris les 5 clusters de la question 7 et comparé leur CA moyen par semaine et leur taux de départ pour adapter les conditions commerciales.

Résultats (CA moyen par semaine et taux de départ):
- Cluster 0: 1045,71€ et 30,30%
- Cluster 1: 508,25€ et 46,58%
- Cluster 2: 865,98€ et 43,75%
- Cluster 3: 2154,27€ et 29,63%
- Cluster 4: 1467,96€ et 14,12%

Recommandations:
- Cluster 0: 3 livraisons par semaine, délais de paiement réduits et remises si les paiements sont a jour
- Cluster 1: 1 a 2 livraisons par semaine, montant minimum de commande et remises pour les commandes regroupées
- Cluster 2: 1 a 2 livraisons regroupées par semaine et remises pour les gros volumes
- Cluster 3: 2 livraisons par semaine, conditions avantageuses et remises selon les volumes
- Cluster 4: 4 livraisons par semaine, conditions flexibles et avantages de fidélité

On recommande de tester une légère hausse des tarifs sur les clients actifs du cluster 4 car ils ont le taux de départ historique le plus faible. On ne peut cependant pas garantir qu'ils accepteront cette hausse.



### Question 9: Comment détecter les commandes atypiques?

On a choisi DBSCAN plutot que K-means car il permet d'identifier les points isolés sans les obliger a appartenir a un cluster.

On a standardisé le prix au kg et le volume commandé. On n'a pas utilisé les invendus car ils ne sont pas encore connus avant la préparation des palettes.

On a utilisé la courbe des distances aux voisins et testé plusieurs valeurs de eps avec min_samples = 4.

On a retenu eps = 0,7 car le nombre d'anomalies reste stable pour les valeurs testées entre 0,7 et 1.

Résultats:
- 694 commandes analysées
- 2 commandes atypiques (0,3%)
- Volume moyen normal: 139,57 kg
- Volume moyen atypique: 1070,40 kg
- Prix moyen normal: 2,03€/kg
- Prix moyen atypique: 0,34€/kg

Commandes atypiques:
- CL4217: 1051,5 kg de courgettes a 0,30€/kg
- CL4247: 1089,3 kg de pommes de terre a 0,38€/kg


On recommande de contacter les clients concernés avant de préparer les palettes.

En supposant que les données couvrent 52 semaines cela représente 2/52 = 0,04 appel par semaine. Une commande atypique n'est pas forcément une commande erronée.




## Synthèse finale

### Mesure 1: Optimiser les volumes d'achat

Les pommes de terre et les carottes représentent 41,5% des invendus totaux.

On recommande d'utiliser les prédictions par produit et les commandes confirmées pour ajuster les achats avec un objectif de réduction de 10% des invendus de ces 2 produits.

Cela représenterait environ 505 kg de gaspillage évité si l'objectif est atteint.



### Mesure 2: Relancer les clients a risque

On recommande de rappeler 30 clients par mois en commençant par les 6 clients ayant les scores les plus élevés.

La précision historique du Top 30 est de 50% contre 31,2% de clients partis dans l'ensemble des données.

On recommande aussi de vérifier les commandes atypiques avant la préparation des palettes, soit 2 appels supplémentaires sur une année supposée.



### Mesure 3: Adapter les conditions commerciales

Les gros clients génèrent 35,92€ de CA par km contre 9,73€ pour les petits clients.

On recommande de regrouper les livraisons des petits clients et des clients éloignés avec 1 a 2 livraisons par semaine et d'adapter les conditions commerciales aux 5 profils identifiés.

On propose aussi de tester une hausse de tarif de 2% sur une partie des clients réguliers encore actifs car leur taux de départ historique est le plus faible (14,12%). Il faudra surveiller leur fréquence de commande pour vérifier leur réaction.