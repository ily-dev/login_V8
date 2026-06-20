
import os
import sys
os.environ['KIVY_LOG_MODE'] = 'PYTHON'

from kivy.config import Config
import logging

sys.stderr = sys.stdout

# Python-Logger konfigurieren: Alles nach stdout (für logcat)
logging.basicConfig(
        stream=sys.stdout, 
        level=logging.DEBUG,
        format='%(levelname)s: %(message)s'
   )

from kivy.core.window import Window
from kivy.utils import platform

# Diese Zeile MUSS vor dem Erstellen der App kommen
if platform == 'android' or platform == 'ios':
    Window.softinput_mode = "below_target"
    #Window.softinput_mode = "resize"

import threading
import queue
import time
import traceback
import datetime

from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivy.lang import Builder
from kivy.clock import Clock
from kivymd.uix.button import MDButton, MDButtonText
from kivymd.uix.label import MDLabel
from kivymd.uix.scrollview import MDScrollView


IS_ANDROID = None
IS_PYDROID = None
JNIUS_AVAILABLE = False
PYTHONSERVICE = None
PYTHONACTIVITY = None
TERMINALACTIVITY = None
INTENT = None

IS_ANDROID = 'android' in sys.platform or 'linux' in sys.platform
IS_PYDROID = 'pydroid' in sys.executable.lower() or 'ru.iiec' in sys.executable

# Globale Log-Datei
LOG_FILE = "/sdcard/python_boot.log"

# ============================================================
# JNIUS IMPORT FÜR LOGGING
# ============================================================
if IS_ANDROID:
    try:
        if not IS_PYDROID:
            from jnius import autoclass, cast
            from android.runnable import run_on_ui_thread
            
            # PythonService Klasse laden
            PYTHONSERVICE = autoclass('org.kivy.android.PythonService')
            PYTHONACTIVITY = autoclass('org.kivy.android.PythonActivity')
            TERMINALACTIVITY = autoclass('com.rk.terminal.ui.activities.terminal.MainActivity')
            INTENT = autoclass('android.content.Intent')
            JNIUS_AVAILABLE = True
        
        else:
            def run_on_ui_thread(func):
                return func
    except Exception:
                error_info = traceback.format_exc()
                # WICHTIG: Schreibe den Fehler ins Logcat, damit wir ihn lesen können!
                JNIUS_AVAILABLE = False
                logging.error(f"❌ load jnius-ERROR:\n{error_info}")

# 1. Definiere immer ein Fallback für run_on_ui_thread
                
#@run_on_ui_thread
def show_log(title, message):
    """Sendet Log an PythonService.showLog"""
    if JNIUS_AVAILABLE:
        try:
            PYTHONSERVICE.showLog(title, message)
        except Exception:
            error_info = traceback.format_exc()
            logging.error(f"❌ Log-Fehler: \n{error_info}")
    else:
        logging.debug(f"[{title}] {message}")
        

def write_log(message, level="INFO"):
    """Schreibt eine Nachricht in die Log-Datei"""
    try:
        with open(LOG_FILE, "a") as f:  # "a" = append (anhängen)
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            f.write(f"{timestamp} - {level}: {message}\n")
        
        if JNIUS_AVAILABLE:
            PYTHONSERVICE.showLog(f"Python: {level}", message)
    except Exception as e:
        logging.error(f"Log-Fehler: {e}")
        
        
 
 # SCHREIBE SOFORT IN EINE DATEI (vor allen anderen Imports!)
try:
    with open(LOG_FILE , "w") as f:
        f.write("PYTHON STARTED!\n")
        f.write(f"sys.path: {sys.path}\n")
        f.write(f"argv: {sys.argv}\n")
        f.write(f"cwd: {os.getcwd()}\n")
    print("Boot log geschrieben")
except Exception as e:
    with open("/sdcard/python_boot_error.log", "w") as f:
        f.write(f"Error: {e}\n")

        

class MainScreen(MDScreen):
    #clasd MainScreen
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.session = None
        self.emulator = None
        self.client = None
        self.output_field = None
        self.output_text = ""
        
        # ========== NEU: Zeilen-Begregung
        self.max_zeilen = 50
        self.log_zeilen = []   
        # ==========================

    def on_enter(self):
        Clock.schedule_once(self.build_ui, 0.5)

    def build_ui(self, dt):
        """Baut das UI für das Termux Terminal"""
        show_log("APP", "KivyMD App wird gestartet...")
        
        if hasattr(self, 'ids') and 'terminal_container' in self.ids:
            self.ids.terminal_container.clear_widgets()
            
            scroll = MDScrollView(
                size_hint=(1, 1),
                do_scroll_x=False,
                do_scroll_y=True,
                bar_width=10,
                bar_color=(0, 1, 0, 0.8),
                bar_inactive_color=(0, 0.5, 0, 0.5)
            )
            
            # MDLabel für kopierbaren Text
            self.output_field = MDLabel(
                text="=== Termux Terminal ===\n\n",
                size_hint_y=None,
                size_hint_x=1,
                font_size="12sp",
                theme_text_color="Custom",
                text_color=(0, 1, 0, 1),
                halign="left",
                valign="top"
            )
            
            # Höhe anpassen (für MDLabel)
            self.output_field.bind(text=self._update_label_height)
            self.output_field.bind(size=self._update_label_height)
            
            scroll.add_widget(self.output_field)
            
            self.ids.terminal_container.add_widget(scroll)
            
            self.log_zeilen = ["=== Termux Terminal ===", ""]
            self.output_text = "=== Termux Terminal ===\n\n"
            
            # Plattform-Info anzeigen
            if not IS_ANDROID:
                self.add_output("[INFO] Nicht auf Android - Terminal nur simuliert")
            elif not JNIUS_AVAILABLE:
                self.add_output("[INFO] jnius nicht verfügbar - Terminal nur simuliert")
            else:
                self.add_output("[INFO] Android erkannt - Terminal bereit")

    def _update_label_height(self, instance, value):
        Clock.schedule_once(lambda dt: self._set_label_height(instance), 0)

    def _set_label_height(self, instance):
        instance.text_size = (instance.width, None)
        instance.height = instance.texture_size[1]
        
    def execute_command(self, command):
        """Führt einen Befehl aus"""
        logging.debug(f"🔍 execute_command -{command}")
        #self.close()
        
        return
        
        if hasattr(self.ids, "log_field"):
            #Eingabe leeren
            self.ids.log_field.text = "" 
        
        """Führt einen Befehl aus"""
        if not IS_ANDROID or not JNIUS_AVAILABLE:
            # Simulation für Pydroid3 oder andere Plattformen
            self.add_output(f"$ {command}")
            self.add_output(f"[Simuliert: {command}]")
            return
        
    
    def on_output(self, text):
        """Callback für Terminal-Ausgabe"""
        Clock.schedule_once(lambda dt, t=text: self.add_output(t), 0)
        
    
    def add_output(self, text):
        # Mehrere Prüfungen
        if text is None:
            logging.debug("add_output: text ist None")
            return
        
        if not isinstance(text, str):
            logging.debug(f"add_output: text ist kein String, sondern {type(text)}")
            return
        
        if text == "":
            logging.debug("add_output: text ist leer")
            return
    
        # Jetzt sicher mit String arbeiten
        neue_zeilen = text.split('\n')
            
        for zeile in neue_zeilen:
            if zeile.strip() != "":
                self.log_zeilen.append(zeile)
        
        if len(self.log_zeilen) > self.max_zeilen:
            ueberschuss = len(self.log_zeilen) - self.max_zeilen
            self.log_zeilen = self.log_zeilen[-self.max_zeilen:]
            # Hinweis einfügen dass Zeilen gelöscht wurden
            self.log_zeilen.insert(0, f"... [{ueberschuss} Zeilen gelöscht] ...")
        
        # Text aus den Zeilen bauen
        self.output_text = '\n'.join(self.log_zeilen)
        
        if self.output_field:
            self.output_field.text = self.output_text
            Clock.schedule_once(lambda dt: self.scroll_to_bottom(), 0.1)


    def scroll_to_bottom(self):
        """Scrollt zum Ende"""
        if hasattr(self, "output_field") and self.output_field:
            if self.output_field.parent:
                self.output_field.parent.scroll_y = 0
                
    def read_output(self):
        """Liest die Terminal-Ausgabe"""
        if self.session:
            try:
                # Text aus der Session lesen
                text = self.session.getTranscriptText()
                logging.debug(f"Ausgabe: {text}")
                return text
            except Exception as e:
                logging.debug(f"Lesefehler: {e}")
                
    
    def clear(self):
        
        self.log_zeilen = ["=== Termux Terminal ===", ""]
        self.output_text = '\n'.join(self.log_zeilen)
        if self.output_field:
            self.output_field.text = self.output_text
    
    
    def on_leave(self):
        """Beim Verlassen des Screens"""
        self.stop_terminal()
            

class MyApp(MDApp):
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.terminal = None
        self.sm = None
        self.log_file = "/sdcard/service_debug.log"
    
    def build(self):
        self.theme_cls.primary_palette = "Green"
        self.root = Builder.load_file("main2.kv")
        return self.root
        
    def on_start(self):
        #
        self.sm = self.root
        self.terminal = self.root.get_screen('main')
        write_log("✅ MDApp : on_start")
    
    def execute_command(self, command):
        """Führt einen Befehl aus"""
        logging.debug(f"🔍 execute_command -{command}")
        self.terminal.add_output(f"$ {command}")
        
        return
        
    
    def refresh_logs(self):
        print("Refresh logs")
        try:
            if os.path.exists(self.log_file):
                with open(self.log_file, 'r') as f:
                    # Lese die Datei zeilenweise
                    lines = f.readlines()
                # Optional: Vorher leeren, falls du das UI-Feld neu aufbauen willst
                # self.terminal.ids.log_field.text = "" 
                
                # Jede Zeile einzeln an add_output übergeben
                for line in lines:
                    # strip() entfernt das Zeilenumbruch-Zeichen am Ende, 
                    # da add_output meist selbst für Zeilenumbrüche sorgt
                    clean_line = line.strip()
                    if clean_line:
                        self.terminal.add_output(clean_line)
                    
            else:
                self.terminal.add_output ("Log-Datei nicht gefunden")
        except Exception as e:
            #self.root.ids.log_field.text = f"Fehler: {e}"
            print(f"Fehler: {e}")

if __name__ == '__main__':
    # Globaler Speicherplatz für den Logger
    logger = None
    
    print("=== App start ===")
    try:
        write_log("✅ MDApp : start MDApp")
        MyApp().run()
    except Exception as e:
        print(f"Fehler: {e}")