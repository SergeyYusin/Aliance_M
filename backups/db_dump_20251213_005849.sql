BEGIN TRANSACTION;
CREATE TABLE companies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                address TEXT,
                phone TEXT,
                director TEXT,
                email TEXT,
                is_active INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
INSERT INTO "companies" VALUES(1,'ЖКХ Сервис Плюс','ул. Центральная, 1','+74950001111','Смирнов А.А.','info@jkh-service.ru',1,'2025-12-11 23:40:30');
INSERT INTO "companies" VALUES(2,'Уютный Дом','пр. Мира, 15','+74950002222','Петрова М.И.','office@uyutniy-dom.ru',1,'2025-12-11 23:40:30');
INSERT INTO "companies" VALUES(3,'Домострой Сервис','ул. Строителей, 23','+74950003333','Козлов С.С.','support@domostroy.ru',1,'2025-12-11 23:40:30');
CREATE TABLE day_reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                master_id INTEGER NOT NULL,
                report_date DATE NOT NULL,
                completed_count INTEGER DEFAULT 0,
                total_hours REAL DEFAULT 0.0,
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (master_id) REFERENCES masters (id)
            );
CREATE TABLE master_schedule (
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
               );
CREATE TABLE masters (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                phone TEXT,
                specialty TEXT,
                salary_percent REAL DEFAULT 70.0,
                hourly_rate REAL DEFAULT 0.0,
                is_active INTEGER DEFAULT 1,
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
INSERT INTO "masters" VALUES(1,'Иванов Иван Иванович','+79161234567','Сантехник',70.0,500.0,1,NULL,'2025-12-11 23:40:30');
INSERT INTO "masters" VALUES(2,'Петров Петр Петрович','+79169876543','Электрик',65.0,600.0,1,NULL,'2025-12-11 23:40:30');
INSERT INTO "masters" VALUES(3,'Сидорова Анна Михайловна','+79161112233','Универсал',75.0,550.0,1,NULL,'2025-12-11 23:40:30');
INSERT INTO "masters" VALUES(4,'Козлов Алексей Сергеевич','+79163334455','Слесарь',80.0,450.0,1,NULL,'2025-12-11 23:40:30');
CREATE TABLE request_files (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                request_id INTEGER NOT NULL,
                file_name TEXT NOT NULL,
                file_path TEXT NOT NULL,
                file_type TEXT,
                uploaded_by TEXT,
                uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (request_id) REFERENCES requests (id)
            );
CREATE TABLE requests (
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
            );
INSERT INTO "requests" VALUES(1,'REQ-1001','2025-12-12','ул. Ленина, д. 10','45','4','1','Иванов Иван','+79161234567',1,2500.0,1000.0,500.0,1,1750.0,3.5,'ожидает','обычный','Сантехнические работы','Протечка в ванной','','admin','2025-12-11 23:40:30','2025-12-11 23:40:30',NULL);
INSERT INTO "requests" VALUES(2,'REQ-1002','2025-12-12','qwe','2','2','2','fdgd','89631234567',3,2000.0,0.0,0.0,1,1400.0,0.0,'в работе','обычный','','','','admin','2025-12-11 23:41:47','2025-12-11 23:41:47',NULL);
CREATE TABLE status_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                request_id INTEGER NOT NULL,
                old_status TEXT,
                new_status TEXT,
                changed_by TEXT,
                change_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                comment TEXT,
                FOREIGN KEY (request_id) REFERENCES requests (id)
            );
INSERT INTO "status_history" VALUES(1,2,NULL,'в работе','admin','2025-12-11 23:41:47','Создание заявки');
CREATE TABLE users (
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
            );
INSERT INTO "users" VALUES(1,'admin','admin123','Администратор Системы','+79161230000',1,1,1,1,1,'2025-12-11 23:40:30');
INSERT INTO "users" VALUES(2,'user','user123','Обычный Пользователь','+79161230001',0,1,1,0,1,'2025-12-11 23:40:30');
CREATE INDEX idx_master_schedule_master_date ON master_schedule(master_id, schedule_date);
CREATE INDEX idx_master_schedule_request ON master_schedule(request_id);
DELETE FROM "sqlite_sequence";
INSERT INTO "sqlite_sequence" VALUES('users',2);
INSERT INTO "sqlite_sequence" VALUES('masters',4);
INSERT INTO "sqlite_sequence" VALUES('companies',3);
INSERT INTO "sqlite_sequence" VALUES('requests',4);
INSERT INTO "sqlite_sequence" VALUES('status_history',1);
COMMIT;
