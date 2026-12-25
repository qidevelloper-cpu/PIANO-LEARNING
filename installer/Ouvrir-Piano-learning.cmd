@echo off
rem Ouvre Piano learning, puis cherche une mise a jour dans le depot prive. Elle sert a l'ouverture suivante.
chcp 65001 >nul
title Piano learning
set "NAV="
for %%N in ("%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe" "%ProgramFiles%\Microsoft\Edge\Application\msedge.exe" "%ProgramFiles%\Google\Chrome\Application\chrome.exe" "%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe") do if not defined NAV if exist %%N set "NAV=%%~N"
set "PAGE=%~dp0index.html"
if defined NAV (start "" "%NAV%" "--app=file:///%PAGE:\=/%") else start "" "%PAGE%"
if not exist "%~dp0depot.txt" exit /b
set /p DEPOT=<"%~dp0depot.txt"
rem Laisse l'appli finir de charger. Sans internet ou sans connexion GitHub, rien ne s'affiche et rien ne change.
ping -n 11 127.0.0.1 >nul
set "GIT_TERMINAL_PROMPT=0"
set "GCM_INTERACTIVE=never"
git -C "%DEPOT%" pull --ff-only --quiet >"%~dp0mise-a-jour.txt" 2>&1
if errorlevel 1 exit /b
rem Ce fichier peut etre remplace par la copie : la sortie reste sur la meme ligne.
call "%DEPOT%\installer\copier.cmd" & exit /b
