@echo off
echo.
echo ========================================
echo  ТРЕНАЖЕР СОРОБАН - ЗАПУСК ПРИЛОЖЕНИЯ
echo ========================================
echo.

:: Проверяем наличие виртуальной среды
if not exist "venv\Scripts\activate.bat" (
    echo ❌ ОШИБКА: Виртуальная среда не найдена!
    echo Создайте виртуальную среду командой: python -m venv venv
    echo Установите зависимости: pip install -r requirements.txt
    pause
    exit /b 1
)

:: Активируем виртуальную среду
echo 🔧 Активация виртуальной среды...
call venv\Scripts\activate.bat

:: Проверяем зависимости
echo 📦 Проверка зависимостей...
python -c "import flask" 2>nul
if errorlevel 1 (
    echo ❌ ОШИБКА: Flask не установлен!
    echo Установите зависимости: pip install -r requirements.txt
    pause
    exit /b 1
)

:: Запускаем приложение
echo 🚀 Запуск приложения Соробан...
echo.
echo 📱 Откройте в браузере: http://localhost:5000
echo ⏹️  Для остановки нажмите Ctrl+C
echo.

python app.py

echo.
echo 👋 Приложение остановлено.
pause