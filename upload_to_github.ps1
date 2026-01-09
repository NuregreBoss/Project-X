# Скрипт для загрузки проекта в GitHub
# Запустите этот скрипт после установки Git

Write-Host "Инициализация Git репозитория..." -ForegroundColor Green
git init

Write-Host "Добавление файлов..." -ForegroundColor Green
git add .

Write-Host "Создание коммита..." -ForegroundColor Green
git commit -m "Initial commit: Flask веб-сервис генерации случайных чисел"

Write-Host "Добавление remote репозитория..." -ForegroundColor Green
git remote add origin https://github.com/NuregreBoss/Project-X.git

Write-Host "Переименование ветки в main..." -ForegroundColor Green
git branch -M main

Write-Host "Загрузка в GitHub..." -ForegroundColor Green
Write-Host "Вам может потребоваться ввести логин и пароль GitHub" -ForegroundColor Yellow
git push -u origin main

Write-Host "Готово! Проект загружен в GitHub." -ForegroundColor Green
