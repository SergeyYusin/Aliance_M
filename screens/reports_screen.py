from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivymd.uix.toolbar import MDTopAppBar
from kivymd.uix.button import MDRaisedButton, MDFlatButton, MDTextButton
from kivymd.uix.label import MDLabel
from kivymd.uix.dialog import MDDialog
from kivymd.uix.card import MDCard
from kivymd.uix.menu import MDDropdownMenu
from kivy.metrics import dp
from kivy.properties import ObjectProperty
from datetime import datetime, date, timedelta


class ReportsScreen(Screen):
    """Экран отчетов и экспорта"""

    app = ObjectProperty(None)

    def __init__(self, app=None, **kwargs):
        super().__init__(**kwargs)
        self.name = 'reports'
        self.app = app
        self.build_ui()

    def build_ui(self):
        layout = BoxLayout(orientation='vertical')

        # Панель инструментов
        self.toolbar = MDTopAppBar(
            title="Отчеты и экспорт",
            elevation=4,
            left_action_items=[['arrow-left', self.go_back]]
        )

        # Контент
        content = BoxLayout(orientation='vertical', padding=dp(20), spacing=dp(20))

        # Карточка экспорта заявок
        export_card = self.create_report_card(
            "📋 Экспорт заявок",
            "Экспорт заявок в Excel за выбранный период",
            self.export_requests
        )

        # Карточка статистики
        stats_card = self.create_report_card(
            "📊 Статистика",
            "Просмотр статистики по заявкам и мастерам",
            self.show_statistics
        )

        # Карточка мастеров
        masters_card = self.create_report_card(
            "👷 Экспорт мастеров",
            "Экспорт списка мастеров в Excel",
            self.export_masters
        )

        # Карточка резервного копирования
        backup_card = self.create_report_card(
            "💾 Резервное копирование",
            "Создать резервную копию базы данных",
            self.create_backup
        )

        content.add_widget(export_card)
        content.add_widget(stats_card)
        content.add_widget(masters_card)
        content.add_widget(backup_card)

        # Добавляем ScrollView для прокрутки
        scroll = ScrollView()
        scroll.add_widget(content)

        layout.add_widget(self.toolbar)
        layout.add_widget(scroll)

        self.add_widget(layout)

    def create_report_card(self, title, description, callback):
        """Создать карточку отчета"""
        card = MDCard(
            size_hint_y=None,
            height=dp(120),
            padding=dp(15),
            elevation=2,
            ripple_behavior=True,
            on_release=callback
        )

        layout = BoxLayout(orientation='vertical', spacing=dp(5))

        # Заголовок
        title_label = MDLabel(
            text=title,
            font_style='H6',
            theme_text_color='Primary',
            size_hint_y=None,
            height=dp(30)
        )

        # Описание
        desc_label = MDLabel(
            text=description,
            font_style='Body2',
            theme_text_color='Secondary',
            size_hint_y=None,
            height=dp(40)
        )

        # Кнопка
        button = MDTextButton(
            text="Открыть →",
            theme_text_color='Primary',
            halign='right',
            size_hint_y=None,
            height=dp(30)
        )

        layout.add_widget(title_label)
        layout.add_widget(desc_label)
        layout.add_widget(button)
        card.add_widget(layout)

        return card

    def export_requests(self, *args):
        """Экспорт заявок"""
        if not self.app or not self.app.db:
            return

        # Диалог выбора периода
        period_dialog = MDDialog(
            title="Выберите период",
            type="custom",
            content_cls=PeriodSelectionDialog(),
            buttons=[
                MDFlatButton(
                    text="ОТМЕНА",
                    on_release=lambda x: period_dialog.dismiss()
                ),
                MDRaisedButton(
                    text="ЭКСПОРТ",
                    on_release=lambda x: self.process_export(period_dialog)
                )
            ]
        )
        period_dialog.open()

    def process_export(self, dialog):
        """Обработать экспорт"""
        form = dialog.content_cls

        from utils import DateUtils
        start_date, end_date = DateUtils.get_date_range(form.period_selector.text)

        dialog.dismiss()

        # Получаем заявки за период
        requests = self.app.db.get_requests_by_period(
            start_date.strftime('%Y-%m-%d'),
            end_date.strftime('%Y-%m-%d')
        )

        if not requests:
            self.show_dialog('Информация', 'Нет заявок за выбранный период')
            return

        # Экспорт в Excel
        from utils import ExcelExporter, FileHandler
        import os

        export_dir = FileHandler.get_export_directory()
        filename = FileHandler.generate_filename(
            f'requests_{start_date.strftime("%Y%m%d")}_{end_date.strftime("%Y%m%d")}')
        filepath = os.path.join(export_dir, filename)

        success, message = ExcelExporter.export_requests_to_excel(requests, filepath)

        if success:
            self.show_dialog('Экспорт завершен',
                             f'Экспортировано {len(requests)} заявок\n'
                             f'Файл сохранен:\n{filepath}')
        else:
            self.show_dialog('Ошибка экспорта', message)

    def show_statistics(self, *args):
        """Показать статистику"""
        if not self.app or not self.app.db:
            return

        # Получаем общую статистику
        today = date.today()
        start_of_month = date(today.year, today.month, 1)

        # Статистика за месяц
        requests = self.app.db.get_requests_by_period(
            start_of_month.strftime('%Y-%m-%d'),
            today.strftime('%Y-%m-%d')
        )

        if not requests:
            self.show_dialog('Статистика', 'Нет данных за текущий месяц')
            return

        # Вычисляем статистику
        total_requests = len(requests)
        total_price = sum(float(r.get('price', 0)) for r in requests)
        total_salary = sum(float(r.get('master_salary', 0)) for r in requests)

        status_counts = {}
        for r in requests:
            status = r.get('status', 'неизвестно')
            status_counts[status] = status_counts.get(status, 0) + 1

        # Формируем текст статистики
        stats_text = f"📊 Статистика за {today.strftime('%B %Y')}\n\n"
        stats_text += f"Всего заявок: {total_requests}\n"
        stats_text += f"Общая сумма: {total_price:.2f} руб.\n"
        stats_text += f"Общая зарплата: {total_salary:.2f} руб.\n"
        stats_text += f"Чистая прибыль: {total_price - total_salary:.2f} руб.\n\n"

        stats_text += "По статусам:\n"
        for status, count in status_counts.items():
            stats_text += f"  • {status}: {count}\n"

        # Статистика по мастерам
        masters = self.app.db.get_all_masters(active_only=True)
        if masters:
            stats_text += "\nМастера:\n"
            for master in masters[:5]:  # Показываем первых 5
                master_stats = self.app.db.get_master_stats(
                    master['id'],
                    start_of_month.strftime('%Y-%m-%d'),
                    today.strftime('%Y-%m-%d')
                )
                if master_stats['total_requests'] > 0:
                    stats_text += f"  • {master['full_name']}: {master_stats['total_requests']} заявок, {master_stats['total_salary']:.2f} руб.\n"

        self.show_dialog('Статистика', stats_text)

    def export_masters(self, *args):
        """Экспорт мастеров"""
        if not self.app or not self.app.db:
            return

        masters = self.app.db.get_all_masters(active_only=False)

        if not masters:
            self.show_dialog('Информация', 'Нет данных для экспорта')
            return

        from utils import ExcelExporter, FileHandler
        import os

        export_dir = FileHandler.get_export_directory()
        filename = FileHandler.generate_filename('masters')
        filepath = os.path.join(export_dir, filename)

        success, message = ExcelExporter.export_masters_to_excel(masters, filepath)

        if success:
            self.show_dialog('Экспорт завершен', f'Экспортировано {len(masters)} мастеров\nФайл сохранен:\n{filepath}')
        else:
            self.show_dialog('Ошибка экспорта', message)

    def create_backup(self, *args):
        """Создать резервную копию БД"""
        import shutil
        import os

        db_file = 'service_requests.db'
        if not os.path.exists(db_file):
            self.show_dialog('Ошибка', 'База данных не найдена')
            return

        from utils import FileHandler
        backup_dir = FileHandler.get_backup_directory()

        # Генерируем имя файла с датой
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_file = os.path.join(backup_dir, f'db_backup_{timestamp}.db')

        try:
            # Копируем файл БД
            shutil.copy2(db_file, backup_file)

            # Также создаем SQL дамп
            import sqlite3
            conn = sqlite3.connect(db_file)
            dump_file = os.path.join(backup_dir, f'db_dump_{timestamp}.sql')

            with open(dump_file, 'w', encoding='utf-8') as f:
                for line in conn.iterdump():
                    f.write(f'{line}\n')

            conn.close()

            self.show_dialog('Резервная копия создана',
                             f'Созданы файлы:\n'
                             f'• {backup_file}\n'
                             f'• {dump_file}\n\n'
                             f'Всего резервных копий: {len(os.listdir(backup_dir)) // 2}')

        except Exception as e:
            self.show_dialog('Ошибка', f'Не удалось создать резервную копию: {str(e)}')

    def show_dialog(self, title, text):
        """Показать диалоговое окно"""
        dialog = MDDialog(
            title=title,
            text=text,
            buttons=[
                MDFlatButton(
                    text='OK',
                    on_release=lambda x: dialog.dismiss()
                )
            ]
        )
        dialog.open()

    def go_back(self, *args):
        """Вернуться назад"""
        self.app.switch_screen('main')


class PeriodSelectionDialog(BoxLayout):
    """Диалог выбора периода"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.spacing = dp(15)
        self.padding = dp(20)
        self.size_hint_y = None
        self.height = dp(200)

        from kivymd.uix.label import MDLabel
        from kivymd.uix.menu import MDDropdownMenu

        label = MDLabel(
            text="Выберите период для экспорта:",
            theme_text_color='Primary',
            size_hint_y=None,
            height=dp(30)
        )

        self.period_selector = MDTextButton(
            text="Сегодня",
            theme_text_color='Primary',
            size_hint_y=None,
            height=dp(40)
        )

        # Создаем меню выбора периода
        self.period_menu = None
        self.setup_period_menu()

        self.period_selector.bind(on_release=self.open_period_menu)

        self.add_widget(label)
        self.add_widget(self.period_selector)

    def setup_period_menu(self):
        """Настроить меню выбора периода"""
        periods = [
            ("Сегодня", "today"),
            ("Вчера", "yesterday"),
            ("Текущая неделя", "week"),
            ("Текущий месяц", "month"),
            ("Прошлый месяц", "last_month"),
            ("Текущий год", "year")
        ]

        menu_items = []
        for period_name, period_value in periods:
            menu_items.append({
                "viewclass": "OneLineListItem",
                "text": period_name,
                "height": dp(40),
                "on_release": lambda x=period_name: self.select_period(x)
            })

        self.period_menu = MDDropdownMenu(
            caller=self.period_selector,
            items=menu_items,
            width=dp(200),
            max_height=dp(200)
        )

    def open_period_menu(self, *args):
        """Открыть меню выбора периода"""
        self.period_menu.open()

    def select_period(self, period_name):
        """Выбрать период"""
        self.period_selector.text = period_name
        self.period_menu.dismiss()