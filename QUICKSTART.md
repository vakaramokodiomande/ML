# Solution Rapide - Claude CLI Windows 10

## Problème : "claude n'est pas reconnu"

Voici les 3 solutions les plus rapides, par ordre de simplicité.

---

## ✅ Solution 1 : Réinstallation Simple (2 minutes)

**Ouvrez PowerShell en tant qu'administrateur** (clic droit > "Exécuter en tant qu'administrateur") :

```powershell
npm install -g @anthropic-ai/claude-code
```

Ensuite :
1. Fermez PowerShell
2. Ouvrez un NOUVEAU PowerShell
3. Testez : `claude --version`

**C'est tout !** Si cela fonctionne, vous avez terminé.

---

## ✅ Solution 2 : Ajouter au PATH (5 minutes)

Si la solution 1 n'a pas fonctionné :

### Méthode Automatique
```powershell
# En tant qu'administrateur
.\repair-claude-path.ps1
```

### Méthode Manuelle
1. Appuyez sur `Windows + R`
2. Tapez `sysdm.cpl` et Entrée
3. Onglet "Avancé" → "Variables d'environnement"
4. Dans "Variables utilisateur", sélectionnez "Path" → "Modifier"
5. Cliquez "Nouveau" et ajoutez :
   ```
   %APPDATA%\npm
   ```
6. Cliquez OK partout
7. Fermez et rouvrez PowerShell
8. Testez : `claude --version`

---

## ✅ Solution 3 : Installation Node.js + Claude (10 minutes)

Si Node.js n'est pas installé :

### Étape 1 : Installer Node.js
1. Allez sur https://nodejs.org/
2. Téléchargez la version LTS (recommandée)
3. Installez avec les options par défaut
4. Redémarrez votre ordinateur

### Étape 2 : Installer Claude CLI
Ouvrez PowerShell en tant qu'administrateur :
```powershell
npm install -g @anthropic-ai/claude-code
```

### Étape 3 : Vérifier
Fermez et rouvrez PowerShell :
```powershell
node --version
npm --version
claude --version
```

Tous les trois devraient afficher un numéro de version.

---

## 🔍 Diagnostic

Si rien ne fonctionne, lancez le diagnostic :

```powershell
.\diagnostic-claude.ps1
```

Il vous dira exactement quel est le problème.

---

## 📌 Points Importants

1. **Toujours fermer et rouvrir** PowerShell après une installation
2. **Droits administrateur** requis pour installer des packages globaux npm
3. **Redémarrer Windows** si le PATH ne se met pas à jour
4. **Antivirus** : peut bloquer l'installation - désactivez temporairement

---

## ❌ Toujours pas résolu ?

1. Vérifiez que vous êtes bien administrateur
2. Désactivez temporairement l'antivirus
3. Redémarrez Windows
4. Consultez le guide complet : `TROUBLESHOOTING_CLAUDE_CLI_WINDOWS.md`

---

## 💬 Version Rapide (TL;DR)

```powershell
# En tant qu'administrateur
npm install -g @anthropic-ai/claude-code

# Fermez et rouvrez PowerShell
claude --version
```

Si cela ne fonctionne pas, ajoutez `%APPDATA%\npm` à votre PATH système.
