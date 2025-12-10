@echo off
cd /d %~dp0\..
echo Getting Google Drive token...
python src/get_token.py
echo Done!
pause
