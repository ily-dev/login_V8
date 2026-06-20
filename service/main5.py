"""
main.py - KivyMD 2.0 App für ReTerminal Service
Verwendung: python3 main.py
"""

print("start")

import os
import sys
import threading
import time
#import traceback
import datetime

from kivy.clock import Clock
from kivy.lang import Builder
from kivy.metrics import dp
from kivy.properties import StringProperty, BooleanProperty
from kivy.uix.scrollview import ScrollView
from kivy.core.window import Window
from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivymd.uix.toolbar import MDTopAppBar
from kivymd.uix.button import MDButton
from kivymd.uix.textfield import MDTextField
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.label import MDLabel
from kivymd.uix.list import MDList, OneLineListItem
from kivymd.uix.navigationdrawer import MDNavigationDrawer, MDNavigationDrawerMenu, MDNavigationDrawerHeader, MDNavigationDrawerLabel, MDNavigationDrawerDivider
from kivymd.uix.navigationdrawer import MDNavigationDrawerItem
from kivymd.uix.navigationdrawer import MDNavigationDrawerIcon

from kivy.utils import platform
import logging



IS_PYDROID = 'pydroid' in sys.executable.lower() or 'ru.iiec' in sys.executable

# ============================================================
# JNIUS IMPORT FÜR LOGGING
# ============================================================
try:
    if platform == 'android' and not IS_PYDROID:
        from jnius import autoclass, cast
        from android.runnable import run_on_ui_thread
        
        # PythonService Klasse laden
        PythonService = autoclass('org.kivy.android.PythonService')
        JNIUS_AVAILABLE = True
    
    else:
        def run_on_ui_thread(func):
            return func
except Exception:
            #error_info = traceback.format_exc()
            # WICHTIG: Schreibe den Fehler ins Logcat, damit wir ihn lesen können!
            JNIUS_AVAILABLE = False
            logging.debug(f"❌ load jnius-ERROR:\n{error_info}")



def show_log(title, message):
    """Sendet Log an PythonService.showLog"""
    if JNIUS_AVAILABLE:
        try:
            PythonService.showLog(title, message)
        except Exception as e:
            print(f"Log Fehler: {e}")
    else:
        print(f"[{title}] {message}")

# ============================================================
# KV LAYOUT (in Python Code)
# ============================================================
KV = '''
<MainScreen>:
    BoxLayout:
        orientation: 'vertical'

        MDTopAppBar:
            id: toolbar
            title: "ReTerminal Service"
            elevation: 4
            pos_hint: {"top": 1}
            md_bg_color: app.theme_cls.primary_color
            specific_text_color: 1, 1, 1, 1
            
            left_action_items:
                [["menu", lambda x: nav_drawer.set_state("open")]]
            
            right_action_items:
                [["refresh", lambda x: app.refresh_logs()]]

        BoxLayout:
            orientation: 'vertical'
            padding: dp(10)
            spacing: dp(10)

            MDTextField:
                id: log_textfield
                hint_text: "Log Ausgabe"
                text: ""
                multiline: True
                readonly: True
                size_hint_y: 0.9
                font_size: "12sp"
                background_color: 0.05, 0.05, 0.05, 1
                fill_color: 0.1, 0.1, 0.1, 1
                text_color: 0, 1, 0, 1
                hint_text_color: 0.5, 0.5, 0.5, 1

            MDButton:
                text: "Log aktualisieren"
                on_release: app.refresh_logs()
                size_hint_y: 0.1
                md_bg_color: 0.2, 0.6, 0.2, 1
                text_color: 1, 1, 1, 1

MDNavigationDrawer:
    id: nav_drawer
    radius: (0, dp(18), dp(18), 0)
    
    MDNavigationDrawerMenu:
        
        MDNavigationDrawerHeader:
            title: "ReTerminal"
            title_color: app.theme_cls.primary_color
            text: "Service Menu"
        
        MDNavigationDrawerDivider:
        
        MDNavigationDrawerLabel:
            text: "Einstellungen"
        
        MDNavigationDrawerItem:
            text: "Dark/Light Mode"
            icon: "theme-light-dark"
            on_release: app.toggle_theme()
        
        MDNavigationDrawerDivider:
        
        MDNavigationDrawerItem:
            text: "Log löschen"
            icon: "delete"
            on_release: app.clear_log()
        
        MDNavigationDrawerItem:
            text: "Log speichern"
            icon: "content-save"
            on_release: app.save_log()
        
        MDNavigationDrawerDivider:
        
        MDNavigationDrawerLabel:
            text: "Info"
        
        MDNavigationDrawerItem:
            text: "Version 1.0"
            icon: "information"
            on_release: app.show_info()
'''

# ============================================================
# MAIN SCREEN
# ============================================================
class MainScreen(MDScreen):
    pass

# ============================================================
# KIVYMD APP
# ============================================================
class ReTerminalServiceApp(MDApp):
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.log_file = "/sdcard/service_debug.log"
        self.auto_refresh = True
        self.refresh_thread = None
    
    def build(self):
        show_log("APP", "KivyMD App wird gestartet...")
        
        # Theme einstellen
        self.theme_cls.primary_palette = "Green"
        self.theme_cls.theme_style = "Dark"
        
        # KV laden
        #self.root = Builder.load_string(KV)
        
        # Log-Datei initial lesen
        Clock.schedule_once(lambda dt: self.refresh_logs(), 0.5)
        
        # Auto-Refresh starten
        self.start_auto_refresh()
        
        show_log("APP", "KivyMD App gestartet")
        return self.root
    
    def start_auto_refresh(self):
        """Startet automatisches Log-Update alle 2 Sekunden"""
        def update():
            while self.auto_refresh:
                Clock.schedule_once(lambda dt: self.refresh_logs(), 0)
                time.sleep(2)
        
        self.refresh_thread = threading.Thread(target=update, daemon=True)
        self.refresh_thread.start()
        show_log("APP", "Auto-Refresh gestartet")
    
    def refresh_logs(self):
        """Liest die Log-Datei und zeigt sie im Textfeld an"""
        try:
            if os.path.exists(self.log_file):
                with open(self.log_file, 'r') as f:
                    content = f.read()
                
                # Textfeld aktualisieren
                textfield = self.root.ids.log_textfield
                textfield.text = content
                
                # Zum Ende scrollen
                Clock.schedule_once(lambda dt: self.scroll_to_end(), 0.1)
                
                show_log("APP", f"Log aktualisiert: {len(content)} Zeichen")
            else:
                self.root.ids.log_textfield.text = f"Log-Datei nicht gefunden:\n{self.log_file}"
                show_log("APP", f"Log-Datei nicht gefunden: {self.log_file}")
        except Exception as e:
            self.root.ids.log_textfield.text = f"Fehler beim Lesen: {e}"
            show_log("ERROR", f"Lesefehler: {e}")
    
    def scroll_to_end(self):
        """Scrollt das Textfeld zum Ende"""
        textfield = self.root.ids.log_textfield
        textfield.cursor = (0, len(textfield.text))
        textfield.focus = True
        textfield.focus = False
    
    def toggle_theme(self):
        """Wechselt zwischen Dark und Light Mode"""
        if self.theme_cls.theme_style == "Dark":
            self.theme_cls.theme_style = "Light"
            show_log("THEME", "Light Mode aktiviert")
        else:
            self.theme_cls.theme_style = "Dark"
            show_log("THEME", "Dark Mode aktiviert")
    
    def clear_log(self):
        """Löscht die Log-Datei"""
        try:
            if os.path.exists(self.log_file):
                with open(self.log_file, 'w') as f:
                    f.write("")
                self.refresh_logs()
                show_log("APP", "Log-Datei gelöscht")
        except Exception as e:
            show_log("ERROR", f"Löschen fehlgeschlagen: {e}")
    
    def save_log(self):
        """Speichert Log als Kopie"""
        try:
            if os.path.exists(self.log_file):
                import datetime
                timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                backup_file = f"/sdcard/service_debug_log_{timestamp}.txt"
                
                with open(self.log_file, 'r') as src:
                    with open(backup_file, 'w') as dst:
                        dst.write(src.read())
                
                show_log("APP", f"Log gespeichert: {backup_file}")
        except Exception as e:
            show_log("ERROR", f"Speichern fehlgeschlagen: {e}")
    
    def show_info(self):
        """Zeigt Info-Dialog"""
        show_log("INFO", "ReTerminal Service v1.0")
    
    def on_stop(self):
        self.auto_refresh = False
        show_log("APP", "App wird beendet")
        super().on_stop()


# ============================================================
# MAIN
# ============================================================
if __name__ == '__main__':
    show_log("START", "ReTerminal Service wird gestartet")
    
    # Schreibe Test-Log
    test_log = "/sdcard/service_debug.log"
    with open(test_log, 'w') as f:
        f.write("=== ReTerminal Service Log ===\n")
        f.write(f"Startzeit: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("================================\n\n")
    
    ReTerminalServiceApp().run()