@echo off
title SmartBin - Configuration Python 3.11
echo.
echo  ============================================
echo    SmartBin - Configuration environnement
echo  ============================================
echo.

REM ── Verifier si Python 3.11 est disponible ───────────────────────────────────
echo Recherche de Python 3.11...
py -3.11 --version 2>nul
if %errorlevel%==0 goto :found311

echo.
echo  Python 3.11 non trouve.
echo.
echo  *** ACTION REQUISE ***
echo  1. Allez sur : https://www.python.org/downloads/release/python-3119/
echo  2. Telechargez "Windows installer (64-bit)"
echo  3. Installez en cochant "Add Python to PATH"
echo  4. Relancez ce fichier SETUP_PY311.bat
echo.
start https://www.python.org/downloads/release/python-3119/
pause
exit /b 1

:found311
echo Python 3.11 trouve !
py -3.11 --version
echo.

REM ── Creer un environnement virtuel avec Python 3.11 ──────────────────────────
echo Creation de l'environnement virtuel (venv311)...
py -3.11 -m venv venv311
echo.

REM ── Activer et installer les dependances ─────────────────────────────────────
echo Installation des dependances dans venv311...
call venv311\Scripts\activate.bat

echo   - pip upgrade...
python -m pip install --upgrade pip --quiet

echo   - flask, pillow, numpy...
pip install flask pillow numpy --quiet

echo   - tensorflow-cpu...
pip install tensorflow-cpu
python -c "import tensorflow as tf; print('[OK] TensorFlow', tf.__version__)" 2>nul || (
    echo   - tensorflow-cpu echoue, essai tensorflow...
    pip install tensorflow
)

echo.
echo  ============================================
echo   Installation terminee !
echo   Lancez maintenant : LANCER.bat
echo  ============================================
echo.
pause
