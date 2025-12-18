
from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivymd.uix.toolbar import MDTopAppBar
from kivymd.uix.button import MDRaisedButton, MDFlatButton
from kivymd.uix.label import MDLabel
from kivymd.uix.dialog import MDDialog
from kivymd.uix.card import MDCard
from kivymd.uix.list import MDList, OneLineListItem
from kivymd.uix.textfield import MDTextField  # Добавлено
from kivy.uix.scrollview import ScrollView
from kivy.properties import ObjectProperty
from kivy.metrics import dp
from datetime import datetime


class MainScreen(Screen):
    """Главный экран"""

    app = ObjectProperty(None)

    def __init__(self, app=None, **kwargs):
        super().__init__(**kwargs)
        self.name = 'main'
        self.app = app
        self.build_ui()

    def build_ui(self):
        layout = BoxLayout(orientation='vertical')

        # Панель инструментов
        toolbar = MDTopAppBar(
            title="Главный экран",
            left_action_items=[['logout', self.logout]],
            right_action_items=[
                ['refresh', self.refresh_screen],
                ['help', self.show_help]
            ]
        )

        # Контент с прокруткой
        scroll = ScrollView()
        content = BoxLayout(
            orientation='vertical',
            padding=[dp(20), dp(10), dp(20), dp(10)],
            spacing=dp(15),
            size_hint_y=None
        )
        content.bind(minimum_height=content.setter('height'))

        # Заголовок и информация о пользователе
        welcome_card = MDCard(
            size_hint_y=None,
            height=dp(120),
            padding=dp(15),
            elevation=2
        )

        welcome_layout = BoxLayout(orientation='vertical', spacing=dp(5))

        if self.app and self.app.current_user:
            username = self.app.current_user.get('username', 'Гость')
            full_name = self.app.current_user.get('full_name', '')

            welcome_label = MDLabel(
                text=f"👋 Добро пожаловать, {full_name or username}!",
                font_style='H5',
                theme_text_color='Primary',
                size_hint_y=None,
                height=dp(30)
            )

            role_text = "Администратор" if self.app.current_user.get('is_admin') else "Пользователь"
            if username == 'master':
                role_text = "Мастер"

            role_label = MDLabel(
                text=f"Роль: {role_text}",
                font_style='Body2',
                theme_text_color='Secondary',
                size_hint_y=None,
                height=dp(25)
            )

            welcome_layout.add_widget(welcome_label)
            welcome_layout.add_widget(role_label)

            # Отладочная информация
            debug_label = MDLabel(
                text=f"Логин: {username} | ID: {self.app.current_user.get('id', 'N/A')}",
                font_style='Caption',
                theme_text_color='Hint',
                size_hint_y=None,
                height=dp(20)
            )
            welcome_layout.add_widget(debug_label)

        welcome_card.add_widget(welcome_layout)
        content.add_widget(welcome_card)

        # Блок управления заявками
        requests_card = MDCard(
            size_hint_y=None,
            height=dp(180),
            padding=dp(15),
            elevation=2
        )

        requests_layout = BoxLayout(orientation='vertical', spacing=dp(10))
        requests_title = MDLabel(
            text="📋 Управление заявками",
            font_style='H6',
            theme_text_color='Primary',
            size_hint_y=None,
            height=dp(30)
        )
        requests_layout.add_widget(requests_title)

        # Кнопки для заявок
        btn1 = MDRaisedButton(
            text="➕ Создать новую заявку",
            on_release=self.add_request,
            size_hint_y=None,
            height=dp(40)
        )

        btn2 = MDRaisedButton(
            text="📋 Просмотреть все заявки",
            on_release=self.view_all_requests,
            size_hint_y=None,
            height=dp(40)
        )

        btn3 = MDRaisedButton(
            text="🔎 Поиск заявок",
            on_release=self.search_requests,
            size_hint_y=None,
            height=dp(40)
        )

        requests_layout.add_widget(btn1)
        requests_layout.add_widget(btn2)
        requests_layout.add_widget(btn3)
        requests_card.add_widget(requests_layout)
        content.add_widget(requests_card)

        # Блок мастеров
        masters_card = MDCard(
            size_hint_y=None,
            height=dp(130),
            padding=dp(15),
            elevation=2
        )

        masters_layout = BoxLayout(orientation='vertical', spacing=dp(10))
        masters_title = MDLabel(
            text="👷 Управление мастерами",
            font_style='H6',
            theme_text_color='Primary',
            size_hint_y=None,
            height=dp(30)
        )
        masters_layout.add_widget(masters_title)

        # Кнопки для мастеров
        masters_btn = MDRaisedButton(
            text="👥 Список мастеров",
            on_release=self.show_masters,
            size_hint_y=None,
            height=dp(40)
        )

        # Кнопка панели мастера
        master_dashboard_btn = MDRaisedButton(
            text="🔧 Панель мастера",
            on_release=self.show_master_dashboard,
            size_hint_y=None,
            height=dp(40),
            md_bg_color=(0.3, 0.5, 0.8, 1)
        )

        masters_layout.add_widget(masters_btn)
        masters_layout.add_widget(master_dashboard_btn)
        masters_card.add_widget(masters_layout)
        content.add_widget(masters_card)

        # Блок отчетов и настроек
        tools_card = MDCard(
            size_hint_y=None,
            height=dp(130),
            padding=dp(15),
            elevation=2
        )

        tools_layout = BoxLayout(orientation='vertical', spacing=dp(10))
        tools_title = MDLabel(
            text="⚙️ Инструменты",
            font_style='H6',
            theme_text_color='Primary',
            size_hint_y=None,
            height=dp(30)
        )
        tools_layout.add_widget(tools_title)

        # Кнопки отчетов и настроек
        reports_btn = MDRaisedButton(
            text="📊 Отчеты и экспорт",
            on_release=self.show_reports,
            size_hint_y=None,
            height=dp(40)
        )

        settings_btn = MDRaisedButton(
            text="⚙️ Настройки",
            on_release=self.show_settings,
            size_hint_y=None,
            height=dp(40)
        )

        tools_layout.add_widget(reports_btn)
        tools_layout.add_widget(settings_btn)
        tools_card.add_widget(tools_layout)
        content.add_widget(tools_card)

        # Статистика (если есть данные)
        if self.app and self.app.db:
            stats = self.get_today_stats()
            if stats['total'] > 0:
                stats_card = MDCard(
                    size_hint_y=None,
                    height=dp(100),
                    padding=dp(15),
                    elevation=2
                )

                stats_layout = BoxLayout(orientation='vertical', spacing=dp(5))
                stats_title = MDLabel(
                    text="📈 Сегодня",
                    font_style='H6',
                    theme_text_color='Primary',
                    size_hint_y=None,
                    height=dp(25)
                )

                stats_text = MDLabel(
                    text=f"Заявок: {stats['total']} | Выполнено: {stats['completed']}\n"
                         f"В работе: {stats['in_progress']} | Ожидает: {stats['pending']}",
                    font_style='Body2',
                    theme_text_color='Secondary',
                    size_hint_y=None,
                    height=dp(50)
                )

                stats_layout.add_widget(stats_title)
                stats_layout.add_widget(stats_text)
                stats_card.add_widget(stats_layout)
                content.add_widget(stats_card)

        scroll.add_widget(content)
        layout.add_widget(toolbar)
        layout.add_widget(scroll)

        self.add_widget(layout)

    def get_today_stats(self):
        """Получить статистику за сегодня"""
        try:
            today = datetime.now().strftime('%Y-%m-%d')
            cursor = self.app.db.conn.cursor()
            cursor.execute('''
                SELECT 
                    COUNT(*) as total,
                    COUNT(CASE WHEN status = 'выполнена' THEN 1 END) as completed,
                    COUNT(CASE WHEN status = 'в работе' THEN 1 END) as in_progress,
                    COUNT(CASE WHEN status = 'ожидает' THEN 1 END) as pending
                FROM requests 
                WHERE request_date = ?
            ''', (today,))

            result = cursor.fetchone()
            if result:
                return {
                    'total': result['total'] or 0,
                    'completed': result['completed'] or 0,
                    'in_progress': result['in_progress'] or 0,
                    'pending': result['pending'] or 0
                }
        except:
            pass
        return {'total': 0, 'completed': 0, 'in_progress': 0, 'pending': 0}

    def add_request(self, *args):
        """Добавить новую заявку"""
        if self.app and self.app.current_user:
            # Проверяем права пользователя
            if self.app.current_user.get('can_create') or self.app.current_user.get('is_admin'):
                # Переходим на экран создания заявки
                request_screen = self.app.sm.get_screen('request')
                request_screen.mode = 'add'
                request_screen.request_id = None
                self.app.switch_screen('request')
            else:
                self.show_dialog("Нет прав", "У вас нет прав для создания заявок")
        else:
            self.show_dialog("Ошибка", "Сначала войдите в систему")

    def view_all_requests(self, *args):
        """Просмотреть все заявки - УПРОЩЕННАЯ РАБОЧАЯ ВЕРСИЯ"""
        if not self.app or not self.app.db:
            self.show_dialog("Ошибка", "Нет подключения к базе данных")
            return

        try:
            cursor = self.app.db.conn.cursor()
            cursor.execute('''
                SELECT r.*, m.full_name as master_name, c.name as company_name
                FROM requests r
                LEFT JOIN masters m ON r.master_id = m.id
                LEFT JOIN companies c ON r.company_id = c.id
                ORDER BY r.request_date DESC, r.created_at DESC
                LIMIT 50
            ''')

            requests = cursor.fetchall()

            if not requests:
                self.show_dialog("Заявки", "Заявок не найдено")
                return

            # Создаем диалог со списком заявок
            dialog_content = BoxLayout(orientation='vertical', spacing=dp(10))

            # Информация о количестве
            info_label = MDLabel(
                text=f"Всего заявок: {len(requests)}\n(показано последние 50)",
                halign='center',
                theme_text_color='Primary',
                size_hint_y=None,
                height=dp(60)
            )

            scroll = ScrollView()
            list_view = MDList()

            for req in requests:
                req_dict = dict(req)

                # Форматируем дату
                request_date = req_dict.get('request_date', '')
                if isinstance(request_date, str):
                    date_display = request_date
                else:
                    try:
                        date_display = request_date.strftime('%d.%m.%Y')
                    except:
                        date_display = str(request_date)

                item_text = f"№{req_dict.get('request_number', '')} - {req_dict.get('client_name', '')}"
                secondary_text = f"{date_display} | {req_dict.get('address', '')}"

                item = OneLineListItem(
                    text=item_text,
                    secondary_text=secondary_text,
                    on_release=lambda x, r=req_dict: self.edit_request(r['id'])
                )
                list_view.add_widget(item)

            scroll.add_widget(list_view)
            dialog_content.add_widget(info_label)
            dialog_content.add_widget(scroll)

            dialog = MDDialog(
                title=f"Все заявки",
                type="custom",
                content_cls=dialog_content,
                buttons=[
                    MDFlatButton(
                        text="Закрыть",
                        on_release=lambda x: dialog.dismiss()
                    ),
                    MDRaisedButton(
                        text="Создать новую",
                        on_release=lambda x: (dialog.dismiss(), self.add_request())
                    )
                ],
                size_hint=(0.9, 0.8)
            )
            dialog.open()

        except Exception as e:
            self.show_dialog("Ошибка", f"Не удалось загрузить заявки: {str(e)}")

    def search_requests(self, *args):
        """Поиск заявок - УПРОЩЕННАЯ РАБОЧАЯ ВЕРСИЯ"""
        # Создаем простой диалог поиска
        dialog_content = BoxLayout(
            orientation='vertical',
            spacing=dp(15),
            padding=dp(20),
            size_hint_y=None,
            height=dp(180)
        )

        # Поле поиска
        search_field = MDTextField(
            hint_text="Введите текст для поиска...",
            mode='rectangle',
            multiline=False
        )

        dialog_content.add_widget(MDLabel(
            text="🔍 Поиск заявок",
            theme_text_color='Primary',
            size_hint_y=None,
            height=dp(30)
        ))
        dialog_content.add_widget(search_field)

        dialog = MDDialog(
            title="Поиск",
            type="custom",
            content_cls=dialog_content,
            buttons=[
                MDFlatButton(
                    text="Отмена",
                    on_release=lambda x: dialog.dismiss()
                ),
                MDRaisedButton(
                    text="Найти",
                    on_release=lambda x: self.perform_search(dialog, search_field.text)
                )
            ]
        )
        dialog.open()

    def perform_search(self, dialog, search_text):
        """Выполнить поиск"""
        dialog.dismiss()

        if not search_text.strip():
            self.show_dialog("Ошибка", "Введите текст для поиска")
            return

        if not self.app or not self.app.db:
            self.show_dialog("Ошибка", "Нет подключения к базе данных")
            return

        try:
            # Используем функцию поиска из базы данных
            results = self.app.db.search_requests(search_text.strip(), 'all')

            if not results:
                self.show_dialog("Результаты поиска",
                                 f"По запросу '{search_text}' ничего не найдено")
                return

            # Показываем результаты
            self.show_search_results(results, search_text)

        except Exception as e:
            self.show_dialog("Ошибка", f"Ошибка при поиске: {str(e)}")

    def show_search_results(self, requests, search_text):
        """Показать результаты поиска"""
        dialog_content = BoxLayout(orientation='vertical', spacing=dp(10))

        # Информация о количестве
        info_label = MDLabel(
            text=f"Найдено заявок: {len(requests)}",
            halign='center',
            theme_text_color='Primary',
            size_hint_y=None,
            height=dp(40)
        )

        scroll = ScrollView()
        list_view = MDList()

        for req in requests:
            req_dict = dict(req)

            # Форматируем дату
            request_date = req_dict.get('request_date', '')
            if isinstance(request_date, str):
                date_display = request_date
            else:
                try:
                    date_display = request_date.strftime('%d.%m.%Y')
                except:
                    date_display = str(request_date)

            item_text = f"№{req_dict.get('request_number', '')} - {req_dict.get('client_name', '')}"
            secondary_text = f"{date_display} | {req_dict.get('address', '')}"

            item = OneLineListItem(
                text=item_text,
                secondary_text=secondary_text,
                on_release=lambda x, r=req_dict: self.edit_request(r['id'])
            )
            list_view.add_widget(item)

        scroll.add_widget(list_view)
        dialog_content.add_widget(info_label)
        dialog_content.add_widget(scroll)

        dialog = MDDialog(
            title=f"Результаты поиска: '{search_text}'",
            type="custom",
            content_cls=dialog_content,
            buttons=[
                MDFlatButton(
                    text="Закрыть",
                    on_release=lambda x: dialog.dismiss()
                ),
                MDRaisedButton(
                    text="Новый поиск",
                    on_release=lambda x: (dialog.dismiss(), self.search_requests())
                )
            ],
            size_hint=(0.9, 0.8)
        )
        dialog.open()

    def edit_request(self, request_id):
        """Редактировать заявку"""
        if self.app and self.app.current_user:
            # Проверяем права пользователя
            if self.app.current_user.get('can_edit') or self.app.current_user.get('is_admin'):
                # Переходим на экран редактирования заявки
                print(f"Открываем заявку #{request_id} для редактирования")
                request_screen = self.app.sm.get_screen('request')
                request_screen.mode = 'edit'
                request_screen.request_id = request_id
                request_screen.load_request_data(request_id)  # Загружаем данные
                self.app.switch_screen('request')
            else:
                self.show_dialog("Нет прав", "У вас нет прав для редактирования заявок")

    def show_master_dashboard(self, *args):
        """Показать панель мастера"""
        if self.app:
            self.app.switch_screen('master')

    def show_masters(self, *args):
        """Показать экран мастеров"""
        self.app.switch_screen('masters')

    def show_reports(self, *args):
        """Показать отчеты"""
        self.app.switch_screen('reports')

    def show_settings(self, *args):
        """Показать настройки"""
        self.app.switch_screen('settings')

    def logout(self, *args):
        """Выйти из системы"""
        if self.app:
            self.app.logout()

    def refresh_screen(self, *args):
        """Обновить экран"""
        # Перестроим UI
        self.clear_widgets()
        self.build_ui()

    def show_help(self, *args):
        """Показать справку"""
        help_text = """📱 Управление заявками v2.0

Основные функции:
1. 📋 Создание и редактирование заявок
2. 👷 Назначение мастеров
3. 📊 Отчеты и экспорт данных
4. ⚙️ Настройки системы

Тестовые аккаунты:
• admin / admin123 (администратор)
• user / user123 (пользователь)
• master / master123 (мастер)

Для работы с панелью мастера
используйте кнопку "🔧 Панель мастера"
        """

        self.show_dialog("Справка", help_text)

    def show_dialog(self, title, text):
        """Показать диалоговое окно"""
        dialog = MDDialog(
            title=title,
            text=text,
            buttons=[
                MDRaisedButton(
                    text='OK',
                    on_release=lambda x: dialog.dismiss()
                )
            ]
        )
        dialog.open()