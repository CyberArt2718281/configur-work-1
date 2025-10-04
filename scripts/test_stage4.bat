@echo off
REM Скрипт для тестирования Этапа 4 - Основные команды
echo Тестирование Этапа 4: Основные команды (ls, cd, cat, tail, echo)
echo ==================================================================

REM Переход в директорию проекта
cd /d "c:\Users\User\Desktop\конфигурационное-управление-1\shell-emulator"

echo.
echo 1. Тестирование всех команд:
echo ---------------------------
c:\Users\User\Desktop\конфигурационное-управление-1\.venv\Scripts\python.exe src\shell_emulator.py --vfs-path vfs\stage4_test.xml --startup-script scripts\test_stage4.txt

echo.
echo 2. Тестирование обработки ошибок:
echo --------------------------------- 
c:\Users\User\Desktop\конфигурационное-управление-1\.venv\Scripts\python.exe src\shell_emulator.py --vfs-path vfs\stage4_test.xml --startup-script scripts\test_stage4_errors.txt

echo.
echo 3. Тестирование с предыдущими VFS:
echo ----------------------------------
c:\Users\User\Desktop\конфигурационное-управление-1\.venv\Scripts\python.exe src\shell_emulator.py --vfs-path vfs\filesystem.xml --startup-script scripts\test_stage4.txt

echo.
echo Тестирование этапа 4 завершено.
pause