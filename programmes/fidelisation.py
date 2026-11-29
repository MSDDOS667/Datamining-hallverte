import numpy as np
import pandas as pd
from sklearn.metrics import precision_score, recall_score
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

chemin_fichier = "data/nettoyees/clients_valides.csv"
df = pd.read_csv(chemin_fichier)

features = [
    "anciennete_mois",
    "commandes_par_semaine",
    "panier_moyen_eur",
    "retards_paiement",
    "litiges_12m",
    "distance_livraison_km",
]
cible = "a_arrete"

X = df[features]
y = (df[cible] == "oui").astype(int)

print("Effectif total clients_valides :", len(df))
print("Repartition a_arrete (0=non, 1=oui) :", y.value_counts().to_dict())
print("\nMoyennes selon a_arrete :")
print(df.groupby(cible)[features].mean().round(2))

#question 5 evaluation par validation croisée stratifiée
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

print("\n--- Q5 : Recherche du meilleur k en validation croisee (5 plis) ---")
for k in [1, 3, 5, 7, 11, 15, 21, 31]:
    modele = make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=k))
    acc_scores = cross_val_score(modele, X, y, cv=cv, scoring="accuracy")
    rec_scores = cross_val_score(modele, X, y, cv=cv, scoring="recall")
    print(
        f"k={k:2d} | Exactitude moy={acc_scores.mean():.3f} (std={acc_scores.std():.3f}) "
        f"| Rappel (detection oui)={rec_scores.mean():.3f}"
    )

# choix d'un k equilibre 
k_choisi = 11
modele_final = make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=k_choisi))
modele_final.fit(X, y)

#  Q6 - Priorisation des 30 clients a rappeler par mois via predict_proba
df_score = df.copy()
df_score["proba_arret"] = modele_final.predict_proba(X)[:, 1]
df_score["arret_reel"] = y
# On classe par probabilite de depart decroissante, puis par panier moyen decroissant

top_30 = df_score.sort_values(
    by=["proba_arret", "panier_moyen_eur"], ascending=[False, False]
).head(30)

nb_arrets_capte = int(top_30["arret_reel"].sum())
total_arrets = int(y.sum())

print(f"\n--- Q6 : Top 30 clients a rappeler par mois (k={k_choisi}) ---")
print(
    top_30[
        [
            "client_id",
            "type_client",
            "anciennete_mois",
            "commandes_par_semaine",
            "panier_moyen_eur",
            "proba_arret",
            "a_arrete",
        ]
    ].to_string(index=False)
)
print(
    f"\nClients ayant reellement arrete captures dans le Top 30 : "
    f"{nb_arrets_capte} / {total_arrets} ({nb_arrets_capte / total_arrets * 100:.1f}%)"
)
print(f"Panier moyen du Top 30 : {top_30['panier_moyen_eur'].mean():.2f} EUR")
