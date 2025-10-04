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


class ShellEmulator:
    def __init__(self, vfs_path=None, startup_script=None):
        """Инициализация эмулятора"""
        self.current_dir = "/"
        self.history = []
        self.vfs_path = vfs_path
        self.startup_script = startup_script
        self.vfs_data = {}
        self.config = {
            'vfs_path': self.vfs_path,
            'startup_script': self.startup_script,
            'current_dir': self.current_dir,
            'platform': platform.system(),
            'platform_release': platform.release(),
            'username': getpass.getuser(),
            'hostname': socket.gethostname()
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

Доступные команды: ls, cd, exit, conf-dump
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
        """Команда-заглушка ls"""
        output = f"ls выполнена с аргументами: {args if args else '(нет аргументов)'}\n"
        output += "Содержимое текущей директории (заглушка):\n"
        output += "drwxr-xr-x 2 user user 4096 окт  4 12:00 .\n"
        output += "drwxr-xr-x 3 user user 4096 окт  4 11:00 ..\n"
        output += "-rw-r--r-- 1 user user  100 окт  4 12:00 example.txt\n"
        output += "-rwxr-xr-x 1 user user 1024 окт  4 11:30 script.sh\n\n"
        self.write_output(output)
        
    def cmd_cd(self, args):
        """Команда-заглушка cd"""
        if not args:
            target = "~"
        else:
            target = args[0]
            
        output = f"cd выполнена с аргументами: {args if args else '(переход в домашнюю директорию)'}\n"
        output += f"Попытка перехода в: {target}\n"
        output += "Директория изменена (заглушка)\n\n"
        self.write_output(output)
        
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