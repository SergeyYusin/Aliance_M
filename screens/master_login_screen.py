# screens/master_login_screen.py
from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivymd.uix.button import MDRaisedButton, MDFlatButton
from kivymd.uix.label import MDLabel
from kivymd.uix.dialog import MDDialog
from kivy.metrics import dp
from kivy.properties import ObjectProperty


class MasterLoginScreen(Screen):
    app = ObjectProperty(None)

    def __init__(self, app=None, **kwargs):
        super().__init__(**kwargs)
        self.name = 'master_login'
        self.app = app
        self.build_ui()

    def build_ui(self):
        layout = BoxLayout(
            orientation='vertical',
            padding=[dp(40), dp(100), dp(40), dp(100)],
            spacing=dp(20)
        )

        title = MDLabel(
            text='🔧 Панель мастера',
            font_style='H4',
            halign='center',
            theme_text_color='Primary'
        )

        subtitle = MDLabel(
            text='Вход для мастеров',
            font_style='Subtitle1',
            halign='center',
            theme_text_color='Secondary'
        )

        # Список мастеров для выбора
        masters_label = MDLabel(
            text='Выберите мастера:',
            halign='center',
            theme_text_color='Primary',
            size_hint_y=None,
            height=dp(40)
        )

        layout.add_widget(title)
        layout.add_widget(subtitle)
        layout.add_widget(masters_label)

        # Кнопки мастеров
        if self.app and self.app.db:
            masters = self.app.db.get_all_masters(active_only=True)

            if masters:
                for master in masters:
                    master_btn = MDRaisedButton(
                        text=f"{master['full_name']} ({master.get('specialty', 'Универсал')})",
                        size_hint_x=0.8,
                        pos_hint={'center_x': 0.5},
                        on_release=lambda x, m=master: self.login_as_master(m)
                    )
                    layout.add_widget(master_btn)
            else:
                no_masters_label = MDLabel(
                    text='Мастеров не найдено',
                    halign='center',
                    theme_text_color='Error'
                )
                layout.add_widget(no_masters_label)

        back_btn = MDFlatButton(
            text='← Назад к входу',
            on_release=self.go_back,
            pos_hint={'center_x': 0.5},
            size_hint_x=0.6
        )

        layout.add_widget(back_btn)

        self.add_widget(layout)

    def login_as_master(self, master):
        """Войти как мастер"""
        # Создаем временную сессию мастера
        master_session = {
            'id': master['id'],
            'full_name': master['full_name'],
            'role': 'master',
            'master_data': master
        }

        self.app.current_master = master_session
        self.app.switch_screen('master')

    def go_back(self, *args):
        """Вернуться на главный экран входа"""
        self.app.switch_screen('login')