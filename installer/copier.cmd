@echo off
rem Copie l'appli et le lanceur sur l'ordinateur. Appele par l'installateur et par le lanceur.
for %%D in ("%~dp0..") do set "DEPOT=%%~fD"
set "CIBLE=%LOCALAPPDATA%\PianoLearning"
if not exist "%DEPOT%\appli\index.html" exit /b 1
xcopy "%DEPOT%\appli" "%CIBLE%" /E /I /Y /Q >nul
if errorlevel 1 exit /b 1
>"%CIBLE%\depot.txt" echo %DEPOT%
copy /Y "%~dp0Ouvrir-Piano-learning.cmd" "%CIBLE%\Ouvrir-Piano-learning.cmd" >nul
exit /b %errorlevel%
