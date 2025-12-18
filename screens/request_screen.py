from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivymd.uix.toolbar import MDTopAppBar
from kivymd.uix.button import MDRaisedButton, MDFlatButton, MDTextButton
from kivymd.uix.textfield import MDTextField
from kivymd.uix.label import MDLabel
from kivymd.uix.dialog import MDDialog
from kivymd.uix.menu import MDDropdownMenu
from kivymd.uix.pickers import MDDatePicker
from datetime import datetime, date
from kivy.metrics import dp
from kivy.properties import ObjectProperty, StringProperty, NumericProperty
import re


class RequestScreen(Screen):
    """Экран создания и редактирования заявок"""

    app = ObjectProperty(None)
    mode = StringProperty('add')  # 'add' или 'edit'
    request_id = NumericProperty(None)

    def __init__(self, app=None, **kwargs):
        super().__init__(**kwargs)
        self.name = 'request'
        self.app = app
        self.selected_date = date.today()
        self.selected_master_id = None
        self.selected_company_id = None
        self.selected_status = 'ожидает'
        self.selected_priority = 'обычный'
        self.build_ui()

    def build_ui(self):
        layout = BoxLayout(orientation='vertical')

        # Панель инструментов
        self.toolbar = MDTopAppBar(
            title="Новая заявка",
            elevation=4,
            left_action_items=[['arrow-left', self.go_back]],
            right_action_items=[['content-save', self.save_request]]
        )

        # Прокручиваемая форма
        self.scroll = ScrollView()
        self.form_layout = BoxLayout(
            orientation='vertical',
            padding=dp(20),
            spacing=dp(15),
            size_hint_y=None
        )
        self.form_layout.bind(minimum_height=self.form_layout.setter('height'))
        self.scroll.add_widget(self.form_layout)

        layout.add_widget(self.toolbar)
        layout.add_widget(self.scroll)
        self.add_widget(layout)

        self.build_form()

    def build_form(self):
        """Построить форму с полями"""
        self.form_layout.clear_widgets()

        # Словарь для хранения ссылок на поля
        self.fields = {}

        # 1. Номер заявки (автоматический или ручной)
        from kivymd.uix.boxlayout import MDBoxLayout
        number_layout = MDBoxLayout(size_hint_y=None, height=dp(60), spacing=dp(10))

        self.fields['request_number'] = MDTextField(
            hint_text="Номер заявки",
            mode="rectangle",
            size_hint_x=0.7,
            helper_text="Оставьте пустым для автономера"
        )

        generate_btn = MDRaisedButton(
            text="Сгенерировать",
            size_hint_x=0.3,
            on_release=self.generate_request_number
        )

        number_layout.add_widget(self.fields['request_number'])
        number_layout.add_widget(generate_btn)
        self.form_layout.add_widget(number_layout)

        # 2. Основные поля
        basic_fields = [
            ('address', 'Адрес*', 'home'),
            ('apartment', 'Квартира', 'door'),
            ('floor', 'Этаж', 'stairs'),
            ('entrance', 'Подъезд', 'door-closed'),
            ('client_name', 'ФИО клиента*', 'account'),
            ('client_phone', 'Телефон клиента*', 'phone'),
            ('price', 'Стоимость работ (руб)*', 'cash'),
            ('prepayment', 'Аванс (руб)', 'cash-check'),
            ('materials_cost', 'Стоимость материалов (руб)', 'package-variant'),
            ('work_hours', 'Часы работы', 'clock'),
            ('work_type', 'Вид работ', 'hammer-wrench'),
            ('comment', 'Комментарий', 'comment-text'),
            ('result_comment', 'Результат выполнения', 'check-circle')
        ]

        for field_name, hint_text, icon in basic_fields:
            field = MDTextField(
                hint_text=hint_text,
                mode="rectangle",
                icon_left=icon,
                required='*' in hint_text
            )
            self.fields[field_name] = field
            self.form_layout.add_widget(field)

        # 3. Кнопка выбора даты
        date_layout = MDBoxLayout(size_hint_y=None, height=dp(60), spacing=dp(10))
        self.date_label = MDLabel(
            text=f"Дата: {self.selected_date.strftime('%d.%m.%Y')}",
            theme_text_color='Primary',
            size_hint_x=0.7
        )
        date_btn = MDRaisedButton(
            text="Выбрать дату",
            size_hint_x=0.3,
            on_release=self.show_date_picker
        )
        date_layout.add_widget(self.date_label)
        date_layout.add_widget(date_btn)
        self.form_layout.add_widget(date_layout)

        # 4. Кнопки выбора: мастер, компания, статус, приоритет
        dropdown_configs = [
            ('master', 'Выбрать мастера', self.show_masters_menu),
            ('company', 'Выбрать УК', self.show_companies_menu),
            ('status', 'Статус: ожидает', self.show_status_menu),
            ('priority', 'Приоритет: обычный', self.show_priority_menu)
        ]

        for field_name, btn_text, callback in dropdown_configs:
            btn_layout = MDBoxLayout(size_hint_y=None, height=dp(60))
            btn = MDTextButton(
                text=btn_text,
                on_release=callback
            )
            btn_layout.add_widget(btn)
            self.form_layout.add_widget(btn_layout)
            setattr(self, f'{field_name}_btn', btn)

        # 5. Кнопки сохранения/удаления
        action_layout = MDBoxLayout(
            size_hint_y=None,
            height=dp(70),
            spacing=dp(10),
            padding=[0, dp(20), 0, 0]
        )

        if self.mode == 'edit' and self.request_id:
            delete_btn = MDFlatButton(
                text="Удалить",
                theme_text_color="Error",
                on_release=self.delete_request
            )
            action_layout.add_widget(delete_btn)

        cancel_btn = MDFlatButton(
            text="Отмена",
            on_release=self.go_back
        )

        save_btn = MDRaisedButton(
            text="Сохранить" if self.mode == 'add' else "Обновить",
            on_release=self.save_request
        )

        action_layout.add_widget(cancel_btn)
        action_layout.add_widget(save_btn)
        self.form_layout.add_widget(action_layout)

    def generate_request_number(self, instance):
        """Сгенерировать номер заявки"""
        if self.app and self.app.db:
            try:
                next_number = self.app.db.get_next_request_number()
                self.fields['request_number'].text = next_number
            except:
                # Если БД недоступна, генерируем простой номер
                import random
                self.fields[
                    'request_number'].text = f"REQ-{datetime.now().strftime('%y%m%d')}-{random.randint(100, 999)}"

    def show_date_picker(self, instance):
        """Показать выбор даты"""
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
        self.date_label.text = f"Дата: {value.strftime('%d.%m.%Y')}"

    def show_masters_menu(self, instance):
        """Показать меню выбора мастера"""
        if not self.app or not self.app.db:
            return

        masters = self.app.db.get_all_masters(active_only=True)
        if not masters:
            self.show_dialog("Нет мастеров", "Сначала добавьте мастеров в разделе 'Мастера'")
            return

        menu_items = []
        # Опция "Без мастера"
        menu_items.append({
            "viewclass": "OneLineListItem",
            "text": "Без мастера",
            "height": dp(40),
            "on_release": lambda: self.select_master(None, "Без мастера")
        })

        for master in masters:
            master_text = f"{master['full_name']} ({master.get('specialty', 'Универсал')})"
            menu_items.append({
                "viewclass": "OneLineListItem",
                "text": master_text,
                "height": dp(40),
                "on_release": lambda m=master: self.select_master(m['id'], m['full_name'])
            })

        self.masters_menu = MDDropdownMenu(
            caller=instance,
            items=menu_items,
            width=dp(300),
            max_height=dp(300)
        )
        self.masters_menu.open()

    def select_master(self, master_id, master_name):
        """Выбрать мастера"""
        self.selected_master_id = master_id
        self.master_btn.text = f"Мастер: {master_name}"
        if hasattr(self, 'masters_menu'):
            self.masters_menu.dismiss()

    def show_companies_menu(self, instance):
        """Показать меню выбора компании"""
        if not self.app or not self.app.db:
            return

        companies = self.app.db.get_all_companies(active_only=True)
        if not companies:
            self.show_dialog("Нет компаний", "Сначала добавьте компании в БД")
            return

        menu_items = []
        for company in companies:
            menu_items.append({
                "viewclass": "OneLineListItem",
                "text": company['name'],
                "height": dp(40),
                "on_release": lambda c=company: self.select_company(c['id'], c['name'])
            })

        self.companies_menu = MDDropdownMenu(
            caller=instance,
            items=menu_items,
            width=dp(300),
            max_height=dp(300)
        )
        self.companies_menu.open()

    def select_company(self, company_id, company_name):
        """Выбрать компанию"""
        self.selected_company_id = company_id
        self.company_btn.text = f"УК: {company_name}"
        if hasattr(self, 'companies_menu'):
            self.companies_menu.dismiss()

    def show_status_menu(self, instance):
        """Показать меню выбора статуса"""
        statuses = [
            ('ожидает', '⏳'),
            ('в работе', '🔧'),
            ('выполнена', '✅'),
            ('отменена', '❌'),
            ('не дозвон', '📞')
        ]

        menu_items = []
        for status, icon in statuses:
            menu_items.append({
                "viewclass": "OneLineListItem",
                "text": f"{icon} {status.capitalize()}",
                "height": dp(40),
                "on_release": lambda s=status: self.select_status(s)
            })

        self.status_menu = MDDropdownMenu(
            caller=instance,
            items=menu_items,
            width=dp(200),
            max_height=dp(250)
        )
        self.status_menu.open()

    def select_status(self, status):
        """Выбрать статус"""
        self.selected_status = status
        self.status_btn.text = f"Статус: {status}"
        if hasattr(self, 'status_menu'):
            self.status_menu.dismiss()

    def show_priority_menu(self, instance):
        """Показать меню выбора приоритета"""
        priorities = [
            ('низкий', '🔽'),
            ('обычный', '➡️'),
            ('высокий', '🔼'),
            ('срочный', '🚨')
        ]

        menu_items = []
        for priority, icon in priorities:
            menu_items.append({
                "viewclass": "OneLineListItem",
                "text": f"{icon} {priority.capitalize()}",
                "height": dp(40),
                "on_release": lambda p=priority: self.select_priority(p)
            })

        self.priority_menu = MDDropdownMenu(
            caller=instance,
            items=menu_items,
            width=dp(200),
            max_height=dp(250)
        )
        self.priority_menu.open()

    def select_priority(self, priority):
        """Выбрать приоритет"""
        self.selected_priority = priority
        self.priority_btn.text = f"Приоритет: {priority}"
        if hasattr(self, 'priority_menu'):
            self.priority_menu.dismiss()

    def validate_form(self):
        """Валидация формы"""
        required_fields = ['address', 'client_name', 'client_phone', 'price']

        for field_name in required_fields:
            field = self.fields.get(field_name)
            if field and not field.text.strip():
                return False, f"Заполните обязательное поле: {field.hint_text}"

        # Валидация телефона
        phone = self.fields['client_phone'].text.strip()
        if not re.match(r'^(\+7|8)[\d\s\-\(\)]{10,}$', phone):
            return False, "Введите корректный номер телефона"

        # Валидация цены
        try:
            price = float(self.fields['price'].text.replace(',', '.'))
            if price < 0:
                return False, "Цена не может быть отрицательной"
        except ValueError:
            return False, "Введите корректную цену"

        # Валидация аванса и материалов
        for field_name in ['prepayment', 'materials_cost']:
            field = self.fields.get(field_name)
            if field and field.text.strip():
                try:
                    value = float(field.text.replace(',', '.'))
                    if value < 0:
                        return False, f"{field.hint_text} не может быть отрицательным"
                except ValueError:
                    return False, f"Введите корректное значение для {field.hint_text}"

        return True, ""

    def save_request(self, instance):
        """Сохранить заявку"""
        is_valid, error_message = self.validate_form()
        if not is_valid:
            self.show_dialog("Ошибка", error_message)
            return

        # Собираем данные
        request_data = {
            'request_number': self.fields['request_number'].text.strip() or None,
            'request_date': self.selected_date,
            'address': self.fields['address'].text.strip(),
            'apartment': self.fields['apartment'].text.strip(),
            'floor': self.fields['floor'].text.strip(),
            'entrance': self.fields['entrance'].text.strip(),
            'client_name': self.fields['client_name'].text.strip(),
            'client_phone': self.fields['client_phone'].text.strip(),
            'company_id': self.selected_company_id,
            'price': float(self.fields['price'].text.replace(',', '.')),
            'prepayment': float(self.fields['prepayment'].text.replace(',', '.')) if self.fields[
                'prepayment'].text.strip() else 0.0,
            'materials_cost': float(self.fields['materials_cost'].text.replace(',', '.')) if self.fields[
                'materials_cost'].text.strip() else 0.0,
            'master_id': self.selected_master_id,
            'work_hours': float(self.fields['work_hours'].text.replace(',', '.')) if self.fields[
                'work_hours'].text.strip() else 0.0,
            'status': self.selected_status,
            'priority': self.selected_priority,
            'work_type': self.fields['work_type'].text.strip(),
            'comment': self.fields['comment'].text.strip(),
            'result_comment': self.fields['result_comment'].text.strip(),
            'created_by': self.app.current_user['username'] if self.app and self.app.current_user else 'unknown'
        }

        try:
            if self.mode == 'add':
                # Добавляем новую заявку
                request_id = self.app.db.add_request(request_data)
                if request_id:
                    self.show_dialog("Успех", f"Заявка №{request_data.get('request_number', '')} создана!")
                    self.clear_form()
                else:
                    self.show_dialog("Ошибка", "Не удалось создать заявку")
            else:
                # Редактируем существующую заявку
                if self.request_id:
                    request_data['updated_by'] = self.app.current_user[
                        'username'] if self.app and self.app.current_user else 'unknown'
                    self.app.db.update_request(self.request_id, request_data)
                    self.show_dialog("Успех", "Заявка обновлена!")
                    self.go_back()

        except Exception as e:
            self.show_dialog("Ошибка сохранения", f"Произошла ошибка: {str(e)}")

    def clear_form(self):
        """Очистить форму"""
        for field in self.fields.values():
            field.text = ''

        self.selected_date = date.today()
        self.date_label.text = f"Дата: {self.selected_date.strftime('%d.%m.%Y')}"

        self.selected_master_id = None
        if hasattr(self, 'master_btn'):
            self.master_btn.text = "Выбрать мастера"

        self.selected_company_id = None
        if hasattr(self, 'company_btn'):
            self.company_btn.text = "Выбрать УК"

        self.selected_status = 'ожидает'
        if hasattr(self, 'status_btn'):
            self.status_btn.text = "Статус: ожидает"

        self.selected_priority = 'обычный'
        if hasattr(self, 'priority_btn'):
            self.priority_btn.text = "Приоритет: обычный"

    def delete_request(self, instance):
        """Удалить заявку"""
        if not self.request_id:
            return

        confirm_dialog = MDDialog(
            title="Подтверждение удаления",
            text="Вы уверены, что хотите удалить эту заявку?",
            buttons=[
                MDFlatButton(
                    text="Отмена",
                    on_release=lambda x: confirm_dialog.dismiss()
                ),
                MDRaisedButton(
                    text="Удалить",
                    theme_text_color="Error",
                    on_release=lambda x: self.confirm_delete(confirm_dialog)
                )
            ]
        )
        confirm_dialog.open()

    def confirm_delete(self, dialog):
        """Подтверждение удаления заявки"""
        try:
            self.app.db.delete_request(self.request_id)
            dialog.dismiss()
            self.show_dialog("Успех", "Заявка удалена")
            self.go_back()
        except Exception as e:
            self.show_dialog("Ошибка", f"Не удалось удалить заявку: {str(e)}")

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

    def go_back(self, instance=None):
        """Вернуться на главный экран"""
        self.app.switch_screen('main')

    def load_request_data(self, request_id):
        """Загрузить данные заявки для редактирования"""
        if not self.app or not self.app.db:
            self.show_dialog("Ошибка", "Нет подключения к базе данных")
            return

        request = self.app.db.get_request_by_id(request_id)
        if not request:
            self.show_dialog("Ошибка", f"Заявка #{request_id} не найдена")
            return

        # Устанавливаем режим редактирования
        self.mode = 'edit'
        self.request_id = request_id

        # Обновляем заголовок
        request_number = request.get('request_number', '')
        if request_number:
            self.toolbar.title = f"Редактирование заявки №{request_number}"
        else:
            self.toolbar.title = f"Редактирование заявки #{request_id}"

        # Заполняем поля
        for field_name, field in self.fields.items():
            if field_name in request and request[field_name] is not None:
                # Преобразуем значения для отображения
                value = request[field_name]
                if isinstance(value, float):
                    field.text = str(int(value)) if value.is_integer() else str(value)
                else:
                    field.text = str(value)

        # Устанавливаем дату
        if request.get('request_date'):
            if isinstance(request['request_date'], str):
                try:
                    self.selected_date = datetime.strptime(request['request_date'], '%Y-%m-%d').date()
                except:
                    self.selected_date = date.today()
            else:
                # Если это уже date объект
                self.selected_date = request['request_date']

            if hasattr(self, 'date_label'):
                self.date_label.text = f"Дата: {self.selected_date.strftime('%d.%m.%Y')}"

        # Устанавливаем мастера
        if request.get('master_id'):
            master = self.app.db.get_master_by_id(request['master_id'])
            if master:
                self.selected_master_id = master['id']
                if hasattr(self, 'master_btn'):
                    self.master_btn.text = f"Мастер: {master['full_name']}"

        # Устанавливаем компанию
        if request.get('company_id'):
            self.selected_company_id = request['company_id']
            company_name = "Неизвестно"
            companies = self.app.db.get_all_companies()
            for company in companies:
                if company['id'] == request['company_id']:
                    company_name = company['name']
                    break
            if hasattr(self, 'company_btn'):
                self.company_btn.text = f"УК: {company_name}"

        # Устанавливаем статус и приоритет
        if request.get('status'):
            self.selected_status = request['status']
            if hasattr(self, 'status_btn'):
                self.status_btn.text = f"Статус: {request['status']}"

        if request.get('priority'):
            self.selected_priority = request['priority']
            if hasattr(self, 'priority_btn'):
                self.priority_btn.text = f"Приоритет: {request['priority']}"

        # Отладочная информация
        print(f"Загружена заявка #{request_id}:")
        print(f"  Номер: {request.get('request_number')}")
        print(f"  Адрес: {request.get('address')}")
        print(f"  Клиент: {request.get('client_name')}")
        print(f"  Статус: {request.get('status')}")
        print(f"  Мастер ID: {request.get('master_id')}")
        print(f"  Компания ID: {request.get('company_id')}")

    def on_enter(self):
        """Действия при входе на экран"""
        if self.mode == 'add':
            self.clear_form()
            self.toolbar.title = "Новая заявка"
            # Автогенерация номера заявки
            self.generate_request_number(None)
        elif self.mode == 'edit' and self.request_id:
            # При входе в режиме редактирования загружаем данные
            self.load_request_data(self.request_id)