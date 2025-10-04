#!/usr/bin/env python3
"""
Эмулятор оболочки ОС с графическим интерфейсом
Этап 1: REPL - базовая функциональность
"""

import tkinter as tk
from tkinter import scrolledtext
import platform
import getpass
import socket
import os
import sys
import argparse
import xml.etree.ElementTree as ET
import base64
import shlex
import stat


class VFSNode:
    """Узел виртуальной файловой системы"""
    def __init__(self, name, is_directory=False, permissions="644", size=0, content=None):
        self.name = name
        self.is_directory = is_directory
        self.permissions = permissions
        self.size = size
        self.content = content
        self.children = {} if is_directory else None
        
    def add_child(self, node):
        """Добавить дочерний узел"""
        if self.is_directory and node:
            self.children[node.name] = node
            
    def get_child(self, name):
        """Получить дочерний узел по имени"""
        if self.is_directory and name in self.children:
            return self.children[name]
        return None
        
    def list_children(self):
        """Получить список дочерних узлов"""
        if self.is_directory:
            return list(self.children.values())
        return []


class VirtualFileSystem:
    """Виртуальная файловая система"""
    def __init__(self, xml_path=None):
        self.root = VFSNode("/", is_directory=True, permissions="755")
        self.current_path = "/"
        
        if xml_path and os.path.exists(xml_path):
            self.load_from_xml(xml_path)
            
    def load_from_xml(self, xml_path):
        """Загрузка VFS из XML файла"""
        try:
            tree = ET.parse(xml_path)
            root_element = tree.getroot()
            
            # Найдем корневую директорию
            filesystem_root = root_element.find(".//directory[@name='/']")
            if filesystem_root is not None:
                self._parse_directory(filesystem_root, self.root)
                
        except Exception as e:
            print(f"Ошибка загрузки VFS: {e}")
            
    def _parse_directory(self, xml_dir, vfs_node):
        """Рекурсивный парсинг директории из XML"""
        # Парсим файлы
        for file_elem in xml_dir.findall("file"):
            name = file_elem.get("name", "")
            permissions = file_elem.get("permissions", "644")
            size = int(file_elem.get("size", "0"))
            
            # Декодируем содержимое из base64
            content = ""
            content_elem = file_elem.find("content")
            if content_elem is not None and content_elem.get("encoding") == "base64":
                try:
                    content = base64.b64decode(content_elem.text or "").decode('utf-8')
                except:
                    content = content_elem.text or ""
                    
            file_node = VFSNode(name, is_directory=False, 
                              permissions=permissions, size=size, content=content)
            vfs_node.add_child(file_node)
            
        # Парсим поддиректории
        for dir_elem in xml_dir.findall("directory"):
            name = dir_elem.get("name", "")
            permissions = dir_elem.get("permissions", "755")
            
            if name and name != "/":  # Избегаем дублирования корня
                dir_node = VFSNode(name, is_directory=True, permissions=permissions)
                vfs_node.add_child(dir_node)
                self._parse_directory(dir_elem, dir_node)
                
    def get_current_directory(self):
        """Получить текущую директорию"""
        return self._get_node_by_path(self.current_path)
        
    def _get_node_by_path(self, path):
        """Получить узел по пути"""
        if path == "/":
            return self.root
            
        # Разбиваем путь на части
        parts = [p for p in path.split("/") if p]
        current = self.root
        
        for part in parts:
            if current and current.is_directory:
                current = current.get_child(part)
            else:
                return None
                
        return current
        
    def change_directory(self, path):
        """Смена директории"""
        if path == "..":
            # Переход в родительскую директорию
            if self.current_path != "/":
                parts = self.current_path.rstrip("/").split("/")
                if len(parts) > 1:
                    self.current_path = "/".join(parts[:-1]) or "/"
                else:
                    self.current_path = "/"
            return True
        elif path == "/" or path == "~":
            self.current_path = "/"
            return True
        else:
            # Относительный или абсолютный путь
            if path.startswith("/"):
                # Абсолютный путь
                target_path = path
            else:
                # Относительный путь
                if self.current_path == "/":
                    target_path = "/" + path
                else:
                    target_path = self.current_path + "/" + path
                    
            # Проверяем существование директории
            node = self._get_node_by_path(target_path)
            if node and node.is_directory:
                self.current_path = target_path
                return True
                
        return False
        
    def list_directory(self, path=None):
        """Получить содержимое директории"""
        if path is None:
            node = self.get_current_directory()
        else:
            if path.startswith("/"):
                node = self._get_node_by_path(path)
            else:
                if self.current_path == "/":
                    full_path = "/" + path
                else:
                    full_path = self.current_path + "/" + path
                node = self._get_node_by_path(full_path)
                
        if node and node.is_directory:
            return node.list_children()
        return []
        
    def get_file_content(self, path):
        """Получить содержимое файла"""
        if path.startswith("/"):
            node = self._get_node_by_path(path)
        else:
            if self.current_path == "/":
                full_path = "/" + path
            else:
                full_path = self.current_path + "/" + path
            node = self._get_node_by_path(full_path)
            
        if node and not node.is_directory:
            return node.content
        return None
        
    def chmod_file(self, path, permissions):
        """Изменить права доступа к файлу или директории"""
        if path.startswith("/"):
            node = self._get_node_by_path(path)
        else:
            if self.current_path == "/":
                full_path = "/" + path
            else:
                full_path = self.current_path + "/" + path
            node = self._get_node_by_path(full_path)
            
        if node:
            old_perms = node.permissions
            node.permissions = permissions
            return True, old_perms
        return False, None


class ShellEmulator:
    def __init__(self, vfs_path=None, startup_script=None):
        """Инициализация эмулятора"""
        self.current_dir = "/"
        self.history = []
        self.vfs_path = vfs_path
        self.startup_script = startup_script
        
        # Инициализация VFS
        self.vfs = VirtualFileSystem(vfs_path)
        
        self.config = {
            'vfs_path': self.vfs_path,
            'startup_script': self.startup_script,
            'current_dir': self.current_dir,
            'platform': platform.system(),
            'platform_release': platform.release(),
            'username': getpass.getuser(),
            'hostname': socket.gethostname(),
            'vfs_loaded': bool(vfs_path and os.path.exists(vfs_path)) if vfs_path else False
        }
        
        # Создание GUI
        self.setup_gui()
        
        # Выполнение стартового скрипта если указан
        if self.startup_script and os.path.exists(self.startup_script):
            self.execute_startup_script()
        
    def setup_gui(self):
        """Настройка графического интерфейса"""
        self.root = tk.Tk()
        
        # Формирование заголовка окна на основе реальных данных ОС
        username = getpass.getuser()
        hostname = socket.gethostname()
        title = f"Эмулятор - [{username}@{hostname}]"
        self.root.title(title)
        
        self.root.geometry("800x600")
        self.root.configure(bg="black")
        
        # Текстовое поле для вывода
        self.output_text = scrolledtext.ScrolledText(
            self.root,
            wrap=tk.WORD,
            bg="black",
            fg="green",
            font=("Courier", 10),
            state=tk.DISABLED
        )
        self.output_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Рамка для ввода команд
        input_frame = tk.Frame(self.root, bg="black")
        input_frame.pack(fill=tk.X, padx=5, pady=(0, 5))
        
        # Приглашение командной строки
        self.prompt_label = tk.Label(
            input_frame,
            text=f"{username}@{hostname}:~$ ",
            bg="black",
            fg="green",
            font=("Courier", 10)
        )
        self.prompt_label.pack(side=tk.LEFT)
        
        # Поле ввода команд
        self.input_entry = tk.Entry(
            input_frame,
            bg="black",
            fg="green",
            font=("Courier", 10),
            insertbackground="green"
        )
        self.input_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.input_entry.bind("<Return>", self.execute_command)
        self.input_entry.focus()
        
        # Приветственное сообщение
        welcome_msg = f"""Добро пожаловать в эмулятор оболочки!
Система: {platform.system()} {platform.release()}
Пользователь: {username}@{hostname}
Текущая директория: {self.current_dir}

Доступные команды: ls, cd, cat, tail, echo, chmod, conf-dump, exit
Для выхода введите 'exit'

"""
        self.write_output(welcome_msg)
        
    def write_output(self, text):
        """Вывод текста в консоль"""
        self.output_text.config(state=tk.NORMAL)
        self.output_text.insert(tk.END, text)
        self.output_text.see(tk.END)
        self.output_text.config(state=tk.DISABLED)
        
    def parse_command(self, command_line):
        """Простой парсер команд - разделение по пробелам"""
        try:
            # Используем shlex для корректного разбора команд с кавычками
            parts = shlex.split(command_line.strip())
            if not parts:
                return None, []
            return parts[0], parts[1:]
        except ValueError as e:
            return None, [str(e)]
            
    def execute_command(self, event=None):
        """Выполнение команды"""
        command_line = self.input_entry.get().strip()
        if not command_line:
            return
            
        # Отображение введённой команды
        username = getpass.getuser()
        hostname = socket.gethostname()
        prompt = f"{username}@{hostname}:{self.current_dir}$ "
        self.write_output(f"{prompt}{command_line}\n")
        
        # Очистка поля ввода
        self.input_entry.delete(0, tk.END)
        
        # Добавление в историю
        self.history.append(command_line)
        
        # Парсинг команды
        command, args = self.parse_command(command_line)
        
        if command is None:
            if args:  # Есть ошибка парсинга
                self.write_output(f"Ошибка парсинга: {args[0]}\n\n")
            return
            
        # Выполнение команды
        try:
            if command == "exit":
                self.cmd_exit(args)
            elif command == "ls":
                self.cmd_ls(args)
            elif command == "cd":
                self.cmd_cd(args)
            elif command == "cat":
                self.cmd_cat(args)
            elif command == "tail":
                self.cmd_tail(args)
            elif command == "echo":
                self.cmd_echo(args)
            elif command == "chmod":
                self.cmd_chmod(args)
            elif command == "conf-dump":
                self.cmd_conf_dump(args)
            else:
                self.write_output(f"Команда не найдена: {command}\n\n")
        except Exception as e:
            self.write_output(f"Ошибка выполнения команды: {e}\n\n")
            
    def cmd_exit(self, args):
        """Команда exit - выход из эмулятора"""
        self.write_output("Выход из эмулятора...\n")
        self.root.quit()
        
    def cmd_ls(self, args):
        """Команда ls - список содержимого директории"""
        # Парсинг аргументов
        show_details = "-l" in args or "-la" in args
        show_all = "-a" in args or "-la" in args
        
        # Определяем путь для листинга
        target_path = None
        for arg in args:
            if not arg.startswith("-"):
                target_path = arg
                break
                
        try:
            # Получаем содержимое директории из VFS
            if self.vfs_path and os.path.exists(self.vfs_path):
                nodes = self.vfs.list_directory(target_path)
                
                output = f"Содержимое директории {target_path if target_path else self.vfs.current_path}:\n"
                
                if show_all:
                    # Добавляем . и ..
                    output += "drwxr-xr-x  2 user user   4096 окт  4 12:00 .\n"
                    if self.vfs.current_path != "/":
                        output += "drwxr-xr-x  3 user user   4096 окт  4 11:00 ..\n"
                
                for node in sorted(nodes, key=lambda n: (not n.is_directory, n.name)):
                    if show_details:
                        # Подробный вывод в стиле Unix
                        file_type = "d" if node.is_directory else "-"
                        perms = node.permissions
                        if len(perms) == 3:  # Преобразуем 644 в rwxrwxrwx
                            perm_str = ""
                            for p in perms:
                                val = int(p)
                                perm_str += "r" if val & 4 else "-"
                                perm_str += "w" if val & 2 else "-" 
                                perm_str += "x" if val & 1 else "-"
                        else:
                            perm_str = perms
                            
                        size_str = str(node.size).rjust(8) if not node.is_directory else "4096".rjust(8)
                        output += f"{file_type}{perm_str}  1 user user {size_str} окт  4 12:00 {node.name}\n"
                    else:
                        # Простой вывод
                        output += f"{node.name}\n"
                        
                output += "\n"
                
            else:
                # Режим заглушки если VFS не загружена
                output = f"ls выполнена с аргументами: {args if args else '(нет аргументов)'}\n"
                output += "VFS не загружена - используется режим заглушки\n"
                output += "Содержимое текущей директории (заглушка):\n"
                output += "drwxr-xr-x 2 user user 4096 окт  4 12:00 .\n"
                output += "drwxr-xr-x 3 user user 4096 окт  4 11:00 ..\n"
                output += "-rw-r--r-- 1 user user  100 окт  4 12:00 example.txt\n"
                output += "-rwxr-xr-x 1 user user 1024 окт  4 11:30 script.sh\n\n"
                
        except Exception as e:
            output = f"Ошибка выполнения ls: {e}\n\n"
            
        self.write_output(output)
        
    def cmd_cd(self, args):
        """Команда cd - смена директории"""
        if not args:
            target = "~"  # Домашняя директория
        else:
            target = args[0]
            
        try:
            if self.vfs_path and os.path.exists(self.vfs_path):
                # Используем VFS
                old_path = self.vfs.current_path
                
                if self.vfs.change_directory(target):
                    self.current_dir = self.vfs.current_path
                    # Обновляем приглашение командной строки
                    username = getpass.getuser()
                    hostname = socket.gethostname()
                    new_prompt = f"{username}@{hostname}:{self.current_dir}$ "
                    self.prompt_label.config(text=new_prompt)
                    
                    output = f"Переход из {old_path} в {self.vfs.current_path}\n\n"
                else:
                    output = f"cd: нет такой директории: {target}\n\n"
            else:
                # Режим заглушки
                output = f"cd выполнена с аргументами: {args if args else '(переход в домашнюю директорию)'}\n"
                output += f"Попытка перехода в: {target}\n"
                output += "VFS не загружена - используется режим заглушки\n\n"
                
        except Exception as e:
            output = f"Ошибка выполнения cd: {e}\n\n"
            
        self.write_output(output)
        
    def cmd_cat(self, args):
        """Команда cat - вывод содержимого файла"""
        if not args:
            self.write_output("cat: отсутствует имя файла\n")
            self.write_output("Использование: cat <файл>\n\n")
            return
            
        filename = args[0]
        
        try:
            if self.vfs_path and os.path.exists(self.vfs_path):
                # Используем VFS
                content = self.vfs.get_file_content(filename)
                if content is not None:
                    self.write_output(f"Содержимое файла {filename}:\n")
                    self.write_output(f"{content}\n\n")
                else:
                    self.write_output(f"cat: {filename}: Нет такого файла или каталога\n\n")
            else:
                # Режим заглушки
                self.write_output(f"cat: {filename} (режим заглушки)\n")
                self.write_output("VFS не загружена - содержимое недоступно\n\n")
                
        except Exception as e:
            self.write_output(f"Ошибка выполнения cat: {e}\n\n")
            
    def cmd_tail(self, args):
        """Команда tail - вывод последних строк файла"""
        lines_count = 10  # по умолчанию 10 строк
        filename = None
        
        # Парсинг аргументов
        i = 0
        while i < len(args):
            if args[i] == "-n" and i + 1 < len(args):
                try:
                    lines_count = int(args[i + 1])
                    i += 2
                except ValueError:
                    self.write_output("tail: неверное количество строк\n\n")
                    return
            elif args[i].startswith("-n"):
                try:
                    lines_count = int(args[i][2:])
                    i += 1
                except ValueError:
                    self.write_output("tail: неверное количество строк\n\n")
                    return
            else:
                filename = args[i]
                i += 1
                
        if not filename:
            self.write_output("tail: отсутствует имя файла\n")
            self.write_output("Использование: tail [-n число] <файл>\n\n")
            return
            
        try:
            if self.vfs_path and os.path.exists(self.vfs_path):
                # Используем VFS
                content = self.vfs.get_file_content(filename)
                if content is not None:
                    lines = content.split('\n')
                    # Убираем последнюю пустую строку если есть
                    if lines and not lines[-1]:
                        lines = lines[:-1]
                        
                    start_idx = max(0, len(lines) - lines_count)
                    tail_lines = lines[start_idx:]
                    
                    self.write_output(f"Последние {min(lines_count, len(lines))} строк файла {filename}:\n")
                    for line in tail_lines:
                        self.write_output(f"{line}\n")
                    self.write_output("\n")
                else:
                    self.write_output(f"tail: {filename}: Нет такого файла или каталога\n\n")
            else:
                # Режим заглушки
                self.write_output(f"tail: {filename} -n {lines_count} (режим заглушки)\n")
                self.write_output("VFS не загружена - содержимое недоступно\n\n")
                
        except Exception as e:
            self.write_output(f"Ошибка выполнения tail: {e}\n\n")
            
    def cmd_echo(self, args):
        """Команда echo - вывод текста"""
        if not args:
            self.write_output("\n")
            return
            
        # Объединяем все аргументы в строку
        text = " ".join(args)
        
        # Обработка простых escape-последовательностей
        text = text.replace("\\n", "\n")
        text = text.replace("\\t", "\t")
        text = text.replace("\\\\", "\\")
        
        self.write_output(f"{text}\n\n")
        
    def cmd_chmod(self, args):
        """Команда chmod - изменение прав доступа к файлам"""
        if len(args) < 2:
            self.write_output("chmod: отсутствуют аргументы\n")
            self.write_output("Использование: chmod <права> <файл>\n")
            self.write_output("Пример: chmod 755 script.sh\n\n")
            return
            
        permissions = args[0]
        filename = args[1]
        
        # Проверка формата прав доступа
        if not self._validate_permissions(permissions):
            self.write_output(f"chmod: неверный формат прав доступа: {permissions}\n")
            self.write_output("Права должны быть в формате XXX (например, 644, 755, 777)\n\n")
            return
        
        try:
            if self.vfs_path and os.path.exists(self.vfs_path):
                # Используем VFS
                success, old_perms = self.vfs.chmod_file(filename, permissions)
                if success:
                    self.write_output(f"Права доступа к '{filename}' изменены: {old_perms} -> {permissions}\n\n")
                else:
                    self.write_output(f"chmod: не удается получить доступ к '{filename}': Нет такого файла или каталога\n\n")
            else:
                # Режим заглушки
                self.write_output(f"chmod {permissions} {filename} (режим заглушки)\n")
                self.write_output("VFS не загружена - изменения не сохраняются\n\n")
                
        except Exception as e:
            self.write_output(f"Ошибка выполнения chmod: {e}\n\n")
            
    def _validate_permissions(self, perms):
        """Проверка корректности формата прав доступа"""
        if len(perms) != 3:
            return False
            
        try:
            for digit in perms:
                val = int(digit)
                if val < 0 or val > 7:
                    return False
            return True
        except ValueError:
            return False
        
    def cmd_conf_dump(self, args):
        """Команда conf-dump - вывод конфигурации эмулятора"""
        self.write_output("Конфигурация эмулятора:\n")
        self.write_output("========================\n")
        
        for key, value in self.config.items():
            if value is None:
                value_str = "(не задано)"
            else:
                value_str = str(value)
            self.write_output(f"{key}: {value_str}\n")
            
        self.write_output("\n")
        
    def execute_startup_script(self):
        """Выполнение стартового скрипта"""
        try:
            self.write_output(f"Выполнение стартового скрипта: {self.startup_script}\n")
            self.write_output("=" * 50 + "\n")
            
            with open(self.startup_script, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                
            for line_num, line in enumerate(lines, 1):
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                    
                # Имитация ввода команды пользователем
                username = getpass.getuser()
                hostname = socket.gethostname()
                prompt = f"{username}@{hostname}:{self.current_dir}$ "
                self.write_output(f"{prompt}{line}\n")
                
                # Парсинг и выполнение команды
                command, args = self.parse_command(line)
                
                if command is None:
                    if args:  # Есть ошибка парсинга
                        self.write_output(f"Ошибка парсинга в строке {line_num}: {args[0]}\n")
                        self.write_output("Выполнение скрипта остановлено.\n\n")
                        return
                    continue
                    
                # Выполнение команды из скрипта
                try:
                    if command == "exit":
                        self.write_output("Команда exit в скрипте игнорируется\n\n")
                    elif command == "ls":
                        self.cmd_ls(args)
                    elif command == "cd":
                        self.cmd_cd(args)
                    elif command == "cat":
                        self.cmd_cat(args)
                    elif command == "tail":
                        self.cmd_tail(args)
                    elif command == "echo":
                        self.cmd_echo(args)
                    elif command == "chmod":
                        self.cmd_chmod(args)
                    elif command == "conf-dump":
                        self.cmd_conf_dump(args)
                    else:
                        self.write_output(f"Команда не найдена: {command}\n")
                        self.write_output("Выполнение скрипта остановлено.\n\n")
                        return
                except Exception as e:
                    self.write_output(f"Ошибка выполнения команды '{command}' в строке {line_num}: {e}\n")
                    self.write_output("Выполнение скрипта остановлено.\n\n")
                    return
                    
            self.write_output("Стартовый скрипт выполнен успешно.\n")
            self.write_output("=" * 50 + "\n\n")
            
        except FileNotFoundError:
            self.write_output(f"Ошибка: стартовый скрипт не найден: {self.startup_script}\n\n")
        except Exception as e:
            self.write_output(f"Ошибка при выполнении стартового скрипта: {e}\n\n")
        
    def run(self):
        """Запуск эмулятора"""
        try:
            self.root.mainloop()
        except KeyboardInterrupt:
            self.write_output("\nПрерывание работы пользователем\n")
        except Exception as e:
            self.write_output(f"Критическая ошибка: {e}\n")


def main():
    """Главная функция"""
    parser = argparse.ArgumentParser(description="Эмулятор оболочки ОС")
    
    # Параметры командной строки для этапа 2
    parser.add_argument(
        '--vfs-path', 
        help="Путь к физическому расположению VFS (XML файл)"
    )
    parser.add_argument(
        '--startup-script', 
        help="Путь к стартовому скрипту"
    )
    
    args = parser.parse_args()
    
    # Отладочный вывод параметров
    if args.vfs_path or args.startup_script:
        print("Параметры эмулятора:")
        print("===================")
        print(f"VFS путь: {args.vfs_path if args.vfs_path else '(не задан)'}")
        print(f"Стартовый скрипт: {args.startup_script if args.startup_script else '(не задан)'}")
        print()
    
    # Создание и запуск эмулятора
    emulator = ShellEmulator(
        vfs_path=args.vfs_path,
        startup_script=args.startup_script
    )
    emulator.run()


if __name__ == "__main__":
    main()