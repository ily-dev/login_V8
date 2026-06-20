import logging
import traceback
from datetime import datetime
from kivy.clock import Clock
from kivymd.uix.screen import MDScreen
from kivymd.uix.label import MDLabel
from kivymd.uix.scrollview import MDScrollView


class SafeLogHandler(logging.Handler):
    def __init__(self):
        super().__init__()
        self.log_buffer = []

    def emit(self, record):
        uhrzeit = datetime.now().strftime("%H:%M:%S.%f")[:-3]  # 18:45:34.343
        log_entry = f"[{uhrzeit}] [{record.levelname}]: {record.getMessage()}"
        self.log_buffer.append(log_entry)



class TerminalScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.log_zeilen = []
        self.max_zeilen = 50
        
        my_logger = logging.getLogger("terminal_logger")
        kivy_logger = SafeLogHandler()
        my_logger.addHandler(kivy_logger)
        my_logger.setLevel(logging.DEBUG)
        
        root_logger = logging.getLogger()
        root_logger.addHandler(kivy_logger)
        root_logger.setLevel(logging.DEBUG)

    def on_enter(self):
        Clock.schedule_once(self.baue_terminal, 0.5)
        Clock.schedule_interval(self.update_logs, 0.3)

    def baue_terminal(self, dt):
        try:
            if hasattr(self, 'ids') and 'terminal_container' in self.ids:
                if not hasattr(self, 'scroll'):
                    self.scroll = MDScrollView(
                        size_hint=(1, 1),
                        do_scroll_x=False,
                        do_scroll_y=True,
                        bar_width=10,
                        bar_color=(0, 1, 0, 0.8),
                        bar_inactive_color=(0, 0.5, 0, 0.5)
                    )
                    
                    self.label = MDLabel(
                        text="=== Terminal Logger ===\n\n",
                        theme_text_color="Custom",
                        text_color=(0, 1, 0, 1),
                        halign="left",
                        valign="top",
                        size_hint_y=None,
                        markup=True
                    )
                    
                    self.label.bind(size=self._update_height)
                    self.label.bind(text=self._update_height)
                    
                    self.scroll.add_widget(self.label)
                    self.ids.terminal_container.add_widget(self.scroll)
                    self.log_zeilen = ["=== Terminal Logger ===", ""]
                    
        except Exception as e:
            print(f"Fehler: {e}")

    def _update_height(self, instance, value):
        Clock.schedule_once(lambda dt: self._set_height(instance), 0)

    def _set_height(self, instance):
        instance.text_size = (instance.width, None)
        instance.height = instance.texture_size[1]

    def update_logs(self, dt):
        try:
            if hasattr(self, 'label') and kivy_logger.log_buffer:
                for log in kivy_logger.log_buffer:
                    self.log_zeilen.append(log)
                
                kivy_logger.log_buffer.clear()
                
                if len(self.log_zeilen) > self.max_zeilen:
                    ueberschuss = len(self.log_zeilen) - self.max_zeilen
                    self.log_zeilen = self.log_zeilen[-self.max_zeilen:]
                    self.log_zeilen.insert(0, f"... [{ueberschuss} Zeilen gelöscht] ...")
                
                self.label.text = '\n'.join(self.log_zeilen)
                
        except:
            pass

    def set_max_zeilen(self, anzahl):
        self.max_zeilen = anzahl
        
    def clear(self):
        """Löscht die Terminal Ausgabe"""
        self.output_text ="=== Terminal Logger ===\n\n",
        if len(self.log_zeilen)>2:
            self.log_zeilen = self.output_text
            
            self.label.text = '\n'.join(self.log_zeilen)

    def on_leave(self):
        pass