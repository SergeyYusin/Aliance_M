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
INSERT INTO "companies" VALUES(1,'ЖКХ Сервис Плюс','ул. Центральная, 1','+74950001111','Смирнов А.А.','info@jkh-service.ru',1,'2025-12-11 22:46:38');
INSERT INTO "companies" VALUES(2,'Уютный Дом','пр. Мира, 15','+74950002222','Петрова М.И.','office@uyutniy-dom.ru',1,'2025-12-11 22:46:38');
INSERT INTO "companies" VALUES(3,'Домострой Сервис','ул. Строителей, 23','+74950003333','Козлов С.С.','support@domostroy.ru',1,'2025-12-11 22:46:38');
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
INSERT INTO "masters" VALUES(1,'Иванов Иван Иванович','+79161234567','Сантехник',70.0,500.0,1,NULL,'2025-12-11 22:46:38');
INSERT INTO "masters" VALUES(2,'Петров Петр Петрович','+79169876543','Электрик',65.0,600.0,1,NULL,'2025-12-11 22:46:38');
INSERT INTO "masters" VALUES(3,'Сидорова Анна Михайловна','+79161112233','Универсал',75.0,550.0,1,NULL,'2025-12-11 22:46:38');
INSERT INTO "masters" VALUES(4,'Козлов Алексей Сергеевич','+79163334455','Слесарь',80.0,450.0,1,NULL,'2025-12-11 22:46:38');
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
INSERT INTO "requests" VALUES(1,'REQ-1001','2025-12-11','ул. Примерная, д. 1, кв. 2','2','2','2','Клиент 1','+79160000001',2,1600.0,0.0,220.0,2,1040.0,2.1,'в работе','обычный','Ремонтные работы','Комментарий к заявке 1','','admin','2025-12-11 22:46:38','2025-12-11 22:46:38',NULL);
INSERT INTO "requests" VALUES(2,'REQ-1002','2025-12-10','ул. Примерная, д. 2, кв. 4','4','3','3','Клиент 2','+79160000002',3,1700.0,0.0,240.0,3,1275.0,2.2,'выполнена','высокий','Ремонтные работы','Комментарий к заявке 2','','admin','2025-12-11 22:46:38','2025-12-11 22:46:38',NULL);
INSERT INTO "requests" VALUES(3,'REQ-1003','2025-12-09','ул. Примерная, д. 3, кв. 6','6','4','1','Клиент 3','+79160000003',1,1800.0,0.0,260.0,4,1440.0,2.3,'отменена','срочный','Ремонтные работы','Комментарий к заявке 3','','admin','2025-12-11 22:46:38','2025-12-11 22:46:38',NULL);
INSERT INTO "requests" VALUES(4,'REQ-1004','2025-12-08','ул. Примерная, д. 4, кв. 8','8','5','2','Клиент 4','+79160000004',2,1900.0,0.0,280.0,1,1330.0,2.4,'не дозвон','низкий','Ремонтные работы','Комментарий к заявке 4','','admin','2025-12-11 22:46:38','2025-12-11 22:46:38',NULL);
INSERT INTO "requests" VALUES(5,'REQ-1005','2025-12-12','ул. Примерная, д. 5, кв. 10','10','6','3','Клиент 5','+79160000005',3,2000.0,0.0,300.0,2,1300.0,2.5,'ожидает','обычный','Ремонтные работы','Комментарий к заявке 5','','admin','2025-12-11 22:46:38','2025-12-11 22:46:38',NULL);
INSERT INTO "requests" VALUES(6,'REQ-1006','2025-12-11','ул. Примерная, д. 6, кв. 12','12','7','1','Клиент 6','+79160000006',1,2100.0,0.0,320.0,3,1575.0,2.6,'в работе','высокий','Ремонтные работы','Комментарий к заявке 6','','admin','2025-12-11 22:46:38','2025-12-11 22:46:38',NULL);
INSERT INTO "requests" VALUES(7,'REQ-1007','2025-12-10','ул. Примерная, д. 7, кв. 14','14','8','2','Клиент 7','+79160000007',2,2200.0,0.0,340.0,4,1760.0,2.7,'выполнена','срочный','Ремонтные работы','Комментарий к заявке 7','','admin','2025-12-11 22:46:38','2025-12-11 22:46:38',NULL);
INSERT INTO "requests" VALUES(8,'REQ-1008','2025-12-09','ул. Примерная, д. 8, кв. 16','16','9','3','Клиент 8','+79160000008',3,2300.0,0.0,360.0,1,1610.0,2.8,'отменена','низкий','Ремонтные работы','Комментарий к заявке 8','','admin','2025-12-11 22:46:38','2025-12-11 22:46:38',NULL);
INSERT INTO "requests" VALUES(9,'REQ-1009','2025-12-08','ул. Примерная, д. 9, кв. 18','18','10','1','Клиент 9','+79160000009',1,2400.0,0.0,380.0,2,1560.0,2.9,'не дозвон','обычный','Ремонтные работы','Комментарий к заявке 9','','admin','2025-12-11 22:46:38','2025-12-11 22:46:38',NULL);
INSERT INTO "requests" VALUES(10,'REQ-1010','2025-12-12','ул. Примерная, д. 10, кв. 20','20','1','2','Клиент 10','+79160000010',2,2500.0,0.0,400.0,3,1875.0,3.0,'ожидает','высокий','Ремонтные работы','Комментарий к заявке 10','','admin','2025-12-11 22:46:38','2025-12-11 22:46:38',NULL);
INSERT INTO "requests" VALUES(11,'REQ-1011','2025-12-11','ул. Примерная, д. 11, кв. 22','22','2','3','Клиент 11','+79160000011',3,2600.0,0.0,420.0,4,2080.0,3.1,'в работе','срочный','Ремонтные работы','Комментарий к заявке 11','','admin','2025-12-11 22:46:38','2025-12-11 22:46:38',NULL);
INSERT INTO "requests" VALUES(12,'REQ-1012','2025-12-10','ул. Примерная, д. 12, кв. 24','24','3','1','Клиент 12','+79160000012',1,2700.0,0.0,440.0,1,1890.0,3.2,'выполнена','низкий','Ремонтные работы','Комментарий к заявке 12','','admin','2025-12-11 22:46:38','2025-12-11 22:46:38',NULL);
INSERT INTO "requests" VALUES(13,'REQ-1013','2025-12-09','ул. Примерная, д. 13, кв. 26','26','4','2','Клиент 13','+79160000013',2,2800.0,0.0,460.0,2,1820.0,3.3,'отменена','обычный','Ремонтные работы','Комментарий к заявке 13','','admin','2025-12-11 22:46:38','2025-12-11 22:46:38',NULL);
INSERT INTO "requests" VALUES(14,'REQ-1014','2025-12-08','ул. Примерная, д. 14, кв. 28','28','5','3','Клиент 14','+79160000014',3,2900.0,0.0,480.0,3,2175.0,3.400000000000000356e+00,'не дозвон','высокий','Ремонтные работы','Комментарий к заявке 14','','admin','2025-12-11 22:46:38','2025-12-11 22:46:38',NULL);
INSERT INTO "requests" VALUES(15,'REQ-1015','2025-12-12','ул. Примерная, д. 15, кв. 30','30','6','1','Клиент 15','+79160000015',1,3000.0,0.0,500.0,4,2400.0,3.5,'ожидает','срочный','Ремонтные работы','Комментарий к заявке 15','','admin','2025-12-11 22:46:38','2025-12-11 22:46:38',NULL);
INSERT INTO "requests" VALUES(17,'REQ-1016','2025-12-12','qweqr 2','23','2','1','asdasfasf','+79636024670',1,1000.0,0.0,0.0,1,700.0,0.0,'в работе','обычный','','','','admin','2025-12-11 23:06:42','2025-12-11 23:06:42',NULL);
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
INSERT INTO "status_history" VALUES(1,17,NULL,'в работе','admin','2025-12-11 23:06:42','Создание заявки');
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
INSERT INTO "users" VALUES(1,'admin','admin123','Администратор Системы','+79161230000',1,1,1,1,1,'2025-12-11 22:46:38');
INSERT INTO "users" VALUES(2,'user','user123','Обычный Пользователь','+79161230001',0,1,1,0,1,'2025-12-11 22:46:38');
DELETE FROM "sqlite_sequence";
INSERT INTO "sqlite_sequence" VALUES('users',2);
INSERT INTO "sqlite_sequence" VALUES('masters',4);
INSERT INTO "sqlite_sequence" VALUES('companies',3);
INSERT INTO "sqlite_sequence" VALUES('requests',18);
INSERT INTO "sqlite_sequence" VALUES('status_history',1);
COMMIT;
