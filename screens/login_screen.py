from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivymd.uix.textfield import MDTextField
from kivymd.uix.button import MDRaisedButton, MDFlatButton
from kivymd.uix.label import MDLabel
from kivymd.uix.dialog import MDDialog
from kivy.metrics import dp
from kivy.properties import ObjectProperty


class LoginScreen(Screen):
    """Экран входа в систему"""

    app = ObjectProperty(None)

    def __init__(self, app=None, **kwargs):
        super().__init__(**kwargs)
        self.name = 'login'
        self.app = app
        self.build_ui()

    def build_ui(self):
        layout = BoxLayout(
            orientation='vertical',
            padding=[dp(40), dp(100), dp(40), dp(100)],
            spacing=dp(20)
        )

        # Логотип/заголовок
        logo = MDLabel(
            text='🏠',
            font_style='H1',
            halign='center',
            size_hint_y=None,
            height=dp(80)
        )

        title = MDLabel(
            text='Service Manager',
            font_style='H4',
            halign='center',
            theme_text_color='Primary',
            size_hint_y=None,
            height=dp(50)
        )

        subtitle = MDLabel(
            text='Управление заявками',
            font_style='Subtitle1',
            halign='center',
            theme_text_color='Secondary',
            size_hint_y=None,
            height=dp(40)
        )

        # Поля ввода
        self.username = MDTextField(
            hint_text='Логин',
            mode='rectangle',
            size_hint_x=None,
            width=dp(320),
            pos_hint={'center_x': 0.5},
            icon_left='account',
            text='admin'
        )

        self.password = MDTextField(
            hint_text='Пароль',
            mode='rectangle',
            password=True,
            size_hint_x=None,
            width=dp(320),
            pos_hint={'center_x': 0.5},
            icon_left='lock',
            text='admin123'
        )

        # Кнопка входа
        login_btn = MDRaisedButton(
            text='ВОЙТИ',
            size_hint_x=None,
            width=dp(320),
            pos_hint={'center_x': 0.5},
            on_release=self.login,
            md_bg_color=(0.2, 0.6, 1, 1)
        )

        # Кнопка входа для мастера
        master_login_btn = MDFlatButton(
            text='Войти как мастер →',
            theme_text_color='Custom',
            text_color=(0.2, 0.5, 1, 1),
            size_hint_x=None,
            width=dp(320),
            pos_hint={'center_x': 0.5},
            on_release=self.login_as_master
        )

        # Тестовая информация
        test_info = MDLabel(
            text='Тестовые аккаунты:\n'
                 '• admin / admin123 (администратор)\n'
                 '• user / user123 (пользователь)\n'
                 '• master / master123 (мастер)\n\n'
                 'Для панели мастера используйте аккаунт master',
            font_style='Caption',
            halign='center',
            theme_text_color='Hint',
            size_hint_y=None,
            height=dp(120)
        )

        layout.add_widget(logo)
        layout.add_widget(title)
        layout.add_widget(subtitle)
        layout.add_widget(self.username)
        layout.add_widget(self.password)
        layout.add_widget(login_btn)
        layout.add_widget(master_login_btn)
        layout.add_widget(test_info)

        self.add_widget(layout)

    def login(self, instance):
        username = self.username.text.strip()
        password = self.password.text.strip()

        if not username:
            self.show_error('Введите логин')
            return

        if not password:
            self.show_error('Введите пароль')
            return

        # Специальная обработка для мастера
        if username == 'master' and password == 'master123':
            # Создаем фиктивного пользователя-мастера
            user = {
                'id': 100,
                'username': 'master',
                'full_name': 'Мастер Иванов',
                'is_admin': 0,
                'can_create': 0,
                'can_edit': 1,
                'can_delete': 0,
                'role': 'master'
            }
        else:
            # Обычная аутентификация
            user = self.app.db.authenticate_user(username, password)

        if user:
            self.app.current_user = user

            # Очищаем поля
            self.username.text = ''
            self.password.text = ''

            # Переходим на главный экран
            self.app.switch_screen('main')
        else:
            self.show_error('Неверный логин или пароль')

    def login_as_master(self, instance):
        """Войти как мастер"""
        self.username.text = 'master'
        self.password.text = 'master123'
        self.login(None)

    def show_error(self, message):
        dialog = MDDialog(
            title='Ошибка входа',
            text=message,
            buttons=[
                MDFlatButton(
                    text='OK',
                    on_release=lambda x: dialog.dismiss()
                )
            ]
        )
        dialog.open()

    def on_pre_enter(self, *args):
        """Перед входом на экран"""
        # Очищаем поля при возврате на экран входа
        self.username.text = ''
        self.password.text = ''