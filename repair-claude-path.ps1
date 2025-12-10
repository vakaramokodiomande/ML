# Script de réparation pour Claude CLI sur Windows 10
# IMPORTANT: Exécutez ce script en tant qu'administrateur

Write-Host "============================================" -ForegroundColor Cyan
Write-Host "   Réparation Claude CLI - Windows 10" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan

# Vérifier les privilèges administrateur
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

if (-not $isAdmin) {
    Write-Host "`n⚠ ATTENTION: Ce script doit être exécuté en tant qu'administrateur" -ForegroundColor Yellow
    Write-Host "Clic droit sur PowerShell > Exécuter en tant qu'administrateur`n" -ForegroundColor Yellow

    $continue = Read-Host "Voulez-vous continuer quand même? (o/N)"
    if ($continue -ne 'o' -and $continue -ne 'O') {
        Write-Host "Opération annulée." -ForegroundColor Red
        exit
    }
}

# Étape 1: Vérifier Node.js et npm
Write-Host "`n[1/4] Vérification de Node.js et npm..." -ForegroundColor Yellow
try {
    $nodeVersion = node --version 2>$null
    $npmVersion = npm --version 2>$null

    if ($nodeVersion -and $npmVersion) {
        Write-Host "  ✓ Node.js $nodeVersion et npm $npmVersion détectés" -ForegroundColor Green
    } else {
        Write-Host "  ✗ Node.js ou npm n'est pas installé!" -ForegroundColor Red
        Write-Host "`nVeuillez installer Node.js depuis: https://nodejs.org/" -ForegroundColor Yellow
        Write-Host "Puis relancez ce script." -ForegroundColor Yellow
        exit 1
    }
} catch {
    Write-Host "  ✗ Erreur lors de la vérification de Node.js/npm" -ForegroundColor Red
    exit 1
}

# Étape 2: Installer/Réinstaller Claude CLI
Write-Host "`n[2/4] Installation de Claude CLI..." -ForegroundColor Yellow
Write-Host "  Cela peut prendre quelques minutes..." -ForegroundColor Gray

try {
    # Désinstaller l'ancienne version si elle existe
    $uninstallOutput = npm uninstall -g @anthropic-ai/claude-code 2>&1
    Write-Host "  - Nettoyage de l'ancienne installation..." -ForegroundColor Gray

    # Installer la nouvelle version
    Write-Host "  - Téléchargement et installation..." -ForegroundColor Gray
    $installOutput = npm install -g @anthropic-ai/claude-code 2>&1

    if ($LASTEXITCODE -eq 0) {
        Write-Host "  ✓ Claude CLI installé avec succès" -ForegroundColor Green
    } else {
        Write-Host "  ✗ Erreur lors de l'installation" -ForegroundColor Red
        Write-Host "  Sortie: $installOutput" -ForegroundColor Gray
        exit 1
    }
} catch {
    Write-Host "  ✗ Erreur lors de l'installation de Claude CLI" -ForegroundColor Red
    Write-Host "  $_" -ForegroundColor Gray
    exit 1
}

# Étape 3: Ajouter au PATH si nécessaire
Write-Host "`n[3/4] Vérification et réparation du PATH..." -ForegroundColor Yellow

$npmPath = "$env:APPDATA\npm"
$currentPath = [Environment]::GetEnvironmentVariable("Path", "User")

if ($currentPath -notlike "*$npmPath*") {
    Write-Host "  - Ajout de $npmPath au PATH utilisateur..." -ForegroundColor Gray

    try {
        $newPath = "$currentPath;$npmPath"
        [Environment]::SetEnvironmentVariable("Path", $newPath, "User")
        Write-Host "  ✓ PATH mis à jour" -ForegroundColor Green

        # Mettre à jour le PATH de la session actuelle
        $env:Path = "$env:Path;$npmPath"
    } catch {
        Write-Host "  ✗ Erreur lors de la mise à jour du PATH" -ForegroundColor Red
        Write-Host "  $_" -ForegroundColor Gray
    }
} else {
    Write-Host "  ✓ Le PATH est déjà configuré correctement" -ForegroundColor Green
}

# Étape 4: Vérification finale
Write-Host "`n[4/4] Vérification de l'installation..." -ForegroundColor Yellow

# Rafraîchir la commande
$env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")

try {
    $claudeVersion = & claude --version 2>&1

    if ($LASTEXITCODE -eq 0) {
        Write-Host "  ✓ Claude CLI fonctionne!" -ForegroundColor Green
        Write-Host "  Version: $claudeVersion" -ForegroundColor Gray
    } else {
        Write-Host "  ⚠ Claude installé mais non accessible immédiatement" -ForegroundColor Yellow
        Write-Host "  Fermez et rouvrez votre terminal, puis testez: claude --version" -ForegroundColor Yellow
    }
} catch {
    Write-Host "  ⚠ Impossible de tester Claude immédiatement" -ForegroundColor Yellow
    Write-Host "  Fermez et rouvrez votre terminal, puis testez: claude --version" -ForegroundColor Yellow
}

# Résumé
Write-Host "`n============================================" -ForegroundColor Cyan
Write-Host "   RÉPARATION TERMINÉE" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan

Write-Host "`n✓ Claude CLI a été installé/réparé" -ForegroundColor Green
Write-Host "`nProchaines étapes:" -ForegroundColor Yellow
Write-Host "1. Fermez cette fenêtre PowerShell" -ForegroundColor White
Write-Host "2. Ouvrez une NOUVELLE fenêtre PowerShell" -ForegroundColor White
Write-Host "3. Testez avec: claude --version" -ForegroundColor Cyan
Write-Host "4. Si le problème persiste, redémarrez Windows`n" -ForegroundColor White

Write-Host "============================================`n" -ForegroundColor Cyan
