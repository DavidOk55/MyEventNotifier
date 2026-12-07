import os
import sys
import json
import traceback
from datetime import datetime, timedelta
from kivy.app import App
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.widget import Widget
from plyer import notification

# ✅ Надёжное определение Android
from kivy.utils import platform
IS_ANDROID = (platform == 'android')

EVENTS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "events.json")


def load_events():
    if not os.path.exists(EVENTS_FILE):
        return []
    try:
        with open(EVENTS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        result = []
        now = datetime.now()
        for e in data:
            event_time = datetime.fromisoformat(e["time"])
            if event_time <= now:
                continue
            rm = e.get("remind_minutes", 30)
            if isinstance(rm, int):
                rm = [rm]
            result.append({
                "title": e["title"],
                "time": event_time,
                "place": e["place"],
                "remind_minutes": rm
            })
        return result
    except Exception:
        return []


def save_events(events):
    data = [{
        "title": e["title"],
        "time": e["time"].isoformat(),
        "place": e["place"],
        "remind_minutes": e["remind_minutes"]
    } for e in events]
    with open(EVENTS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


class MyEventApp(App):
    def on_start(self):
        # Запрашиваем разрешения на уведомления при запуске
        if IS_ANDROID:
            Clock.schedule_once(self.request_permissions, 2.0)

    def request_permissions(self, dt):
        try:
            from android.permissions import request_permissions, Permission
            # POST_NOTIFICATIONS для Android 13+
            request_permissions([Permission.POST_NOTIFICATIONS])
        except Exception as e:
            print(f"Ошибка запроса разрешений: {e}")

    def build(self):
        self.events = load_events()
        self.editing_index = None

        root = BoxLayout(orientation='vertical', padding=dp(15), spacing=dp(10))

        self.title_input = TextInput(hint_text="Название события", multiline=False, size_hint=(1, None), height=dp(45), font_size=dp(16))
        root.add_widget(self.title_input)

        self.date_input = TextInput(hint_text="Дата и время (ГГГГ-ММ-ДД ЧЧ:ММ)", multiline=False, size_hint=(1, None), height=dp(45), font_size=dp(16))
        root.add_widget(self.date_input)

        self.place_input = TextInput(hint_text="Место", multiline=False, size_hint=(1, None), height=dp(45), font_size=dp(16))
        root.add_widget(self.place_input)

        self.reminders_box = BoxLayout(orientation='vertical', size_hint_y=None, spacing=dp(5))
        self.reminders_box.bind(minimum_height=self.reminders_box.setter('height'))
        self.add_reminder_field(can_delete=False)
        root.add_widget(self.reminders_box)

        plus_btn = Button(text="+ Добавить напоминание", size_hint=(1, None), height=dp(40))
        plus_btn.bind(on_press=lambda x: self.add_reminder_field())
        root.add_widget(plus_btn)

        self.add_btn = Button(text="Добавить событие", size_hint=(1, None), height=dp(50), font_size=dp(16))
        self.add_btn.bind(on_press=self.add_or_update_event)
        root.add_widget(self.add_btn)

        scroll = ScrollView(size_hint=(1, 1))
        self.events_layout = BoxLayout(orientation='vertical', size_hint_y=None, spacing=dp(5))
        self.events_layout.bind(minimum_height=self.events_layout.setter('height'))
        scroll.add_widget(self.events_layout)
        root.add_widget(scroll)

        check_btn = Button(text="Проверить ближайшее событие", size_hint=(1, None), height=dp(50), font_size=dp(16))
        check_btn.bind(on_press=self.check_events)
        root.add_widget(check_btn)

        self.refresh_list()
        for event in self.events:
            self.schedule_reminder(event, event["remind_minutes"])
        
        # Таймер для удаления прошедших событий каждую минуту
        Clock.schedule_interval(self.clean_past_events, 60)
        return root

    def add_reminder_field(self, text="", can_delete=True):
        row = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(45), spacing=dp(5))
        txt = TextInput(text=text, hint_text="Минут до события", multiline=False, font_size=dp(16))
        row.add_widget(txt)
        
        if can_delete:
            del_btn = Button(text="X", size_hint=(0.2, 1), font_size=dp(16))
            del_btn.bind(on_press=lambda x: self.reminders_box.remove_widget(row))
            row.add_widget(del_btn)
        else:
            # Заглушка для выравнивания первого поля
            row.add_widget(Widget(size_hint=(0.2, 1)))
            
        self.reminders_box.add_widget(row)

    def get_reminders(self):
        res = []
        for child in self.reminders_box.children:
            txt_input = child.children[1] 
            if isinstance(txt_input, TextInput):
                val = txt_input.text.strip()
                if val:
                    try:
                        res.append(int(val))
                    except ValueError:
                        pass
            else:
                txt_input = child.children[0]
                if isinstance(txt_input, TextInput):
                    val = txt_input.text.strip()
                    if val:
                        try:
                            res.append(int(val))
                        except ValueError:
                            pass
        return res if res else [30]

    def clean_past_events(self, dt):
        now = datetime.now()
        new_events = [e for e in self.events if e["time"] > now]
        if len(new_events) != len(self.events):
            self.events = new_events
            save_events(self.events)
            self.refresh_list()

    def add_or_update_event(self, instance):
        title = self.title_input.text.strip()
        date_str = self.date_input.text.strip()
        place = self.place_input.text.strip()

        if not title or not date_str or not place:
            self.show_message("Заполните все поля")
            return

        try:
            event_time = datetime.strptime(date_str, "%Y-%m-%d %H:%M")
        except ValueError:
            self.show_message("Неверный формат даты. Пример: 2026-12-01 14:30")
            return

        remind_list = self.get_reminders()
        event = {"title": title, "time": event_time, "place": place, "remind_minutes": remind_list}

        if self.editing_index is not None:
            self.events[self.editing_index] = event
            self.editing_index = None
            self.add_btn.text = "Добавить событие"
        else:
            self.events.append(event)

        save_events(self.events)
        self.refresh_list()
        self.schedule_reminder(event, remind_list)

        self.title_input.text = ""
        self.date_input.text = ""
        self.place_input.text = ""
        self.reminders_box.clear_widgets()
        self.add_reminder_field(can_delete=False)

    def edit_event(self, index):
        event = self.events[index]
        self.title_input.text = event["title"]
        self.date_input.text = event["time"].strftime("%Y-%m-%d %H:%M")
        self.place_input.text = event["place"]
        
        self.reminders_box.clear_widgets()
        for i, rm in enumerate(event["remind_minutes"]):
            self.add_reminder_field(str(rm), can_delete=(i > 0))
            
        self.editing_index = index
        self.add_btn.text = "Сохранить изменения"

    def delete_event(self, index):
        del self.events[index]
        save_events(self.events)
        self.refresh_list()

    def schedule_reminder(self, event, remind_minutes_list):
        for minutes in remind_minutes_list:
            reminder_time = event["time"] - timedelta(minutes=minutes)
            now = datetime.now()
            if reminder_time <= now:
                continue

            if IS_ANDROID:
                self.schedule_android_alarm(event, minutes, reminder_time)

    def schedule_android_alarm(self, event, minutes, reminder_time):
        try:
            from jnius import autoclass
            from android import mActivity

            Context = autoclass('android.content.Context')
            Intent = autoclass('android.content.Intent')
            PendingIntent = autoclass('android.app.PendingIntent')
            AlarmManager = autoclass('android.app.AlarmManager')
            BuildVersion = autoclass('android.os.Build$VERSION')
            AlarmClockInfo = autoclass('android.app.AlarmManager$AlarmClockInfo')
            Uri = autoclass('android.net.Uri')

            context = mActivity.getApplicationContext()
            alarm_manager = context.getSystemService(Context.ALARM_SERVICE)
            trigger_ms = int(reminder_time.timestamp() * 1000)

            intent = Intent()
            intent.setClassName(context.getPackageName(), "org.test.myeventnotifier.AlarmReceiver")
            intent.putExtra("title", "Ближайшее событие")
            intent.putExtra("message", f"{event['title']} в {event['time'].strftime('%H:%M')}, {event['place']}")

            request_code = (int(trigger_ms) + minutes) % 100000
            pending = PendingIntent.getBroadcast(
                context, request_code, intent,
                PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE
            )

            # Проверка разрешения (Android 12+)
            if BuildVersion.SDK_INT >= 31:
                if not alarm_manager.canScheduleExactAlarms():
                    # Пытаемся открыть системное окно для выдачи разрешения
                    try:
                        request_intent = Intent("android.settings.REQUEST_SCHEDULE_EXACT_ALARM")
                        request_intent.setData(Uri.parse("package:" + context.getPackageName()))
                        request_intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                        context.startActivity(request_intent)
                        self.show_message("Разрешите 'Будильники и напоминания' в настройках")
                    except Exception as e:
                        self.show_message(f"Не удалось открыть настройки: {e}")
                    return # Прерываем, чтобы пользователь выдал разрешение и попробовал снова

                # Используем setAlarmClock - он может быть надежнее на Tecno
                alarm_clock_info = AlarmClockInfo(trigger_ms, pending)
                alarm_manager.setAlarmClock(alarm_clock_info, pending)
            else:
                alarm_manager.setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, trigger_ms, pending)

        except Exception as e:
            self.show_message(f"Ошибка AlarmManager: {e}")

    def refresh_list(self):
        self.events_layout.clear_widgets()
        if not self.events:
            self.events_layout.add_widget(Label(text="Событий пока нет", size_hint_y=None, height=dp(40), font_size=dp(16)))
            return

        sorted_events = sorted(enumerate(self.events), key=lambda x: x[1]["time"])
        for original_index, e in sorted_events:
            row = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(55), spacing=dp(5))
            text = f"{e['title']} — {e['time'].strftime('%d.%m %H:%M')}, {e['place']}"
            row.add_widget(Label(text=text, size_hint_x=0.5, font_size=dp(14)))

            edit_btn = Button(text="Изменить", size_hint_x=0.25, font_size=dp(14))
            edit_btn.bind(on_press=lambda instance, idx=original_index: self.edit_event(idx))
            row.add_widget(edit_btn)

            del_btn = Button(text="Удалить", size_hint_x=0.25, font_size=dp(14))
            del_btn.bind(on_press=lambda instance, idx=original_index: self.delete_event(idx))
            row.add_widget(del_btn)

            self.events_layout.add_widget(row)

    def check_events(self, instance):
        now = datetime.now()
        future_events = [e for e in self.events if e["time"] > now]
        if not future_events:
            self.show_message("Нет предстоящих событий")
            return

        nearest = min(future_events, key=lambda e: e["time"])
        message = f"{nearest['title']} в {nearest['time'].strftime('%H:%M')}, {nearest['place']}"
        
        if IS_ANDROID:
            try:
                notification.notify(title="Ближайшее событие", message=message, app_name="Event Notifier", timeout=10)
                self.show_message("Уведомление отправлено")
            except Exception as e:
                self.show_message(f"Ошибка: {e}")
        else:
            self.show_message("Эта кнопка работает только на Android")

    def show_message(self, text):
        self.events_layout.clear_widgets()
        msg = TextInput(text=text, readonly=True, size_hint_y=None, height=dp(100), font_size=dp(12))
        self.events_layout.add_widget(msg)

if __name__ == '__main__':
    MyEventApp().run()