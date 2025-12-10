@echo off
chcp 65001 >nul
cd /d %~dp0\..

REM Проверяем версию Python
python --version 2>nul
if errorlevel 1 (
    echo Python не установлен!
    echo Пожалуйста, установите Python 3 с сайта python.org
    pause
    exit /b 1
)

python -c "import sys; sys.exit(0 if sys.version_info[0] >= 3 else 1)"
if errorlevel 1 (
    echo Требуется Python 3!
    echo Текущая версия Python - версия 2
    echo Пожалуйста, установите Python 3 с сайта python.org
    pause
    exit /b 1
)

echo Installing requirements...

REM Обновляем pip
python -m pip install --upgrade pip --trusted-host pypi.org --trusted-host files.pythonhosted.org

REM Устанавливаем базовые пакеты
python -m pip install --user --trusted-host pypi.org --trusted-host files.pythonhosted.org httplib2>=0.19.0
python -m pip install --user --trusted-host pypi.org --trusted-host files.pythonhosted.org google-auth>=2.15.0
python -m pip install --user --trusted-host pypi.org --trusted-host files.pythonhosted.org google-auth-httplib2>=0.1.0

REM Устанавливаем основные пакеты
python -m pip install --user --trusted-host pypi.org --trusted-host files.pythonhosted.org google-api-python-client>=2.86.0
python -m pip install --user --trusted-host pypi.org --trusted-host files.pythonhosted.org google-auth-oauthlib>=1.0.0
python -m pip install --user --trusted-host pypi.org --trusted-host files.pythonhosted.org slack-sdk>=3.19.5

echo Done!
pause
