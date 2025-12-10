# Script de diagnostic pour Claude CLI sur Windows 10
# Exécutez ce script dans PowerShell pour identifier le problème

Write-Host "============================================" -ForegroundColor Cyan
Write-Host "   Diagnostic Claude CLI - Windows 10" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan

$issues = @()

# 1. Vérifier Node.js et npm
Write-Host "`n[1/6] Vérification de Node.js et npm..." -ForegroundColor Yellow
try {
    $nodeVersion = node --version 2>$null
    $npmVersion = npm --version 2>$null

    if ($nodeVersion -and $npmVersion) {
        Write-Host "  ✓ Node.js: $nodeVersion" -ForegroundColor Green
        Write-Host "  ✓ npm: $npmVersion" -ForegroundColor Green
    } else {
        Write-Host "  ✗ Node.js ou npm n'est pas installé!" -ForegroundColor Red
        $issues += "Node.js/npm manquant"
    }
} catch {
    Write-Host "  ✗ ERREUR: Impossible de vérifier Node.js/npm" -ForegroundColor Red
    $issues += "Node.js/npm inaccessible"
}

# 2. Chercher la commande claude
Write-Host "`n[2/6] Recherche de la commande 'claude'..." -ForegroundColor Yellow
$claudeCommand = Get-Command claude -ErrorAction SilentlyContinue
if ($claudeCommand) {
    Write-Host "  ✓ Claude CLI trouvé: $($claudeCommand.Source)" -ForegroundColor Green
} else {
    Write-Host "  ✗ La commande 'claude' n'est pas dans le PATH" -ForegroundColor Red
    $issues += "Claude non trouvé dans PATH"
}

# 3. Vérifier l'installation via npm
Write-Host "`n[3/6] Vérification de l'installation npm..." -ForegroundColor Yellow
try {
    $npmList = npm list -g 2>&1 | Select-String "claude"
    if ($npmList) {
        Write-Host "  ✓ Package Claude trouvé:" -ForegroundColor Green
        $npmList | ForEach-Object { Write-Host "    $_" -ForegroundColor Gray }
    } else {
        Write-Host "  ✗ Aucun package Claude trouvé dans npm global" -ForegroundColor Red
        $issues += "Package npm manquant"
    }
} catch {
    Write-Host "  ✗ Erreur lors de la vérification npm" -ForegroundColor Red
    $issues += "Erreur npm"
}

# 4. Vérifier les chemins npm dans PATH
Write-Host "`n[4/6] Vérification du PATH système..." -ForegroundColor Yellow
$npmPaths = $env:Path -split ';' | Where-Object {
    $_ -like "*npm*" -or $_ -like "*nodejs*" -or $_ -like "*node_modules*"
}

if ($npmPaths) {
    Write-Host "  ✓ Chemins npm/node trouvés dans PATH:" -ForegroundColor Green
    foreach ($path in $npmPaths) {
        Write-Host "    $path" -ForegroundColor Gray

        # Vérifier si le chemin existe
        if (Test-Path $path) {
            Write-Host "      [Existe]" -ForegroundColor Green
        } else {
            Write-Host "      [N'existe pas!]" -ForegroundColor Red
            $issues += "Chemin PATH invalide: $path"
        }
    }
} else {
    Write-Host "  ✗ Aucun chemin npm/node dans PATH" -ForegroundColor Red
    $issues += "Chemins npm absents du PATH"
}

# 5. Chercher l'emplacement de claude.cmd ou claude.exe
Write-Host "`n[5/6] Recherche des fichiers Claude..." -ForegroundColor Yellow
$possiblePaths = @(
    "$env:APPDATA\npm",
    "$env:ProgramFiles\nodejs",
    "$env:ProgramFiles(x86)\nodejs",
    "$env:LOCALAPPDATA\Programs"
)

$foundFiles = @()
foreach ($path in $possiblePaths) {
    if (Test-Path $path) {
        $files = Get-ChildItem -Path $path -Filter "claude.*" -ErrorAction SilentlyContinue
        if ($files) {
            $foundFiles += $files
            foreach ($file in $files) {
                Write-Host "  ✓ Trouvé: $($file.FullName)" -ForegroundColor Green
            }
        }
    }
}

if ($foundFiles.Count -eq 0) {
    Write-Host "  ✗ Aucun fichier claude.cmd ou claude.exe trouvé" -ForegroundColor Red
    $issues += "Fichiers Claude introuvables"
}

# 6. Tester l'exécution directe
Write-Host "`n[6/6] Test d'exécution..." -ForegroundColor Yellow
if ($claudeCommand) {
    try {
        $version = & claude --version 2>&1
        Write-Host "  ✓ Claude s'exécute: $version" -ForegroundColor Green
    } catch {
        Write-Host "  ✗ Erreur lors de l'exécution de Claude" -ForegroundColor Red
        $issues += "Erreur d'exécution"
    }
} else {
    Write-Host "  - Test ignoré (commande non trouvée)" -ForegroundColor Yellow
}

# Résumé et recommandations
Write-Host "`n============================================" -ForegroundColor Cyan
Write-Host "   RÉSUMÉ" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan

if ($issues.Count -eq 0) {
    Write-Host "`n✓ Aucun problème détecté!" -ForegroundColor Green
    Write-Host "  Si vous avez toujours des problèmes, essayez de:" -ForegroundColor Yellow
    Write-Host "  1. Fermer et rouvrir votre terminal" -ForegroundColor Yellow
    Write-Host "  2. Redémarrer votre ordinateur" -ForegroundColor Yellow
} else {
    Write-Host "`n✗ Problèmes détectés ($($issues.Count)):" -ForegroundColor Red
    foreach ($issue in $issues) {
        Write-Host "  - $issue" -ForegroundColor Red
    }

    Write-Host "`n============================================" -ForegroundColor Cyan
    Write-Host "   RECOMMANDATIONS" -ForegroundColor Cyan
    Write-Host "============================================" -ForegroundColor Cyan

    if ($issues -contains "Node.js/npm manquant" -or $issues -contains "Node.js/npm inaccessible") {
        Write-Host "`n1. Installez Node.js:" -ForegroundColor Yellow
        Write-Host "   Téléchargez depuis: https://nodejs.org/" -ForegroundColor White
        Write-Host "   Version recommandée: LTS (Long Term Support)" -ForegroundColor White
    }

    if ($issues -like "*Package npm manquant*" -or $issues -like "*Fichiers Claude introuvables*") {
        Write-Host "`n2. Installez Claude CLI:" -ForegroundColor Yellow
        Write-Host "   Exécutez dans PowerShell (en tant qu'administrateur):" -ForegroundColor White
        Write-Host "   npm install -g @anthropic-ai/claude-code" -ForegroundColor Cyan
    }

    if ($issues -like "*PATH*") {
        Write-Host "`n3. Réparez le PATH:" -ForegroundColor Yellow
        Write-Host "   Option A - Automatique:" -ForegroundColor White
        Write-Host "   Exécutez le script: .\repair-claude-path.ps1" -ForegroundColor Cyan
        Write-Host "`n   Option B - Manuel:" -ForegroundColor White
        Write-Host "   1. Panneau de configuration > Système > Paramètres système avancés" -ForegroundColor White
        Write-Host "   2. Variables d'environnement > Path > Modifier" -ForegroundColor White
        Write-Host "   3. Ajoutez: $env:APPDATA\npm" -ForegroundColor Cyan
        Write-Host "   4. Fermez et rouvrez votre terminal" -ForegroundColor White
    }
}

Write-Host "`n============================================" -ForegroundColor Cyan
Write-Host "Pour plus d'aide, consultez:" -ForegroundColor Yellow
Write-Host "TROUBLESHOOTING_CLAUDE_CLI_WINDOWS.md" -ForegroundColor White
Write-Host "============================================`n" -ForegroundColor Cyan
