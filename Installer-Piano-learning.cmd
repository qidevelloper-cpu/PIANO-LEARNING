@echo off
chcp 65001 >nul
title Piano learning
rem Met a jour le depot, copie l'appli sur l'ordinateur et cree un raccourci sur le Bureau. Cree par Daniel Noufe.
if not exist "%~dp0.git\" goto copie
where git >nul 2>&1
if errorlevel 1 goto copie
echo Recherche des mises a jour...
git -C "%~dp0." pull --ff-only
if errorlevel 1 echo Mise a jour impossible pour l'instant. Installation de la version deja presente.
:copie
rem NE PAS CHANGER les lignes du dessus : ce fichier se met a jour pendant qu'il tourne. Tout le reste est dans installer\.
call "%~dp0installer\copier.cmd"
if errorlevel 1 (
  echo La copie a echoue. Verifie que ce fichier est dans le dossier PIANO-LEARNING, ferme l'appli, puis recommence.
  pause
  exit /b 1
)
powershell -NoProfile -Command "$c=$env:CIBLE; $r=Join-Path ([Environment]::GetFolderPath('Desktop')) 'Piano learning.lnk'; $s=(New-Object -ComObject WScript.Shell).CreateShortcut($r); $s.TargetPath=Join-Path $c 'Ouvrir-Piano-learning.cmd'; $s.WindowStyle=7; $s.IconLocation=Join-Path $c 'icones\icone.ico'; $s.WorkingDirectory=$c; $s.Save(); Start-Process $r"
if errorlevel 1 (
  echo Le raccourci n'a pas pu etre cree. Ouvre ce fichier : "%CIBLE%\Ouvrir-Piano-learning.cmd"
  pause
  exit /b 1
)
echo Piano learning est installe. Il se mettra a jour tout seul a chaque ouverture.
timeout /t 6 >nul
