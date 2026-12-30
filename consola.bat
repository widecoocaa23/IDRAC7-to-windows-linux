@echo off
cd /d "%~dp0"
rem Edita la IP de tu iDRAC y, si lo usas, tu proxy local
py -3 consola.py --idrac 192.168.1.120 --proxy http://192.168.1.10:18080
if errorlevel 1 python consola.py --idrac 192.168.1.120 --proxy http://192.168.1.10:18080
pause
