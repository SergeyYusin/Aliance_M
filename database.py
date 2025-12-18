import sqlite3
import os
from datetime import datetime, date, timedelta
from typing import List, Dict, Optional, Tuple
import json


class Database:
    """Класс для работы с базой данных"""

    def __init__(self, db_name: str = 'service_requests.db'):
        self.db_name = db_name
        self.conn = None
        self.init_database()

    def init_database(self):
        """Инициализация базы данных"""
        self.conn = sqlite3.connect(self.db_name, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.create_tables()
        self.create_default_data()

    def create_tables(self):
        """Создание таблиц"""
        cursor = self.conn.cursor()

        # Пользователи
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                full_name TEXT,
                phone TEXT,
                is_admin INTEGER DEFAULT 0,
                can_create INTEGER DEFAULT 0,
                can_edit INTEGER DEFAULT 0,
                can_delete INTEGER DEFAULT 0,
                is_active INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Мастера
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS masters (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                phone TEXT,
                specialty TEXT,
                salary_percent REAL DEFAULT 70.0,
                hourly_rate REAL DEFAULT 0.0,
                is_active INTEGER DEFAULT 1,
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Управляющие компании
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS companies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                address TEXT,
                phone TEXT,
                director TEXT,
                email TEXT,
                is_active INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Заявки
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                request_number TEXT UNIQUE,
                request_date DATE NOT NULL,
                address TEXT NOT NULL,
                apartment TEXT,
                floor TEXT,
                entrance TEXT,
                client_name TEXT NOT NULL,
                client_phone TEXT NOT NULL,
                company_id INTEGER,
                price REAL DEFAULT 0.0,
                prepayment REAL DEFAULT 0.0,
                materials_cost REAL DEFAULT 0.0,
                master_id INTEGER,
                master_salary REAL DEFAULT 0.0,
                work_hours REAL DEFAULT 0.0,
                status TEXT DEFAULT 'ожидает',
                priority TEXT DEFAULT 'обычный',
                work_type TEXT,
                comment TEXT,
                result_comment TEXT,
                created_by TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                completed_at TIMESTAMP,
                FOREIGN KEY (master_id) REFERENCES masters (id),
                FOREIGN KEY (company_id) REFERENCES companies (id)
            )   
        ''')

        # История изменений статусов
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS status_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                request_id INTEGER NOT NULL,
                old_status TEXT,
                new_status TEXT,
                changed_by TEXT,
                change_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                comment TEXT,
                FOREIGN KEY (request_id) REFERENCES requests (id)
            )
        ''')

        # Файлы
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS request_files (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                request_id INTEGER NOT NULL,
                file_name TEXT NOT NULL,
                file_path TEXT NOT NULL,
                file_type TEXT,
                uploaded_by TEXT,
                uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (request_id) REFERENCES requests (id)
            )
        ''')

        # Расписание мастеров
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS master_schedule (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                master_id INTEGER NOT NULL,
                request_id INTEGER NOT NULL,
                schedule_date DATE NOT NULL,
                position INTEGER NOT NULL,  -- Порядковый номер (0, 1, 2...)
                planned_start TIME,         -- Планируемое время начала
                planned_end TIME,           -- Планируемое время окончания
                actual_start TIME,          -- Фактическое время начала
                actual_end TIME,            -- Фактическое время окончания
                travel_time INTEGER,        -- Время на дорогу (минуты)
                notes TEXT,                 -- Заметки мастера
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(master_id, schedule_date, position),
                UNIQUE(master_id, schedule_date, request_id),
                FOREIGN KEY (master_id) REFERENCES masters (id),
                FOREIGN KEY (request_id) REFERENCES requests (id)
            )
        ''')

        # Дневные отчеты
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS day_reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                master_id INTEGER NOT NULL,
                report_date DATE NOT NULL,
                completed_count INTEGER DEFAULT 0,
                total_hours REAL DEFAULT 0.0,
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (master_id) REFERENCES masters (id)
            )
        ''')

        # Индексы для быстрого поиска
        cursor.execute(
            'CREATE INDEX IF NOT EXISTS idx_master_schedule_master_date ON master_schedule(master_id, schedule_date)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_master_schedule_request ON master_schedule(request_id)')

        self.conn.commit()

    def create_default_data(self):
        """Создание тестовых данных"""
        cursor = self.conn.cursor()

        # Проверяем есть ли администратор
        cursor.execute("SELECT COUNT(*) FROM users WHERE username = 'admin'")
        if cursor.fetchone()[0] == 0:
            cursor.execute('''
                INSERT INTO users 
                (username, password, full_name, phone, is_admin, can_create, can_edit, can_delete)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', ('admin', 'admin123', 'Администратор Системы', '+79161230000', 1, 1, 1, 1))

        # Проверяем есть ли пользователь
        cursor.execute("SELECT COUNT(*) FROM users WHERE username = 'user'")
        if cursor.fetchone()[0] == 0:
            cursor.execute('''
                INSERT INTO users 
                (username, password, full_name, phone, is_admin, can_create, can_edit, can_delete)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', ('user', 'user123', 'Обычный Пользователь', '+79161230001', 0, 1, 1, 0))

        # Добавляем мастера в пользователи
        cursor.execute("SELECT COUNT(*) FROM users WHERE username = 'master'")
        if cursor.fetchone()[0] == 0:
            cursor.execute('''
                INSERT INTO users 
                (username, password, full_name, phone, is_admin, can_create, can_edit, can_delete)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', ('master', 'master123', 'Иванов Иван Иванович (Мастер)', '+79161234567', 0, 0, 1, 0))

        # Создаем мастеров
        cursor.execute("SELECT COUNT(*) FROM masters")
        if cursor.fetchone()[0] == 0:
            masters = [
                ('Иванов Иван Иванович', '+79161234567', 'Сантехник', 70.0, 500.0),
                ('Петров Петр Петрович', '+79169876543', 'Электрик', 65.0, 600.0),
                ('Сидорова Анна Михайловна', '+79161112233', 'Универсал', 75.0, 550.0),
                ('Козлов Алексей Сергеевич', '+79163334455', 'Слесарь', 80.0, 450.0)
            ]
            for master in masters:
                cursor.execute('''
                    INSERT INTO masters (full_name, phone, specialty, salary_percent, hourly_rate)
                    VALUES (?, ?, ?, ?, ?)
                ''', master)

        # Создаем компании
        cursor.execute("SELECT COUNT(*) FROM companies")
        if cursor.fetchone()[0] == 0:
            companies = [
                ('ЖКХ Сервис Плюс', 'ул. Центральная, 1', '+74950001111', 'Смирнов А.А.', 'info@jkh-service.ru'),
                ('Уютный Дом', 'пр. Мира, 15', '+74950002222', 'Петрова М.И.', 'office@uyutniy-dom.ru'),
                ('Домострой Сервис', 'ул. Строителей, 23', '+74950003333', 'Козлов С.С.', 'support@domostroy.ru')
            ]
            for company in companies:
                cursor.execute('''
                    INSERT INTO companies (name, address, phone, director, email)
                    VALUES (?, ?, ?, ?, ?)
                ''', company)

        # Создаем тестовые заявки
        cursor.execute("SELECT COUNT(*) FROM requests")
        if cursor.fetchone()[0] == 0:
            test_requests = [
                {
                    'request_number': 'REQ-1001',
                    'request_date': date.today(),
                    'address': 'ул. Ленина, д. 10',
                    'apartment': '45',
                    'floor': '4',
                    'entrance': '1',
                    'client_name': 'Иванов Иван',
                    'client_phone': '+79161234567',
                    'company_id': 1,
                    'price': 2500.0,
                    'prepayment': 1000.0,
                    'materials_cost': 500.0,
                    'master_id': 1,
                    'work_hours': 3.5,
                    'status': 'ожидает',
                    'priority': 'обычный',
                    'work_type': 'Сантехнические работы',
                    'comment': 'Протечка в ванной',
                    'result_comment': '',
                    'created_by': 'admin'
                },
                {
                    'request_number': 'REQ-1002',
                    'request_date': date.today(),
                    'address': 'ул. Мира, д. 5',
                    'apartment': '12',
                    'floor': '3',
                    'entrance': '2',
                    'client_name': 'Петров Петр',
                    'client_phone': '+79169876543',
                    'company_id': 2,
                    'price': 1800.0,
                    'prepayment': 500.0,
                    'materials_cost': 300.0,
                    'master_id': 2,
                    'work_hours': 2.5,
                    'status': 'в работе',
                    'priority': 'высокий',
                    'work_type': 'Электрические работы',
                    'comment': 'Замена розеток',
                    'result_comment': '',
                    'created_by': 'admin'
                }
            ]

            for req in test_requests:
                cursor.execute('''
                    INSERT OR IGNORE INTO requests 
                    (request_number, request_date, address, apartment, floor, entrance,
                     client_name, client_phone, company_id, price, prepayment,
                     materials_cost, master_id, work_hours, status, priority,
                     work_type, comment, result_comment, created_by)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    req['request_number'], req['request_date'], req['address'],
                    req['apartment'], req['floor'], req['entrance'],
                    req['client_name'], req['client_phone'], req['company_id'],
                    req['price'], req['prepayment'], req['materials_cost'],
                    req['master_id'], req['work_hours'], req['status'],
                    req['priority'], req['work_type'], req['comment'],
                    req['result_comment'], req['created_by']
                ))

        # Обновляем зарплаты мастеров
        cursor.execute('''
            UPDATE requests 
            SET master_salary = price * (SELECT salary_percent FROM masters WHERE id = requests.master_id) / 100.0
            WHERE master_id IS NOT NULL
        ''')

        self.conn.commit()

    # ========== USER METHODS ==========

    def authenticate_user(self, username: str, password: str) -> Optional[Dict]:
        """Аутентификация пользователя"""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT * FROM users 
            WHERE username = ? AND password = ? AND is_active = 1
        ''', (username, password))
        row = cursor.fetchone()
        return dict(row) if row else None

    def get_user_by_id(self, user_id: int) -> Optional[Dict]:
        """Получить пользователя по ID"""
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def get_all_users(self) -> List[Dict]:
        """Получить всех пользователей"""
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM users ORDER BY username')
        return [dict(row) for row in cursor.fetchall()]

    def add_user(self, user_data: Dict) -> int:
        """Добавить нового пользователя"""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO users 
            (username, password, full_name, phone, is_admin, can_create, can_edit, can_delete, is_active)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            user_data.get('username'),
            user_data.get('password'),
            user_data.get('full_name', ''),
            user_data.get('phone', ''),
            user_data.get('is_admin', 0),
            user_data.get('can_create', 0),
            user_data.get('can_edit', 0),
            user_data.get('can_delete', 0),
            user_data.get('is_active', 1)
        ))
        self.conn.commit()
        return cursor.lastrowid

    def update_user(self, user_id: int, user_data: Dict):
        """Обновить пользователя"""
        cursor = self.conn.cursor()
        cursor.execute('''
            UPDATE users SET
                username = ?,
                password = ?,
                full_name = ?,
                phone = ?,
                is_admin = ?,
                can_create = ?,
                can_edit = ?,
                can_delete = ?,
                is_active = ?
            WHERE id = ?
        ''', (
            user_data.get('username'),
            user_data.get('password'),
            user_data.get('full_name', ''),
            user_data.get('phone', ''),
            user_data.get('is_admin', 0),
            user_data.get('can_create', 0),
            user_data.get('can_edit', 0),
            user_data.get('can_delete', 0),
            user_data.get('is_active', 1),
            user_id
        ))
        self.conn.commit()

    # ========== MASTER METHODS ==========

    def get_all_masters(self, active_only: bool = True) -> List[Dict]:
        """Получить всех мастеров"""
        cursor = self.conn.cursor()
        if active_only:
            cursor.execute('SELECT * FROM masters WHERE is_active = 1 ORDER BY full_name')
        else:
            cursor.execute('SELECT * FROM masters ORDER BY full_name')
        return [dict(row) for row in cursor.fetchall()]

    def get_master_by_id(self, master_id: int) -> Optional[Dict]:
        """Получить мастера по ID"""
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM masters WHERE id = ?', (master_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def get_master_by_username(self, username: str) -> Optional[Dict]:
        """Получить мастера по имени пользователя"""
        cursor = self.conn.cursor()

        # Ищем мастера с похожим именем
        cursor.execute('''
            SELECT * FROM masters 
            WHERE LOWER(full_name) LIKE ?
            LIMIT 1
        ''', (f'%{username}%',))

        row = cursor.fetchone()
        return dict(row) if row else None

    def add_master(self, master_data: Dict) -> int:
        """Добавить нового мастера"""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO masters 
            (full_name, phone, specialty, salary_percent, hourly_rate, is_active, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            master_data.get('full_name'),
            master_data.get('phone', ''),
            master_data.get('specialty', ''),
            master_data.get('salary_percent', 70.0),
            master_data.get('hourly_rate', 0.0),
            master_data.get('is_active', 1),
            master_data.get('notes', '')
        ))
        self.conn.commit()
        return cursor.lastrowid

    def update_master(self, master_id: int, master_data: Dict):
        """Обновить мастера"""
        cursor = self.conn.cursor()
        cursor.execute('''
            UPDATE masters SET
                full_name = ?,
                phone = ?,
                specialty = ?,
                salary_percent = ?,
                hourly_rate = ?,
                is_active = ?,
                notes = ?
            WHERE id = ?
        ''', (
            master_data.get('full_name'),
            master_data.get('phone', ''),
            master_data.get('specialty', ''),
            master_data.get('salary_percent', 70.0),
            master_data.get('hourly_rate', 0.0),
            master_data.get('is_active', 1),
            master_data.get('notes', ''),
            master_id
        ))
        self.conn.commit()

    def delete_master(self, master_id: int):
        """Удалить мастера (деактивировать)"""
        cursor = self.conn.cursor()
        cursor.execute('UPDATE masters SET is_active = 0 WHERE id = ?', (master_id,))
        self.conn.commit()

    # ========== COMPANY METHODS ==========

    def get_all_companies(self, active_only: bool = True) -> List[Dict]:
        """Получить все компании"""
        cursor = self.conn.cursor()
        if active_only:
            cursor.execute('SELECT * FROM companies WHERE is_active = 1 ORDER BY name')
        else:
            cursor.execute('SELECT * FROM companies ORDER BY name')
        return [dict(row) for row in cursor.fetchall()]

    # ========== REQUEST METHODS ==========

    def add_request(self, request_data: Dict) -> int:
        """Добавить новую заявку"""
        cursor = self.conn.cursor()

        # Рассчитываем зарплату мастера
        master_salary = 0.0
        master_id = request_data.get('master_id')
        price = request_data.get('price', 0.0)

        if master_id and price:
            master = self.get_master_by_id(master_id)
            if master:
                salary_percent = master.get('salary_percent', 70.0)
                work_hours = request_data.get('work_hours', 0.0)
                hourly_rate = master.get('hourly_rate', 0.0)

                if hourly_rate > 0 and work_hours > 0:
                    master_salary = hourly_rate * work_hours
                else:
                    master_salary = price * (salary_percent / 100.0)

        cursor.execute('''
            INSERT INTO requests 
            (request_number, request_date, address, apartment, floor, entrance, 
             client_name, client_phone, company_id, price, prepayment, 
             materials_cost, master_id, master_salary, work_hours, status, 
             priority, work_type, comment, result_comment, created_by)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            request_data.get('request_number'),
            request_data.get('request_date'),
            request_data.get('address', ''),
            request_data.get('apartment', ''),
            request_data.get('floor', ''),
            request_data.get('entrance', ''),
            request_data.get('client_name', ''),
            request_data.get('client_phone', ''),
            request_data.get('company_id'),
            price,
            request_data.get('prepayment', 0.0),
            request_data.get('materials_cost', 0.0),
            master_id,
            master_salary,
            request_data.get('work_hours', 0.0),
            request_data.get('status', 'ожидает'),
            request_data.get('priority', 'обычный'),
            request_data.get('work_type', ''),
            request_data.get('comment', ''),
            request_data.get('result_comment', ''),
            request_data.get('created_by', '')
        ))

        request_id = cursor.lastrowid

        # Записываем в историю статусов
        if request_id:
            cursor.execute('''
                INSERT INTO status_history 
                (request_id, old_status, new_status, changed_by, comment)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                request_id,
                None,
                request_data.get('status', 'ожидает'),
                request_data.get('created_by', ''),
                'Создание заявки'
            ))

        self.conn.commit()
        return request_id

    def update_request(self, request_id: int, request_data: Dict):
        """Обновить заявку"""
        cursor = self.conn.cursor()

        # Получаем старый статус
        cursor.execute('SELECT status FROM requests WHERE id = ?', (request_id,))
        old_status_row = cursor.fetchone()
        old_status = dict(old_status_row)['status'] if old_status_row else None
        new_status = request_data.get('status')

        # Рассчитываем зарплату мастера
        master_salary = 0.0
        master_id = request_data.get('master_id')
        price = request_data.get('price', 0.0)

        if master_id and price:
            master = self.get_master_by_id(master_id)
            if master:
                salary_percent = master.get('salary_percent', 70.0)
                work_hours = request_data.get('work_hours', 0.0)
                hourly_rate = master.get('hourly_rate', 0.0)

                if hourly_rate > 0 and work_hours > 0:
                    master_salary = hourly_rate * work_hours
                else:
                    master_salary = price * (salary_percent / 100.0)

        cursor.execute('''
            UPDATE requests SET
                request_number = ?,
                request_date = ?,
                address = ?,
                apartment = ?,
                floor = ?,
                entrance = ?,
                client_name = ?,
                client_phone = ?,
                company_id = ?,
                price = ?,
                prepayment = ?,
                materials_cost = ?,
                master_id = ?,
                master_salary = ?,
                work_hours = ?,
                status = ?,
                priority = ?,
                work_type = ?,
                comment = ?,
                result_comment = ?,
                updated_at = CURRENT_TIMESTAMP,
                completed_at = CASE WHEN ? = 'выполнена' THEN CURRENT_TIMESTAMP ELSE completed_at END
            WHERE id = ?
        ''', (
            request_data.get('request_number'),
            request_data.get('request_date'),
            request_data.get('address', ''),
            request_data.get('apartment', ''),
            request_data.get('floor', ''),
            request_data.get('entrance', ''),
            request_data.get('client_name', ''),
            request_data.get('client_phone', ''),
            request_data.get('company_id'),
            price,
            request_data.get('prepayment', 0.0),
            request_data.get('materials_cost', 0.0),
            master_id,
            master_salary,
            request_data.get('work_hours', 0.0),
            new_status,
            request_data.get('priority', 'обычный'),
            request_data.get('work_type', ''),
            request_data.get('comment', ''),
            request_data.get('result_comment', ''),
            new_status,
            request_id
        ))

        # Записываем изменение статуса в историю
        if old_status != new_status:
            cursor.execute('''
                INSERT INTO status_history 
                (request_id, old_status, new_status, changed_by, comment)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                request_id,
                old_status,
                new_status,
                request_data.get('updated_by', ''),
                request_data.get('status_comment', 'Изменение статуса')
            ))

        self.conn.commit()

    def get_request_by_id(self, request_id: int) -> Optional[Dict]:
        """Получить заявку по ID"""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT r.*, 
                   m.full_name as master_name,
                   c.name as company_name
            FROM requests r
            LEFT JOIN masters m ON r.master_id = m.id
            LEFT JOIN companies c ON r.company_id = c.id
            WHERE r.id = ?
        ''', (request_id,))
        row = cursor.fetchone()

        if row:
            result = dict(row)
            print(f"DEBUG: Найдена заявка #{request_id}:")
            print(f"  Данные: {result}")
            return result
        else:
            print(f"DEBUG: Заявка #{request_id} не найдена")
            return None


    def get_requests_by_date(self, date_str: str) -> List[Dict]:
        """Получить заявки на дату"""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT r.*, 
                   m.full_name as master_name,
                   c.name as company_name
            FROM requests r
            LEFT JOIN masters m ON r.master_id = m.id
            LEFT JOIN companies c ON r.company_id = c.id
            WHERE r.request_date = ?
            ORDER BY 
                CASE r.priority 
                    WHEN 'срочный' THEN 1
                    WHEN 'высокий' THEN 2
                    WHEN 'обычный' THEN 3
                    WHEN 'низкий' THEN 4
                    ELSE 5
                END,
                CASE r.status 
                    WHEN 'в работе' THEN 1
                    WHEN 'ожидает' THEN 2
                    WHEN 'выполнена' THEN 3
                    WHEN 'отменена' THEN 4
                    WHEN 'не дозвон' THEN 5
                    ELSE 6
                END,
                r.created_at DESC
        ''', (date_str,))
        return [dict(row) for row in cursor.fetchall()]

    def get_requests_by_period(self, start_date: str, end_date: str) -> List[Dict]:
        """Получить заявки за период"""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT r.*, 
                   m.full_name as master_name,
                   c.name as company_name
            FROM requests r
            LEFT JOIN masters m ON r.master_id = m.id
            LEFT JOIN companies c ON r.company_id = c.id
            WHERE r.request_date BETWEEN ? AND ?
            ORDER BY r.request_date, r.created_at DESC
        ''', (start_date, end_date))
        return [dict(row) for row in cursor.fetchall()]

    def get_requests_by_master_and_date(self, master_id: int, date_str: str) -> List[Dict]:
        """Получить заявки мастера на дату с информацией о расписании"""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT 
                r.*,
                ms.position,
                ms.planned_start,
                ms.planned_end,
                ms.actual_start,
                ms.actual_end,
                ms.travel_time,
                ms.notes as schedule_notes
            FROM requests r
            LEFT JOIN master_schedule ms ON r.id = ms.request_id 
                AND ms.master_id = ? AND ms.schedule_date = ?
            WHERE r.master_id = ? AND r.request_date = ?
            ORDER BY COALESCE(ms.position, 999)
        ''', (master_id, date_str, master_id, date_str))
        return [dict(row) for row in cursor.fetchall()]

    def update_master_schedule(self, master_id: int, date_str: str, schedule_data: List[Dict]):
        """Обновить расписание мастера"""
        cursor = self.conn.cursor()

        # Удаляем старое расписание
        cursor.execute('DELETE FROM master_schedule WHERE master_id = ? AND schedule_date = ?',
                       (master_id, date_str))

        # Добавляем новое
        for i, item in enumerate(schedule_data):
            cursor.execute('''
                INSERT INTO master_schedule 
                (master_id, request_id, schedule_date, position, 
                 planned_start, planned_end, travel_time, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                master_id,
                item['request_id'],
                date_str,
                i,
                item.get('planned_start'),
                item.get('planned_end'),
                item.get('travel_time'),
                item.get('notes', '')
            ))

        self.conn.commit()

    # ========== SCHEDULE METHODS ==========

    def get_master_schedule_for_date(self, master_id: int, date_str: str) -> List[Dict]:
        """Получить расписание мастера на дату"""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT ms.*, r.request_number, r.address, r.client_name, r.status
            FROM master_schedule ms
            JOIN requests r ON ms.request_id = r.id
            WHERE ms.master_id = ? AND ms.schedule_date = ?
            ORDER BY ms.position
        ''', (master_id, date_str))
        return [dict(row) for row in cursor.fetchall()]

    def update_schedule_position(self, schedule_id: int, new_position: int):
        """Обновить позицию в расписании"""
        cursor = self.conn.cursor()
        cursor.execute('UPDATE master_schedule SET position = ? WHERE id = ?',
                       (new_position, schedule_id))
        self.conn.commit()

    def reorder_schedule_positions(self, master_id: int, date_str: str):
        """Пересчитать порядковые номера в расписании"""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT id FROM master_schedule 
            WHERE master_id = ? AND schedule_date = ?
            ORDER BY position
        ''', (master_id, date_str))

        rows = cursor.fetchall()
        for i, row in enumerate(rows):
            cursor.execute('UPDATE master_schedule SET position = ? WHERE id = ?',
                           (i, row['id']))

        self.conn.commit()

    def add_to_schedule(self, master_id: int, request_id: int, date_str: str,
                        planned_start: str = None, planned_end: str = None) -> int:
        """Добавить заявку в расписание мастера"""
        cursor = self.conn.cursor()

        # Получаем максимальную позицию
        cursor.execute('SELECT MAX(position) as max_pos FROM master_schedule WHERE master_id = ? AND schedule_date = ?',
                       (master_id, date_str))
        result = cursor.fetchone()
        next_position = (result['max_pos'] + 1) if result and result['max_pos'] is not None else 0

        cursor.execute('''
            INSERT INTO master_schedule 
            (master_id, request_id, schedule_date, position, planned_start, planned_end)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (master_id, request_id, date_str, next_position, planned_start, planned_end))

        self.conn.commit()
        return cursor.lastrowid

    def remove_from_schedule(self, schedule_id: int):
        """Удалить заявку из расписания"""
        cursor = self.conn.cursor()
        cursor.execute('DELETE FROM master_schedule WHERE id = ?', (schedule_id,))
        self.conn.commit()

    def update_schedule_time(self, schedule_id: int, planned_start: str = None,
                             planned_end: str = None, travel_time: int = None, notes: str = None):
        """Обновить время в расписании"""
        cursor = self.conn.cursor()

        update_fields = []
        params = []

        if planned_start is not None:
            update_fields.append("planned_start = ?")
            params.append(planned_start)

        if planned_end is not None:
            update_fields.append("planned_end = ?")
            params.append(planned_end)

        if travel_time is not None:
            update_fields.append("travel_time = ?")
            params.append(travel_time)

        if notes is not None:
            update_fields.append("notes = ?")
            params.append(notes)

        if update_fields:
            params.append(schedule_id)
            query = f"UPDATE master_schedule SET {', '.join(update_fields)} WHERE id = ?"
            cursor.execute(query, params)
            self.conn.commit()

    # ========== OTHER METHODS ==========

    def get_status_history(self, request_id: int) -> List[Dict]:
        """Получить историю статусов заявки"""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT * FROM status_history 
            WHERE request_id = ?
            ORDER BY change_date DESC
        ''', (request_id,))
        return [dict(row) for row in cursor.fetchall()]

    def delete_request(self, request_id: int):
        """Удалить заявку"""
        cursor = self.conn.cursor()
        cursor.execute('DELETE FROM requests WHERE id = ?', (request_id,))
        cursor.execute('DELETE FROM status_history WHERE request_id = ?', (request_id,))
        cursor.execute('DELETE FROM master_schedule WHERE request_id = ?', (request_id,))
        self.conn.commit()

    def get_totals_by_date(self, date_str: str) -> Dict:
        """Получить итоги по дате"""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT 
                COUNT(*) as total_count,
                COUNT(CASE WHEN status = 'выполнена' THEN 1 END) as completed_count,
                COUNT(CASE WHEN status = 'в работе' THEN 1 END) as in_progress_count,
                COUNT(CASE WHEN status = 'ожидает' THEN 1 END) as pending_count,
                COUNT(CASE WHEN status = 'отменена' THEN 1 END) as cancelled_count,
                COALESCE(SUM(price), 0) as total_price,
                COALESCE(SUM(master_salary), 0) as total_salary,
                COALESCE(SUM(materials_cost), 0) as total_materials,
                COALESCE(SUM(work_hours), 0) as total_hours
            FROM requests 
            WHERE request_date = ?
        ''', (date_str,))
        row = cursor.fetchone()
        return dict(row) if row else {
            'total_count': 0, 'completed_count': 0, 'in_progress_count': 0,
            'pending_count': 0, 'cancelled_count': 0, 'total_price': 0,
            'total_salary': 0, 'total_materials': 0, 'total_hours': 0
        }

    def get_master_stats(self, master_id: int, start_date: str, end_date: str) -> Dict:
        """Получить статистику мастера за период"""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT 
                COUNT(*) as total_requests,
                COUNT(CASE WHEN status = 'выполнена' THEN 1 END) as completed_requests,
                COALESCE(SUM(price), 0) as total_price,
                COALESCE(SUM(master_salary), 0) as total_salary,
                COALESCE(SUM(work_hours), 0) as total_hours
            FROM requests 
            WHERE master_id = ? AND request_date BETWEEN ? AND ?
        ''', (master_id, start_date, end_date))
        row = cursor.fetchone()
        return dict(row) if row else {
            'total_requests': 0, 'completed_requests': 0,
            'total_price': 0, 'total_salary': 0, 'total_hours': 0
        }

    def search_requests(self, search_term: str, search_field: str = 'all') -> List[Dict]:
        """Поиск заявок"""
        cursor = self.conn.cursor()

        if search_field == 'address':
            cursor.execute('''
                SELECT r.*, m.full_name as master_name, c.name as company_name
                FROM requests r
                LEFT JOIN masters m ON r.master_id = m.id
                LEFT JOIN companies c ON r.company_id = c.id
                WHERE r.address LIKE ?
                ORDER BY r.request_date DESC
            ''', (f'%{search_term}%',))
        elif search_field == 'client':
            cursor.execute('''
                SELECT r.*, m.full_name as master_name, c.name as company_name
                FROM requests r
                LEFT JOIN masters m ON r.master_id = m.id
                LEFT JOIN companies c ON r.company_id = c.id
                WHERE r.client_name LIKE ? OR r.client_phone LIKE ?
                ORDER BY r.request_date DESC
            ''', (f'%{search_term}%', f'%{search_term}%'))
        elif search_field == 'number':
            cursor.execute('''
                SELECT r.*, m.full_name as master_name, c.name as company_name
                FROM requests r
                LEFT JOIN masters m ON r.master_id = m.id
                LEFT JOIN companies c ON r.company_id = c.id
                WHERE r.request_number LIKE ?
                ORDER BY r.request_date DESC
            ''', (f'%{search_term}%',))
        else:  # all fields
            cursor.execute('''
                SELECT r.*, m.full_name as master_name, c.name as company_name
                FROM requests r
                LEFT JOIN masters m ON r.master_id = m.id
                LEFT JOIN companies c ON r.company_id = c.id
                WHERE r.request_number LIKE ? 
                   OR r.address LIKE ? 
                   OR r.client_name LIKE ? 
                   OR r.client_phone LIKE ?
                   OR r.comment LIKE ?
                ORDER BY r.request_date DESC
            ''', (
                f'%{search_term}%', f'%{search_term}%', f'%{search_term}%',
                f'%{search_term}%', f'%{search_term}%'
            ))

        return [dict(row) for row in cursor.fetchall()]

    def get_next_request_number(self) -> str:
        """Получить следующий номер заявки"""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT MAX(CAST(SUBSTR(request_number, 5) AS INTEGER)) as max_num
            FROM requests 
            WHERE request_number LIKE 'REQ-%'
        ''')
        row = cursor.fetchone()
        max_num = dict(row)['max_num'] if row and row['max_num'] else 0
        return f'REQ-{max_num + 1:04d}'

    def close(self):
        """Закрыть соединение с БД"""
        if self.conn:
            self.conn.close()