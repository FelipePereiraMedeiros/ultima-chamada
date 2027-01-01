@echo off
cd /d %~dp0f
set B="C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
%B% -b --factory-startup -P cena_fantasma.py -- 1 1-288 100 32 > f1.txt 2>&1
%B% -b --factory-startup -P cena_fantasma.py -- 2 289-640 100 32 > f2.txt 2>&1
echo fim > fantasma\pronto.txt
