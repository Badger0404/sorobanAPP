#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Простой лаунчер для приложения Соробан
Запускает веб-сервер на localhost:5000
"""

import os
import sys
import subprocess
import webbrowser
import time
import threading

def check_dependencies():
    """Проверяет наличие всех зависимостей."""
    print("🔍 Проверка зависимостей...")
    
    required_packages = ['flask']
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"  ✅ {package} - OK")
        except ImportError:
            missing_packages.append(package)
            print(f"  ❌ {package} - НЕ НАЙДЕН")
    
    if missing_packages:
        print(f"\n❌ ОШИБКА: Отсутствуют пакеты: {', '.join(missing_packages)}")
        print("💡 Установите их командой: pip install -r requirements.txt")
        return False
    
    return True

def setup_virtual_env():
    """Проверяет и настраивает виртуальную среду."""
    print("🐍 Проверка Python окружения...")
    
    # Проверяем, запущены ли мы из виртуальной среды
    if hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print("  ✅ Виртуальная среда активна")
        return True
    
    print("  ⚠️  Виртуальная среда не обнаружена")
    
    # Проверяем, существует ли папка venv
    if os.path.exists("venv"):
        print("  📁 Обнаружена папка venv")
        return True
    
    print("  💡 Рекомендуется создать виртуальную среду: python -m venv venv")
    return True  # Продолжаем, пользователь может установить зависимости глобально

def launch_app():
    """Запускает приложение."""
    print("\n🚀 Запуск приложения Соробан...")
    print("=" * 50)
    print("🌐 URL: http://localhost:5000")
    print("📱 Приложение откроется автоматически через 3 секунды")
    print("⏹️  Для остановки нажмите Ctrl+C")
    print("=" * 50)
    
    # Открываем браузер через 3 секунды
    def open_browser():
        time.sleep(3)
        try:
            webbrowser.open("http://localhost:5000")
            print("🔗 Браузер открыт")
        except:
            print("⚠️  Не удалось автоматически открыть браузер")
    
    threading.Thread(target=open_browser, daemon=True).start()
    
    # Импортируем и запускаем приложение
    try:
        from app import app
        app.run(host='localhost', port=5000, debug=False)
    except KeyboardInterrupt:
        print("\n\n👋 Приложение остановлено пользователем")
    except Exception as e:
        print(f"\n❌ Ошибка запуска: {e}")
        sys.exit(1)

def main():
    """Главная функция."""
    print("\n" + "=" * 50)
    print("TRENAZHER SOROBAN - ZAPUSK PRILOZHENIYA")
    print("=" * 50)
    
    # Проверяем окружение
    if not setup_virtual_env():
        sys.exit(1)
    
    # Проверяем зависимости
    if not check_dependencies():
        sys.exit(1)
    
    # Запускаем приложение
    launch_app()

if __name__ == "__main__":
    main()