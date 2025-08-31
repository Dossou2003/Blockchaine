@echo off
echo ========================================
echo    Trading AI Platform - Installation
echo ========================================
echo.

echo [1/6] Verification de Python...
python --version
if %errorlevel% neq 0 (
    echo ERREUR: Python n'est pas installe ou pas dans le PATH
    echo Installez Python 3.10+ depuis https://python.org
    pause
    exit /b 1
)

echo [2/6] Creation de l'environnement virtuel...
if exist venv (
    echo L'environnement virtuel existe deja
) else (
    python -m venv venv
    if %errorlevel% neq 0 (
        echo ERREUR: Impossible de creer l'environnement virtuel
        pause
        exit /b 1
    )
)

echo [3/6] Activation de l'environnement virtuel...
call venv\Scripts\activate.bat
if %errorlevel% neq 0 (
    echo ERREUR: Impossible d'activer l'environnement virtuel
    pause
    exit /b 1
)

echo [4/6] Mise a jour de pip...
python -m pip install --upgrade pip

echo [5/6] Installation des dependances...
echo Installation des packages de base...
pip install Django==4.2.7 djangorestframework==3.14.0 django-cors-headers==4.3.1

echo Installation des packages de communication...
pip install channels==4.0.0 channels-redis==4.1.0 websockets==12.0

echo Installation de Redis et Celery...
pip install redis==5.0.1 "celery[redis]==5.3.4"

echo Installation des packages de data science...
pip install pandas==2.1.4 numpy==1.24.3 scikit-learn==1.3.2

echo Installation de TensorFlow...
pip install tensorflow==2.15.0

echo Installation des packages de trading...
pip install ta==0.10.2 python-binance==1.0.19 ccxt==4.1.77

echo Installation des packages de production...
pip install python-dotenv==1.0.0 django-environ==0.11.2 django-celery-beat==2.5.0

echo [6/6] Configuration initiale...
if not exist .env (
    if exist env_example.txt (
        copy env_example.txt .env
        echo Fichier .env cree a partir de env_example.txt
    ) else (
        echo ATTENTION: Fichier env_example.txt non trouve
    )
)

echo.
echo ========================================
echo    Installation terminee avec succes!
echo ========================================
echo.
echo Prochaines etapes:
echo 1. Editer le fichier .env avec vos parametres
echo 2. Lancer: python manage.py migrate
echo 3. Lancer: python manage.py createsuperuser
echo 4. Lancer: python manage.py runserver
echo.
echo Pour plus d'informations, consultez:
echo - docs/developer-guide.md
echo - docs/user-guide.md
echo.
pause
