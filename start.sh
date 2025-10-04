#!/bin/bash
# Автоматический запуск эмулятора оболочки ОС
# Версия: 1.0

echo "========================================"
echo "   Эмулятор оболочки ОС - Автозапуск"
echo "========================================"
echo

# Переход в директорию скрипта
cd "$(dirname "$0")"

# Проверка наличия Python
if ! command -v python3 &> /dev/null && ! command -v python &> /dev/null; then
    echo "ОШИБКА: Python не найден!"
    echo "Установите Python:"
    echo "  Ubuntu/Debian: sudo apt install python3"
    echo "  macOS: brew install python3"
    echo "  Или скачайте с https://python.org"
    exit 1
fi

# Определяем команду Python
if command -v python3 &> /dev/null; then
    PYTHON_CMD="python3"
else
    PYTHON_CMD="python"
fi

# Проверка наличия основного файла
if [ ! -f "src/shell_emulator.py" ]; then
    echo "ОШИБКА: Файл src/shell_emulator.py не найден!"
    echo "Убедитесь, что вы находитесь в папке shell-emulator"
    exit 1
fi

echo "Python найден ($PYTHON_CMD). Запуск эмулятора..."
echo

# Меню выбора режима запуска
while true; do
    echo "Выберите режим запуска:"
    echo "1. Базовый запуск (без файловой системы)"
    echo "2. С минимальной VFS"
    echo "3. С полной VFS (рекомендуется)"
    echo "4. Демонстрация всех команд"
    echo "5. Выход"
    echo

    read -p "Введите номер (1-5): " choice

    case $choice in
        1)
            echo "Запуск базового эмулятора..."
            $PYTHON_CMD src/shell_emulator.py
            break
            ;;
        2)
            echo "Запуск с минимальной VFS..."
            $PYTHON_CMD src/shell_emulator.py --vfs-path vfs/minimal.xml
            break
            ;;
        3)
            echo "Запуск с полной VFS..."
            $PYTHON_CMD src/shell_emulator.py --vfs-path vfs/filesystem.xml
            break
            ;;
        4)
            echo "Демонстрация всех команд..."
            $PYTHON_CMD src/shell_emulator.py --vfs-path vfs/stage4_test.xml --startup-script scripts/test_all_stages.txt
            break
            ;;
        5)
            echo "Выход..."
            exit 0
            ;;
        *)
            echo "Неверный выбор. Попробуйте еще раз."
            echo
            ;;
    esac
done

echo
echo "Работа завершена."