"""
================================================================================
SCRIPT DE TEST DU MODELE DE PREDICTION DE BUS
================================================================================
Ce script permet de tester le modele entraine en faisant des predictions
sur de nouvelles donnees ou sur les donnees existantes.

Usage:
    python test_modele.py

================================================================================
"""

import joblib
import pandas as pd
import numpy as np
import sys
import io

# Configurer l'encodage UTF-8 pour Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

print("="*80)
print("TEST DU MODELE DE PREDICTION DU NOMBRE OPTIMAL DE BUS")
print("="*80)
print()

# ==============================================================================
# CHARGEMENT DU MODELE ET DES FICHIERS NECESSAIRES
# ==============================================================================

print("Chargement du modele et des fichiers...")
print("-" * 80)

try:
    # Charger le modele
    modele = joblib.load('modele_bus_final.pkl')
    print("[OK] Modele charge : modele_bus_final.pkl")

    # Charger le scaler
    scaler = joblib.load('scaler.pkl')
    print("[OK] Scaler charge : scaler.pkl")

    # Charger la liste des features
    with open('features.txt', 'r', encoding='utf-8') as f:
        features_list = [line.strip() for line in f.readlines()]
    print(f"[OK] Liste des features chargee : {len(features_list)} features")
    print()

except FileNotFoundError as e:
    print(f"[ERREUR] Fichier manquant : {e}")
    print("Assurez-vous d'avoir entraine le modele d'abord (python model_optimisation_bus.py)")
    sys.exit(1)

# ==============================================================================
# AFFICHER LES INFORMATIONS DU MODELE
# ==============================================================================

print("INFORMATIONS SUR LE MODELE :")
print("-" * 80)
print(f"Type de modele : {type(modele).__name__}")
print(f"Nombre de features : {len(features_list)}")
print()
print("Features utilisees par le modele :")
for i, feature in enumerate(features_list, 1):
    print(f"  {i:2d}. {feature}")
print()

# ==============================================================================
# MENU PRINCIPAL
# ==============================================================================

print("="*80)
print("MENU PRINCIPAL")
print("="*80)
print()
print("Que voulez-vous faire ?")
print("  1. Tester sur TOUS les itineraires (recommande)")
print("  2. Tester sur UN SEUL itineraire specifique")
print("  3. Afficher le code pour tester avec de nouvelles donnees")
print("  4. Quitter")
print()

try:
    choix_menu = input("Votre choix (1-4) : ").strip()
    print()
except (EOFError, KeyboardInterrupt):
    print("\nProgramme interrompu.")
    sys.exit(0)

# ==============================================================================
# OPTION 1 : TESTER SUR TOUS LES ITINERAIRES
# ==============================================================================

if choix_menu == '1':
    print("="*80)
    print("TEST SUR TOUS LES ITINERAIRES")
    print("="*80)
    print()

    try:
        # Charger les donnees
        print("Chargement des donnees...")
        df_bus = pd.read_csv('optimisation_bus.csv')
        df_trafic = pd.read_csv('trafic_abidjan.csv')
        df_demande = pd.read_csv('demande_passager.csv')
        print("[OK] Donnees chargees")
        print()

        # Preprocessing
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

        # Remplir les valeurs manquantes (correction du warning)
        for col in df_enrichi.select_dtypes(include=[np.number]).columns:
            if df_enrichi[col].isnull().sum() > 0:
                df_enrichi[col] = df_enrichi[col].fillna(df_enrichi[col].median())

        # Preparer X
        X_test = df_enrichi.drop(['nb_bus_necessaires', 'itineraire',
                                   'heures_service_debut', 'heures_service_fin'], axis=1)

        # Reordonner les colonnes selon l'ordre des features
        X_test = X_test[features_list]

        # Standardiser
        X_test_scaled = scaler.transform(X_test)

        print("[OK] Donnees preparees")
        print()

        # Predire
        print("Predictions en cours...")
        predictions = modele.predict(X_test_scaled)
        print("[OK] Predictions terminees")
        print()

        # Afficher les resultats
        resultats = pd.DataFrame({
            'Itineraire': df_enrichi['itineraire'],
            'Nb Bus Reel': df_enrichi['nb_bus_necessaires'],
            'Nb Bus Predit': np.round(predictions).astype(int),
            'Erreur': np.round(predictions).astype(int) - df_enrichi['nb_bus_necessaires']
        })

        print("RESULTATS DES PREDICTIONS :")
        print("=" * 80)
        print(resultats.to_string(index=False))
        print("=" * 80)
        print()

        # Statistiques
        mae = np.mean(np.abs(resultats['Erreur']))
        rmse = np.sqrt(np.mean(resultats['Erreur']**2))

        print("STATISTIQUES :")
        print(f"  Erreur Absolue Moyenne (MAE) : {mae:.2f} bus")
        print(f"  Erreur Quadratique Moyenne (RMSE) : {rmse:.2f} bus")
        print(f"  Predictions exactes : {(resultats['Erreur'] == 0).sum()}/{len(resultats)}")
        print(f"  Predictions a +/-1 bus : {(np.abs(resultats['Erreur']) <= 1).sum()}/{len(resultats)}")
        print()

    except FileNotFoundError as e:
        print(f"[ERREUR] Fichier non trouve : {e}")
        print()

# ==============================================================================
# OPTION 2 : TESTER UN ITINERAIRE SPECIFIQUE
# ==============================================================================

elif choix_menu == '2':
    print("="*80)
    print("TEST SUR UN ITINERAIRE SPECIFIQUE")
    print("="*80)
    print()

    try:
        df_bus = pd.read_csv('optimisation_bus.csv')

        print("Itineraires disponibles :")
        for i, itineraire in enumerate(df_bus['itineraire'], 1):
            nb_bus = df_bus[df_bus['itineraire'] == itineraire]['nb_bus_necessaires'].values[0]
            print(f"  {i:2d}. {itineraire:30s} (nb reel : {nb_bus} bus)")
        print()

        try:
            choix = int(input("Numero de l'itineraire a tester : ").strip())
            if 1 <= choix <= len(df_bus):
                idx = choix - 1
                itineraire_choisi = df_bus['itineraire'].iloc[idx]

                print()
                print(f"ITINERAIRE : {itineraire_choisi}")
                print("-" * 80)

                # Charger les donnees pour enrichissement
                print("Chargement des donnees...")
                df_trafic = pd.read_csv('trafic_abidjan.csv')
                df_demande = pd.read_csv('demande_passager.csv')

                # Preprocessing (meme que option 1)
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
                        df_enrichi[col] = df_enrichi[col].fillna(df_enrichi[col].median())

                # Extraire la ligne de l'itineraire choisi
                ligne = df_enrichi[df_enrichi['itineraire'] == itineraire_choisi].iloc[0]

                # Preparer X
                X_test = df_enrichi[df_enrichi['itineraire'] == itineraire_choisi].drop(
                    ['nb_bus_necessaires', 'itineraire', 'heures_service_debut', 'heures_service_fin'], axis=1
                )

                # Reordonner les colonnes
                X_test = X_test[features_list]

                # Standardiser
                X_test_scaled = scaler.transform(X_test)

                # Predire
                prediction = modele.predict(X_test_scaled)[0]
                prediction_arrondie = round(prediction)

                print("[OK] Prediction effectuee")
                print()

                # Afficher les caracteristiques importantes
                print("Caracteristiques principales :")
                print(f"  Temps cycle               : {ligne['temps_cycle_min']} min")
                print(f"  Distance totale           : {ligne['distance_totale_km']} km")
                print(f"  Passagers par heure       : {ligne['passagers_par_heure']}")
                print(f"  Frequence souhaitee       : {ligne['frequence_souhaitee_min']} min")
                print(f"  Nombre d'arrets           : {ligne['nb_arrets']}")
                print()

                # Afficher le resultat
                print("RESULTAT DE LA PREDICTION :")
                print("=" * 80)
                print(f"  Nombre REEL de bus       : {ligne['nb_bus_necessaires']} bus")
                print(f"  Nombre PREDIT de bus     : {prediction_arrondie} bus")
                print(f"  Erreur                   : {prediction_arrondie - ligne['nb_bus_necessaires']:+d} bus")
                print("=" * 80)
                print()

            else:
                print("[ERREUR] Numero invalide")
        except (ValueError, EOFError, KeyboardInterrupt):
            print("[ERREUR] Entree invalide")

    except FileNotFoundError as e:
        print(f"[ERREUR] Fichier non trouve : {e}")

# ==============================================================================
# OPTION 3 : CODE POUR NOUVELLES DONNEES
# ==============================================================================

elif choix_menu == '3':
    print("="*80)
    print("CODE POUR TESTER AVEC DE NOUVELLES DONNEES")
    print("="*80)
    print()
    print("Copiez et adaptez ce code pour tester avec de nouvelles donnees :")
    print()
    print("-" * 80)
    print()

    code_exemple = """import joblib
import pandas as pd
import numpy as np

# 1. Charger le modele et le scaler
modele = joblib.load('modele_bus_final.pkl')
scaler = joblib.load('scaler.pkl')

# 2. Charger la liste des features requises
with open('features.txt', 'r') as f:
    features_requises = [line.strip() for line in f.readlines()]

print(f"Le modele necessite {len(features_requises)} features")

# 3. Creer un DataFrame avec vos nouvelles donnees
# IMPORTANT : Vous devez fournir TOUTES les """ + str(len(features_list)) + """ features !
# Voici la liste complete des features requises :
"""

    # Afficher le code avec la liste des features
    print(code_exemple)

    for i, feature in enumerate(features_list, 1):
        print(f"#   {i:2d}. {feature}")

    print()
    print("# Exemple avec quelques features (vous devez fournir les 31) :")
    print("nouvelle_donnee = pd.DataFrame({")
    print("    'temps_aller_min': [45],")
    print("    'temps_retour_min': [50],")
    print("    'temps_cycle_min': [95],")
    print("    'vitesse_operationnelle_kmh': [22.5],")
    print("    'passagers_par_heure': [350],")
    print("    # ... completez avec toutes les autres features")
    print("})")
    print()
    print("# 4. Verifier et reordonner les colonnes")
    print("if len(nouvelle_donnee.columns) == len(features_requises):")
    print("    nouvelle_donnee = nouvelle_donnee[features_requises]")
    print()
    print("    # 5. Standardiser")
    print("    nouvelle_donnee_scaled = scaler.transform(nouvelle_donnee)")
    print()
    print("    # 6. Predire")
    print("    prediction = modele.predict(nouvelle_donnee_scaled)")
    print()
    print("    print(f'Nombre de bus necessaires : {round(prediction[0])} bus')")
    print("else:")
    print("    print(f'ERREUR : {len(nouvelle_donnee.columns)} features fournies')")
    print("    print(f'         {len(features_requises)} features requises')")

    print()
    print("-" * 80)
    print()

# ==============================================================================
# OPTION 4 : QUITTER
# ==============================================================================

elif choix_menu == '4':
    print("Au revoir !")
    print()
    sys.exit(0)

else:
    print("[ERREUR] Choix invalide. Veuillez relancer le script.")
    print()

print("="*80)
print("FIN DU TEST")
print("="*80)
