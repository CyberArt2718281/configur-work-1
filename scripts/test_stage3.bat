@echo off
REM Скрипт для тестирования Этапа 3 - VFS
echo Тестирование Этапа 3: Виртуальная файловая система (VFS)
echo =========================================================

REM Переход в директорию проекта
cd /d "c:\Users\User\Desktop\конфигурационное-управление-1\shell-emulator"

echo.
echo 1. Тест с минимальной VFS:
echo --------------------------
c:\Users\User\Desktop\конфигурационное-управление-1\.venv\Scripts\python.exe src\shell_emulator.py --vfs-path vfs\minimal.xml --startup-script scripts\test_vfs.txt

echo.
echo 2. Тест с множественными файлами:
echo ---------------------------------
c:\Users\User\Desktop\конфигурационное-управление-1\.venv\Scripts\python.exe src\shell_emulator.py --vfs-path vfs\multi_files.xml --startup-script scripts\test_vfs.txt

echo.
echo 3. Тест с полной файловой системой (3+ уровня):
echo -----------------------------------------------
c:\Users\User\Desktop\конфигурационное-управление-1\.venv\Scripts\python.exe src\shell_emulator.py --vfs-path vfs\filesystem.xml --startup-script scripts\test_vfs_advanced.txt

echo.
echo Тестирование VFS завершено.
pause