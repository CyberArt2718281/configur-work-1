@echo off
REM Скрипт для тестирования Этапа 5 - Дополнительные команды (chmod)
echo Тестирование Этапа 5: Дополнительные команды (chmod)
echo ====================================================

REM Переход в директорию проекта
cd /d "c:\Users\User\Desktop\конфигурационное-управление-1\shell-emulator"

echo.
echo 1. Тестирование команды chmod:
echo -----------------------------
c:\Users\User\Desktop\конфигурационное-управление-1\.venv\Scripts\python.exe src\shell_emulator.py --vfs-path vfs\stage4_test.xml --startup-script scripts\test_stage5.txt

echo.
echo 2. Тестирование обработки ошибок chmod:
echo --------------------------------------
c:\Users\User\Desktop\конфигурационное-управление-1\.venv\Scripts\python.exe src\shell_emulator.py --vfs-path vfs\stage4_test.xml --startup-script scripts\test_stage5_errors.txt

echo.
echo 3. Комплексный тест всех этапов:
echo -------------------------------
c:\Users\User\Desktop\конфигурационное-управление-1\.venv\Scripts\python.exe src\shell_emulator.py --vfs-path vfs\stage4_test.xml --startup-script scripts\test_all_stages.txt

echo.
echo Тестирование всех этапов завершено!
pause