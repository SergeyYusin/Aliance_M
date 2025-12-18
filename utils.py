import os
import json
from datetime import datetime, date, timedelta
from typing import List, Dict, Optional, Tuple
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter


class ExcelExporter:
    """Класс для экспорта данных в Excel"""

    @staticmethod
    def export_requests_to_excel(requests: List[Dict], file_path: str) -> Tuple[bool, str]:
        """Экспорт заявок в Excel"""
        try:
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Заявки"

            # Стили
            header_font = Font(bold=True, color="FFFFFF")
            header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
            header_alignment = Alignment(horizontal="center", vertical="center")
            thin_border = Border(
                left=Side(style='thin'),
                right=Side(style='thin'),
                top=Side(style='thin'),
                bottom=Side(style='thin')
            )

            # Заголовки
            headers = [
                "ID", "Номер заявки", "Дата", "Адрес", "Квартира", "Этаж", "Подъезд",
                "Клиент", "Телефон", "УК", "Тип работ", "Приоритет", "Статус",
                "Цена", "Аванс", "Материалы", "Мастер", "Зарплата", "Часы",
                "Комментарий", "Результат", "Создал", "Создано"
            ]

            for col_num, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col_num, value=header)
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = header_alignment
                cell.border = thin_border

            # Данные
            for row_num, req in enumerate(requests, 2):
                ws.cell(row=row_num, column=1, value=req.get('id'))
                ws.cell(row=row_num, column=2, value=req.get('request_number'))

                # Дата
                if req.get('request_date'):
                    if isinstance(req['request_date'], str):
                        ws.cell(row=row_num, column=3, value=req['request_date'])
                    else:
                        ws.cell(row=row_num, column=3, value=req['request_date'].strftime('%d.%m.%Y'))

                ws.cell(row=row_num, column=4, value=req.get('address'))
                ws.cell(row=row_num, column=5, value=req.get('apartment'))
                ws.cell(row=row_num, column=6, value=req.get('floor'))
                ws.cell(row=row_num, column=7, value=req.get('entrance'))
                ws.cell(row=row_num, column=8, value=req.get('client_name'))
                ws.cell(row=row_num, column=9, value=req.get('client_phone'))
                ws.cell(row=row_num, column=10, value=req.get('company_name'))
                ws.cell(row=row_num, column=11, value=req.get('work_type'))
                ws.cell(row=row_num, column=12, value=req.get('priority'))
                ws.cell(row=row_num, column=13, value=req.get('status'))
                ws.cell(row=row_num, column=14, value=float(req.get('price', 0)))
                ws.cell(row=row_num, column=15, value=float(req.get('prepayment', 0)))
                ws.cell(row=row_num, column=16, value=float(req.get('materials_cost', 0)))
                ws.cell(row=row_num, column=17, value=req.get('master_name'))
                ws.cell(row=row_num, column=18, value=float(req.get('master_salary', 0)))
                ws.cell(row=row_num, column=19, value=float(req.get('work_hours', 0)))
                ws.cell(row=row_num, column=20, value=req.get('comment'))
                ws.cell(row=row_num, column=21, value=req.get('result_comment'))
                ws.cell(row=row_num, column=22, value=req.get('created_by'))

                # Время создания
                if req.get('created_at'):
                    if isinstance(req['created_at'], str):
                        ws.cell(row=row_num, column=23, value=req['created_at'])
                    else:
                        ws.cell(row=row_num, column=23, value=req['created_at'].strftime('%d.%m.%Y %H:%M'))

            # Автонастройка ширины столбцов
            for column in ws.columns:
                max_length = 0
                column_letter = get_column_letter(column[0].column)

                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass

                adjusted_width = min(max_length + 2, 50)
                ws.column_dimensions[column_letter].width = adjusted_width

            # Добавляем форматирование
            for row in ws.iter_rows(min_row=2, max_row=len(requests) + 1, min_col=1, max_col=23):
                for cell in row:
                    cell.border = thin_border
                    if cell.column in [14, 15, 16, 18, 19]:  # Числовые колонки
                        cell.number_format = '#,##0.00'

            # Создаем лист с итогами
            ws2 = wb.create_sheet("Итоги")

            # Итоги по статусам
            status_totals = {}
            for req in requests:
                status = req.get('status', 'неизвестно')
                price = float(req.get('price', 0))
                if status not in status_totals:
                    status_totals[status] = {'count': 0, 'total': 0}
                status_totals[status]['count'] += 1
                status_totals[status]['total'] += price

            ws2.cell(row=1, column=1, value="Статус")
            ws2.cell(row=1, column=2, value="Количество")
            ws2.cell(row=1, column=3, value="Сумма")

            row_num = 2
            for status, data in status_totals.items():
                ws2.cell(row=row_num, column=1, value=status)
                ws2.cell(row=row_num, column=2, value=data['count'])
                ws2.cell(row=row_num, column=3, value=data['total'])
                row_num += 1

            # Сохраняем файл
            wb.save(file_path)
            return True, "Файл успешно сохранен"

        except Exception as e:
            return False, f"Ошибка экспорта: {str(e)}"

    @staticmethod
    def export_masters_to_excel(masters: List[Dict], file_path: str) -> Tuple[bool, str]:
        """Экспорт мастеров в Excel"""
        try:
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Мастера"

            headers = ["ID", "ФИО", "Телефон", "Специальность", "Процент", "Ставка/час", "Активен", "Примечания"]

            for col_num, header in enumerate(headers, 1):
                ws.cell(row=1, column=col_num, value=header)

            for row_num, master in enumerate(masters, 2):
                ws.cell(row=row_num, column=1, value=master.get('id'))
                ws.cell(row=row_num, column=2, value=master.get('full_name'))
                ws.cell(row=row_num, column=3, value=master.get('phone'))
                ws.cell(row=row_num, column=4, value=master.get('specialty'))
                ws.cell(row=row_num, column=5, value=float(master.get('salary_percent', 0)))
                ws.cell(row=row_num, column=6, value=float(master.get('hourly_rate', 0)))
                ws.cell(row=row_num, column=7, value="Да" if master.get('is_active') else "Нет")
                ws.cell(row=row_num, column=8, value=master.get('notes', ''))

            # Автонастройка ширины
            for column in ws.columns:
                max_length = 0
                column_letter = get_column_letter(column[0].column)
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 30)
                ws.column_dimensions[column_letter].width = adjusted_width

            wb.save(file_path)
            return True, "Файл успешно сохранен"

        except Exception as e:
            return False, f"Ошибка экспорта: {str(e)}"


class DateUtils:
    """Утилиты для работы с датами"""

    @staticmethod
    def get_date_range(period: str = 'today') -> Tuple[date, date]:
        """Получить диапазон дат для периода"""
        today = date.today()

        if period == 'today':
            return today, today
        elif period == 'yesterday':
            yesterday = today - timedelta(days=1)
            return yesterday, yesterday
        elif period == 'week':
            start = today - timedelta(days=today.weekday())
            return start, today
        elif period == 'month':
            start = date(today.year, today.month, 1)
            return start, today
        elif period == 'last_month':
            if today.month == 1:
                start = date(today.year - 1, 12, 1)
                end = date(today.year - 1, 12, 31)
            else:
                start = date(today.year, today.month - 1, 1)
                end = date(today.year, today.month, 1) - timedelta(days=1)
            return start, end
        elif period == 'year':
            start = date(today.year, 1, 1)
            return start, today
        else:
            return today, today

    @staticmethod
    def format_date_range(start_date: date, end_date: date) -> str:
        """Форматировать диапазон дат"""
        if start_date == end_date:
            return start_date.strftime('%d.%m.%Y')
        else:
            return f"{start_date.strftime('%d.%m.%Y')} - {end_date.strftime('%d.%m.%Y')}"

    @staticmethod
    def get_month_name(month_num: int) -> str:
        """Получить название месяца"""
        months = [
            'Январь', 'Февраль', 'Март', 'Апрель', 'Май', 'Июнь',
            'Июль', 'Август', 'Сентябрь', 'Октябрь', 'Ноябрь', 'Декабрь'
        ]
        return months[month_num - 1] if 1 <= month_num <= 12 else ''

    @staticmethod
    def get_week_days(start_date: date) -> List[date]:
        """Получить дни недели начиная с даты"""
        return [start_date + timedelta(days=i) for i in range(7)]


class Validation:
    """Класс для валидации данных"""

    @staticmethod
    def validate_phone(phone: str) -> bool:
        """Валидация номера телефона"""
        import re
        pattern = r'^\+?[78][-\s]?\(?\d{3}\)?[-\s]?\d{3}[-\s]?\d{2}[-\s]?\d{2}$'
        return bool(re.match(pattern, phone)) if phone else True

    @staticmethod
    def validate_email(email: str) -> bool:
        """Валидация email"""
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email)) if email else True

    @staticmethod
    def validate_price(price: str) -> Tuple[bool, float]:
        """Валидация цены"""
        try:
            price_float = float(price)
            if price_float >= 0:
                return True, price_float
            return False, 0.0
        except:
            return False, 0.0

    @staticmethod
    def validate_date(date_str: str) -> Tuple[bool, Optional[date]]:
        """Валидация даты"""
        try:
            # Пробуем разные форматы
            formats = ['%d.%m.%Y', '%Y-%m-%d', '%d/%m/%Y', '%d-%m-%Y']
            for fmt in formats:
                try:
                    dt = datetime.strptime(date_str, fmt).date()
                    return True, dt
                except:
                    continue
            return False, None
        except:
            return False, None


class FileHandler:
    """Класс для работы с файлами"""

    @staticmethod
    def ensure_directory(directory: str):
        """Создать директорию если не существует"""
        if not os.path.exists(directory):
            os.makedirs(directory)

    @staticmethod
    def get_export_directory() -> str:
        """Получить директорию для экспорта"""
        export_dir = os.path.join(os.getcwd(), 'exports')
        FileHandler.ensure_directory(export_dir)
        return export_dir

    @staticmethod
    def get_backup_directory() -> str:
        """Получить директорию для бэкапов"""
        backup_dir = os.path.join(os.getcwd(), 'backups')
        FileHandler.ensure_directory(backup_dir)
        return backup_dir

    @staticmethod
    def generate_filename(prefix: str, extension: str = 'xlsx') -> str:
        """Сгенерировать имя файла"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        return f"{prefix}_{timestamp}.{extension}"