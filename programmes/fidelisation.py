import pandas as pd
from sklearn.metrics import make_scorer, precision_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict, cross_val_score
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
y = (df[cible].astype(str).str.strip().str.lower() == "oui").astype(int)

# Baseline naive : predire toujours la classe majoritaire (0 = client non parti)
part_classe_majoritaire = max(y.mean(), 1 - y.mean())

print("Effectif total clients_valides :", len(df))
print("Repartition a_arrete (0=actif/non parti, 1=arrete/oui) :", y.value_counts().to_dict())
print(f"Exactitude baseline naive (classe majoritaire) : {part_classe_majoritaire:.3f}")
print("\nMoyennes selon a_arrete :")
print(df.groupby(cible)[features].mean().round(2))


# Q5 & Q6 (evaluation) : Validation croisee stratifiee (5 plis)
# Pour chaque k, on calcule :
# - Exactitude, Precision et Rappel moyens en validation croisee
# - Precision du Top 30 global obtenu en reunissant les scores hors-echantillon
#   (cross_val_predict) de l'ensemble des 250 clients et en appliquant le meme
#   classement (proba_arret decroissante, puis panier_moyen_eur decroissant).

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
scorer_precision = make_scorer(precision_score, zero_division=0)
top_n = 30

print("\n--- Q5 : Comparaison de k en validation croisee (5 plis) ---")
for k in [1, 3, 5, 7, 11, 15, 21, 31]:
    modele = make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=k))
    acc_scores = cross_val_score(modele, X, y, cv=cv, scoring="accuracy")
    prec_scores = cross_val_score(modele, X, y, cv=cv, scoring=scorer_precision)
    rec_scores = cross_val_score(modele, X, y, cv=cv, scoring="recall")

    # Probabilites hors-echantillon sur les 250 clients (chaque client est note hors entrainement)
    probas_cv = cross_val_predict(modele, X, y, cv=cv, method="predict_proba")[:, 1]
    df_cv = df.copy()
    df_cv["proba_arret"] = probas_cv
    df_cv["arret_historique"] = y

    top_30_cv = df_cv.sort_values(
        by=["proba_arret", "panier_moyen_eur"], ascending=[False, False]
    ).head(top_n)
    precision_top_n = top_30_cv["arret_historique"].mean()

    print(
        f"k={k:2d} | Acc={acc_scores.mean():.3f} | "
        f"Precision(classe 1)={prec_scores.mean():.3f} | Rappel={rec_scores.mean():.3f} | "
        f"Precision Top {top_n}={precision_top_n:.3f}"
    )

# Compromis retenu : k=3 offre un bon equilibre entre precision sur le Top 30
# hors-echantillon (~50%) et rappel (~46.1%), limitant ainsi les appels inutiles.
k_choisi = 3

# Q6 : Selection des 30 clients actifs a rappeler
# Calcul des scores hors entrainement
modele_final = make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=k_choisi))

df_score = df.copy()
df_score["arret_historique"] = y
df_score["proba_arret"] = cross_val_predict(modele_final, X, y, cv=cv, method="predict_proba")[:, 1]

clients_actifs = df_score[df_score["arret_historique"] == 0].copy()
top_30_actifs = clients_actifs.sort_values(
    by=["proba_arret", "panier_moyen_eur"], ascending=[False, False]
).head(30)

print(f"\n--- Q6 : Top 30 clients ACTIFS a rappeler par mois (k={k_choisi}) ---")
print(
    top_30_actifs[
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
print(f"\nNombre de clients actifs eligibles : {len(clients_actifs)}")
print(f"Proba moyenne de depart du Top 30 actif : {top_30_actifs['proba_arret'].mean():.3f}")
print(f"Panier moyen du Top 30 actif : {top_30_actifs['panier_moyen_eur'].mean():.2f} EUR")
