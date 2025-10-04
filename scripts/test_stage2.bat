@echo off
REM Скрипт для тестирования Этапа 2 - Конфигурация
echo Тестирование Этапа 2: Конфигурация эмулятора
echo ============================================

REM Переход в директорию проекта
cd /d "c:\Users\User\Desktop\конфигурационное-управление-1\shell-emulator"

echo.
echo 1. Запуск без параметров (базовый режим):
echo -----------------------------------------
c:\Users\User\Desktop\конфигурационное-управление-1\.venv\Scripts\python.exe src\shell_emulator.py

echo.
echo 2. Запуск со стартовым скриптом:
echo --------------------------------
c:\Users\User\Desktop\конфигурационное-управление-1\.venv\Scripts\python.exe src\shell_emulator.py --startup-script scripts\test_basic.txt

echo.
echo 3. Запуск с указанием VFS пути:
echo -------------------------------
c:\Users\User\Desktop\конфигурационное-управление-1\.venv\Scripts\python.exe src\shell_emulator.py --vfs-path vfs\filesystem.xml

echo.
echo 4. Запуск с обоими параметрами:
echo -------------------------------
c:\Users\User\Desktop\конфигурационное-управление-1\.venv\Scripts\python.exe src\shell_emulator.py --vfs-path vfs\filesystem.xml --startup-script scripts\test_advanced.txt

echo.
echo Тестирование завершено.
pause