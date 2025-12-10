@echo off
chcp 65001 >nul
echo Обновление переменных среды...

:: Получаем текущие переменные среды из реестра
for /f "tokens=2*" %%a in ('reg query "HKLM\System\CurrentControlSet\Control\Session Manager\Environment" /v Path') do set "syspath=%%b"
for /f "tokens=2*" %%a in ('reg query "HKCU\Environment" /v Path') do set "userpath=%%b"

:: Обновляем PATH
set "PATH=%userpath%;%syspath%"

echo Переменные среды обновлены!
