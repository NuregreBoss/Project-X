# Инструкции по загрузке проекта в GitHub

## Шаг 1: Установка Git (если не установлен)

1. Скачайте Git с официального сайта: https://git-scm.com/download/win
2. Установите Git, следуя инструкциям установщика
3. Перезапустите терминал после установки

## Шаг 2: Настройка Git (первый раз)

```bash
git config --global user.name "Ваше Имя"
git config --global user.email "ваш.email@example.com"
```

## Шаг 3: Инициализация репозитория и загрузка

Выполните следующие команды в папке проекта:

```bash
# Инициализация git репозитория
git init

# Добавление всех файлов (кроме тех, что в .gitignore)
git add .

# Создание первого коммита
git commit -m "Initial commit: Flask веб-сервис генерации случайных чисел"

# Добавление remote репозитория
git remote add origin https://github.com/NuregreBoss/Project-X.git

# Переименование основной ветки в main (если нужно)
git branch -M main

# Загрузка в GitHub
git push -u origin main
```

## Альтернативный способ через GitHub Desktop

1. Установите GitHub Desktop: https://desktop.github.com/
2. Войдите в свой аккаунт GitHub
3. File → Add Local Repository → выберите папку проекта
4. Нажмите "Publish repository"

## Примечание

Файл `123.txt` с токеном Telegram бота закомментирован в .gitignore. 
Если вы хотите его загрузить, раскомментируйте последнюю строку в .gitignore.
