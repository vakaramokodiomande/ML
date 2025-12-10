@echo off
echo ================================================================================
echo     LANCEMENT DE L'INTERFACE WEB - PREDICTION BUS ABIDJAN
echo ================================================================================
echo.

cd /d D:\Trafic_Routier

echo Verification des fichiers necessaires...
if not exist "modele_bus_final.pkl" (
    echo [ERREUR] Le modele n'a pas ete entraine !
    echo Veuillez d'abord executer : python model_optimisation_bus.py
    pause
    exit /b 1
)

if not exist "scaler.pkl" (
    echo [ERREUR] Le scaler est manquant !
    pause
    exit /b 1
)

if not exist "features.txt" (
    echo [ERREUR] Le fichier features.txt est manquant !
    pause
    exit /b 1
)

echo [OK] Tous les fichiers sont presents
echo.
echo Lancement de l'interface web...
echo.
echo L'interface va s'ouvrir dans votre navigateur a l'adresse :
echo http://localhost:8501
echo.
echo Pour fermer l'interface, appuyez sur Ctrl+C dans cette fenetre.
echo.
echo ================================================================================
echo.

streamlit run app_interface.py

pause
