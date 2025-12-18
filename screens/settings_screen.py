from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivymd.uix.toolbar import MDTopAppBar
from kivymd.uix.button import MDRaisedButton, MDFlatButton
from kivymd.uix.label import MDLabel
from kivymd.uix.dialog import MDDialog
from kivymd.uix.card import MDCard
from kivy.metrics import dp
from kivy.properties import ObjectProperty


class SettingsScreen(Screen):
    """Экран настроек"""

    app = ObjectProperty(None)

    def __init__(self, app=None, **kwargs):
        super().__init__(**kwargs)
        self.name = 'settings'
        self.app = app
        self.build_ui()

    def build_ui(self):
        layout = BoxLayout(orientation='vertical')

        # Панель инструментов
        self.toolbar = MDTopAppBar(
            title="Настройки",
            elevation=4,
            left_action_items=[['arrow-left', self.go_back]]
        )

        # Контент
        content = BoxLayout(orientation='vertical', padding=dp(20), spacing=dp(20))

        # Информация о пользователе
        if self.app and self.app.current_user:
            user_card = self.create_user_card()
            content.add_widget(user_card)

        # Настройки приложения (упрощенная версия)
        settings_card = self.create_simple_settings_card()
        content.add_widget(settings_card)

        # О программе
        about_card = self.create_about_card()
        content.add_widget(about_card)

        # Кнопка выхода
        logout_btn = MDRaisedButton(
            text="Выйти из системы",
            theme_text_color="Custom",
            text_color=(1, 0.2, 0.2, 1),
            size_hint_x=0.8,
            pos_hint={'center_x': 0.5},
            on_release=self.logout
        )
        content.add_widget(logout_btn)

        # Добавляем ScrollView для прокрутки
        scroll = ScrollView()
        scroll.add_widget(content)

        layout.add_widget(self.toolbar)
        layout.add_widget(scroll)

        self.add_widget(layout)

    def create_user_card(self):
        """Создать карточку информации о пользователе"""
        card = MDCard(
            size_hint_y=None,
            height=dp(180),
            padding=dp(15),
            elevation=2
        )

        layout = BoxLayout(orientation='vertical', spacing=dp(10))

        user = self.app.current_user

        # Заголовок
        title = MDLabel(
            text="👤 Ваш профиль",
            font_style='H6',
            theme_text_color='Primary',
            size_hint_y=None,
            height=dp(30)
        )

        # Информация
        info_layout = BoxLayout(orientation='vertical', spacing=dp(5))

        username_label = MDLabel(
            text=f"Логин: {user.get('username', 'Неизвестно')}",
            font_style='Body2',
            theme_text_color='Secondary'
        )

        name_label = MDLabel(
            text=f"Имя: {user.get('full_name', 'Не указано')}",
            font_style='Body2',
            theme_text_color='Secondary'
        )

        role_label = MDLabel(
            text=f"Роль: {'Администратор' if user.get('is_admin') else 'Пользователь'}",
            font_style='Body2',
            theme_text_color='Secondary'
        )

        permissions_text = "Права: "
        permissions = []
        if user.get('can_create'):
            permissions.append("создание")
        if user.get('can_edit'):
            permissions.append("редактирование")
        if user.get('can_delete'):
            permissions.append("удаление")

        permissions_label = MDLabel(
            text=permissions_text + (", ".join(permissions) if permissions else "ограниченные"),
            font_style='Body2',
            theme_text_color='Secondary'
        )

        info_layout.add_widget(username_label)
        info_layout.add_widget(name_label)
        info_layout.add_widget(role_label)
        info_layout.add_widget(permissions_label)

        # Кнопка смены пароля
        change_pass_btn = MDFlatButton(
            text="Сменить пароль",
            theme_text_color='Primary',
            size_hint_y=None,
            height=dp(30),
            on_release=self.change_password
        )

        layout.add_widget(title)
        layout.add_widget(info_layout)
        layout.add_widget(change_pass_btn)
        card.add_widget(layout)

        return card

    def create_simple_settings_card(self):
        """Создать упрощенную карточку настроек"""
        card = MDCard(
            size_hint_y=None,
            height=dp(180),
            padding=dp(15),
            elevation=2
        )

        layout = BoxLayout(orientation='vertical', spacing=dp(10))

        title = MDLabel(
            text="⚙️ Настройки приложения",
            font_style='H6',
            theme_text_color='Primary',
            size_hint_y=None,
            height=dp(30)
        )

        # Простые кнопки вместо переключателей
        auto_update_btn = MDRaisedButton(
            text="Автообновление: ВКЛ",
            size_hint_y=None,
            height=dp(40),
            on_release=self.toggle_auto_update
        )

        notifications_btn = MDRaisedButton(
            text="Уведомления: ВКЛ",
            size_hint_y=None,
            height=dp(40),
            on_release=self.toggle_notifications
        )

        theme_btn = MDRaisedButton(
            text="Тема: Светлая",
            size_hint_y=None,
            height=dp(40),
            on_release=self.toggle_theme
        )

        # Кнопка сохранения настроек
        save_btn = MDRaisedButton(
            text="Сохранить настройки",
            size_hint_y=None,
            height=dp(40),
            on_release=self.save_settings
        )

        layout.add_widget(title)
        layout.add_widget(auto_update_btn)
        layout.add_widget(notifications_btn)
        layout.add_widget(theme_btn)
        layout.add_widget(save_btn)
        card.add_widget(layout)

        # Сохраняем ссылки на кнопки для обновления текста
        self.auto_update_btn = auto_update_btn
        self.notifications_btn = notifications_btn
        self.theme_btn = theme_btn

        return card

    def create_about_card(self):
        """Создать карточку "О программе" """
        card = MDCard(
            size_hint_y=None,
            height=dp(180),
            padding=dp(15),
            elevation=2
        )

        layout = BoxLayout(orientation='vertical', spacing=dp(10))

        title = MDLabel(
            text="ℹ️ О программе",
            font_style='H6',
            theme_text_color='Primary',
            size_hint_y=None,
            height=dp(30)
        )

        about_text = MDLabel(
            text="Service Manager v2.0\n\n"
                 "Система управления заявками на обслуживание.\n"
                 "Разработано на KivyMD.\n\n"
                 "Функции:\n"
                 "• Управление заявками\n"
                 "• Назначение мастеров\n"
                 "• Отчеты и экспорт\n"
                 "• Резервное копирование",
            font_style='Body2',
            theme_text_color='Secondary',
            size_hint_y=None,
            height=dp(120)
        )

        layout.add_widget(title)
        layout.add_widget(about_text)
        card.add_widget(layout)

        return card

    def change_password(self, *args):
        """Сменить пароль"""
        if not self.app or not self.app.current_user:
            return

        dialog = MDDialog(
            title="Смена пароля",
            type="custom",
            content_cls=ChangePasswordDialog(),
            buttons=[
                MDFlatButton(
                    text="ОТМЕНА",
                    on_release=lambda x: dialog.dismiss()
                ),
                MDRaisedButton(
                    text="СМЕНИТЬ",
                    on_release=lambda x: self.process_password_change(dialog)
                )
            ]
        )
        dialog.open()

    def process_password_change(self, dialog):
        """Обработать смену пароля"""
        form = dialog.content_cls

        old_pass = form.old_password.text
        new_pass = form.new_password.text
        confirm_pass = form.confirm_password.text

        # Валидация
        if not old_pass or not new_pass or not confirm_pass:
            self.show_dialog('Ошибка', 'Заполните все поля')
            return

        if new_pass != confirm_pass:
            self.show_dialog('Ошибка', 'Новые пароли не совпадают')
            return

        if len(new_pass) < 6:
            self.show_dialog('Ошибка', 'Пароль должен быть не менее 6 символов')
            return

        # Проверяем старый пароль
        user = self.app.current_user
        if old_pass != user.get('password', ''):
            self.show_dialog('Ошибка', 'Неверный текущий пароль')
            return

        # Обновляем пароль
        try:
            user_data = {**user, 'password': new_pass}
            self.app.db.update_user(user['id'], user_data)

            # Обновляем текущего пользователя
            self.app.current_user = user_data

            self.show_dialog('Успех', 'Пароль успешно изменен')
            dialog.dismiss()

        except Exception as e:
            self.show_dialog('Ошибка', f'Не удалось изменить пароль: {str(e)}')

    def toggle_auto_update(self, btn):
        """Переключить автообновление"""
        if "ВКЛ" in btn.text:
            btn.text = "Автообновление: ВЫКЛ"
            btn.md_bg_color = (0.8, 0.2, 0.2, 1)  # Красный
        else:
            btn.text = "Автообновление: ВКЛ"
            btn.md_bg_color = (0.2, 0.6, 0.2, 1)  # Зеленый

    def toggle_notifications(self, btn):
        """Переключить уведомления"""
        if "ВКЛ" in btn.text:
            btn.text = "Уведомления: ВЫКЛ"
            btn.md_bg_color = (0.8, 0.2, 0.2, 1)  # Красный
        else:
            btn.text = "Уведомления: ВКЛ"
            btn.md_bg_color = (0.2, 0.6, 0.2, 1)  # Зеленый

    def toggle_theme(self, btn):
        """Переключить тему"""
        if self.app:
            if "Светлая" in btn.text:
                btn.text = "Тема: Темная"
                btn.md_bg_color = (0.3, 0.3, 0.3, 1)  # Темный
                self.app.theme_cls.theme_style = "Dark"
            else:
                btn.text = "Тема: Светлая"
                btn.md_bg_color = (0.2, 0.5, 0.8, 1)  # Синий
                self.app.theme_cls.theme_style = "Light"

    def save_settings(self, *args):
        """Сохранить настройки"""
        self.show_dialog('Настройки', 'Настройки сохранены')

    def logout(self, *args):
        """Выйти из системы"""
        self.app.logout()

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


class ChangePasswordDialog(BoxLayout):
    """Диалог смены пароля"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.spacing = dp(15)
        self.padding = dp(20)
        self.size_hint_y = None
        self.height = dp(250)

        from kivymd.uix.label import MDLabel

        label = MDLabel(
            text="Введите данные для смены пароля:",
            theme_text_color='Primary',
            size_hint_y=None,
            height=dp(30)
        )

        self.old_password = MDTextField(
            hint_text="Текущий пароль",
            password=True,
            mode='rectangle'
        )

        self.new_password = MDTextField(
            hint_text="Новый пароль",
            password=True,
            mode='rectangle'
        )

        self.confirm_password = MDTextField(
            hint_text="Повторите новый пароль",
            password=True,
            mode='rectangle'
        )

        self.add_widget(label)
        self.add_widget(self.old_password)
        self.add_widget(self.new_password)
        self.add_widget(self.confirm_password)