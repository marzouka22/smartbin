@echo off
title SmartBin - Installation TensorFlow
echo.
echo  ============================================
echo    Installation de TensorFlow pour SmartBin
echo  ============================================
echo.

REM ── Afficher la version Python ───────────────────────────────────────────────
echo Version Python detectee :
python --version
echo.

REM ── Mettre a jour pip ────────────────────────────────────────────────────────
echo Mise a jour de pip...
python -m pip install --upgrade pip setuptools wheel
echo.

REM ── Essai 1 : tensorflow-cpu (plus leger, plus compatible) ───────────────────
echo Tentative 1 : tensorflow-cpu ...
pip install tensorflow-cpu
python -c "import tensorflow as tf; print('OK tensorflow-cpu :', tf.__version__)" 2>nul && goto :success

REM ── Essai 2 : tensorflow classique ──────────────────────────────────────────
echo Tentative 2 : tensorflow ...
pip install tensorflow
python -c "import tensorflow as tf; print('OK tensorflow :', tf.__version__)" 2>nul && goto :success

REM ── Essai 3 : version 2.13 (compatible Python 3.8-3.11) ─────────────────────
echo Tentative 3 : tensorflow 2.13 ...
pip install tensorflow==2.13.0
python -c "import tensorflow as tf; print('OK tensorflow 2.13 :', tf.__version__)" 2>nul && goto :success

REM ── Essai 4 : version 2.12 (compatible Python 3.8-3.10) ─────────────────────
echo Tentative 4 : tensorflow 2.12 ...
pip install tensorflow==2.12.0
python -c "import tensorflow as tf; print('OK tensorflow 2.12 :', tf.__version__)" 2>nul && goto :success

REM ── Echec ────────────────────────────────────────────────────────────────────
echo.
echo  *** ECHEC : aucune version n'a pu s'installer ***
echo.
python --version
echo.
echo  Solutions :
echo    - Mettez a jour Python (3.9, 3.10 ou 3.11 recommande)
echo    - Telechargez Python sur : https://www.python.org/downloads/
echo.
pause
exit /b 1

:success
echo.
echo  ============================================
echo   TensorFlow installe avec succes !
echo   Lancez maintenant LANCER.bat
echo  ============================================
echo.
pause
