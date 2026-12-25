@echo off
chcp 65001 >nul
title Piano learning
rem Copie l'appli sur l'ordinateur et cree un raccourci sur le Bureau. Cree par Daniel Noufe.
set "SOURCE=%~dp0appli"
if not exist "%SOURCE%\index.html" (
  echo Ouvre d'abord le fichier zip avec un clic droit, puis "Extraire tout".
  echo Relance ensuite ce fichier depuis le dossier extrait.
  pause
  exit /b 1
)
set "CIBLE=%LOCALAPPDATA%\PianoLearning"
xcopy "%SOURCE%" "%CIBLE%" /E /I /Y /Q >nul
if errorlevel 1 (
  echo La copie a echoue. Ferme l'appli, puis recommence.
  pause
  exit /b 1
)
powershell -NoProfile -Command "$c=$env:CIBLE; $n=@(\"${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe\",\"$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe\",\"$env:ProgramFiles\Google\Chrome\Application\chrome.exe\",\"$env:LOCALAPPDATA\Google\Chrome\Application\chrome.exe\") | Where-Object { Test-Path $_ } | Select-Object -First 1; $u=([uri](Join-Path $c 'index.html')).AbsoluteUri; $r=Join-Path ([Environment]::GetFolderPath('Desktop')) 'Piano learning.lnk'; $s=(New-Object -ComObject WScript.Shell).CreateShortcut($r); if ($n) { $s.TargetPath=$n; $s.Arguments='--app=\"'+$u+'\"' } else { $s.TargetPath=Join-Path $c 'index.html' }; $s.IconLocation=Join-Path $c 'icones\icone.ico'; $s.WorkingDirectory=$c; $s.Save(); Start-Process $r"
if errorlevel 1 (
  echo Le raccourci n'a pas pu etre cree. Ouvre ce fichier : "%CIBLE%\index.html"
  pause
  exit /b 1
)
echo Piano learning est installe. Le raccourci est sur le Bureau.
timeout /t 6 >nul
