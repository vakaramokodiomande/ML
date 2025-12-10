"""
================================================================================
MODÈLE DE PRÉDICTION DU NOMBRE OPTIMAL DE BUS
================================================================================
Projet : Optimisation du deploiement de bus a Abidjan
Objectif : Predire nb_bus_necessaires pour chaque itineraire
Approche : Machine Learning avec augmentation de donnees

Étapes conventionnelles :
1. Chargement et exploration des donnees (EDA)
2. Enrichissement avec features agregees
3. Data Augmentation (augmentation des echantillons)
4. Pretraitement des donnees
5. Separation Train/Test (80/20)
6. Entrainement de plusieurs modeles (baseline)
7. Optimisation des hyperparametres
8. Évaluation finale
9. Sauvegarde du modele

Auteur : Assistant Claude
Date : 2024-11-19
================================================================================
"""

# ==============================================================================
# ÉTAPE 1 : IMPORTS DES BIBLIOTHÈQUES
# ==============================================================================

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split, GridSearchCV, cross_val_score
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.linear_model import LinearRegression, Ridge, Lasso
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.svm import SVR
from sklearn.tree import DecisionTreeRegressor
import joblib
import warnings
warnings.filterwarnings('ignore')

# Configuration pour les graphiques
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")

# Configurer l'encodage UTF-8 pour Windows
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

print("="*80)
print("MODELE DE PREDICTION DU NOMBRE OPTIMAL DE BUS")
print("="*80)
print()

# ==============================================================================
# ÉTAPE 2 : CHARGEMENT ET EXPLORATION DES DONNÉES (EDA)
# ==============================================================================

print("ÉTAPE 1/9 : Chargement des donnees...")
print("-" * 80)

# Charger les 3 fichiers
df_bus = pd.read_csv('optimisation_bus.csv')
df_trafic = pd.read_csv('trafic_abidjan.csv')
df_demande = pd.read_csv('demande_passager.csv')

print(f"[OK] optimisation_bus.csv : {df_bus.shape[0]} lignes, {df_bus.shape[1]} colonnes")
print(f"[OK] trafic_abidjan.csv : {df_trafic.shape[0]} lignes, {df_trafic.shape[1]} colonnes")
print(f"[OK] demande_passager.csv : {df_demande.shape[0]} lignes, {df_demande.shape[1]} colonnes")
print()

# Exploration rapide
print("Apercu des donnees principales (optimisation_bus.csv) :")
print(df_bus.head())
print()

print("Informations sur les colonnes :")
print(df_bus.info())
print()

print("Statistiques descriptives :")
print(df_bus.describe())
print()

print(f"Valeurs manquantes : {df_bus.isnull().sum().sum()}")
print()

print(f"Variable cible (nb_bus_necessaires) - Distribution :")
print(f"  Min : {df_bus['nb_bus_necessaires'].min()}")
print(f"  Max : {df_bus['nb_bus_necessaires'].max()}")
print(f"  Moyenne : {df_bus['nb_bus_necessaires'].mean():.2f}")
print(f"  Mediane : {df_bus['nb_bus_necessaires'].median():.2f}")
print()

# ==============================================================================
# ÉTAPE 3 : ENRICHISSEMENT AVEC FEATURES AGRÉGÉES
# ==============================================================================

print("ÉTAPE 2/9 : Enrichissement avec features agregees...")
print("-" * 80)

# Agreger les donnees de trafic par itineraire
trafic_agg = df_trafic.groupby('itineraire').agg({
    'taux_congestion_pct': ['mean', 'max', 'std'],
    'vitesse_moyenne_kmh': ['mean', 'min'],
    'temps_parcours_minutes': ['mean', 'max'],
    'accident': 'sum',
    'travaux': 'sum',
    'pluie_mm': 'mean'
}).reset_index()

# Aplatir les noms de colonnes
trafic_agg.columns = ['itineraire',
                      'taux_congestion_moyen', 'taux_congestion_max', 'taux_congestion_std',
                      'vitesse_moyenne', 'vitesse_min',
                      'temps_parcours_moyen', 'temps_parcours_max',
                      'nb_accidents_total', 'nb_travaux_total', 'pluie_moyenne']

# Agreger les donnees de demande par flux O-D (on va matcher avec itineraire)
# On cree une correspondance entre flux_od et itineraire
demande_agg = df_demande.groupby('flux_od').agg({
    'passagers_montes_heure': ['mean', 'max', 'std'],
    'temps_attente_min': ['mean', 'max'],
    'frequentation_arret_journalier': 'mean'
}).reset_index()

demande_agg.columns = ['itineraire',  # On renomme flux_od en itineraire pour le merge
                       'passagers_montes_moyen', 'passagers_montes_max', 'passagers_montes_std',
                       'temps_attente_moyen', 'temps_attente_max',
                       'frequentation_journaliere']

# Fusionner avec le dataset principal
df_enrichi = df_bus.copy()
df_enrichi = df_enrichi.merge(trafic_agg, on='itineraire', how='left')
df_enrichi = df_enrichi.merge(demande_agg, on='itineraire', how='left')

# Remplir les valeurs manquantes avec la mediane
for col in df_enrichi.select_dtypes(include=[np.number]).columns:
    if df_enrichi[col].isnull().sum() > 0:
        df_enrichi[col].fillna(df_enrichi[col].median(), inplace=True)

print(f"[OK] Dataset enrichi : {df_enrichi.shape[0]} lignes, {df_enrichi.shape[1]} colonnes")
print(f"[OK] Nouvelles features ajoutees : {df_enrichi.shape[1] - df_bus.shape[1]}")
print()

# ==============================================================================
# ÉTAPE 4 : DATA AUGMENTATION (GÉNÉRATION D'ÉCHANTILLONS SYNTHÉTIQUES)
# ==============================================================================

print("ÉTAPE 3/9 : Generation d'echantillons synthetiques (Data Augmentation)...")
print("-" * 80)

def generer_echantillons_synthetiques(df, n_samples=5, noise_level=0.05):
    """
    Genere des echantillons synthetiques en ajoutant du bruit gaussien

    Parameters:
    - df: DataFrame original
    - n_samples: nombre de copies par echantillon original
    - noise_level: niveau de bruit (% de l'ecart-type)
    """
    df_augmente = [df.copy()]  # Garder l'original

    # Colonnes numeriques (exclure la colonne cible et les identifiants)
    cols_numeriques = df.select_dtypes(include=[np.number]).columns
    cols_a_bruiter = [col for col in cols_numeriques if col not in ['nb_bus_necessaires']]

    for i in range(n_samples - 1):
        df_copie = df.copy()

        # Ajouter du bruit gaussien a chaque colonne numerique
        for col in cols_a_bruiter:
            std = df[col].std()
            bruit = np.random.normal(0, std * noise_level, size=len(df))
            df_copie[col] = df[col] + bruit

            # S'assurer que les valeurs restent positives pour certaines colonnes
            if col in ['temps_aller_min', 'temps_retour_min', 'temps_cycle_min',
                       'passagers_par_heure', 'distance_totale_km', 'nb_arrets']:
                df_copie[col] = df_copie[col].abs()

        df_augmente.append(df_copie)

    return pd.concat(df_augmente, ignore_index=True)

# Generer 5 copies de chaque echantillon (30 → 150 echantillons)
df_augmente = generer_echantillons_synthetiques(df_enrichi, n_samples=5, noise_level=0.05)

print(f"[OK] Dataset original : {len(df_enrichi)} echantillons")
print(f"[OK] Dataset augmente : {len(df_augmente)} echantillons (×{len(df_augmente)//len(df_enrichi)})")
print(f"[OK] Niveau de bruit : 5% de l'ecart-type")
print()

# ==============================================================================
# ÉTAPE 5 : PRÉTRAITEMENT DES DONNÉES
# ==============================================================================

print("ÉTAPE 4/9 : Pretraitement des donnees...")
print("-" * 80)

# Separer les features et la target
X = df_augmente.drop(['nb_bus_necessaires', 'itineraire', 'heures_service_debut',
                      'heures_service_fin'], axis=1)
y = df_augmente['nb_bus_necessaires']

print(f"[OK] Features (X) : {X.shape}")
print(f"[OK] Target (y) : {y.shape}")
print()

print("Features utilisees :")
for i, col in enumerate(X.columns, 1):
    print(f"  {i:2d}. {col}")
print()

# Standardisation des features (importante pour SVM et regression)
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)
X_scaled = pd.DataFrame(X_scaled, columns=X.columns)

print("[OK] Standardisation des features effectuee (mean=0, std=1)")
print()

# ==============================================================================
# ÉTAPE 6 : SÉPARATION TRAIN/TEST (80/20)
# ==============================================================================

print("ÉTAPE 5/9 : Separation Train/Test (80/20)...")
print("-" * 80)

X_train, X_test, y_train, y_test = train_test_split(
    X_scaled, y, test_size=0.2, random_state=42, shuffle=True
)

print(f"[OK] Ensemble d'entrainement : {X_train.shape[0]} echantillons ({X_train.shape[0]/len(X_scaled)*100:.1f}%)")
print(f"[OK] Ensemble de test : {X_test.shape[0]} echantillons ({X_test.shape[0]/len(X_scaled)*100:.1f}%)")
print()

# ==============================================================================
# ÉTAPE 7 : ENTRAÎNEMENT DE PLUSIEURS MODÈLES (BASELINE)
# ==============================================================================

print("ÉTAPE 6/9 : Entrainement de plusieurs modeles (baseline)...")
print("-" * 80)

# Dictionnaire des modeles a tester
modeles = {
    'Linear Regression': LinearRegression(),
    'Ridge Regression': Ridge(random_state=42),
    'Lasso Regression': Lasso(random_state=42),
    'Decision Tree': DecisionTreeRegressor(random_state=42),
    'Random Forest': RandomForestRegressor(n_estimators=100, random_state=42),
    'Gradient Boosting': GradientBoostingRegressor(n_estimators=100, random_state=42),
    'SVR': SVR()
}

# Stocker les resultats
resultats = []

for nom, modele in modeles.items():
    print(f"  Entrainement : {nom}...", end=" ")

    # Entrainer le modele
    modele.fit(X_train, y_train)

    # Predictions
    y_pred_train = modele.predict(X_train)
    y_pred_test = modele.predict(X_test)

    # Metriques
    mae_train = mean_absolute_error(y_train, y_pred_train)
    mae_test = mean_absolute_error(y_test, y_pred_test)
    rmse_train = np.sqrt(mean_squared_error(y_train, y_pred_train))
    rmse_test = np.sqrt(mean_squared_error(y_test, y_pred_test))
    r2_train = r2_score(y_train, y_pred_train)
    r2_test = r2_score(y_test, y_pred_test)

    resultats.append({
        'Modele': nom,
        'MAE_train': mae_train,
        'MAE_test': mae_test,
        'RMSE_train': rmse_train,
        'RMSE_test': rmse_test,
        'R2_train': r2_train,
        'R2_test': r2_test
    })

    print(f"[OK] (R² test: {r2_test:.3f}, MAE test: {mae_test:.3f})")

print()

# Afficher les resultats sous forme de tableau
df_resultats = pd.DataFrame(resultats)
df_resultats = df_resultats.sort_values('R2_test', ascending=False)

print("RÉSULTATS DES MODÈLES (tries par R² test) :")
print("=" * 100)
print(df_resultats.to_string(index=False))
print("=" * 100)
print()

# Identifier le meilleur modele
meilleur_modele_nom = df_resultats.iloc[0]['Modele']
print(f"[WINNER] MEILLEUR MODÈLE (baseline) : {meilleur_modele_nom}")
print(f"   R² test : {df_resultats.iloc[0]['R2_test']:.4f}")
print(f"   MAE test : {df_resultats.iloc[0]['MAE_test']:.4f}")
print(f"   RMSE test : {df_resultats.iloc[0]['RMSE_test']:.4f}")
print()

# ==============================================================================
# ÉTAPE 8 : OPTIMISATION DES HYPERPARAMÈTRES (GRIDSEARCH)
# ==============================================================================

print("ÉTAPE 7/9 : Optimisation des hyperparametres...")
print("-" * 80)

# On optimise les 3 meilleurs modeles
top_3_modeles = df_resultats.head(3)['Modele'].tolist()

# Definir les grilles de parametres
param_grids = {
    'Random Forest': {
        'n_estimators': [50, 100, 200],
        'max_depth': [None, 10, 20, 30],
        'min_samples_split': [2, 5, 10],
        'min_samples_leaf': [1, 2, 4]
    },
    'Gradient Boosting': {
        'n_estimators': [50, 100, 200],
        'learning_rate': [0.01, 0.1, 0.2],
        'max_depth': [3, 5, 7],
        'min_samples_split': [2, 5, 10]
    },
    'SVR': {
        'C': [0.1, 1, 10, 100],
        'kernel': ['rbf', 'poly', 'linear'],
        'gamma': ['scale', 'auto', 0.1, 0.01],
        'epsilon': [0.01, 0.1, 0.2]
    },
    'Ridge Regression': {
        'alpha': [0.01, 0.1, 1.0, 10.0, 100.0]
    },
    'Decision Tree': {
        'max_depth': [None, 5, 10, 20, 30],
        'min_samples_split': [2, 5, 10, 20],
        'min_samples_leaf': [1, 2, 4, 8]
    }
}

meilleurs_modeles_optimises = {}

for nom_modele in top_3_modeles:
    if nom_modele in param_grids:
        print(f"  Optimisation de {nom_modele}...", end=" ")

        # Recreer le modele
        if nom_modele == 'Random Forest':
            modele_base = RandomForestRegressor(random_state=42)
        elif nom_modele == 'Gradient Boosting':
            modele_base = GradientBoostingRegressor(random_state=42)
        elif nom_modele == 'SVR':
            modele_base = SVR()
        elif nom_modele == 'Ridge Regression':
            modele_base = Ridge(random_state=42)
        elif nom_modele == 'Decision Tree':
            modele_base = DecisionTreeRegressor(random_state=42)

        # GridSearch avec validation croisee (3-fold car on a peu de donnees)
        grid_search = GridSearchCV(
            modele_base,
            param_grids[nom_modele],
            cv=3,
            scoring='r2',
            n_jobs=-1,
            verbose=0
        )

        grid_search.fit(X_train, y_train)

        meilleurs_modeles_optimises[nom_modele] = grid_search.best_estimator_

        print(f"[OK] (Meilleur R²: {grid_search.best_score_:.4f})")
        print(f"    Meilleurs parametres : {grid_search.best_params_}")
    else:
        # Pour les modeles sans hyperparametres a optimiser
        meilleurs_modeles_optimises[nom_modele] = modeles[nom_modele]

print()

# ==============================================================================
# ÉTAPE 9 : ÉVALUATION FINALE SUR LE TEST SET
# ==============================================================================

print("ÉTAPE 8/9 : Évaluation finale sur le test set...")
print("-" * 80)

resultats_finaux = []

for nom, modele_optimise in meilleurs_modeles_optimises.items():
    # Predictions sur test
    y_pred = modele_optimise.predict(X_test)

    # Metriques
    mae = mean_absolute_error(y_test, y_pred)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    r2 = r2_score(y_test, y_pred)

    resultats_finaux.append({
        'Modele': nom + ' (optimise)',
        'MAE': mae,
        'RMSE': rmse,
        'R²': r2
    })

df_resultats_finaux = pd.DataFrame(resultats_finaux)
df_resultats_finaux = df_resultats_finaux.sort_values('R²', ascending=False)

print("RÉSULTATS FINAUX (modeles optimises sur test set) :")
print("=" * 80)
print(df_resultats_finaux.to_string(index=False))
print("=" * 80)
print()

# Selectionner le modele final
modele_final_nom = df_resultats_finaux.iloc[0]['Modele'].replace(' (optimise)', '')
modele_final = meilleurs_modeles_optimises[modele_final_nom]

print(f"[WINNER] MODÈLE FINAL SÉLECTIONNÉ : {modele_final_nom}")
print(f"   R² : {df_resultats_finaux.iloc[0]['R²']:.4f}")
print(f"   MAE : {df_resultats_finaux.iloc[0]['MAE']:.4f} bus")
print(f"   RMSE : {df_resultats_finaux.iloc[0]['RMSE']:.4f} bus")
print()

# ==============================================================================
# ÉTAPE 10 : VISUALISATION DES RÉSULTATS
# ==============================================================================

print("Generation des visualisations...")
print("-" * 80)

# Creer une figure avec 4 sous-graphiques
fig, axes = plt.subplots(2, 2, figsize=(15, 12))

# 1. Comparaison des modeles (R²)
ax1 = axes[0, 0]
modeles_noms = df_resultats['Modele'].tolist()
r2_scores = df_resultats['R2_test'].tolist()
colors = ['green' if nom == meilleur_modele_nom else 'skyblue' for nom in modeles_noms]
ax1.barh(modeles_noms, r2_scores, color=colors)
ax1.set_xlabel('R² Score (test)', fontsize=11)
ax1.set_title('Comparaison des modeles - R² Score', fontsize=12, fontweight='bold')
ax1.axvline(x=0.8, color='red', linestyle='--', linewidth=1, label='R²=0.8 (bon modele)')
ax1.legend()
ax1.grid(axis='x', alpha=0.3)

# 2. Predictions vs Realite
ax2 = axes[0, 1]
y_pred_final = modele_final.predict(X_test)
ax2.scatter(y_test, y_pred_final, alpha=0.6, s=100, edgecolors='black', linewidth=0.5)
ax2.plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()],
         'r--', lw=2, label='Prediction parfaite')
ax2.set_xlabel('Valeurs reelles (nb_bus)', fontsize=11)
ax2.set_ylabel('Valeurs predites (nb_bus)', fontsize=11)
ax2.set_title(f'Predictions vs Realite - {modele_final_nom}', fontsize=12, fontweight='bold')
ax2.legend()
ax2.grid(True, alpha=0.3)

# 3. Distribution des erreurs
ax3 = axes[1, 0]
erreurs = y_test - y_pred_final
ax3.hist(erreurs, bins=15, edgecolor='black', color='coral', alpha=0.7)
ax3.axvline(x=0, color='red', linestyle='--', linewidth=2, label='Erreur = 0')
ax3.set_xlabel('Erreur de prediction (bus)', fontsize=11)
ax3.set_ylabel('Frequence', fontsize=11)
ax3.set_title('Distribution des erreurs de prediction', fontsize=12, fontweight='bold')
ax3.legend()
ax3.grid(axis='y', alpha=0.3)

# 4. Feature Importance (si applicable)
ax4 = axes[1, 1]
if hasattr(modele_final, 'feature_importances_'):
    importances = modele_final.feature_importances_
    indices = np.argsort(importances)[-10:]  # Top 10 features
    ax4.barh(range(len(indices)), importances[indices], color='teal')
    ax4.set_yticks(range(len(indices)))
    ax4.set_yticklabels([X.columns[i] for i in indices], fontsize=9)
    ax4.set_xlabel('Importance', fontsize=11)
    ax4.set_title(f'Top 10 Features Importantes - {modele_final_nom}',
                  fontsize=12, fontweight='bold')
    ax4.grid(axis='x', alpha=0.3)
else:
    ax4.text(0.5, 0.5, f'{modele_final_nom}\nne fournit pas\nd\'importance de features',
             ha='center', va='center', fontsize=14, color='gray')
    ax4.set_title('Feature Importance non disponible', fontsize=12, fontweight='bold')

plt.tight_layout()
plt.savefig('resultats_modele.png', dpi=300, bbox_inches='tight')
print("[OK] Graphiques sauvegardes : resultats_modele.png")
print()

# ==============================================================================
# ÉTAPE 11 : SAUVEGARDE DU MODÈLE FINAL
# ==============================================================================

print("ÉTAPE 9/9 : Sauvegarde du modele final...")
print("-" * 80)

# Sauvegarder le modele
joblib.dump(modele_final, 'modele_bus_final.pkl')
print("[OK] Modele sauvegarde : modele_bus_final.pkl")

# Sauvegarder le scaler
joblib.dump(scaler, 'scaler.pkl')
print("[OK] Scaler sauvegarde : scaler.pkl")

# Sauvegarder les noms des features
with open('features.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(X.columns.tolist()))
print("[OK] Liste des features sauvegardee : features.txt")

print()
print("="*80)
print("[SUCCESS] MODÈLE ENTRAÎNÉ ET SAUVEGARDÉ AVEC SUCCÈS !")
print("="*80)
print()

# ==============================================================================
# EXEMPLE D'UTILISATION DU MODÈLE
# ==============================================================================

print("EXEMPLE D'UTILISATION DU MODÈLE :")
print("-" * 80)
print("""
# Pour utiliser le modele sauvegarde :

import joblib
import pandas as pd

# Charger le modele et le scaler
modele = joblib.load('modele_bus_final.pkl')
scaler = joblib.load('scaler.pkl')

# Preparer de nouvelles donnees (exemple)
nouvelle_donnee = pd.DataFrame({
    'temps_aller_min': [45],
    'temps_retour_min': [50],
    # ... toutes les autres features
})

# Standardiser
nouvelle_donnee_scaled = scaler.transform(nouvelle_donnee)

# Predire
prediction = modele.predict(nouvelle_donnee_scaled)
print(f"Nombre de bus necessaires : {round(prediction[0])}")
""")

print("="*80)
print("FIN DU SCRIPT")
print("="*80)
