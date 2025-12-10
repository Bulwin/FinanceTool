@echo off
chcp 65001 >nul
cd /d %~dp0\..

echo Checking Python installation...
python --version >nul 2>&1
if %errorlevel% equ 0 (
    echo Python already installed, checking version...
    python -c "import sys; sys.exit(0 if sys.version_info[0] >= 3 else 1)"
    if %errorlevel% equ 0 (
        echo Python 3 detected, proceeding with setup...
        call windows\setup.bat
        exit /b
    ) else (
        echo Python 2 detected. Installing Python 3...
    )
) else (
    echo Python not found. Installing Python 3...
)

echo Python 3 not found. Downloading Python installer...

REM Скачиваем Python 3.11 (последняя стабильная версия)
powershell -Command "& {[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; Invoke-WebRequest -Uri 'https://www.python.org/ftp/python/3.11.0/python-3.11.0-amd64.exe' -OutFile 'python_installer.exe'}"

if not exist "python_installer.exe" (
    echo Failed to download Python installer!
    echo Please download and install Python 3 manually from python.org
    pause
    exit /b 1
)

echo Installing Python 3...
start /wait python_installer.exe /quiet InstallAllUsers=1 PrependPath=1 Include_test=0

echo Cleaning up...
del python_installer.exe

echo Refreshing environment variables...
call refreshenv.bat 2>nul
if %errorlevel% neq 0 (
    echo Please restart your computer to update environment variables
    echo Then run setup.bat manually
    pause
    exit /b
)

echo Python 3 installed successfully!
echo Running setup...
call windows\setup.bat
