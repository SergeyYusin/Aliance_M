from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.properties import ObjectProperty, StringProperty
from kivy.metrics import dp
from kivy.clock import Clock
from kivymd.uix.toolbar import MDTopAppBar
from kivymd.uix.button import MDRaisedButton, MDFlatButton, MDIconButton
from kivymd.uix.label import MDLabel
from kivymd.uix.dialog import MDDialog
from kivymd.uix.card import MDCard
from kivymd.uix.menu import MDDropdownMenu
from kivymd.uix.textfield import MDTextField
from kivymd.uix.list import MDList, OneLineListItem, TwoLineListItem
from datetime import datetime, date, timedelta
import sqlite3


class ClickableStatusLabel(MDLabel):
    """Кликабельный статус"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.parent_card = None

    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos):
            if self.parent_card and hasattr(self.parent_card, 'on_status_click'):
                self.parent_card.on_status_click()
                return True
        return super().on_touch_down(touch)


class RequestCard(MDCard):
    """Карточка заявки с кликабельным статусом и перетаскиванием"""

    def __init__(self, request_data, position, screen_instance, **kwargs):
        super().__init__(**kwargs)
        self.request_data = request_data
        self.position = position
        self.screen = screen_instance
        self.request_id = request_data['id']
        self.drag_start_y = None
        self.drag_touch = None
        self.is_dragging = False
        self.build_card()

    def build_card(self):
        self.size_hint_y = None
        self.height = dp(180)
        self.padding = dp(10)
        self.elevation = 2
        self.ripple_behavior = True

        layout = BoxLayout(orientation='vertical', spacing=dp(3))

        # Верхняя строка с номером и статусом
        top_row = BoxLayout(size_hint_y=None, height=dp(30), spacing=dp(5))

        # Область для перетаскивания (иконка и номер)
        self.drag_area = BoxLayout(size_hint_x=0.15, orientation='horizontal')
        drag_icon = MDLabel(
            text="☰",
            font_size='20sp',
            theme_text_color='Hint'
        )
        drag_icon.bind(on_touch_down=self.on_drag_area_touch_down)

        self.drag_area.add_widget(drag_icon)
        self.drag_area.add_widget(MDLabel(
            text=f"{self.position + 1}.",
            font_style='H6',
            theme_text_color='Primary'
        ))

        # Информация о заявке
        info_label = MDLabel(
            text=f"№{self.request_data.get('request_number', 'Б/Н')}",
            font_style='Subtitle2',
            theme_text_color='Primary',
            size_hint_x=0.5,
            shorten=True,
            shorten_from='right'
        )

        # Статус - КЛИКАБЕЛЬНЫЙ
        status = self.request_data.get('status', 'ожидает')
        status_color = self.screen.get_status_color(status)
        self.status_label = ClickableStatusLabel(
            text=status.upper(),
            theme_text_color='Custom',
            text_color=status_color,
            bold=True,
            size_hint_x=0.35,
            halign='right',
            valign='center'
        )
        self.status_label.parent_card = self

        top_row.add_widget(self.drag_area)
        top_row.add_widget(info_label)
        top_row.add_widget(self.status_label)

        # Основная информация
        main_info = BoxLayout(
            orientation='vertical',
            spacing=dp(2),
            size_hint_y=None,
            height=dp(70)
        )

        # Клиент
        client_name = self.request_data.get('client_name', 'Не указан')
        if len(client_name) > 20:
            client_name = client_name[:17] + "..."

        client_label = MDLabel(
            text=f"Клиент: {client_name}",
            font_style='Body2',
            theme_text_color='Secondary',
            size_hint_y=None,
            height=dp(25)
        )

        # Адрес
        address = self.request_data.get('address', 'Не указан')
        if len(address) > 25:
            address = address[:22] + "..."

        address_label = MDLabel(
            text=f"Адрес: {address}",
            font_style='Body2',
            theme_text_color='Secondary',
            size_hint_y=None,
            height=dp(25)
        )

        # Телефон
        phone_label = MDLabel(
            text=f"Тел: {self.request_data.get('client_phone', 'Не указан')}",
            font_style='Body2',
            theme_text_color='Secondary',
            size_hint_y=None,
            height=dp(25)
        )

        main_info.add_widget(client_label)
        main_info.add_widget(address_label)
        main_info.add_widget(phone_label)

        # Нижняя строка: кнопки
        bottom_row = BoxLayout(
            size_hint_y=None,
            height=dp(40),
            spacing=dp(5),
            padding=[0, dp(5), 0, 0]
        )

        # Кнопка деталей
        details_btn = MDRaisedButton(
            text="Подробнее",
            size_hint_x=0.5,
            on_release=lambda x: self.screen.show_request_details(self.request_data)
        )

        # Кнопка меню
        self.menu_btn = MDIconButton(
            icon='dots-vertical',
            size_hint_x=0.2,
            on_release=lambda x: self.screen.show_request_actions_menu(self.request_data, self.menu_btn)
        )

        bottom_row.add_widget(details_btn)
        bottom_row.add_widget(self.menu_btn)

        layout.add_widget(top_row)
        layout.add_widget(main_info)
        layout.add_widget(bottom_row)

        self.add_widget(layout)

    def on_drag_area_touch_down(self, widget, touch):
        """Обработчик касания области перетаскивания"""
        if widget.collide_point(*touch.pos):
            self.drag_touch = touch
            self.drag_start_y = touch.y
            Clock.schedule_once(lambda dt: self.start_dragging(touch),
                                0.3)  # Задержка для различения клика и перетаскивания
            return True
        return False

    def start_dragging(self, touch):
        """Начать перетаскивание после задержки"""
        if (self.drag_touch == touch and
                self.drag_start_y is not None and
                not self.is_dragging):

            # Проверяем, что палец ещё на месте (не просто клик)
            if abs(touch.y - self.drag_start_y) < dp(5):
                self.is_dragging = True
                self.elevation = 6
                # Захватываем тач для перетаскивания
                touch.grab(self)
                return True

        return False

    def on_touch_move(self, touch, *args):
        """Обработчик перемещения при перетаскивании"""
        if self.is_dragging and touch.grab_current == self:
            # Здесь можно добавить визуальную обратную связь
            return True
        return super().on_touch_move(touch)

    def on_touch_up(self, touch, *args):
        """Обработчик завершения касания"""
        if touch == self.drag_touch:
            if self.is_dragging:
                # Завершаем перетаскивание
                self.elevation = 2
                self.is_dragging = False
                touch.ungrab(self)

                # Определяем направление перетаскивания
                delta = touch.y - self.drag_start_y
                if abs(delta) > dp(40):
                    direction = -1 if delta > 0 else 1
                    self.screen.move_request_position(self.request_id, direction)

                self.drag_touch = None
                self.drag_start_y = None
                return True
            else:
                # Это был просто клик, отменяем запланированное перетаскивание
                self.drag_touch = None
                self.drag_start_y = None

        return super().on_touch_up(touch)

    def on_status_click(self):
        """Обработчик клика по статусу"""
        self.screen.show_status_menu_for_request(self.request_data, self.status_label)


class SimpleMasterScreen(Screen):
    """Экран мастера с исправленным кликабельным статусом и перетаскиванием"""

    app = ObjectProperty(None)
    current_date = StringProperty("")

    def __init__(self, app=None, **kwargs):
        super().__init__(**kwargs)
        self.name = 'master'
        self.app = app
        self.selected_date = date.today()
        self.current_date = self.selected_date.strftime('%d.%m.%Y')
        self.schedule_items = []
        self.build_ui()

    def build_ui(self):
        layout = BoxLayout(orientation='vertical')

        # Панель инструментов
        self.toolbar = MDTopAppBar(
            title=f"Заявки на {self.current_date}",
            elevation=2,
            left_action_items=[['arrow-left', self.go_back]],
            right_action_items=[
                ['magnify', self.show_search_dialog],
                ['calendar-month', self.show_calendar_dialog]
            ]
        )

        # Блок управления датой
        date_controls = BoxLayout(
            size_hint_y=None,
            height=dp(50),
            padding=[dp(10), 0, dp(10), 0],
            spacing=dp(10)
        )

        prev_btn = MDIconButton(
            icon='chevron-left',
            theme_icon_color='Primary',
            on_release=lambda x: self.change_date(-1)
        )

        self.date_label = MDLabel(
            text=self.current_date,
            font_style='H6',
            theme_text_color='Primary',
            halign='center',
            valign='center'
        )

        next_btn = MDIconButton(
            icon='chevron-right',
            theme_icon_color='Primary',
            on_release=lambda x: self.change_date(1)
        )

        date_controls.add_widget(prev_btn)
        date_controls.add_widget(self.date_label)
        date_controls.add_widget(next_btn)

        # Кнопка "Сегодня"
        today_btn = MDRaisedButton(
            text="Сегодня",
            size_hint_x=0.3,
            pos_hint={'center_x': 0.5},
            on_release=self.go_to_today
        )

        # Инструкция по перетаскиванию
        instruction_label = MDLabel(
            text="☰ Удерживайте значок для перетаскивания карточек",
            halign='center',
            theme_text_color='Hint',
            font_style='Caption',
            size_hint_y=None,
            height=dp(30)
        )

        # Список заявок
        self.scroll_view = ScrollView()
        self.requests_container = GridLayout(
            cols=1,
            spacing=dp(8),
            padding=dp(10),
            size_hint_y=None
        )
        self.requests_container.bind(minimum_height=self.requests_container.setter('height'))
        self.scroll_view.add_widget(self.requests_container)

        layout.add_widget(self.toolbar)
        layout.add_widget(date_controls)
        layout.add_widget(today_btn)
        layout.add_widget(instruction_label)
        layout.add_widget(self.scroll_view)

        self.add_widget(layout)

    def on_enter(self):
        """При входе на экран"""
        self.update_title()
        self.load_requests()

    def update_title(self):
        """Обновить заголовок"""
        self.current_date = self.selected_date.strftime('%d.%m.%Y')
        self.toolbar.title = f"Заявки на {self.current_date}"
        self.date_label.text = self.current_date

    def change_date(self, days_delta):
        """Изменить дату"""
        self.selected_date += timedelta(days=days_delta)
        self.update_title()
        self.load_requests()

    def go_to_today(self, *args):
        """Перейти на сегодня"""
        self.selected_date = date.today()
        self.update_title()
        self.load_requests()

    def show_calendar_dialog(self, *args):
        """Показать календарь для выбора даты"""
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
        self.update_title()
        self.load_requests()

    def show_search_dialog(self, *args):
        """Показать диалог поиска"""
        dialog_content = BoxLayout(
            orientation='vertical',
            spacing=dp(15),
            padding=dp(20),
            size_hint_y=None,
            height=dp(150)
        )

        search_field = MDTextField(
            hint_text="Искать заявки...",
            mode='rectangle',
            multiline=False
        )

        dialog_content.add_widget(MDLabel(
            text="Поиск заявки",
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
                    on_release=lambda x: (dialog.dismiss(), self.perform_search(search_field.text))
                )
            ]
        )
        dialog.open()

    def load_requests(self, *args):
        """Загрузить заявки мастера"""
        self.requests_container.clear_widgets()
        self.schedule_items = []

        if not self.app or not self.app.db or not self.app.current_user:
            return

        # Получаем ID мастера
        master_id = self.get_master_id()
        if not master_id:
            return

        # Получаем информацию о мастере
        master_info = self.app.db.get_master_by_id(master_id)
        master_name = master_info['full_name'] if master_info else f"Мастер #{master_id}"

        # Обновляем заголовок
        if len(master_name) > 20:
            master_name = master_name[:17] + "..."
        self.toolbar.title = f"{master_name} | {self.current_date}"

        # Загружаем заявки
        date_str = self.selected_date.strftime('%Y-%m-%d')
        requests = self.app.db.get_requests_by_master_and_date(master_id, date_str)

        if not requests:
            empty_card = MDCard(
                size_hint_y=None,
                height=dp(120),
                padding=dp(20),
                elevation=2
            )

            empty_label = MDLabel(
                text=f"На {self.current_date} заявок нет",
                halign='center',
                theme_text_color='Secondary',
                font_style='H6'
            )

            empty_card.add_widget(empty_label)
            self.requests_container.add_widget(empty_card)
            return

        # Сортируем по позиции
        def sort_key(x):
            position = x.get('position')
            return position if position is not None else 99999

        requests.sort(key=sort_key)

        # Сохраняем данные заявок
        self.schedule_items = [dict(req) for req in requests]

        # Отображаем заявки
        for idx, req_data in enumerate(self.schedule_items):
            card = RequestCard(req_data, idx, self)
            self.requests_container.add_widget(card)

    def move_request_position(self, request_id, direction):
        """Переместить заявку вверх или вниз"""
        current_idx = None
        for i, item in enumerate(self.schedule_items):
            if item['id'] == request_id:
                current_idx = i
                break

        if current_idx is None:
            return

        new_idx = current_idx + direction

        if 0 <= new_idx < len(self.schedule_items):
            self.schedule_items[current_idx], self.schedule_items[new_idx] = \
                self.schedule_items[new_idx], self.schedule_items[current_idx]

            self.update_schedule_order()
            self.load_requests()

    def update_schedule_order(self):
        """Обновить порядок в базе данных"""
        if not self.app or not self.app.db:
            return

        try:
            cursor = self.app.db.conn.cursor()
            date_str = self.selected_date.strftime('%Y-%m-%d')
            master_id = self.get_master_id()

            if not master_id:
                return

            cursor.execute('DELETE FROM master_schedule WHERE master_id = ? AND schedule_date = ?',
                           (master_id, date_str))

            for position, item in enumerate(self.schedule_items):
                cursor.execute('''
                    INSERT INTO master_schedule 
                    (master_id, request_id, schedule_date, position)
                    VALUES (?, ?, ?, ?)
                ''', (master_id, item['id'], date_str, position))

            self.app.db.conn.commit()
            print(f"Порядок обновлен для {len(self.schedule_items)} заявок")

        except Exception as e:
            print(f"Ошибка обновления порядка: {e}")

    def get_master_id(self):
        """Получить ID мастера"""
        username = self.app.current_user.get('username', '')
        master_id = None

        if username == 'master':
            cursor = self.app.db.conn.cursor()
            cursor.execute("SELECT id FROM masters WHERE is_active = 1 LIMIT 1")
            result = cursor.fetchone()
            master_id = result['id'] if result else None
        else:
            master = self.app.db.get_master_by_username(username)
            if master:
                master_id = master['id']

        return master_id

    def show_status_menu_for_request(self, request, caller_widget):
        """Показать меню статусов"""
        if hasattr(self, 'request_actions_menu'):
            try:
                self.request_actions_menu.dismiss()
            except:
                pass

        if hasattr(self, 'single_status_menu'):
            try:
                self.single_status_menu.dismiss()
            except:
                pass

        statuses = [
            ('ожидает', 'В ожидании'),
            ('в работе', 'В работе'),
            ('выполнена', 'Выполнена'),
            ('отменена', 'Отменена'),
            ('не дозвон', 'Не дозвон')
        ]

        menu_items = []
        for status, desc in statuses:
            menu_items.append({
                "viewclass": "TwoLineListItem",
                "text": desc,
                "secondary_text": f"Изменить статус на: {desc.lower()}",
                "height": dp(70),
                "on_release": lambda s=status, r=request: self.update_single_status(r['id'], s)
            })

        self.single_status_menu = MDDropdownMenu(
            caller=caller_widget,
            items=menu_items,
            width=dp(400),
            max_height=dp(400),
            radius=[10, 10, 10, 10],
            border_margin=dp(20),
            ver_growth="down",
            hor_growth="right",
            position="auto"
        )

        self.single_status_menu.open()

    def show_request_actions_menu(self, request, caller_widget):
        """Показать меню действий"""
        if hasattr(self, 'single_status_menu'):
            try:
                self.single_status_menu.dismiss()
            except:
                pass

        menu_items = [
            {
                "viewclass": "TwoLineListItem",
                "text": "Перенести на другую дату",
                "secondary_text": "Изменить дату выполнения",
                "height": dp(70),
                "on_release": lambda r=request: self.reschedule_single_request(r['id'])
            },
            {
                "viewclass": "TwoLineListItem",
                "text": "Редактировать заявку",
                "secondary_text": "Изменить данные заявки",
                "height": dp(70),
                "on_release": lambda r=request: self.edit_request(r['id'])
            },
            {
                "viewclass": "TwoLineListItem",
                "text": "Удалить из расписания",
                "secondary_text": "Убрать из списка на сегодня",
                "height": dp(70),
                "on_release": lambda r=request: self.remove_from_schedule(r['id'])
            }
        ]

        self.request_actions_menu = MDDropdownMenu(
            caller=caller_widget,
            items=menu_items,
            width=dp(380),
            max_height=dp(250),
            radius=[10, 10, 10, 10],
            border_margin=dp(20),
            ver_growth="down",
            hor_growth="left"
        )
        self.request_actions_menu.open()

    def show_request_details(self, request):
        """Показать детали заявки"""
        request_date = request.get('request_date', '')
        if isinstance(request_date, str):
            date_display = request_date
        else:
            try:
                date_display = request_date.strftime('%d.%m.%Y')
            except:
                date_display = str(request_date)

        details_text = f"""
Заявка №{request.get('request_number', 'Б/Н')}
Дата: {date_display}

Адрес: {request.get('address', 'Не указан')}
Квартира: {request.get('apartment', '-')} 
Этаж: {request.get('floor', '-')} 
Подъезд: {request.get('entrance', '-')}

Клиент: {request.get('client_name', 'Не указан')}
Телефон: {request.get('client_phone', 'Не указан')}

Стоимость: {request.get('price', 0)} руб.
Аванс: {request.get('prepayment', 0)} руб.
Материалы: {request.get('materials_cost', 0)} руб.
Часы работы: {request.get('work_hours', 0)} ч.

Вид работ: {request.get('work_type', 'Не указан')}
Комментарий: {request.get('comment', 'Нет')}
Результат: {request.get('result_comment', 'Не заполнен')}

Статус: {request.get('status', 'ожидает')}
Приоритет: {request.get('priority', 'обычный')}
        """

        dialog = MDDialog(
            title=f"Заявка №{request.get('request_number', 'Б/Н')}",
            text=details_text,
            buttons=[
                MDFlatButton(
                    text="Закрыть",
                    on_release=lambda x: dialog.dismiss()
                ),
                MDRaisedButton(
                    text="Редактировать",
                    on_release=lambda x: (dialog.dismiss(), self.edit_request(request['id']))
                ),
                MDRaisedButton(
                    text="Изменить статус",
                    md_bg_color=(0.2, 0.5, 1, 1),
                    on_release=lambda x: (dialog.dismiss(), self.show_status_menu_for_request(request, dialog))
                )
            ],
            size_hint=(0.9, 0.8)
        )
        dialog.open()

    def edit_request(self, request_id):
        """Редактировать заявку"""
        if self.app:
            self.app.switch_screen('request', mode='edit', request_id=request_id)

    def reschedule_single_request(self, request_id):
        """Перенести заявку на другую дату"""
        if hasattr(self, 'request_actions_menu'):
            self.request_actions_menu.dismiss()

        from kivymd.uix.pickers import MDDatePicker
        from datetime import datetime

        try:
            cursor = self.app.db.conn.cursor()
            cursor.execute('SELECT request_date FROM requests WHERE id = ?', (request_id,))
            result = cursor.fetchone()

            if result:
                current_date_str = result['request_date']
                if isinstance(current_date_str, str):
                    current_date = datetime.strptime(current_date_str, '%Y-%m-%d').date()
                else:
                    current_date = date.today()
            else:
                current_date = date.today()
        except:
            current_date = date.today()

        date_dialog = MDDatePicker(
            year=current_date.year,
            month=current_date.month,
            day=current_date.day,
            title="Выберите новую дату"
        )
        date_dialog.bind(on_save=lambda instance, value, date_range:
        self.confirm_reschedule_single_request(request_id, value))
        date_dialog.open()

    def confirm_reschedule_single_request(self, request_id, new_date):
        """Подтвердить перенос заявки"""
        try:
            cursor = self.app.db.conn.cursor()
            new_date_str = new_date.strftime('%Y-%m-%d')

            print(f"Перенос заявки {request_id} на {new_date_str}")

            cursor.execute('SELECT request_date FROM requests WHERE id = ?', (request_id,))
            result = cursor.fetchone()

            if not result:
                self.show_dialog('Ошибка', 'Заявка не найдена')
                return

            old_date = result['request_date']

            cursor.execute('''
                UPDATE requests 
                SET request_date = ?, updated_at = CURRENT_TIMESTAMP 
                WHERE id = ?
            ''', (new_date_str, request_id))

            cursor.execute('''
                INSERT INTO status_history 
                (request_id, old_status, new_status, changed_by, comment)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                request_id,
                'перенос',
                'перенесена',
                self.app.current_user.get('username', 'master'),
                f"Перенос с {old_date} на {new_date_str}"
            ))

            master_id = self.get_master_id()
            if master_id:
                cursor.execute('DELETE FROM master_schedule WHERE master_id = ? AND request_id = ?',
                               (master_id, request_id))

            self.app.db.conn.commit()

            self.show_dialog('Успех', f'Заявка перенесена на {new_date.strftime("%d.%m.%Y")}')
            self.load_requests()

        except Exception as e:
            print(f"Ошибка при переносе: {str(e)}")
            self.show_dialog('Ошибка', f'Не удалось перенести заявку: {str(e)}')

    def update_single_status(self, request_id, new_status):
        """Обновить статус заявки"""
        try:
            cursor = self.app.db.conn.cursor()

            cursor.execute('SELECT status FROM requests WHERE id = ?', (request_id,))
            result = cursor.fetchone()

            if not result:
                self.show_dialog('Ошибка', 'Заявка не найдена')
                return

            old_status = result['status']

            cursor.execute('''
                UPDATE requests 
                SET status = ?, updated_at = CURRENT_TIMESTAMP,
                    completed_at = CASE WHEN ? = 'выполнена' THEN CURRENT_TIMESTAMP ELSE completed_at END
                WHERE id = ?
            ''', (new_status, new_status, request_id))

            cursor.execute('''
                INSERT INTO status_history 
                (request_id, old_status, new_status, changed_by, comment)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                request_id,
                old_status,
                new_status,
                self.app.current_user.get('username', 'master'),
                f"Мастер изменил статус на {new_status}"
            ))

            self.app.db.conn.commit()

            if hasattr(self, 'single_status_menu'):
                self.single_status_menu.dismiss()

            self.show_dialog('Успех', f'Статус изменен на "{new_status}"')
            self.load_requests()

        except Exception as e:
            self.show_dialog('Ошибка', f'Не удалось изменить статус: {str(e)}')

    def remove_from_schedule(self, request_id):
        """Удалить из расписания"""
        dialog = MDDialog(
            title="Подтверждение",
            text="Удалить эту заявку из расписания на сегодня?\n(Заявка останется в системе)",
            buttons=[
                MDFlatButton(
                    text="Отмена",
                    on_release=lambda x: dialog.dismiss()
                ),
                MDRaisedButton(
                    text="Удалить",
                    theme_text_color='Error',
                    on_release=lambda x: (dialog.dismiss(), self.confirm_remove_from_schedule(request_id))
                )
            ]
        )
        dialog.open()

    def confirm_remove_from_schedule(self, request_id):
        """Подтвердить удаление"""
        try:
            cursor = self.app.db.conn.cursor()
            date_str = self.selected_date.strftime('%Y-%m-%d')

            master_id = self.get_master_id()
            if master_id:
                cursor.execute(
                    'DELETE FROM master_schedule WHERE master_id = ? AND request_id = ? AND schedule_date = ?',
                    (master_id, request_id, date_str))

                self.app.db.conn.commit()
                self.show_dialog('Успех', 'Заявка удалена из расписания')
                self.load_requests()

        except Exception as e:
            print(f"Ошибка удаления: {e}")
            self.show_dialog('Ошибка', f'Не удалось удалить: {str(e)}')

    def perform_search(self, search_text):
        """Поиск заявок"""
        if not search_text.strip():
            self.show_dialog('Ошибка', 'Введите текст для поиска')
            return

        if self.app and self.app.db:
            try:
                master_id = self.get_master_id()
                if not master_id:
                    return

                search_pattern = f'%{search_text}%'
                cursor = self.app.db.conn.cursor()
                cursor.execute('''
                    SELECT r.* FROM requests r
                    WHERE r.master_id = ?
                    AND (r.request_number LIKE ? 
                         OR r.address LIKE ? 
                         OR r.client_name LIKE ? 
                         OR r.client_phone LIKE ?)
                    ORDER BY r.request_date DESC
                    LIMIT 20
                ''', (master_id, search_pattern, search_pattern,
                      search_pattern, search_pattern))

                results = cursor.fetchall()

                if not results:
                    self.show_dialog('Результаты', f'По запросу "{search_text}" ничего не найдено')
                    return

                self.show_search_results(results, search_text)

            except Exception as e:
                self.show_dialog('Ошибка', f'Ошибка при поиске: {str(e)}')

    def show_search_results(self, results, search_text):
        """Показать результаты поиска"""
        dialog_content = BoxLayout(orientation='vertical', spacing=dp(10))

        scroll = ScrollView()
        list_view = MDList()

        for req in results:
            req_dict = dict(req)

            item = OneLineListItem(
                text=f"Заявка №{req_dict.get('request_number', '')} - {req_dict.get('client_name', '')}",
                secondary_text=f"{req_dict.get('address', '')}",
                on_release=lambda x, r=req_dict: self.show_request_details(r)
            )
            list_view.add_widget(item)

        scroll.add_widget(list_view)
        dialog_content.add_widget(MDLabel(
            text=f"Найдено: {len(results)} заявок",
            halign='center',
            size_hint_y=None,
            height=dp(40)
        ))
        dialog_content.add_widget(scroll)

        dialog = MDDialog(
            title=f"Результаты поиска: '{search_text}'",
            type="custom",
            content_cls=dialog_content,
            buttons=[
                MDFlatButton(
                    text="Закрыть",
                    on_release=lambda x: dialog.dismiss()
                )
            ],
            size_hint=(0.9, 0.8)
        )
        dialog.open()

    def get_status_color(self, status):
        """Получить цвет статуса"""
        colors = {
            'ожидает': (1, 0.6, 0, 1),
            'в работе': (0.2, 0.5, 1, 1),
            'выполнена': (0, 0.7, 0, 1),
            'отменена': (1, 0.2, 0.2, 1),
            'не дозвон': (0.5, 0.5, 0.5, 1)
        }
        return colors.get(status, (0.5, 0.5, 0.5, 1))

    def go_back(self, *args):
        """Вернуться назад"""
        self.app.switch_screen('main')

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
            ],
            size_hint=(0.8, None)
        )
        dialog.open()