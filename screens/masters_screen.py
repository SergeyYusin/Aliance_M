from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivymd.uix.toolbar import MDTopAppBar
from kivymd.uix.button import MDRaisedButton, MDFlatButton, MDRoundFlatButton, MDIconButton
from kivymd.uix.label import MDLabel
from kivymd.uix.dialog import MDDialog
from kivymd.uix.textfield import MDTextField
from kivymd.uix.card import MDCard
from kivymd.uix.menu import MDDropdownMenu
from kivy.metrics import dp
from kivy.properties import ObjectProperty, StringProperty
from datetime import datetime, date


class MastersScreen(Screen):
    """Экран управления мастерами"""

    app = ObjectProperty(None)

    def __init__(self, app=None, **kwargs):
        super().__init__(**kwargs)
        self.name = 'masters'
        self.app = app
        self.build_ui()

    def build_ui(self):
        layout = BoxLayout(orientation='vertical')

        # Панель инструментов
        self.toolbar = MDTopAppBar(
            title="Управление мастерами",
            elevation=4,
            left_action_items=[['arrow-left', self.go_back]],
            right_action_items=[
                ['refresh', self.refresh_list],
                ['plus', self.add_master],
                ['file-excel', self.export_excel]
            ]
        )

        # Поиск
        search_layout = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=dp(60),
            padding=[dp(10), dp(5), dp(10), dp(5)]
        )

        self.search_field = MDTextField(
            hint_text='Поиск мастера...',
            mode='rectangle',
            size_hint_x=0.7,
            on_text_validate=self.search_masters
        )

        search_btn = MDIconButton(
            icon='magnify',
            on_release=self.search_masters
        )

        clear_btn = MDIconButton(
            icon='close-circle',
            on_release=self.clear_search
        )

        search_layout.add_widget(self.search_field)
        search_layout.add_widget(search_btn)
        search_layout.add_widget(clear_btn)

        # Список мастеров
        self.scroll_view = ScrollView()
        self.masters_grid = GridLayout(cols=1, spacing=dp(10), padding=dp(10), size_hint_y=None)
        self.masters_grid.bind(minimum_height=self.masters_grid.setter('height'))
        self.scroll_view.add_widget(self.masters_grid)

        layout.add_widget(self.toolbar)
        layout.add_widget(search_layout)
        layout.add_widget(self.scroll_view)

        self.add_widget(layout)

    def on_enter(self):
        """При входе на экран"""
        self.load_masters()

    def load_masters(self, search_term=None):
        """Загрузить список мастеров"""
        self.masters_grid.clear_widgets()

        if self.app and self.app.db:
            if search_term:
                # Здесь можно добавить поиск
                masters = self.app.db.get_all_masters(active_only=False)
                masters = [m for m in masters if search_term.lower() in m['full_name'].lower()]
            else:
                masters = self.app.db.get_all_masters(active_only=False)

            if masters:
                for master in masters:
                    self.masters_grid.add_widget(self.create_master_card(master))
            else:
                empty_label = MDLabel(
                    text='Мастеров не найдено',
                    halign='center',
                    theme_text_color='Secondary',
                    font_style='H5',
                    size_hint_y=None,
                    height=dp(100)
                )
                self.masters_grid.add_widget(empty_label)

    def create_master_card(self, master):
        """Создать карточку мастера"""
        card = MDCard(
            size_hint_y=None,
            height=dp(140),
            padding=dp(15),
            elevation=2
        )

        layout = BoxLayout(orientation='vertical', spacing=dp(5))

        # Верхняя строка: ФИО и статус
        top_row = BoxLayout(size_hint_y=None, height=dp(30))
        top_row.add_widget(MDLabel(
            text=master['full_name'],
            font_style='Subtitle1',
            theme_text_color='Primary'
        ))

        status_color = (0.2, 0.8, 0.2, 1) if master['is_active'] else (0.8, 0.2, 0.2, 1)
        status_text = "Активен" if master['is_active'] else "Неактивен"
        top_row.add_widget(MDLabel(
            text=status_text,
            theme_text_color='Custom',
            text_color=status_color,
            halign='right',
            font_style='Caption',
            bold=True
        ))

        # Средняя строка: телефон и специальность
        middle_row = BoxLayout(size_hint_y=None, height=dp(25))
        middle_row.add_widget(MDLabel(
            text=f"📞 {master['phone']}",
            font_style='Body2',
            theme_text_color='Secondary'
        ))
        middle_row.add_widget(MDLabel(
            text=f"👷 {master.get('specialty', 'Универсал')}",
            font_style='Body2',
            theme_text_color='Secondary',
            halign='right'
        ))

        # Нижняя строка: ставки и кнопки
        bottom_row = BoxLayout(size_hint_y=None, height=dp(40))

        # Информация о ставках
        rates_text = f"💼 {master['salary_percent']}%"
        if master.get('hourly_rate', 0) > 0:
            rates_text += f" | ⏰ {master['hourly_rate']} руб/час"

        bottom_row.add_widget(MDLabel(
            text=rates_text,
            font_style='Caption',
            theme_text_color='Hint'
        ))

        # Кнопки действий
        actions_layout = BoxLayout(size_hint_x=0.5, spacing=dp(5))

        schedule_btn = MDIconButton(
            icon='calendar',
            size_hint_x=None,
            width=dp(40),
            theme_text_color='Custom',
            text_color=(0.2, 0.7, 0.2, 1),
            on_release=lambda x, m=master: self.show_master_schedule(m)
        )

        edit_btn = MDIconButton(
            icon='pencil',
            size_hint_x=None,
            width=dp(40),
            theme_text_color='Custom',
            text_color=(0.2, 0.5, 1, 1),
            on_release=lambda x, m=master: self.edit_master(m)
        )

        delete_btn = MDIconButton(
            icon='delete' if master['is_active'] else 'restore',
            size_hint_x=None,
            width=dp(40),
            theme_text_color='Custom',
            text_color=(1, 0.2, 0.2, 1) if master['is_active'] else (0.2, 0.8, 0.2, 1),
            on_release=lambda x, m=master: self.toggle_master_active(m)
        )

        actions_layout.add_widget(schedule_btn)
        actions_layout.add_widget(edit_btn)
        actions_layout.add_widget(delete_btn)
        bottom_row.add_widget(actions_layout)

        layout.add_widget(top_row)
        layout.add_widget(middle_row)
        layout.add_widget(bottom_row)
        card.add_widget(layout)

        return card

    def show_master_schedule(self, master):
        """Показать расписание мастера"""
        if self.app:
            if 'master_schedule' not in self.app.sm.screen_names:
                from screens.master_schedule_screen import MasterScheduleScreen
                self.app.sm.add_widget(MasterScheduleScreen(name='master_schedule', app=self.app))

            schedule_screen = self.app.sm.get_screen('master_schedule')
            schedule_screen.master_id = master['id']
            schedule_screen.selected_date = date.today()
            self.app.switch_screen('master_schedule')

    def add_master(self, *args):
        """Добавить нового мастера"""
        if not self.app or not self.app.current_user or not self.app.current_user.get('is_admin'):
            self.show_dialog('Доступ запрещен', 'Требуются права администратора')
            return

        dialog = MDDialog(
            title="Добавить мастера",
            type="custom",
            content_cls=MasterFormDialog(),
            buttons=[
                MDFlatButton(
                    text="ОТМЕНА",
                    on_release=lambda x: dialog.dismiss()
                ),
                MDRaisedButton(
                    text="СОХРАНИТЬ",
                    on_release=lambda x: self.save_new_master(dialog)
                )
            ]
        )
        dialog.open()

    def save_new_master(self, dialog):
        """Сохранить нового мастера"""
        form = dialog.content_cls

        # Валидация
        if not form.fields['full_name'].text.strip():
            self.show_dialog('Ошибка', 'Введите ФИО мастера')
            return

        try:
            salary_percent = float(form.fields['salary_percent'].text or '70')
            hourly_rate = float(form.fields['hourly_rate'].text or '0')
        except ValueError:
            self.show_dialog('Ошибка', 'Введите корректные числовые значения')
            return

        master_data = {
            'full_name': form.fields['full_name'].text.strip(),
            'phone': form.fields['phone'].text.strip(),
            'specialty': form.fields['specialty'].text.strip(),
            'salary_percent': salary_percent,
            'hourly_rate': hourly_rate,
            'notes': form.fields['notes'].text.strip()
        }

        try:
            master_id = self.app.db.add_master(master_data)
            if master_id:
                self.show_dialog('Успех', 'Мастер успешно добавлен')
                dialog.dismiss()
                self.load_masters()
            else:
                self.show_dialog('Ошибка', 'Не удалось добавить мастера')
        except Exception as e:
            self.show_dialog('Ошибка', f'Ошибка при сохранении: {str(e)}')

    def edit_master(self, master):
        """Редактировать мастера"""
        if not self.app or not self.app.current_user or not self.app.current_user.get('is_admin'):
            self.show_dialog('Доступ запрещен', 'Требуются права администратора')
            return

        dialog = MDDialog(
            title="Редактировать мастера",
            type="custom",
            content_cls=MasterFormDialog(master),
            buttons=[
                MDFlatButton(
                    text="ОТМЕНА",
                    on_release=lambda x: dialog.dismiss()
                ),
                MDRaisedButton(
                    text="СОХРАНИТЬ",
                    on_release=lambda x: self.update_master(dialog, master['id'])
                )
            ]
        )
        dialog.open()

    def update_master(self, dialog, master_id):
        """Обновить данные мастера"""
        form = dialog.content_cls

        # Валидация
        if not form.fields['full_name'].text.strip():
            self.show_dialog('Ошибка', 'Введите ФИО мастера')
            return

        try:
            salary_percent = float(form.fields['salary_percent'].text or '70')
            hourly_rate = float(form.fields['hourly_rate'].text or '0')
        except ValueError:
            self.show_dialog('Ошибка', 'Введите корректные числовые значения')
            return

        master_data = {
            'full_name': form.fields['full_name'].text.strip(),
            'phone': form.fields['phone'].text.strip(),
            'specialty': form.fields['specialty'].text.strip(),
            'salary_percent': salary_percent,
            'hourly_rate': hourly_rate,
            'is_active': form.active_switch.active,
            'notes': form.fields['notes'].text.strip()
        }

        try:
            self.app.db.update_master(master_id, master_data)
            self.show_dialog('Успех', 'Данные мастера обновлены')
            dialog.dismiss()
            self.load_masters()
        except Exception as e:
            self.show_dialog('Ошибка', f'Ошибка при обновлении: {str(e)}')

    def toggle_master_active(self, master):
        """Активировать/деактивировать мастера"""
        if not self.app or not self.app.current_user or not self.app.current_user.get('is_admin'):
            self.show_dialog('Доступ запрещен', 'Требуются права администратора')
            return

        action = 'деактивировать' if master['is_active'] else 'активировать'

        confirm_dialog = MDDialog(
            title="Подтверждение",
            text=f"Вы уверены, что хотите {action} мастера {master['full_name']}?",
            buttons=[
                MDFlatButton(
                    text="ОТМЕНА",
                    on_release=lambda x: confirm_dialog.dismiss()
                ),
                MDRaisedButton(
                    text="ПОДТВЕРДИТЬ",
                    theme_text_color="Custom",
                    text_color=(1, 0.2, 0.2, 1) if master['is_active'] else (0.2, 0.8, 0.2, 1),
                    on_release=lambda x: self.confirm_toggle_master(confirm_dialog, master)
                )
            ]
        )
        confirm_dialog.open()

    def confirm_toggle_master(self, dialog, master):
        """Подтверждение активации/деактивации"""
        try:
            master_data = {**master, 'is_active': 0 if master['is_active'] else 1}
            self.app.db.update_master(master['id'], master_data)
            dialog.dismiss()
            self.load_masters()
        except Exception as e:
            self.show_dialog('Ошибка', f'Ошибка при изменении статуса: {str(e)}')

    def search_masters(self, *args):
        """Поиск мастеров"""
        search_term = self.search_field.text.strip()
        self.load_masters(search_term if search_term else None)

    def clear_search(self, *args):
        """Очистить поиск"""
        self.search_field.text = ''
        self.load_masters()

    def refresh_list(self, *args):
        """Обновить список"""
        self.load_masters()

    def export_excel(self, *args):
        """Экспорт в Excel"""
        if not self.app or not self.app.db:
            return

        from utils import ExcelExporter, FileHandler
        import os

        masters = self.app.db.get_all_masters(active_only=False)

        if not masters:
            self.show_dialog('Информация', 'Нет данных для экспорта')
            return

        export_dir = FileHandler.get_export_directory()
        filename = FileHandler.generate_filename('masters')
        filepath = os.path.join(export_dir, filename)

        success, message = ExcelExporter.export_masters_to_excel(masters, filepath)

        if success:
            self.show_dialog('Экспорт завершен', f'Файл сохранен:\n{filepath}')
        else:
            self.show_dialog('Ошибка экспорта', message)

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


class MasterFormDialog(BoxLayout):
    """Форма для добавления/редактирования мастера"""

    def __init__(self, master=None, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.spacing = dp(10)
        self.padding = dp(10)
        self.size_hint_y = None
        self.height = dp(400)

        self.fields = {}

        # Поля формы
        field_configs = [
            ('full_name', 'ФИО мастера*', 'account'),
            ('phone', 'Телефон', 'phone'),
            ('specialty', 'Специальность', 'briefcase'),
            ('salary_percent', 'Процент от заявки (%)', 'percent'),
            ('hourly_rate', 'Ставка за час (руб.)', 'clock'),
            ('notes', 'Примечания', 'note-text')
        ]

        for field_name, hint_text, icon in field_configs:
            field = MDTextField(
                hint_text=hint_text,
                mode='rectangle',
                icon_left=icon,
                size_hint_x=None,
                width=dp(350),
                pos_hint={'center_x': 0.5}
            )

            # Заполняем значениями если редактируем
            if master:
                if field_name == 'salary_percent':
                    field.text = str(master.get(field_name, 70))
                elif field_name == 'hourly_rate':
                    field.text = str(master.get(field_name, 0))
                else:
                    field.text = str(master.get(field_name, ''))

            self.fields[field_name] = field
            self.add_widget(field)

        # Переключатель активности (только при редактировании)
        if master:
            from kivymd.uix.selectioncontrol import MDCheckbox
            from kivymd.uix.boxlayout import MDBoxLayout
            from kivymd.uix.label import MDLabel

            switch_layout = MDBoxLayout(
                orientation='horizontal',
                size_hint_y=None,
                height=dp(40),
                spacing=dp(10)
            )

            switch_layout.add_widget(MDLabel(
                text='Активен:',
                size_hint_x=None,
                width=dp(100)
            ))

            self.active_switch = MDCheckbox(
                active=bool(master.get('is_active', 1)),
                size_hint_x=None,
                width=dp(40)
            )

            switch_layout.add_widget(self.active_switch)
            self.add_widget(switch_layout)