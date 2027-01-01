@echo off
cd /d %~dp0
set B="C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
%B% -b --factory-startup -P cena_dracula.py -- 1 1-472 100 32 > f1.txt 2>&1
%B% -b --factory-startup -P cena_dracula.py -- 2 473-700 100 32 > f2.txt 2>&1
echo fim > dracula\pronto.txt
