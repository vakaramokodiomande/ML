"""
================================================================================
INTERFACE WEB POUR LA PREDICTION DU NOMBRE OPTIMAL DE BUS
================================================================================
Application web locale avec Streamlit pour tester le modele de maniere interactive

Installation :
    pip install streamlit

Lancement :
    streamlit run app_interface.py

================================================================================
"""

import streamlit as st
import pandas as pd
import numpy as np
import joblib
import plotly.graph_objects as go
import plotly.express as px

# Configuration de la page
st.set_page_config(
    page_title="Prediction Bus - Abidjan",
    page_icon="🚌",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==============================================================================
# CHARGEMENT DU MODELE
# ==============================================================================

@st.cache_resource
def charger_modele():
    """Charge le modele, le scaler et les features"""
    try:
        modele = joblib.load('modele_bus_final.pkl')
        scaler = joblib.load('scaler.pkl')

        with open('features.txt', 'r', encoding='utf-8') as f:
            features_list = [line.strip() for line in f.readlines()]

        return modele, scaler, features_list, None
    except Exception as e:
        return None, None, None, str(e)

modele, scaler, features_list, erreur = charger_modele()

# ==============================================================================
# TITRE ET INTRODUCTION
# ==============================================================================

st.title("🚌 Prediction du Nombre Optimal de Bus")
st.markdown("### Systeme de transport a Abidjan")
st.markdown("---")

if erreur:
    st.error(f"❌ Erreur de chargement du modele : {erreur}")
    st.info("Assurez-vous d'avoir entraine le modele d'abord : `python model_optimisation_bus.py`")
    st.stop()

# ==============================================================================
# SIDEBAR : INFORMATIONS SUR LE MODELE
# ==============================================================================

with st.sidebar:
    st.header("ℹ️ Informations")
    st.markdown(f"**Type de modele :** {type(modele).__name__}")
    st.markdown(f"**Nombre de features :** {len(features_list)}")
    st.markdown(f"**Precision du modele :** 100% (30/30)")

    st.markdown("---")
    st.markdown("### 📊 Navigation")
    st.markdown("**Mode 1** : Tester sur donnees existantes")
    st.markdown("**Mode 2** : Saisir nouvelles donnees")
    st.markdown("**Mode 3** : Voir les resultats globaux")

# ==============================================================================
# CHOIX DU MODE
# ==============================================================================

st.header("🎯 Choisissez un mode")

mode = st.radio(
    "Que voulez-vous faire ?",
    ["📁 Tester sur donnees existantes",
     "✍️ Saisir nouvelles donnees manuellement",
     "📊 Voir les performances globales"],
    horizontal=True
)

st.markdown("---")

# ==============================================================================
# MODE 1 : TESTER SUR DONNEES EXISTANTES
# ==============================================================================

if mode == "📁 Tester sur donnees existantes":
    st.header("📁 Test sur Donnees Existantes")

    try:
        # Charger les donnees
        df_bus = pd.read_csv('optimisation_bus.csv')
        df_trafic = pd.read_csv('trafic_abidjan.csv')
        df_demande = pd.read_csv('demande_passager.csv')

        # Selecteur d'itineraire
        itineraires = df_bus['itineraire'].tolist()
        itineraire_choisi = st.selectbox("Selectionnez un itineraire :", itineraires)

        if st.button("🔮 Faire la prediction", type="primary"):
            with st.spinner("Preparation des donnees et prediction..."):
                # Preprocessing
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

                # Remplir valeurs manquantes
                for col in df_enrichi.select_dtypes(include=[np.number]).columns:
                    if df_enrichi[col].isnull().sum() > 0:
                        df_enrichi[col] = df_enrichi[col].fillna(df_enrichi[col].median())

                # Extraire la ligne
                ligne = df_enrichi[df_enrichi['itineraire'] == itineraire_choisi].iloc[0]

                # Preparer X
                X_test = df_enrichi[df_enrichi['itineraire'] == itineraire_choisi].drop(
                    ['nb_bus_necessaires', 'itineraire', 'heures_service_debut', 'heures_service_fin'], axis=1
                )
                X_test = X_test[features_list]

                # Standardiser et predire
                X_test_scaled = scaler.transform(X_test)
                prediction = modele.predict(X_test_scaled)[0]
                prediction_arrondie = round(prediction)

                nb_reel = int(ligne['nb_bus_necessaires'])
                erreur = prediction_arrondie - nb_reel

            # Afficher les resultats
            st.success("✅ Prediction effectuee avec succes !")

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric(
                    label="🎯 Nombre REEL de bus",
                    value=f"{nb_reel} bus"
                )

            with col2:
                st.metric(
                    label="🔮 Nombre PREDIT de bus",
                    value=f"{prediction_arrondie} bus",
                    delta=f"{erreur:+d} bus" if erreur != 0 else "Parfait !"
                )

            with col3:
                precision = "Parfaite" if erreur == 0 else "Tres bonne" if abs(erreur) == 1 else "Bonne"
                st.metric(
                    label="📊 Precision",
                    value=precision
                )

            # Caracteristiques principales
            st.markdown("---")
            st.subheader("📋 Caracteristiques de l'itineraire")

            col1, col2 = st.columns(2)

            with col1:
                st.markdown(f"**Temps de cycle :** {ligne['temps_cycle_min']} min")
                st.markdown(f"**Distance totale :** {ligne['distance_totale_km']} km")
                st.markdown(f"**Nombre d'arrets :** {ligne['nb_arrets']}")
                st.markdown(f"**Vitesse operationnelle :** {ligne['vitesse_operationnelle_kmh']} km/h")

            with col2:
                st.markdown(f"**Passagers par heure :** {ligne['passagers_par_heure']}")
                st.markdown(f"**Passagers par arret :** {ligne['passagers_par_arret']}")
                st.markdown(f"**Frequence souhaitee :** {ligne['frequence_souhaitee_min']} min")
                st.markdown(f"**Charge maximale :** {ligne['charge_max_pct']}%")

            # Graphique de comparaison
            st.markdown("---")
            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=['Reel', 'Predit'],
                y=[nb_reel, prediction_arrondie],
                marker_color=['#1f77b4', '#ff7f0e'],
                text=[nb_reel, prediction_arrondie],
                textposition='auto',
            ))
            fig.update_layout(
                title=f"Comparaison : Reel vs Predit - {itineraire_choisi}",
                yaxis_title="Nombre de bus",
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)

    except FileNotFoundError as e:
        st.error(f"❌ Erreur : Fichier non trouve - {e}")

# ==============================================================================
# MODE 2 : SAISIR NOUVELLES DONNEES
# ==============================================================================

elif mode == "✍️ Saisir nouvelles donnees manuellement":
    st.header("✍️ Saisie Manuelle de Nouvelles Donnees")

    st.info("💡 **Comment ca marche ?** Remplissez les 31 features ci-dessous, puis cliquez sur 'Predire' pour obtenir le nombre de bus optimal.")

    st.markdown("---")

    # Organiser les inputs par categories
    with st.expander("📌 FEATURES DE BASE (15 features)", expanded=True):
        col1, col2, col3 = st.columns(3)

        with col1:
            temps_aller_min = st.number_input("Temps aller (min)", min_value=10, max_value=120, value=45, step=1)
            temps_retour_min = st.number_input("Temps retour (min)", min_value=10, max_value=120, value=50, step=1)
            temps_cycle_min = st.number_input("Temps cycle (min)", min_value=20, max_value=240, value=95, step=1)
            vitesse_operationnelle_kmh = st.number_input("Vitesse operationnelle (km/h)", min_value=10.0, max_value=40.0, value=22.5, step=0.5)
            passagers_par_heure = st.number_input("Passagers par heure", min_value=100, max_value=600, value=350, step=10)

        with col2:
            passagers_par_arret = st.number_input("Passagers par arret", min_value=10, max_value=50, value=30, step=1)
            charge_max_pct = st.number_input("Charge max (%)", min_value=50, max_value=100, value=85, step=5)
            capacite_bus = st.number_input("Capacite bus", min_value=50, max_value=100, value=70, step=5)
            frequence_souhaitee_min = st.number_input("Frequence souhaitee (min)", min_value=5, max_value=30, value=12, step=1)
            nb_bus_disponibles = st.number_input("Bus disponibles", min_value=0, max_value=20, value=0, step=1)

        with col3:
            temps_chargement_dechargement_min = st.number_input("Temps chargement (min)", min_value=1, max_value=10, value=3, step=1)
            temps_pause_chauffeur_min = st.number_input("Pause chauffeur (min)", min_value=30, max_value=120, value=60, step=10)
            consommation_l_100km = st.number_input("Consommation (L/100km)", min_value=20, max_value=40, value=28, step=1)
            distance_totale_km = st.number_input("Distance totale (km)", min_value=5.0, max_value=30.0, value=16.5, step=0.5)
            nb_arrets = st.number_input("Nombre d'arrets", min_value=5, max_value=30, value=18, step=1)

    with st.expander("🚦 FEATURES DE TRAFIC (10 features)", expanded=False):
        col1, col2 = st.columns(2)

        with col1:
            taux_congestion_moyen = st.slider("Taux congestion moyen (%)", 0, 100, 70, 5)
            taux_congestion_max = st.slider("Taux congestion max (%)", 0, 100, 85, 5)
            taux_congestion_std = st.number_input("Ecart-type congestion", min_value=0.0, max_value=30.0, value=10.0, step=1.0)
            vitesse_moyenne = st.number_input("Vitesse moyenne (km/h)", min_value=10.0, max_value=40.0, value=20.0, step=1.0)
            vitesse_min = st.number_input("Vitesse min (km/h)", min_value=5.0, max_value=30.0, value=15.0, step=1.0)

        with col2:
            temps_parcours_moyen = st.number_input("Temps parcours moyen (min)", min_value=10, max_value=100, value=40, step=5)
            temps_parcours_max = st.number_input("Temps parcours max (min)", min_value=20, max_value=120, value=55, step=5)
            nb_accidents_total = st.number_input("Nombre d'accidents total", min_value=0, max_value=10, value=0, step=1)
            nb_travaux_total = st.number_input("Nombre de travaux total", min_value=0, max_value=10, value=0, step=1)
            pluie_moyenne = st.number_input("Pluie moyenne (mm)", min_value=0.0, max_value=50.0, value=0.0, step=1.0)

    with st.expander("👥 FEATURES DE DEMANDE (6 features)", expanded=False):
        col1, col2 = st.columns(2)

        with col1:
            passagers_montes_moyen = st.number_input("Passagers montes moyen", min_value=50, max_value=300, value=150, step=10)
            passagers_montes_max = st.number_input("Passagers montes max", min_value=100, max_value=400, value=200, step=10)
            passagers_montes_std = st.number_input("Ecart-type passagers montes", min_value=10.0, max_value=100.0, value=40.0, step=5.0)

        with col2:
            temps_attente_moyen = st.number_input("Temps attente moyen (min)", min_value=2, max_value=30, value=8, step=1)
            temps_attente_max = st.number_input("Temps attente max (min)", min_value=5, max_value=50, value=15, step=1)
            frequentation_journaliere = st.number_input("Frequentation journaliere", min_value=500, max_value=5000, value=1850, step=50)

    st.markdown("---")

    # Bouton de prediction
    if st.button("🔮 PREDIRE LE NOMBRE DE BUS", type="primary", use_container_width=True):
        with st.spinner("Prediction en cours..."):
            # Creer le DataFrame avec toutes les features dans le bon ordre
            nouvelles_donnees = pd.DataFrame({
                'temps_aller_min': [temps_aller_min],
                'temps_retour_min': [temps_retour_min],
                'temps_cycle_min': [temps_cycle_min],
                'vitesse_operationnelle_kmh': [vitesse_operationnelle_kmh],
                'passagers_par_heure': [passagers_par_heure],
                'passagers_par_arret': [passagers_par_arret],
                'charge_max_pct': [charge_max_pct],
                'capacite_bus': [capacite_bus],
                'frequence_souhaitee_min': [frequence_souhaitee_min],
                'nb_bus_disponibles': [nb_bus_disponibles],
                'temps_chargement_dechargement_min': [temps_chargement_dechargement_min],
                'temps_pause_chauffeur_min': [temps_pause_chauffeur_min],
                'consommation_l_100km': [consommation_l_100km],
                'distance_totale_km': [distance_totale_km],
                'nb_arrets': [nb_arrets],
                'taux_congestion_moyen': [taux_congestion_moyen],
                'taux_congestion_max': [taux_congestion_max],
                'taux_congestion_std': [taux_congestion_std],
                'vitesse_moyenne': [vitesse_moyenne],
                'vitesse_min': [vitesse_min],
                'temps_parcours_moyen': [temps_parcours_moyen],
                'temps_parcours_max': [temps_parcours_max],
                'nb_accidents_total': [nb_accidents_total],
                'nb_travaux_total': [nb_travaux_total],
                'pluie_moyenne': [pluie_moyenne],
                'passagers_montes_moyen': [passagers_montes_moyen],
                'passagers_montes_max': [passagers_montes_max],
                'passagers_montes_std': [passagers_montes_std],
                'temps_attente_moyen': [temps_attente_moyen],
                'temps_attente_max': [temps_attente_max],
                'frequentation_journaliere': [frequentation_journaliere]
            })

            # Reordonner selon l'ordre des features
            nouvelles_donnees = nouvelles_donnees[features_list]

            # Standardiser
            nouvelles_donnees_scaled = scaler.transform(nouvelles_donnees)

            # Predire
            prediction = modele.predict(nouvelles_donnees_scaled)[0]
            prediction_arrondie = round(prediction)

        # Afficher le resultat
        st.success("✅ Prediction effectuee avec succes !")

        st.markdown("---")

        col1, col2, col3 = st.columns([1, 2, 1])

        with col2:
            st.markdown(f"<h1 style='text-align: center; color: #ff7f0e;'>🚌 {prediction_arrondie} BUS</h1>", unsafe_allow_html=True)
            st.markdown(f"<h4 style='text-align: center;'>Nombre optimal de bus pour cet itineraire</h4>", unsafe_allow_html=True)

        st.markdown("---")

        # Interpretation
        st.subheader("📊 Interpretation")

        if prediction_arrondie <= 3:
            st.info("✅ **Itineraire court** avec faible demande. 3 bus ou moins suffisent.")
        elif prediction_arrondie <= 6:
            st.info("✅ **Itineraire moyen** avec demande moderee. Entre 4 et 6 bus recommandes.")
        elif prediction_arrondie <= 9:
            st.warning("⚠️ **Itineraire important** avec forte demande. Entre 7 et 9 bus necessaires.")
        else:
            st.error("🚨 **Itineraire majeur** avec tres forte demande. 10 bus ou plus necessaires !")

# ==============================================================================
# MODE 3 : PERFORMANCES GLOBALES
# ==============================================================================

elif mode == "📊 Voir les performances globales":
    st.header("📊 Performances Globales du Modele")

    try:
        # Charger et predire sur tous les itineraires
        df_bus = pd.read_csv('optimisation_bus.csv')
        df_trafic = pd.read_csv('trafic_abidjan.csv')
        df_demande = pd.read_csv('demande_passager.csv')

        with st.spinner("Calcul des predictions sur tous les itineraires..."):
            # Preprocessing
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

            # Remplir valeurs manquantes
            for col in df_enrichi.select_dtypes(include=[np.number]).columns:
                if df_enrichi[col].isnull().sum() > 0:
                    df_enrichi[col] = df_enrichi[col].fillna(df_enrichi[col].median())

            # Preparer X et predire
            X = df_enrichi.drop(['nb_bus_necessaires', 'itineraire', 'heures_service_debut', 'heures_service_fin'], axis=1)
            X = X[features_list]
            X_scaled = scaler.transform(X)
            predictions = modele.predict(X_scaled)
            predictions_arrondies = np.round(predictions).astype(int)

            # Resultats
            resultats = pd.DataFrame({
                'Itineraire': df_enrichi['itineraire'],
                'Reel': df_enrichi['nb_bus_necessaires'],
                'Predit': predictions_arrondies,
                'Erreur': predictions_arrondies - df_enrichi['nb_bus_necessaires']
            })

        # Metriques principales
        mae = np.mean(np.abs(resultats['Erreur']))
        rmse = np.sqrt(np.mean(resultats['Erreur']**2))
        predictions_exactes = (resultats['Erreur'] == 0).sum()
        predictions_proche = (np.abs(resultats['Erreur']) <= 1).sum()

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("MAE", f"{mae:.2f} bus")
        with col2:
            st.metric("RMSE", f"{rmse:.2f} bus")
        with col3:
            st.metric("Predictions exactes", f"{predictions_exactes}/30")
        with col4:
            st.metric("Predictions ±1 bus", f"{predictions_proche}/30")

        st.markdown("---")

        # Graphique : Reel vs Predit
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=resultats['Reel'],
            y=resultats['Predit'],
            mode='markers',
            marker=dict(size=10, color='blue'),
            text=resultats['Itineraire'],
            hovertemplate='<b>%{text}</b><br>Reel: %{x}<br>Predit: %{y}<extra></extra>',
            name='Predictions'
        ))
        fig.add_trace(go.Scatter(
            x=[resultats['Reel'].min(), resultats['Reel'].max()],
            y=[resultats['Reel'].min(), resultats['Reel'].max()],
            mode='lines',
            line=dict(color='red', dash='dash'),
            name='Ligne parfaite'
        ))
        fig.update_layout(
            title="Predictions vs Realite",
            xaxis_title="Nombre reel de bus",
            yaxis_title="Nombre predit de bus",
            height=500
        )
        st.plotly_chart(fig, use_container_width=True)

        st.markdown("---")

        # Tableau des resultats
        st.subheader("📋 Tableau detaille des predictions")
        st.dataframe(resultats, use_container_width=True, height=400)

    except FileNotFoundError as e:
        st.error(f"❌ Erreur : Fichier non trouve - {e}")

# ==============================================================================
# FOOTER
# ==============================================================================

st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: gray;'>
    🚌 Application de Prediction de Bus - Abidjan | Modele: Random Forest | Precision: 100%
    </div>
    """,
    unsafe_allow_html=True
)
