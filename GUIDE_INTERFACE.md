# 🚌 GUIDE D'UTILISATION - INTERFACE WEB

## 📋 Qu'est-ce que c'est ?

Une **interface web locale** (qui s'ouvre dans votre navigateur) pour tester votre modèle de prédiction de bus **sans utiliser le CMD** !

---

## 🚀 INSTALLATION (À faire une seule fois)

### Étape 1 : Installer les dépendances

Ouvrez votre CMD et tapez :

```bash
cd D:\Trafic_Routier
pip install -r requirements_interface.txt
```

Cela va installer :
- **Streamlit** : Pour l'interface web
- **Plotly** : Pour les graphiques interactifs

---

## 🎯 LANCEMENT DE L'INTERFACE

### Dans votre CMD, tapez :

```bash
cd D:\Trafic_Routier
streamlit run app_interface.py
```

**Résultat :**
- Votre navigateur s'ouvrira automatiquement
- Vous verrez une belle page web à l'adresse : `http://localhost:8501`

---

## 📱 LES 3 MODES DISPONIBLES

### **MODE 1 : 📁 Tester sur données existantes**

**Ce que ça fait :**
- Vous choisissez un itinéraire existant dans une liste déroulante
- Cliquez sur "Faire la prédiction"
- Vous voyez :
  - ✅ Nombre RÉEL de bus
  - 🔮 Nombre PRÉDIT de bus
  - 📊 Un graphique de comparaison
  - 📋 Toutes les caractéristiques de l'itinéraire

**Comment l'utiliser :**
1. Sélectionnez un itinéraire (par exemple "Abobo-Adjame")
2. Cliquez sur "🔮 Faire la prédiction"
3. Regardez les résultats !

---

### **MODE 2 : ✍️ Saisir nouvelles données manuellement** ⭐ **VOTRE DEMANDE**

**Ce que ça fait :**
- Vous remplissez **les 31 features** via des champs de saisie interactifs
- Le modèle prédit le nombre de bus nécessaires pour votre nouvel itinéraire

**Comment ça marche :**

#### 📌 **Étape 1 : Remplir les features de base (15)**
Des champs comme :
- Temps aller (min) : curseur ou saisie
- Passagers par heure : saisie numérique
- Distance totale (km) : saisie avec décimales

#### 🚦 **Étape 2 : Remplir les features de trafic (10)**
Des sliders pour :
- Taux de congestion moyen (%)
- Vitesse moyenne (km/h)
- Nombre d'accidents

#### 👥 **Étape 3 : Remplir les features de demande (6)**
Des champs pour :
- Passagers montés moyen
- Temps d'attente moyen

#### 🔮 **Étape 4 : Cliquer sur "PRÉDIRE"**
- Le modèle fait la prédiction
- Vous voyez en GROS le résultat : **"🚌 X BUS"**
- Une interprétation vous explique si c'est un itinéraire court/moyen/important

**Comment ça fonctionne derrière :**

1. **Collecte des données** :
   - Vous saisissez les 31 features dans l'interface
   - Python crée un DataFrame avec vos valeurs

2. **Réorganisation** :
   - Les features sont mises dans le bon ordre (celui du fichier `features.txt`)

3. **Standardisation** :
   - Le Scaler transforme vos valeurs (moyenne=0, écart-type=1)
   - C'est nécessaire car le modèle a été entraîné sur des données standardisées

4. **Prédiction** :
   - Le modèle Random Forest analyse les 31 features
   - Il compare avec les patterns qu'il a appris
   - Il prédit le nombre de bus optimal

5. **Affichage** :
   - Le résultat est arrondi (on ne peut pas avoir 7.3 bus !)
   - Vous voyez le résultat + une interprétation

---

### **MODE 3 : 📊 Voir les performances globales**

**Ce que ça fait :**
- Affiche les performances du modèle sur TOUS les 30 itinéraires
- Graphiques interactifs
- Tableau détaillé

**Ce que vous voyez :**
- Métriques : MAE, RMSE, Précision
- Graphique : Réel vs Prédit (points bleus)
- Tableau : Tous les itinéraires avec erreurs

---

## 🎨 EXEMPLE CONCRET - MODE 2 (Saisie manuelle)

### Vous voulez tester un NOUVEL itinéraire : "Abobo-Cocody-Express"

**Étape par étape :**

1. **Lancez l'interface** : `streamlit run app_interface.py`

2. **Choisissez "Mode 2"** (✍️ Saisir nouvelles données)

3. **Remplissez les features** :

   **Features de base :**
   - Temps aller : 58 min
   - Temps retour : 65 min
   - Temps cycle : 123 min
   - Vitesse opérationnelle : 19.5 km/h
   - Passagers par heure : 335
   - Passagers par arrêt : 30
   - Charge max : 85%
   - Capacité bus : 70
   - Fréquence souhaitée : 10 min
   - Bus disponibles : 0
   - Temps chargement : 4 min
   - Pause chauffeur : 60 min
   - Consommation : 28 L/100km
   - Distance totale : 21.8 km
   - Nombre d'arrêts : 21

   **Features de trafic :**
   - Taux congestion moyen : 75%
   - Taux congestion max : 90%
   - Écart-type congestion : 12.0
   - Vitesse moyenne : 18 km/h
   - Vitesse min : 14 km/h
   - Temps parcours moyen : 60 min
   - Temps parcours max : 80 min
   - Accidents : 0
   - Travaux : 0
   - Pluie moyenne : 0 mm

   **Features de demande :**
   - Passagers montés moyen : 180
   - Passagers montés max : 250
   - Écart-type passagers : 50
   - Temps attente moyen : 9 min
   - Temps attente max : 18 min
   - Fréquentation journalière : 2100

4. **Cliquez sur "🔮 PRÉDIRE LE NOMBRE DE BUS"**

5. **Résultat affiché** :
   ```
   🚌 11 BUS

   Nombre optimal de bus pour cet itinéraire

   Interprétation :
   🚨 Itinéraire majeur avec très forte demande. 10 bus ou plus nécessaires !
   ```

---

## ❓ QUESTIONS FRÉQUENTES

### **Q1 : Où sont stockées mes données saisies ?**
**R :** Nulle part ! Les données ne sont pas sauvegardées. Elles sont juste utilisées pour la prédiction en temps réel.

### **Q2 : Comment savoir quelles valeurs mettre pour les features ?**
**R :**
- Regardez les valeurs du fichier `optimisation_bus.csv` pour avoir des exemples
- Les champs ont des valeurs par défaut raisonnables
- Utilisez les sliders pour voir les plages acceptées

### **Q3 : Pourquoi 31 features exactement ?**
**R :**
- 15 features de base (de votre fichier original)
- 10 features agrégées du trafic
- 6 features agrégées de la demande de passagers
- Le modèle a été entraîné avec ces 31 features, il en a besoin de toutes !

### **Q4 : L'interface ne se lance pas ?**
**R :**
```bash
# Vérifiez que Streamlit est installé
pip install streamlit

# Vérifiez que vous êtes dans le bon dossier
cd D:\Trafic_Routier

# Relancez
streamlit run app_interface.py
```

### **Q5 : Comment fermer l'interface ?**
**R :** Dans le CMD, appuyez sur `Ctrl+C`

---

## 🎓 COMPRENDRE LE PROCESSUS TECHNIQUE

### **Que se passe-t-il quand vous cliquez sur "Prédire" ?**

```
VOUS SAISISSEZ LES DONNÉES
        ↓
[DataFrame créé avec 31 colonnes]
        ↓
[Réorganisation selon features.txt]
        ↓
[Standardisation par le Scaler]
   (mean=0, std=1)
        ↓
[Modèle Random Forest reçoit les données]
        ↓
[100 arbres de décision analysent]
        ↓
[Chaque arbre vote pour un nombre]
        ↓
[Moyenne des votes = Prédiction]
        ↓
[Arrondi au nombre entier]
        ↓
RÉSULTAT AFFICHÉ : "🚌 X BUS"
```

### **Pourquoi la standardisation ?**

Exemple sans standardisation :
- `distance_totale_km` : valeurs entre 5 et 30
- `passagers_par_heure` : valeurs entre 100 et 600
- Le modèle penserait que `passagers_par_heure` est plus important juste parce que les chiffres sont plus grands !

Avec standardisation :
- Toutes les features ont la même échelle
- Le modèle peut juger de leur vraie importance

---

## 🎉 RÉSUMÉ RAPIDE

1. **Installation** : `pip install -r requirements_interface.txt`
2. **Lancement** : `streamlit run app_interface.py`
3. **Utilisation** : Choisissez un mode et suivez les instructions
4. **Mode 2 favori** : Saisissez vos 31 features, cliquez sur Prédire !

---

## 📞 BESOIN D'AIDE ?

Si quelque chose ne fonctionne pas, vérifiez que :
- ✅ Vous avez bien entraîné le modèle (`python model_optimisation_bus.py`)
- ✅ Les fichiers `modele_bus_final.pkl`, `scaler.pkl` et `features.txt` existent
- ✅ Vous êtes dans le dossier `D:\Trafic_Routier`
- ✅ Streamlit est installé

---

**Bon test ! 🚀**
