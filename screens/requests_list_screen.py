# screens/requests_list_screen.py
from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivymd.uix.toolbar import MDTopAppBar
from kivymd.uix.button import MDRaisedButton, MDFlatButton, MDIconButton
from kivymd.uix.label import MDLabel
from kivymd.uix.dialog import MDDialog
from kivymd.uix.card import MDCard
from kivy.metrics import dp
from kivy.properties import ObjectProperty
from datetime import datetime


class RequestsListScreen(Screen):
    app = ObjectProperty(None)

    def __init__(self, app=None, **kwargs):
        super().__init__(**kwargs)
        self.name = 'requests_list'
        self.app = app
        self.build_ui()

    def build_ui(self):
        layout = BoxLayout(orientation='vertical')

        # Панель инструментов
        self.toolbar = MDTopAppBar(
            title="Список заявок",
            elevation=4,
            left_action_items=[['arrow-left', self.go_back]],
            right_action_items=[
                ['refresh', self.load_requests],
                ['plus', self.add_request]
            ]
        )

        # Список
        self.scroll_view = ScrollView()
        self.requests_grid = GridLayout(cols=1, spacing=dp(10), padding=dp(10), size_hint_y=None)
        self.requests_grid.bind(minimum_height=self.requests_grid.setter('height'))
        self.scroll_view.add_widget(self.requests_grid)

        layout.add_widget(self.toolbar)
        layout.add_widget(self.scroll_view)
        self.add_widget(layout)

    def on_enter(self):
        """При входе на экран"""
        self.load_requests()

    def load_requests(self, *args):
        """Загрузить заявки"""
        self.requests_grid.clear_widgets()

        if not self.app or not self.app.db:
            return

        # Получаем заявки
        cursor = self.app.db.conn.cursor()
        cursor.execute('''
            SELECT r.*, m.full_name as master_name, c.name as company_name
            FROM requests r
            LEFT JOIN masters m ON r.master_id = m.id
            LEFT JOIN companies c ON r.company_id = c.id
            ORDER BY r.request_date DESC, r.created_at DESC
        ''')

        requests = cursor.fetchall()

        if not requests:
            self.requests_grid.add_widget(MDLabel(
                text="Заявок не найдено",
                halign='center',
                theme_text_color='Secondary'
            ))
            return

        for req in requests:
            req_dict = dict(req)
            card = self.create_request_card(req_dict)
            self.requests_grid.add_widget(card)

    def create_request_card(self, request):
        """Создать карточку заявки"""
        card = MDCard(
            size_hint_y=None,
            height=dp(120),
            padding=dp(15),
            elevation=2,
            on_release=lambda x, r=request: self.edit_request(r['id'])
        )

        layout = BoxLayout(orientation='vertical', spacing=dp(5))

        # Верхняя строка
        top_row = BoxLayout(size_hint_y=None, height=dp(30))
        top_row.add_widget(MDLabel(
            text=f"№{request.get('request_number', '')}",
            font_style='Subtitle1',
            theme_text_color='Primary'
        ))

        status_color = self.get_status_color(request.get('status', ''))
        top_row.add_widget(MDLabel(
            text=request.get('status', '').upper(),
            theme_text_color='Custom',
            text_color=status_color,
            halign='right',
            bold=True
        ))

        # Средняя строка
        middle_row = BoxLayout(size_hint_y=None, height=dp(25))
        middle_row.add_widget(MDLabel(
            text=request.get('client_name', ''),
            font_style='Body1',
            theme_text_color='Secondary'
        ))
        middle_row.add_widget(MDLabel(
            text=f"💰 {request.get('price', 0)} руб.",
            font_style='Body2',
            theme_text_color='Primary',
            halign='right'
        ))

        # Нижняя строка
        bottom_row = BoxLayout(size_hint_y=None, height=dp(25))
        bottom_row.add_widget(MDLabel(
            text=request.get('address', ''),
            font_style='Caption',
            theme_text_color='Secondary'
        ))
        bottom_row.add_widget(MDLabel(
            text=f"👷 {request.get('master_name', 'Не назначен')}",
            font_style='Caption',
            theme_text_color='Secondary',
            halign='right'
        ))

        layout.add_widget(top_row)
        layout.add_widget(middle_row)
        layout.add_widget(bottom_row)
        card.add_widget(layout)

        return card

    def get_status_color(self, status):
        """Получить цвет статуса"""
        colors = {
            'ожидает': (1, 0.6, 0, 1),  # оранжевый
            'в работе': (0.2, 0.5, 1, 1),  # синий
            'выполнена': (0, 0.7, 0, 1),  # зеленый
            'отменена': (1, 0.2, 0.2, 1),  # красный
            'не дозвон': (0.5, 0.5, 0.5, 1)  # серый
        }
        return colors.get(status, (0.5, 0.5, 0.5, 1))

    def edit_request(self, request_id):
        """Редактировать заявку"""
        if self.app:
            self.app.switch_screen('request', mode='edit', request_id=request_id)

    def add_request(self, *args):
        """Добавить заявку"""
        if self.app:
            self.app.switch_screen('request', mode='add', request_id=None)

    def go_back(self, *args):
        """Вернуться назад"""
        self.app.switch_screen('main')