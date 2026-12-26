@echo off
rem ============================================================
rem  Boton "Acomodar ahora"
rem  Dale doble clic y el organizador acomoda todo en este momento,
rem  sin esperar a las 7 am ni a las 11 pm.
rem ============================================================

rem Letras con acento y n con tilde bien en la ventana
chcp 65001 >nul

rem Entrar a la carpeta donde esta este archivo (la del proyecto)
cd /d "%~dp0"

python organizador.py --de-verdad

echo.
echo Si algo no te gusto, puedes regresarlo con:
echo     python organizador.py --deshacer --de-verdad
echo.
pause
