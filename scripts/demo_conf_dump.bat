@echo off
REM Демонстрация работы команды conf-dump
echo Демонстрация команды conf-dump
echo ==============================

REM Переход в директорию проекта
cd /d "c:\Users\User\Desktop\конфигурационное-управление-1\shell-emulator"

echo.
echo Запуск с различными параметрами для демонстрации conf-dump:
echo ----------------------------------------------------------
c:\Users\User\Desktop\конфигурационное-управление-1\.venv\Scripts\python.exe src\shell_emulator.py --vfs-path vfs\test_filesystem.xml --startup-script scripts\test_basic.txt

echo.
echo Демонстрация завершена.
pause