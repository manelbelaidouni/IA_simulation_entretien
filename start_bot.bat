@echo off
echo ==================================================
echo      Lancement du Simulateur d'Entretien
echo ==================================================

cd /d "%~dp0"

REM 1. Check Python availability
python --version >nul 2>&1
IF %ERRORLEVEL% NEQ 0 (
    echo ERREUR: Python n'est pas installe ou n'est pas dans le PATH.
    pause
    exit /b
)

REM 2. Create VENV if missing
IF NOT EXIST venv (
    echo [1/4] Creation de l'environnement virtuel...
    python -m venv venv
) ELSE (
    echo [1/4] Environnement virtuel detecte.
)

REM 3. Install dependencies using the VENV executable directly
echo [2/4] Installation des dependances...
.\venv\Scripts\python.exe -m pip install --upgrade pip
.\venv\Scripts\python.exe -m pip install -r requirements.txt

REM 4. Install Spacy model manually (Direct URL to avoid download errors)
echo [2.5/4] Telechargement du modele de langue...
.\venv\Scripts\python.exe -m pip install https://github.com/explosion/spacy-models/releases/download/fr_core_news_sm-3.7.0/fr_core_news_sm-3.7.0-py3-none-any.whl

echo [3/4] Demarrage du serveur Flask...
echo.
echo ========================================================
echo   LE SERVEUR EST EN LIGNE !
echo   Ouvrez votre navigateur a l'adresse : http://127.0.0.1:5000
echo ========================================================
echo.

REM 5. Run the app using the VENV python
.\venv\Scripts\python.exe app.py
pause
