# Guide de Dépannage - Claude CLI sur Windows 10

## Problème : "claude n'est pas reconnu en tant que commande interne..."

### Causes possibles
1. Claude CLI n'est pas installé
2. Claude CLI n'est pas dans le PATH système
3. Installation corrompue après une mise à jour Windows

---

## Solution 1 : Vérifier l'installation de Claude CLI

### Étape 1 : Vérifier si Claude CLI est installé

Ouvrez PowerShell et exécutez :

```powershell
# Vérifier si claude est installé via npm
npm list -g claude-code

# Ou chercher l'exécutable
where.exe claude
```

---

## Solution 2 : Réinstaller Claude CLI

### Via NPM (méthode recommandée)

```powershell
# Désinstaller l'ancienne version
npm uninstall -g @anthropic-ai/claude-code

# Réinstaller la dernière version
npm install -g @anthropic-ai/claude-code

# Vérifier l'installation
claude --version
```

### Via Standalone Installer

1. Téléchargez le dernier installateur depuis : https://github.com/anthropics/claude-code
2. Exécutez l'installateur en tant qu'administrateur
3. Redémarrez votre terminal

---

## Solution 3 : Ajouter Claude CLI au PATH manuellement

### Trouver le chemin d'installation

```powershell
# Si installé via npm, le chemin est généralement :
C:\Users\VotreNom\AppData\Roaming\npm

# Ou pour une installation globale :
C:\Program Files\nodejs
```

### Ajouter au PATH (Windows 10)

1. Clic droit sur **Ce PC** → **Propriétés**
2. Cliquez sur **Paramètres système avancés**
3. Cliquez sur **Variables d'environnement**
4. Dans **Variables système**, trouvez **Path** et cliquez sur **Modifier**
5. Cliquez sur **Nouveau** et ajoutez le chemin trouvé ci-dessus
6. Cliquez sur **OK** pour tout fermer
7. **IMPORTANT** : Fermez et rouvrez votre terminal/PowerShell

### Vérifier le PATH

```powershell
# Afficher le PATH actuel
$env:Path -split ';'

# Chercher les entrées npm
$env:Path -split ';' | Select-String "npm"
```

---

## Solution 4 : Script de diagnostic automatique

Exécutez ce script PowerShell pour diagnostiquer le problème :

```powershell
# Enregistrez ce script dans diagnostic-claude.ps1 et exécutez-le

Write-Host "=== Diagnostic Claude CLI ===" -ForegroundColor Cyan

# 1. Vérifier Node.js et npm
Write-Host "`n1. Vérification de Node.js et npm..." -ForegroundColor Yellow
try {
    $nodeVersion = node --version
    $npmVersion = npm --version
    Write-Host "   Node.js: $nodeVersion" -ForegroundColor Green
    Write-Host "   npm: $npmVersion" -ForegroundColor Green
} catch {
    Write-Host "   ERREUR: Node.js ou npm n'est pas installé!" -ForegroundColor Red
    Write-Host "   Téléchargez Node.js depuis: https://nodejs.org/" -ForegroundColor Yellow
}

# 2. Chercher Claude CLI
Write-Host "`n2. Recherche de Claude CLI..." -ForegroundColor Yellow
$claudeCommand = Get-Command claude -ErrorAction SilentlyContinue
if ($claudeCommand) {
    Write-Host "   Claude CLI trouvé: $($claudeCommand.Source)" -ForegroundColor Green
} else {
    Write-Host "   Claude CLI non trouvé dans le PATH" -ForegroundColor Red
}

# 3. Vérifier l'installation npm
Write-Host "`n3. Vérification des packages npm globaux..." -ForegroundColor Yellow
$npmList = npm list -g --depth=0 2>&1 | Select-String "claude"
if ($npmList) {
    Write-Host "   $npmList" -ForegroundColor Green
} else {
    Write-Host "   Claude CLI n'est pas installé via npm" -ForegroundColor Red
}

# 4. Afficher le PATH npm
Write-Host "`n4. Chemins npm dans PATH..." -ForegroundColor Yellow
$npmPaths = $env:Path -split ';' | Where-Object { $_ -like "*npm*" -or $_ -like "*nodejs*" }
if ($npmPaths) {
    foreach ($path in $npmPaths) {
        Write-Host "   $path" -ForegroundColor Green
    }
} else {
    Write-Host "   Aucun chemin npm trouvé dans PATH" -ForegroundColor Red
}

# 5. Recommandations
Write-Host "`n=== Recommandations ===" -ForegroundColor Cyan
if (-not $claudeCommand) {
    Write-Host "Exécutez: npm install -g @anthropic-ai/claude-code" -ForegroundColor Yellow
}
```

---

## Solution 5 : Utiliser un alias temporaire

En attendant de résoudre le problème PATH, vous pouvez créer un alias :

```powershell
# Dans votre profil PowerShell
notepad $PROFILE

# Ajoutez cette ligne (ajustez le chemin selon votre installation) :
Set-Alias -Name claude -Value "C:\Users\VotreNom\AppData\Roaming\npm\claude.cmd"

# Rechargez le profil
. $PROFILE
```

---

## Vérification finale

Après avoir appliqué une solution :

```powershell
# Fermez et rouvrez PowerShell, puis testez :
claude --version
claude --help
```

---

## Besoin d'aide supplémentaire ?

Si le problème persiste :

1. Vérifiez que vous avez les droits administrateur
2. Vérifiez votre antivirus (il peut bloquer l'exécution)
3. Essayez de redémarrer Windows
4. Consultez les logs : `%APPDATA%\npm\node_modules\@anthropic-ai\claude-code\logs`

---

## Ressources utiles

- Documentation officielle Claude Code : https://github.com/anthropics/claude-code
- Documentation npm : https://docs.npmjs.com/
- Gestion du PATH Windows : https://learn.microsoft.com/windows/win32/procthread/environment-variables
