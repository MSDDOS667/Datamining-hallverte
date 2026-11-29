from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.metrics import precision_score, recall_score
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

racine_projet = Path(__file__).resolve().parent.parent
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


# Q5 : Evaluation hors-echantillon par validation croisee stratifiee (5 plis)
# On compare exactitude, precision (eviter les appels inutiles) et rappel.

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

print("\n--- Q5 : Comparaison de k en validation croisee (5 plis) ---")
for k in [1, 3, 5, 7, 11, 15, 21, 31]:
    modele = make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=k))
    acc_scores = cross_val_score(modele, X, y, cv=cv, scoring="accuracy")
    prec_scores = cross_val_score(modele, X, y, cv=cv, scoring="precision")
    rec_scores = cross_val_score(modele, X, y, cv=cv, scoring="recall")
    print(
        f"k={k:2d} | Acc={acc_scores.mean():.3f} | "
        f"Precision(classe 1)={prec_scores.mean():.3f} | Rappel(classe 1)={rec_scores.mean():.3f}"
    )

# Choix de k : on retient un k qui evite le bruit de k=1 tout en conservant
# un compromis lisible entre precision et rappel (ex. k=11 ou k=7 selon tes sorties).
k_choisi = 11

# Estimation hors-echantillon de la precision d'un Top-30 de validation
# (sur chaque pli de test, on classe les clients du pli par proba predite)
top_n = min(30, len(df) // 5)
precisions_top_n_cv = []
for train_idx, test_idx in cv.split(X, y):
    pipe_pli = make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=k_choisi))
    pipe_pli.fit(X.iloc[train_idx], y.iloc[train_idx])
    probas_test = pipe_pli.predict_proba(X.iloc[test_idx])[:, 1]
    ordre_test = np.argsort(-probas_test)[:top_n]
    y_test_top = y.iloc[test_idx].iloc[ordre_test]
    precisions_top_n_cv.append(precision_score(y_test_top, np.ones(len(y_test_top)), zero_division=0))

print(
    f"\nPrecision moyenne hors-echantillon sur le Top {top_n} par pli (k={k_choisi}) : "
    f"{np.mean(precisions_top_n_cv):.3f}"
)


# Q6 : Selection operationnelle des 30 clients ACTIFS a rappeler par mois
# On entraine le modele final sur l'historique complet, puis on ne garde que
# les clients encore actifs (y == 0) afin de cibler une action preventive.

modele_final = make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=k_choisi))
modele_final.fit(X, y)

df_score = df.copy()
df_score["arret_historique"] = y
df_score["proba_arret"] = modele_final.predict_proba(X)[:, 1]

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
