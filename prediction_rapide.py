"""
================================================================================
PREDICTION RAPIDE - Script simplifie pour tester le modele
================================================================================
Ce script fait des predictions sur tous les itineraires du fichier original
et affiche les resultats de maniere claire.

Usage:
    python prediction_rapide.py

================================================================================
"""

import joblib
import pandas as pd
import numpy as np
import sys
import io

# Configurer l'encodage UTF-8
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

print("="*80)
print("PREDICTIONS RAPIDES - MODELE DE BUS")
print("="*80)
print()

# Charger le modele et le scaler
print("Chargement du modele...")
modele = joblib.load('modele_bus_final.pkl')
scaler = joblib.load('scaler.pkl')
print("[OK] Modele charge")
print()

# Charger les donnees
print("Chargement des donnees...")
df_bus = pd.read_csv('optimisation_bus.csv')
df_trafic = pd.read_csv('trafic_abidjan.csv')
df_demande = pd.read_csv('demande_passager.csv')
print("[OK] Donnees chargees")
print()

# Preprocessing (identique au script d'entrainement)
print("Preparation des donnees...")

# Agreger trafic
trafic_agg = df_trafic.groupby('itineraire').agg({
    'taux_congestion_pct': ['mean', 'max', 'std'],
    'vitesse_moyenne_kmh': ['mean', 'min'],
    'temps_parcours_minutes': ['mean', 'max'],
    'accident': 'sum',
    'travaux': 'sum',
    'pluie_mm': 'mean'
}).reset_index()

trafic_agg.columns = ['itineraire',
                      'taux_congestion_moyen', 'taux_congestion_max', 'taux_congestion_std',
                      'vitesse_moyenne', 'vitesse_min',
                      'temps_parcours_moyen', 'temps_parcours_max',
                      'nb_accidents_total', 'nb_travaux_total', 'pluie_moyenne']

# Agreger demande
demande_agg = df_demande.groupby('flux_od').agg({
    'passagers_montes_heure': ['mean', 'max', 'std'],
    'temps_attente_min': ['mean', 'max'],
    'frequentation_arret_journalier': 'mean'
}).reset_index()

demande_agg.columns = ['itineraire',
                       'passagers_montes_moyen', 'passagers_montes_max', 'passagers_montes_std',
                       'temps_attente_moyen', 'temps_attente_max',
                       'frequentation_journaliere']

# Fusionner
df_enrichi = df_bus.copy()
df_enrichi = df_enrichi.merge(trafic_agg, on='itineraire', how='left')
df_enrichi = df_enrichi.merge(demande_agg, on='itineraire', how='left')

# Remplir les valeurs manquantes
for col in df_enrichi.select_dtypes(include=[np.number]).columns:
    if df_enrichi[col].isnull().sum() > 0:
        df_enrichi[col].fillna(df_enrichi[col].median(), inplace=True)

# Preparer X
X = df_enrichi.drop(['nb_bus_necessaires', 'itineraire',
                     'heures_service_debut', 'heures_service_fin'], axis=1)

# Standardiser
X_scaled = scaler.transform(X)

print("[OK] Donnees preparees")
print()

# Faire les predictions
print("Predictions en cours...")
predictions = modele.predict(X_scaled)
predictions_arrondies = np.round(predictions).astype(int)
print("[OK] Predictions terminees")
print()

# Creer le tableau de resultats
resultats = pd.DataFrame({
    'Itineraire': df_enrichi['itineraire'],
    'Reel': df_enrichi['nb_bus_necessaires'],
    'Predit': predictions_arrondies,
    'Erreur': predictions_arrondies - df_enrichi['nb_bus_necessaires'],
    'Erreur_abs': np.abs(predictions_arrondies - df_enrichi['nb_bus_necessaires'])
})

# Afficher les resultats
print("="*90)
print("RESULTATS DES PREDICTIONS")
print("="*90)
print()
print(resultats[['Itineraire', 'Reel', 'Predit', 'Erreur']].to_string(index=False))
print("="*90)
print()

# Statistiques globales
print("STATISTIQUES GLOBALES :")
print("-"*80)
mae = resultats['Erreur_abs'].mean()
rmse = np.sqrt((resultats['Erreur']**2).mean())
predictions_exactes = (resultats['Erreur'] == 0).sum()
predictions_proche = (resultats['Erreur_abs'] <= 1).sum()

print(f"Erreur Absolue Moyenne (MAE)     : {mae:.2f} bus")
print(f"Erreur Quadratique Moyenne (RMSE): {rmse:.2f} bus")
print(f"Predictions exactes              : {predictions_exactes}/{len(resultats)} ({predictions_exactes/len(resultats)*100:.1f}%)")
print(f"Predictions a +/-1 bus           : {predictions_proche}/{len(resultats)} ({predictions_proche/len(resultats)*100:.1f}%)")
print()

# Analyse par erreur
print("REPARTITION DES ERREURS :")
print("-"*80)
erreur_counts = resultats['Erreur'].value_counts().sort_index()
for erreur, count in erreur_counts.items():
    if erreur == 0:
        print(f"  Erreur = {erreur:+2d} bus : {count:2d} itineraires (PARFAIT)")
    elif abs(erreur) == 1:
        print(f"  Erreur = {erreur:+2d} bus : {count:2d} itineraires (TRES BON)")
    else:
        print(f"  Erreur = {erreur:+2d} bus : {count:2d} itineraires")
print()

# Meilleurs et pires predictions
print("MEILLEURES PREDICTIONS (erreur = 0) :")
print("-"*80)
predictions_parfaites = resultats[resultats['Erreur'] == 0]
if len(predictions_parfaites) > 0:
    for _, row in predictions_parfaites.iterrows():
        print(f"  {row['Itineraire']:30s} : {row['Reel']} bus (parfait !)")
else:
    print("  Aucune prediction parfaite")
print()

print("PREDICTIONS A AMELIORER (|erreur| >= 2) :")
print("-"*80)
predictions_mauvaises = resultats[resultats['Erreur_abs'] >= 2].sort_values('Erreur_abs', ascending=False)
if len(predictions_mauvaises) > 0:
    for _, row in predictions_mauvaises.iterrows():
        print(f"  {row['Itineraire']:30s} : Reel={row['Reel']}, Predit={row['Predit']}, Erreur={row['Erreur']:+d}")
else:
    print("  Toutes les predictions sont bonnes (erreur < 2) !")
print()

print("="*80)
print("FIN DES PREDICTIONS")
print("="*80)
