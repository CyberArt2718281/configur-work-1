@echo off
REM Скрипт для тестирования Этапа 1 - REPL
echo Запуск эмулятора оболочки - Этап 1: REPL
echo ==========================================

REM Переход в директорию проекта
cd /d "c:\Users\User\Desktop\конфигурационное-управление-1\shell-emulator"

REM Запуск эмулятора
echo Запуск эмулятора...
c:\Users\User\Desktop\конфигурационное-управление-1\.venv\Scripts\python.exe src\shell_emulator.py

echo Эмулятор завершён.
pause