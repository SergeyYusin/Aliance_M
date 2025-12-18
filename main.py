from kivymd.app import MDApp
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.core.window import Window
from kivy.lang import Builder
from kivy.properties import ObjectProperty, StringProperty, NumericProperty
from kivy.clock import Clock
import os

# Настройки окна
Window.size = (400, 700)
if os.name == 'posix':  # Для Linux/Mac
    Window.size = (400, 700)
elif os.name == 'nt':  # Для Windows
    Window.size = (400, 700)

# Импортируем экраны
from screens.login_screen import LoginScreen
from screens.main_screen import MainScreen
from screens.request_screen import RequestScreen
from screens.masters_screen import MastersScreen
from screens.reports_screen import ReportsScreen
from screens.settings_screen import SettingsScreen
from screens.simple_master_screen import SimpleMasterScreen
from screens.master_schedule_screen import MasterScheduleScreen


class ServiceApp(MDApp):
    """Главное приложение"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.title = "Управление заявками v2.0"
        self.db = None
        self.current_user = None
        self.current_master = None
        self.theme_cls.primary_palette = "Blue"
        self.theme_cls.theme_style = "Light"
        self.theme_cls.material_style = "M3"

    def build(self):
        # Инициализируем БД
        from database import Database
        self.db = Database()

        # Создаем менеджер экранов
        self.sm = ScreenManager()

        # Добавляем экраны
        self.sm.add_widget(LoginScreen(name='login', app=self))
        self.sm.add_widget(MainScreen(name='main', app=self))
        self.sm.add_widget(RequestScreen(name='request', app=self))
        self.sm.add_widget(MastersScreen(name='masters', app=self))
        self.sm.add_widget(ReportsScreen(name='reports', app=self))
        self.sm.add_widget(SettingsScreen(name='settings', app=self))
        self.sm.add_widget(SimpleMasterScreen(name='master', app=self))
        self.sm.add_widget(MasterScheduleScreen(name='master_schedule', app=self))

        return self.sm

    def switch_screen(self, screen_name: str, **kwargs):
        """Переключить экран"""
        if screen_name in self.sm.screen_names:
            screen = self.sm.get_screen(screen_name)

            # Передаем параметры если есть
            for key, value in kwargs.items():
                if hasattr(screen, key):
                    setattr(screen, key, value)

            self.sm.current = screen_name

    def logout(self):
        """Выход из системы"""
        self.current_user = None
        self.current_master = None
        self.switch_screen('login')

    def on_stop(self):
        """При закрытии приложения"""
        if self.db:
            self.db.close()


if __name__ == '__main__':
    ServiceApp().run()