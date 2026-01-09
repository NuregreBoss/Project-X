@echo off
echo Инициализация Git репозитория...
git init

echo Добавление файлов...
git add .

echo Создание коммита...
git commit -m "Initial commit: Flask веб-сервис генерации случайных чисел"

echo Добавление remote репозитория...
git remote add origin https://github.com/NuregreBoss/Project-X.git

echo Переименование ветки в main...
git branch -M main

echo Загрузка в GitHub...
echo Вам может потребоваться ввести логин и пароль GitHub
git push -u origin main

echo Готово! Проект загружен в GitHub.
pause
