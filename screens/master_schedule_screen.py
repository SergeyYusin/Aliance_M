from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.properties import ObjectProperty, StringProperty, NumericProperty
from kivy.metrics import dp
from kivymd.uix.toolbar import MDTopAppBar
from kivymd.uix.button import MDRaisedButton, MDFlatButton, MDIconButton
from kivymd.uix.label import MDLabel
from kivymd.uix.dialog import MDDialog
from kivymd.uix.card import MDCard
from kivymd.uix.textfield import MDTextField
from kivymd.uix.menu import MDDropdownMenu
from datetime import datetime, date, timedelta
import sqlite3


class MasterScheduleScreen(Screen):
    """Экран расписания мастера с возможностью перетаскивания"""

    app = ObjectProperty(None)
    master_id = NumericProperty(0)
    schedule_date = StringProperty("")

    def __init__(self, app=None, **kwargs):
        super().__init__(**kwargs)
        self.name = 'master_schedule'
        self.app = app
        self.selected_date = date.today()
        self.schedule_items = []  # Будет хранить ID заявок
        self.build_ui()

    def build_ui(self):
        layout = BoxLayout(orientation='vertical')

        # Панель инструментов
        self.toolbar = MDTopAppBar(
            title="Расписание мастера",
            elevation=4,
            left_action_items=[['arrow-left', self.go_back]],
            right_action_items=[
                ['refresh', self.load_schedule],
                ['calendar', self.show_date_picker],
                ['plus', self.add_request_to_schedule]
            ]
        )

        # Блок даты и информации
        date_layout = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=dp(60),
            padding=[dp(10), 0, dp(10), 0]
        )

        self.date_label = MDLabel(
            text=self.selected_date.strftime('%d.%m.%Y (%A)'),
            font_style='H6',
            theme_text_color='Primary'
        )

        prev_btn = MDIconButton(
            icon='chevron-left',
            on_release=lambda x: self.change_date(-1)
        )

        next_btn = MDIconButton(
            icon='chevron-right',
            on_release=lambda x: self.change_date(1)
        )

        today_btn = MDRaisedButton(
            text="Сегодня",
            size_hint_x=None,
            width=dp(100),
            on_release=self.go_to_today
        )

        date_layout.add_widget(prev_btn)
        date_layout.add_widget(self.date_label)
        date_layout.add_widget(next_btn)
        date_layout.add_widget(today_btn)

        # Область для перетаскивания заявок
        self.scroll_view = ScrollView()
        self.schedule_container = GridLayout(
            cols=1,
            spacing=dp(10),
            padding=dp(10),
            size_hint_y=None
        )
        self.schedule_container.bind(minimum_height=self.schedule_container.setter('height'))
        self.scroll_view.add_widget(self.schedule_container)

        # Кнопки действий
        actions_layout = BoxLayout(
            size_hint_y=None,
            height=dp(60),
            padding=[dp(10), dp(5), dp(10), dp(5)],
            spacing=dp(10)
        )

        save_btn = MDRaisedButton(
            text="Сохранить изменения",
            on_release=self.save_schedule
        )

        clear_btn = MDFlatButton(
            text="Очистить расписание",
            theme_text_color='Error',
            on_release=self.clear_schedule
        )

        actions_layout.add_widget(clear_btn)
        actions_layout.add_widget(save_btn)

        layout.add_widget(self.toolbar)
        layout.add_widget(date_layout)
        layout.add_widget(self.scroll_view)
        layout.add_widget(actions_layout)

        self.add_widget(layout)

    def on_enter(self):
        """При входе на экран"""
        self.load_schedule()

    def load_schedule(self, *args):
        """Загрузить расписание мастера"""
        self.schedule_container.clear_widgets()
        self.schedule_items = []

        if not self.app or not self.app.db or not self.master_id:
            return

        # Получаем информацию о мастере
        master = self.app.db.get_master_by_id(self.master_id)
        if not master:
            return

        # Обновляем заголовок
        self.toolbar.title = f"Расписание: {master['full_name']}"

        # Получаем расписание на выбранную дату
        date_str = self.selected_date.strftime('%Y-%m-%d')
        schedule_items = self.app.db.get_master_schedule_for_date(self.master_id, date_str)

        if not schedule_items:
            # Показываем пустое состояние
            empty_card = MDCard(
                size_hint_y=None,
                height=dp(100),
                padding=dp(20),
                elevation=2
            )

            empty_label = MDLabel(
                text="На этот день расписание не составлено\n\nДобавьте заявки с помощью кнопки ➕",
                halign='center',
                theme_text_color='Secondary',
                font_style='H6'
            )

            empty_card.add_widget(empty_label)
            self.schedule_container.add_widget(empty_card)
            return

        # Отображаем заявки в порядке их позиции
        for i, item in enumerate(schedule_items):
            self.schedule_items.append(item['id'])
            card = self.create_schedule_card(item, i)
            self.schedule_container.add_widget(card)

        # Добавляем инструкцию по перетаскиванию
        instruction = MDLabel(
            text="ℹ️ Удерживайте и перетаскивайте карточки для изменения порядка",
            halign='center',
            theme_text_color='Hint',
            size_hint_y=None,
            height=dp(40)
        )
        self.schedule_container.add_widget(instruction)

    def create_schedule_card(self, schedule_item, position):
        """Создать карточку заявки в расписании"""
        card = MDCard(
            size_hint_y=None,
            height=dp(140),
            padding=dp(15),
            elevation=3,
            ripple_behavior=True
        )

        card.schedule_id = schedule_item['id']
        card.request_id = schedule_item['request_id']
        card.position = position

        layout = BoxLayout(orientation='vertical', spacing=dp(5))

        # Верхняя строка: номер и кнопки управления
        top_row = BoxLayout(size_hint_y=None, height=dp(30))

        # Номер позиции и иконка перетаскивания
        drag_handle = BoxLayout(size_hint_x=0.1)
        drag_icon = MDLabel(
            text="☰",
            font_size='20sp',
            theme_text_color='Hint'
        )
        drag_handle.add_widget(drag_icon)

        position_label = MDLabel(
            text=f"{position + 1}.",
            font_style='H6',
            theme_text_color='Primary',
            size_hint_x=0.1
        )

        request_info = MDLabel(
            text=f"Заявка №{schedule_item.get('request_number', '')}",
            font_style='Subtitle1',
            theme_text_color='Primary'
        )

        # Кнопки действий
        actions_box = BoxLayout(size_hint_x=0.3, spacing=dp(5))

        edit_btn = MDIconButton(
            icon='pencil',
            size_hint_x=None,
            width=dp(40),
            on_release=lambda x, r=schedule_item['request_id']: self.edit_request(r)
        )

        time_btn = MDIconButton(
            icon='clock',
            size_hint_x=None,
            width=dp(40),
            on_release=lambda x, s=schedule_item['id']: self.edit_schedule_time(s)
        )

        delete_btn = MDIconButton(
            icon='close',
            size_hint_x=None,
            width=dp(40),
            theme_text_color='Error',
            on_release=lambda x, s=schedule_item['id']: self.remove_from_schedule(s)
        )

        actions_box.add_widget(edit_btn)
        actions_box.add_widget(time_btn)
        actions_box.add_widget(delete_btn)

        top_row.add_widget(drag_handle)
        top_row.add_widget(position_label)
        top_row.add_widget(request_info)
        top_row.add_widget(actions_box)

        # Информация о заявке
        info_layout = BoxLayout(orientation='vertical', spacing=dp(5))

        address_label = MDLabel(
            text=f"📍 {schedule_item.get('address', 'Адрес не указан')}",
            font_style='Body2',
            theme_text_color='Secondary',
            size_hint_y=None,
            height=dp(25)
        )

        client_label = MDLabel(
            text=f"👤 {schedule_item.get('client_name', 'Клиент не указан')}",
            font_style='Body2',
            theme_text_color='Secondary',
            size_hint_y=None,
            height=dp(25)
        )

        # Время
        time_info = ""
        if schedule_item.get('planned_start'):
            time_info = f"🕐 {schedule_item['planned_start']}"
            if schedule_item.get('planned_end'):
                time_info += f" - {schedule_item['planned_end']}"

        time_label = MDLabel(
            text=time_info or "Время не назначено",
            font_style='Body1',
            theme_text_color='Primary',
            size_hint_y=None,
            height=dp(30)
        )

        info_layout.add_widget(address_label)
        info_layout.add_widget(client_label)
        info_layout.add_widget(time_label)

        layout.add_widget(top_row)
        layout.add_widget(info_layout)
        card.add_widget(layout)

        # Обработчики для перетаскивания
        card.bind(on_touch_down=self.on_card_touch_down)
        card.bind(on_touch_move=self.on_card_touch_move)
        card.bind(on_touch_up=self.on_card_touch_up)

        return card

    def on_card_touch_down(self, card, touch):
        """Начало перетаскивания"""
        if card.collide_point(*touch.pos):
            self.dragging_card = card
            self.drag_start_y = touch.y
            return True
        return False

    def on_card_touch_move(self, card, touch):
        """Перетаскивание карточки"""
        if hasattr(self, 'dragging_card') and self.dragging_card == card:
            # Можно добавить визуальную обратную связь
            card.elevation = 6  # Поднимаем карточку при перетаскивании
            return True
        return False

    def on_card_touch_up(self, card, touch):
        """Завершение перетаскивания"""
        if hasattr(self, 'dragging_card') and self.dragging_card == card:
            card.elevation = 3  # Возвращаем нормальную высоту

            # Определяем новую позицию
            if hasattr(self, 'drag_start_y'):
                delta = touch.y - self.drag_start_y
                if abs(delta) > dp(20):  # Минимальное перемещение
                    direction = 1 if delta > 0 else -1
                    self.move_card_position(card, direction)

            delattr(self, 'dragging_card')
            return True
        return False

    def move_card_position(self, card, direction):
        """Переместить карточку вверх или вниз"""
        current_pos = card.position
        new_pos = current_pos + direction

        # Проверяем границы
        if 0 <= new_pos < len(self.schedule_items):
            # Меняем местами элементы в списке
            self.schedule_items[current_pos], self.schedule_items[new_pos] = \
                self.schedule_items[new_pos], self.schedule_items[current_pos]

            # Обновляем UI
            self.update_schedule_display()

    def update_schedule_display(self):
        """Обновить отображение расписания"""
        self.schedule_container.clear_widgets()

        # Получаем обновленные данные
        date_str = self.selected_date.strftime('%Y-%m-%d')
        schedule_items = self.app.db.get_master_schedule_for_date(self.master_id, date_str)

        # Сортируем по новому порядку
        schedule_dict = {item['id']: item for item in schedule_items}
        ordered_items = []

        for schedule_id in self.schedule_items:
            if schedule_id in schedule_dict:
                ordered_items.append(schedule_dict[schedule_id])

        # Отображаем в новом порядке
        for i, item in enumerate(ordered_items):
            card = self.create_schedule_card(item, i)
            self.schedule_container.add_widget(card)

    def change_date(self, days_delta):
        """Изменить дату"""
        self.selected_date += timedelta(days=days_delta)
        self.date_label.text = self.selected_date.strftime('%d.%m.%Y (%A)')
        self.load_schedule()

    def go_to_today(self, *args):
        """Перейти на сегодня"""
        self.selected_date = date.today()
        self.date_label.text = self.selected_date.strftime('%d.%m.%Y (%A)')
        self.load_schedule()

    def show_date_picker(self, *args):
        """Показать выбор даты"""
        from kivymd.uix.pickers import MDDatePicker
        date_dialog = MDDatePicker(
            year=self.selected_date.year,
            month=self.selected_date.month,
            day=self.selected_date.day
        )
        date_dialog.bind(on_save=self.on_date_selected)
        date_dialog.open()

    def on_date_selected(self, instance, value, date_range):
        """Обработчик выбора даты"""
        self.selected_date = value
        self.date_label.text = value.strftime('%d.%m.%Y (%A)')
        self.load_schedule()

    def add_request_to_schedule(self, *args):
        """Добавить заявку в расписание"""
        if not self.app or not self.app.db:
            return

        # Получаем доступные заявки для мастера
        cursor = self.app.db.conn.cursor()
        date_str = self.selected_date.strftime('%Y-%m-%d')

        # Заявки мастера на эту дату, которые еще не в расписании
        cursor.execute('''
            SELECT r.* 
            FROM requests r
            WHERE r.master_id = ? 
                AND r.request_date = ?
                AND r.id NOT IN (
                    SELECT request_id FROM master_schedule 
                    WHERE master_id = ? AND schedule_date = ?
                )
                AND r.status IN ('ожидает', 'в работе')
            ORDER BY r.created_at DESC
        ''', (self.master_id, date_str, self.master_id, date_str))

        available_requests = cursor.fetchall()

        if not available_requests:
            self.show_dialog("Нет заявок", "Все заявки уже в расписании или нет подходящих заявок")
            return

        # Создаем диалог выбора заявки
        dialog_content = BoxLayout(orientation='vertical', spacing=dp(10))

        for req in available_requests:
            req_dict = dict(req)
            request_btn = MDRaisedButton(
                text=f"№{req_dict.get('request_number', '')} - {req_dict.get('client_name', '')}",
                size_hint_y=None,
                height=dp(50),
                on_release=lambda x, r=req_dict: self.add_request_to_schedule_confirm(r['id'])
            )
            dialog_content.add_widget(request_btn)

        dialog = MDDialog(
            title="Выберите заявку для добавления",
            type="custom",
            content_cls=dialog_content,
            buttons=[
                MDFlatButton(
                    text="Отмена",
                    on_release=lambda x: dialog.dismiss()
                )
            ]
        )
        dialog.open()

    def add_request_to_schedule_confirm(self, request_id):
        """Добавить выбранную заявку в расписание"""
        try:
            cursor = self.app.db.conn.cursor()
            date_str = self.selected_date.strftime('%Y-%m-%d')

            # Определяем следующую позицию
            cursor.execute(
                'SELECT MAX(position) as max_pos FROM master_schedule WHERE master_id = ? AND schedule_date = ?',
                (self.master_id, date_str))
            result = cursor.fetchone()
            next_position = (result['max_pos'] + 1) if result and result['max_pos'] is not None else 0

            # Добавляем в расписание
            cursor.execute('''
                INSERT INTO master_schedule 
                (master_id, request_id, schedule_date, position, planned_start, planned_end)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (self.master_id, request_id, date_str, next_position, '09:00', '10:00'))

            self.app.db.conn.commit()
            self.show_dialog("Успех", "Заявка добавлена в расписание")
            self.load_schedule()

        except Exception as e:
            self.show_dialog("Ошибка", f"Не удалось добавить заявку: {str(e)}")

    def edit_request(self, request_id):
        """Редактировать заявку"""
        if self.app:
            self.app.switch_screen('request', mode='edit', request_id=request_id)

    def edit_schedule_time(self, schedule_id):
        """Редактировать время в расписании"""
        if not self.app or not self.app.db:
            return

        # Получаем текущее время
        cursor = self.app.db.conn.cursor()
        cursor.execute('SELECT * FROM master_schedule WHERE id = ?', (schedule_id,))
        schedule_item = cursor.fetchone()

        if not schedule_item:
            return

        schedule_dict = dict(schedule_item)

        # Создаем форму для редактирования времени
        dialog_content = BoxLayout(
            orientation='vertical',
            spacing=dp(15),
            padding=dp(20),
            size_hint_y=None,
            height=dp(200)
        )

        start_time_field = MDTextField(
            hint_text="Начало (HH:MM)",
            text=schedule_dict.get('planned_start', '09:00'),
            mode='rectangle'
        )

        end_time_field = MDTextField(
            hint_text="Окончание (HH:MM)",
            text=schedule_dict.get('planned_end', '10:00'),
            mode='rectangle'
        )

        travel_time_field = MDTextField(
            hint_text="Время на дорогу (минуты)",
            text=str(schedule_dict.get('travel_time', '30')),
            mode='rectangle'
        )

        notes_field = MDTextField(
            hint_text="Заметки",
            text=schedule_dict.get('notes', ''),
            mode='rectangle'
        )

        dialog_content.add_widget(start_time_field)
        dialog_content.add_widget(end_time_field)
        dialog_content.add_widget(travel_time_field)
        dialog_content.add_widget(notes_field)

        dialog = MDDialog(
            title="Редактирование времени",
            type="custom",
            content_cls=dialog_content,
            buttons=[
                MDFlatButton(
                    text="Отмена",
                    on_release=lambda x: dialog.dismiss()
                ),
                MDRaisedButton(
                    text="Сохранить",
                    on_release=lambda x: self.save_schedule_time(
                        dialog, schedule_id,
                        start_time_field.text,
                        end_time_field.text,
                        travel_time_field.text,
                        notes_field.text
                    )
                )
            ]
        )
        dialog.open()

    def save_schedule_time(self, dialog, schedule_id, start_time, end_time, travel_time, notes):
        """Сохранить изменения времени"""
        try:
            cursor = self.app.db.conn.cursor()

            # Валидация времени
            if start_time and not self.validate_time(start_time):
                self.show_dialog("Ошибка", "Неверный формат времени начала (используйте HH:MM)")
                return

            if end_time and not self.validate_time(end_time):
                self.show_dialog("Ошибка", "Неверный формат времени окончания (используйте HH:MM)")
                return

            travel_time_int = None
            if travel_time and travel_time.strip():
                try:
                    travel_time_int = int(travel_time)
                except ValueError:
                    self.show_dialog("Ошибка", "Время на дорогу должно быть числом (минуты)")
                    return

            cursor.execute('''
                UPDATE master_schedule 
                SET planned_start = ?, planned_end = ?, travel_time = ?, notes = ?
                WHERE id = ?
            ''', (
                start_time if start_time and start_time.strip() else None,
                end_time if end_time and end_time.strip() else None,
                travel_time_int,
                notes.strip(),
                schedule_id
            ))

            self.app.db.conn.commit()
            dialog.dismiss()
            self.show_dialog("Успех", "Время обновлено")
            self.load_schedule()

        except Exception as e:
            self.show_dialog("Ошибка", f"Не удалось сохранить время: {str(e)}")

    def validate_time(self, time_str):
        """Проверка формата времени HH:MM"""
        try:
            if not time_str:
                return True
            parts = time_str.split(':')
            if len(parts) != 2:
                return False
            hour = int(parts[0])
            minute = int(parts[1])
            return 0 <= hour < 24 and 0 <= minute < 60
        except:
            return False

    def remove_from_schedule(self, schedule_id):
        """Удалить заявку из расписания"""
        confirm_dialog = MDDialog(
            title="Подтверждение",
            text="Удалить эту заявку из расписания?",
            buttons=[
                MDFlatButton(
                    text="Отмена",
                    on_release=lambda x: confirm_dialog.dismiss()
                ),
                MDRaisedButton(
                    text="Удалить",
                    theme_text_color='Error',
                    on_release=lambda x: self.confirm_remove_schedule(confirm_dialog, schedule_id)
                )
            ]
        )
        confirm_dialog.open()

    def confirm_remove_schedule(self, dialog, schedule_id):
        """Подтверждение удаления из расписания"""
        try:
            cursor = self.app.db.conn.cursor()
            cursor.execute('DELETE FROM master_schedule WHERE id = ?', (schedule_id,))
            self.app.db.conn.commit()

            dialog.dismiss()
            self.show_dialog("Успех", "Заявка удалена из расписания")
            self.load_schedule()

        except Exception as e:
            self.show_dialog("Ошибка", f"Не удалось удалить: {str(e)}")

    def save_schedule(self, *args):
        """Сохранить изменения расписания"""
        try:
            # Обновляем позиции в базе данных
            for i, schedule_id in enumerate(self.schedule_items):
                self.app.db.update_schedule_position(schedule_id, i)

            self.show_dialog("Успех", "Расписание сохранено")

        except Exception as e:
            self.show_dialog("Ошибка", f"Не удалось сохранить расписание: {str(e)}")

    def clear_schedule(self, *args):
        """Очистить расписание на выбранный день"""
        confirm_dialog = MDDialog(
            title="Подтверждение",
            text="Очистить расписание на этот день?",
            buttons=[
                MDFlatButton(
                    text="Отмена",
                    on_release=lambda x: confirm_dialog.dismiss()
                ),
                MDRaisedButton(
                    text="Очистить",
                    theme_text_color='Error',
                    on_release=lambda x: self.confirm_clear_schedule(confirm_dialog)
                )
            ]
        )
        confirm_dialog.open()

    def confirm_clear_schedule(self, dialog):
        """Подтверждение очистки расписания"""
        try:
            cursor = self.app.db.conn.cursor()
            date_str = self.selected_date.strftime('%Y-%m-%d')
            cursor.execute('DELETE FROM master_schedule WHERE master_id = ? AND schedule_date = ?',
                           (self.master_id, date_str))
            self.app.db.conn.commit()

            dialog.dismiss()
            self.show_dialog("Успех", "Расписание очищено")
            self.load_schedule()

        except Exception as e:
            self.show_dialog("Ошибка", f"Не удалось очистить расписание: {str(e)}")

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

    def go_back(self, *args):
        """Вернуться назад"""
        self.app.switch_screen('masters')