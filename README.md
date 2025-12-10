"# Guide de Réparation - Claude CLI sur Windows 10

## Problème : "claude n'est pas reconnu..."

Ce dépôt contient des outils pour diagnostiquer et réparer les problèmes de Claude CLI sur Windows 10.

---

## 🚀 Solution Rapide (Recommandée)

### 1. Diagnostic
Ouvrez PowerShell et exécutez :

```powershell
# Téléchargez ce dépôt
git clone https://github.com/votre-repo/ML.git
cd ML

# Exécutez le diagnostic
.\diagnostic-claude.ps1
```

### 2. Réparation
Si le diagnostic détecte des problèmes :

```powershell
# Exécutez en tant qu'administrateur (clic droit > "Exécuter en tant qu'administrateur")
.\repair-claude-path.ps1
```

### 3. Vérification
Fermez et rouvrez PowerShell, puis :

```powershell
claude --version
```

---

## 📁 Fichiers Disponibles

- **diagnostic-claude.ps1** : Script de diagnostic automatique
- **repair-claude-path.ps1** : Script de réparation automatique
- **TROUBLESHOOTING_CLAUDE_CLI_WINDOWS.md** : Guide de dépannage complet

---

## 🔧 Solutions Manuelles

### Solution 1 : Réinstallation rapide

```powershell
# Ouvrez PowerShell en tant qu'administrateur
npm install -g @anthropic-ai/claude-code

# Fermez et rouvrez le terminal
claude --version
```

### Solution 2 : Ajouter au PATH manuellement

1. Appuyez sur `Windows + R`
2. Tapez `sysdm.cpl` et appuyez sur Entrée
3. Allez dans l'onglet **Avancé**
4. Cliquez sur **Variables d'environnement**
5. Dans **Variables utilisateur**, trouvez **Path**
6. Cliquez sur **Modifier** puis **Nouveau**
7. Ajoutez : `%APPDATA%\npm`
8. Cliquez sur **OK** partout
9. Fermez et rouvrez votre terminal

---

## ⚠️ Prérequis

Claude CLI nécessite Node.js. Si vous n'avez pas Node.js :

1. Téléchargez depuis : https://nodejs.org/
2. Installez la version LTS (recommandée)
3. Redémarrez votre ordinateur
4. Suivez les étapes ci-dessus

---

## 📖 Documentation Complète

Pour plus de détails, consultez :
- [TROUBLESHOOTING_CLAUDE_CLI_WINDOWS.md](TROUBLESHOOTING_CLAUDE_CLI_WINDOWS.md)

---

## 💡 Conseils

- Toujours fermer et rouvrir le terminal après une modification du PATH
- Exécutez les scripts de réparation en tant qu'administrateur
- Si le problème persiste, redémarrez Windows

---

## 🆘 Support

Si les scripts ne résolvent pas votre problème :

1. Vérifiez votre antivirus (il peut bloquer l'installation)
2. Désactivez temporairement le pare-feu Windows
3. Essayez avec les droits administrateur
4. Consultez les logs npm : `%APPDATA%\npm-cache\_logs`" 
