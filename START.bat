@echo off
chcp 65001 >nul
REM Автоматический запуск эмулятора оболочки ОС
REM Версия: 1.0

echo ========================================
echo    Эмулятор оболочки ОС - Автозапуск
echo ========================================
echo.

REM Переход в директорию скрипта
cd /d "%~dp0"

REM Проверка наличия Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ОШИБКА: Python не найден!
    echo Установите Python с https://python.org
    echo Или используйте 'python3' вместо 'python'
    pause
    exit /b 1
)

REM Проверка наличия основного файла
if not exist "src\shell_emulator.py" (
    echo ОШИБКА: Файл src\shell_emulator.py не найден!
    echo Убедитесь, что вы находитесь в папке shell-emulator
    pause
    exit /b 1
)

echo Python найден. Запуск эмулятора...
echo.

REM Меню выбора режима запуска
:menu
echo Выберите режим запуска:
echo 1. Базовый запуск (без файловой системы)
echo 2. С минимальной VFS
echo 3. С полной VFS (рекомендуется)
echo 4. Демонстрация всех команд
echo 5. Тестирование этапа 1 (REPL)
echo 6. Тестирование этапа 2 (Конфигурация)
echo 7. Тестирование этапа 3 (VFS)
echo 8. Тестирование этапа 4 (Команды)
echo 9. Тестирование этапа 5 (chmod и все функции)
echo 0. Выход
echo.

set /p choice="Введите номер (0-9): "

if "%choice%"=="1" (
    echo Запуск базового эмулятора...
    python src\shell_emulator.py
    goto end
)

if "%choice%"=="2" (
    echo Запуск с минимальной VFS...
    python src\shell_emulator.py --vfs-path vfs\minimal.xml
    goto end
)

if "%choice%"=="3" (
    echo Запуск с полной VFS...
    python src\shell_emulator.py --vfs-path vfs\filesystem.xml
    goto end
)

if "%choice%"=="4" (
    echo Демонстрация всех команд...
    python src\shell_emulator.py --vfs-path vfs\stage4_test.xml --startup-script scripts\test_all_stages.txt
    goto end
)

if "%choice%"=="5" (
    echo Тестирование этапа 1...
    call scripts\test_stage1.bat
    goto end
)

if "%choice%"=="6" (
    echo Тестирование этапа 2...
    call scripts\test_stage2.bat
    goto end
)

if "%choice%"=="7" (
    echo Тестирование этапа 3...
    call scripts\test_stage3.bat
    goto end
)

if "%choice%"=="8" (
    echo Тестирование этапа 4...
    call scripts\test_stage4.bat
    goto end
)

if "%choice%"=="9" (
    echo Тестирование этапа 5...
    call scripts\test_stage5.bat
    goto end
)

if "%choice%"=="0" (
    echo Выход...
    goto end
)

echo Неверный выбор. Попробуйте еще раз.
echo.
goto menu

:end
echo.
echo Работа завершена.
pause