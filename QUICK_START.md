# Быстрый старт - Эмулятор оболочки ОС

## Самый быстрый способ запуска

### 1. Убедитесь, что у вас установлен Python 3.6+
```cmd
python --version
```

### 2. Перейдите в папку проекта
```cmd
cd shell-emulator
```

### 3. Запустите эмулятор
```cmd
# Базовый запуск
python src\shell_emulator.py

# С тестовой файловой системой
python src\shell_emulator.py --vfs-path vfs\filesystem.xml

# С автоматическим выполнением команд
python src\shell_emulator.py --vfs-path vfs\stage4_test.xml --startup-script scripts\test_all_stages.txt
```

## Готовые тесты (Windows)

Просто запустите любой из этих файлов:

```cmd
scripts\test_stage1.bat    # Базовый тест
scripts\test_stage2.bat    # Тест конфигурации
scripts\test_stage3.bat    # Тест файловой системы
scripts\test_stage4.bat    # Тест команд cat, tail, echo
scripts\test_stage5.bat    # Полный тест всех функций
```

## Доступные команды в эмуляторе

- `ls` - показать файлы
- `ls -l` - подробный список
- `cd /path` - сменить папку
- `cat file.txt` - показать содержимое файла
- `tail file.txt` - показать последние строки
- `tail -n 5 file.txt` - показать последние 5 строк
- `echo "текст"` - вывести текст
- `chmod 755 file` - изменить права доступа
- `conf-dump` - показать настройки
- `exit` - выход

## Проблемы?

**Python не найден?**
- Установите Python с https://python.org
- Или используйте `python3` вместо `python`

**Ошибка tkinter?**
- Windows: переустановите Python с галочкой "tcl/tk"
- Linux: `sudo apt install python3-tk`

**Нужна подробная инструкция?**
- Смотрите файл `LAUNCH_GUIDE.md`

## Пример сессии

```bash
user@hostname:~$ ls -la
# Показывает файлы в текущей папке

user@hostname:~$ cd docs
# Переходим в папку docs

user@hostname:/docs$ cat readme.txt
# Читаем файл readme.txt

user@hostname:/docs$ chmod 755 script.sh
# Меняем права доступа к скрипту

user@hostname:/docs$ exit
# Выходим из эмулятора
```

---
**Готово!** Ваш эмулятор Unix-оболочки запущен и готов к работе! 🚀