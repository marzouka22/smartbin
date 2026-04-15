@echo off
title SmartBin - Demarrage
echo.
echo  ====================================
echo    SmartBin - Tri intelligent des dechets
echo  ====================================
echo.

REM ── Si un venv311 existe, l'utiliser en priorite ─────────────────────────────
if exist "venv311\Scripts\activate.bat" (
    echo Environnement Python 3.11 detecte, activation...
    call venv311\Scripts\activate.bat
    echo.
) else (
    echo Aucun venv311 detecte. Lancez d'abord SETUP_PY311.bat
    echo.
)

REM ── Demarrage ────────────────────────────────────────────────────────────────
echo  Serveur demarre sur : http://localhost:5000
echo  Ouvrez ce lien dans votre navigateur
echo  Ctrl+C pour arreter
echo.

python app.py
pause
