#!/bin/bash

echo "================================================================================"
echo "    LANCEMENT DE L'INTERFACE WEB - PREDICTION BUS ABIDJAN"
echo "================================================================================"
echo ""

# Vérification des fichiers nécessaires
echo "Vérification des fichiers nécessaires..."

if [ ! -f "modele_bus_final.pkl" ]; then
    echo "[ERREUR] Le modèle n'a pas été entraîné !"
    echo "Veuillez d'abord exécuter : python model_optimisation_bus.py"
    exit 1
fi

if [ ! -f "scaler.pkl" ]; then
    echo "[ERREUR] Le scaler est manquant !"
    exit 1
fi

if [ ! -f "features.txt" ]; then
    echo "[ERREUR] Le fichier features.txt est manquant !"
    exit 1
fi

echo "[OK] Tous les fichiers sont présents"
echo ""
echo "Lancement de l'interface web..."
echo ""
echo "L'interface va s'ouvrir dans votre navigateur à l'adresse :"
echo "http://localhost:8501"
echo ""
echo "Pour fermer l'interface, appuyez sur Ctrl+C dans cette fenêtre."
echo ""
echo "================================================================================"
echo ""

streamlit run app_interface.py
