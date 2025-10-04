# Инструкция по запуску эмулятора оболочки ОС

## Системные требования

### Обязательные компоненты:
- **Python 3.6 или новее** (рекомендуется Python 3.8+)
- **tkinter** - обычно входит в стандартную поставку Python
- **Операционная система**: Windows 10/11, Linux, macOS

### Проверка Python:
```cmd
python --version
# или
python3 --version
```

## Предварительная настройка

### 1. Установка виртуального окружения (рекомендуется)

**Windows (PowerShell):**
```powershell
# Создание виртуального окружения
python -m venv .venv

# Активация окружения
.venv\Scripts\Activate.ps1

# Если возникают проблемы с политикой выполнения:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

**Linux/macOS:**
```bash
# Создание виртуального окружения
python3 -m venv .venv

# Активация окружения
source .venv/bin/activate
```

### 2. Структура проекта

Убедитесь, что у вас есть следующая структура:
```
shell-emulator/
├── src/
│   └── shell_emulator.py      # Основной файл эмулятора
├── scripts/
│   ├── test_stage1.bat        # Тестовые скрипты Windows
│   ├── test_stage2.bat
│   ├── test_stage3.bat
│   ├── test_stage4.bat
│   ├── test_stage5.bat
│   ├── test_*.txt            # Стартовые скрипты команд
│   └── demo_*.bat            # Демонстрационные скрипты
├── vfs/
│   ├── minimal.xml           # Минимальная VFS
│   ├── multi_files.xml       # VFS с несколькими файлами
│   ├── filesystem.xml        # Полная VFS (3+ уровня)
│   └── stage4_test.xml       # VFS для тестирования команд
├── README.md
└── LAUNCH_GUIDE.md           # Этот файл
```

## Способы запуска

### 1. Базовый запуск (без параметров)

**Windows:**
```cmd
cd shell-emulator
python src\shell_emulator.py
```

**Linux/macOS:**
```bash
cd shell-emulator
python3 src/shell_emulator.py
```

### 2. Запуск с виртуальной файловой системой

```cmd
# Минимальная VFS
python src\shell_emulator.py --vfs-path vfs\minimal.xml

# VFS с множественными файлами
python src\shell_emulator.py --vfs-path vfs\multi_files.xml

# Полная VFS с 3+ уровнями директорий
python src\shell_emulator.py --vfs-path vfs\filesystem.xml

# VFS для тестирования команд
python src\shell_emulator.py --vfs-path vfs\stage4_test.xml
```

### 3. Запуск со стартовым скриптом

```cmd
# Основные команды
python src\shell_emulator.py --startup-script scripts\test_basic.txt

# Тестирование конфигурации
python src\shell_emulator.py --startup-script scripts\test_conf_dump.txt

# Продвинутые команды
python src\shell_emulator.py --startup-script scripts\test_advanced.txt
```

### 4. Запуск с обоими параметрами

```cmd
# VFS + стартовый скрипт
python src\shell_emulator.py --vfs-path vfs\filesystem.xml --startup-script scripts\test_vfs_advanced.txt

# Полное тестирование всех команд
python src\shell_emulator.py --vfs-path vfs\stage4_test.xml --startup-script scripts\test_all_stages.txt
```

## Автоматические тесты

### Готовые batch-скрипты для Windows:

```cmd
# Тестирование этапа 1 (базовый REPL)
scripts\test_stage1.bat

# Тестирование этапа 2 (конфигурация)
scripts\test_stage2.bat

# Тестирование этапа 3 (VFS)
scripts\test_stage3.bat

# Тестирование этапа 4 (основные команды)
scripts\test_stage4.bat

# Тестирование этапа 5 (chmod и финальное тестирование)
scripts\test_stage5.bat
```

### Демонстрационные скрипты:

```cmd
# Демонстрация команды conf-dump
scripts\demo_conf_dump.bat

# Тестирование обработки ошибок
scripts\test_error_handling.bat
```

## Использование эмулятора

### После запуска вы увидите:
1. **Графическое окно** с терминалом
2. **Заголовок окна**: `Эмулятор - [username@hostname]`
3. **Приглашение командной строки**: `user@hostname:~$ `
4. **Поле ввода команд** внизу окна

### Доступные команды:

| Команда | Описание | Примеры |
|---------|----------|---------|
| `ls [опции] [путь]` | Список файлов и директорий | `ls`, `ls -l`, `ls -la /home` |
| `cd [путь]` | Смена директории | `cd /home`, `cd ..`, `cd` |
| `cat <файл>` | Вывод содержимого файла | `cat readme.txt` |
| `tail [-n число] <файл>` | Последние строки файла | `tail test.txt`, `tail -n 5 log.txt` |
| `echo [текст]` | Вывод текста | `echo "Привет!"`, `echo Текст без кавычек` |
| `chmod <права> <файл>` | Изменение прав доступа | `chmod 755 script.sh`, `chmod 644 file.txt` |
| `conf-dump` | Показать конфигурацию | `conf-dump` |
| `exit` | Выход из эмулятора | `exit` |

### Примеры escape-последовательностей в echo:
```bash
echo "Строка с переносом\nВторая строка"
echo "Табуляция:\tЗдесь табуляция"
echo "Обратный слеш: \\"
```

### Примеры прав доступа для chmod:
- `644` - чтение/запись для владельца, только чтение для группы и остальных
- `755` - полные права для владельца, чтение/выполнение для остальных
- `777` - полные права для всех
- `600` - чтение/запись только для владельца

## Решение проблем

### Проблема: "python не является внутренней командой"
**Решение**: 
1. Установите Python с официального сайта
2. Добавьте Python в PATH
3. Используйте `python3` вместо `python`

### Проблема: "No module named 'tkinter'"
**Решение**: 
- **Windows**: Переустановите Python с опцией "tcl/tk and IDLE"
- **Linux**: `sudo apt install python3-tk` (Ubuntu/Debian)
- **macOS**: Используйте Python с Homebrew или официальный установщик

### Проблема: Ошибка политики выполнения (Windows)
**Решение**:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Проблема: VFS файл не найден
**Решение**: 
1. Убедитесь, что указан правильный путь к XML файлу
2. Проверьте, что файл существует: `dir vfs\` (Windows) или `ls vfs/` (Linux/macOS)

### Проблема: Стартовый скрипт не выполняется
**Решение**: 
1. Проверьте путь к файлу скрипта
2. Убедитесь, что в скрипте нет синтаксических ошибок
3. Скрипт должен содержать только поддерживаемые команды

## Отладка

### Включение отладочного режима:
При запуске с параметрами эмулятор автоматически выводит отладочную информацию:
```
Параметры эмулятора:
===================
VFS путь: vfs\filesystem.xml
Стартовый скрипт: scripts\test.txt
```

### Проверка содержимого VFS:
```cmd
# Запуск с минимальной VFS для тестирования
python src\shell_emulator.py --vfs-path vfs\minimal.xml
```

### Тестирование без GUI (для отладки):
```cmd
python -c "
import sys
sys.path.append('src')
from shell_emulator import VirtualFileSystem
vfs = VirtualFileSystem('vfs/minimal.xml')
print('VFS загружена успешно')
"
```

## Дополнительные возможности

### Создание собственных VFS файлов:
1. Скопируйте один из существующих XML файлов
2. Измените структуру директорий и файлов
3. Для текстового содержимого используйте base64 кодирование:
   ```python
   import base64
   content = "Ваш текст"
   encoded = base64.b64encode(content.encode('utf-8')).decode('ascii')
   print(encoded)
   ```

### Создание собственных стартовых скриптов:
1. Создайте .txt файл в папке scripts/
2. Добавьте команды по одной на строку
3. Используйте # для комментариев
4. Запустите с параметром `--startup-script`

## Контакты и поддержка

- **Автор**: Разработано в рамках курса "Конфигурационное управление"
- **Git репозиторий**: Локально в папке .git/
- **Документация**: README.md в корне проекта

## История версий

- **v1.5** - Этап 5: Команда chmod
- **v1.4** - Этап 4: Команды cat, tail, echo  
- **v1.3** - Этап 3: Виртуальная файловая система
- **v1.2** - Этап 2: Конфигурация и параметры
- **v1.1** - Этап 1: Базовый REPL с GUI