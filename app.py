from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import sqlite3
import random
import logging
import os
from functools import wraps
from dotenv import load_dotenv

# Загружаем переменные окружения из .env файла
load_dotenv()

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET_KEY', 'your-secret-key-change-in-production')

DATABASE = 'database.db'

# Инициализация базы данных
def init_db():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    # Таблица пользователей
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            trial_used BOOLEAN DEFAULT 0,
            subscription_active BOOLEAN DEFAULT 0,
            subscription_expires_at TIMESTAMP
        )
    ''')
    
    # Таблица платежей
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            status TEXT DEFAULT 'pending',
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    
    # Таблица сгенерированных чисел
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS generated_numbers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            number INTEGER NOT NULL,
            generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    
    conn.commit()
    conn.close()
    logger.info("База данных инициализирована")

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        
        if not username or not email or not password:
            return render_template('register.html', error='Все поля обязательны для заполнения')
        
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            password_hash = generate_password_hash(password)
            cursor.execute('''
                INSERT INTO users (username, email, password_hash)
                VALUES (?, ?, ?)
            ''', (username, email, password_hash))
            conn.commit()
            user_id = cursor.lastrowid
            logger.info(f"Новый пользователь зарегистрирован: {username} (ID: {user_id})")
            
            session['user_id'] = user_id
            session['username'] = username
            return redirect(url_for('index'))
        except sqlite3.IntegrityError:
            conn.rollback()
            return render_template('register.html', error='Пользователь с таким именем или email уже существует')
        finally:
            conn.close()
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
        user = cursor.fetchone()
        conn.close()
        
        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            logger.info(f"Пользователь вошел в систему: {username}")
            return redirect(url_for('index'))
        else:
            return render_template('login.html', error='Неверное имя пользователя или пароль')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    username = session.get('username', 'Unknown')
    session.clear()
    logger.info(f"Пользователь вышел из системы: {username}")
    return redirect(url_for('index'))

@app.route('/generate', methods=['POST'])
@login_required
def generate_number():
    user_id = session['user_id']
    conn = get_db()
    cursor = conn.cursor()
    
    # Получаем информацию о пользователе
    cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
    user = cursor.fetchone()
    
    # Проверяем подписку
    subscription_active = user['subscription_active']
    subscription_expires = None
    if user['subscription_expires_at']:
        subscription_expires = datetime.fromisoformat(user['subscription_expires_at'])
    
    # Проверяем, активна ли подписка
    if subscription_active and subscription_expires and subscription_expires > datetime.now():
        # Подписка активна - можно генерировать
        number = random.randint(1, 1000)
        cursor.execute('''
            INSERT INTO generated_numbers (user_id, number)
            VALUES (?, ?)
        ''', (user_id, number))
        conn.commit()
        conn.close()
        logger.info(f"Пользователь {user_id} сгенерировал число: {number}")
        return jsonify({'success': True, 'number': number, 'message': f'Ваше число: {number}'})
    
    # Проверяем пробную генерацию
    if not user['trial_used']:
        # Используем пробную генерацию
        number = random.randint(1, 1000)
        cursor.execute('''
            INSERT INTO generated_numbers (user_id, number)
            VALUES (?, ?)
        ''', (user_id, number))
        cursor.execute('UPDATE users SET trial_used = 1 WHERE id = ?', (user_id,))
        conn.commit()
        conn.close()
        logger.info(f"Пользователь {user_id} использовал пробную генерацию: {number}")
        return jsonify({
            'success': True, 
            'number': number, 
            'message': f'Ваше число: {number}',
            'trial_used': True
        })
    
    # Нет подписки и пробная использована
    conn.close()
    return jsonify({
        'success': False, 
        'message': 'Необходима подписка',
        'needs_subscription': True
    })

@app.route('/payment', methods=['GET', 'POST'])
@login_required
def payment():
    if request.method == 'POST':
        user_id = session['user_id']
        conn = get_db()
        cursor = conn.cursor()
        
        # Создаем запись о платеже
        cursor.execute('''
            INSERT INTO payments (user_id, amount, status)
            VALUES (?, ?, ?)
        ''', (user_id, 100.0, 'completed'))
        
        # Активируем подписку на месяц
        expires_at = datetime.now() + timedelta(days=30)
        cursor.execute('''
            UPDATE users 
            SET subscription_active = 1, subscription_expires_at = ?
            WHERE id = ?
        ''', (expires_at.isoformat(), user_id))
        
        conn.commit()
        conn.close()
        logger.info(f"Пользователь {user_id} оплатил подписку до {expires_at}")
        return redirect(url_for('index'))
    
    return render_template('payment.html')

@app.route('/profile')
@login_required
def profile():
    user_id = session['user_id']
    conn = get_db()
    cursor = conn.cursor()
    
    # Получаем данные пользователя
    cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
    user = cursor.fetchone()
    
    # Получаем все сгенерированные числа
    cursor.execute('''
        SELECT number, generated_at 
        FROM generated_numbers 
        WHERE user_id = ? 
        ORDER BY generated_at DESC
    ''', (user_id,))
    numbers = cursor.fetchall()
    
    # Получаем статистику платежей
    cursor.execute('''
        SELECT COUNT(*) as count, SUM(amount) as total
        FROM payments 
        WHERE user_id = ? AND status = 'completed'
    ''', (user_id,))
    payment_stats = cursor.fetchone()
    
    conn.close()
    
    # Подготавливаем данные для диаграммы
    numbers_list = [row['number'] for row in numbers]
    
    # Проверяем, активна ли подписка
    subscription_active = False
    if user['subscription_active'] and user['subscription_expires_at']:
        expires = datetime.fromisoformat(user['subscription_expires_at'])
        subscription_active = expires > datetime.now()
    
    return render_template('profile.html', 
                         user=user, 
                         numbers=numbers,
                         numbers_list=numbers_list,
                         payment_stats=payment_stats,
                         datetime=datetime,
                         subscription_active=subscription_active)

if __name__ == '__main__':
    init_db()
    logger.info("Приложение запущено")
    app.run(debug=True, host='0.0.0.0', port=5000)
