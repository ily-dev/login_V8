import os
import sys
sys.stderr = sys.stdout

os.environ['KIVY_GRAPHICS'] = 'gles'

# Kivy-Logging konfigurieren


from kivy.config import Config

# Erzwingt die Nutzung von OpenGL ES 3 (wichtig für Material Design 3 / KivyMD 2.0)
Config.set('graphics', 'multisamples', '0')
os.environ['KIVY_LOG_MODE'] = 'PYTHON'


# stderr auf stdout umleiten, damit auch C-Fehler im Log landen


#softkeyboard
from kivy.core.window import Window #wichtig oben
from kivy.utils import platform


# Diese Zeile MUSS vor dem Erstellen der App kommen
if platform == 'android' or platform == 'ios':
    Window.softinput_mode = "below_target"
    #Window.softinput_mode = "resize"

# Erst danach kommen deine anderen Imports und die App-Klasse


import logging
# Python-Logger konfigurieren: Alles nach stdout (für logcat)
logging.basicConfig(
        stream=sys.stdout, 
        level=logging.DEBUG,
        format='%(levelname)s: %(message)s'
    )
    
import traceback
import datetime
import ctypes
import subprocess
from ctypes import CDLL

from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivy.lang import Builder
from kivy.factory import Factory
from kivy.core.window import Window
from kivy.uix.screenmanager import SlideTransition , FadeTransition, SwapTransition
from kivymd.uix.screenmanager import MDScreenManager
from kivymd.uix.appbar import MDTopAppBar
from kivy.animation import Animation
from kivy.metrics import dp


from kivymd.uix.button import MDButton, MDButtonText
from kivymd.uix.label import MDLabel
from kivymd.uix.screen import MDScreen
from kivy.clock import Clock
from kivy.utils import get_color_from_hex as hex_color
from jnius import autoclass

from android.permissions import request_permissions, Permission
from android.storage import primary_external_storage_path

IS_ANDROID = 'android' in sys.platform or 'linux' in sys.platform
PYTHONACTIVITY = None

if IS_ANDROID:
    try:
        from jnius import autoclass
        from android.runnable import run_on_ui_thread
        JNIUS_AVAILABLE = True
        
        # Klasse laden
        
        PYTHONSERVICE = autoclass('org.kivy.android.PythonService')
        PYTHONACTIVITY = autoclass('org.kivy.android.PythonActivity')
        TERMINALACTIVITY = autoclass('com.rk.terminal.ui.activities.terminal.MainActivity')
        INTENT = autoclass('android.content.Intent')
       
        # showLog aufrufen (static method)
        PYTHONSERVICE.showLog("PYTHON", "Hallo vom Python-Main!")
        
    except ImportError:
        #Fallback wenn jinus nicht installiert
        def run_on_ui_thread(func):
            return func
        JNIUS_AVAILABLE = False
        
    except Exception:
        error_info = traceback.format_exc()
        # WICHTIG: Schreibe den Fehler ins Logcat, damit wir ihn lesen können!
        logging.debug(f"❌ load jnius-ERROR:\n{error_info}")
        JNIUS_AVAILABLE = False
        
else:
    def run_on_ui_thread(func):
        return func
    JNIUS_AVAILABLE = False


# Globale Log-Datei
LOG_FILE = "/sdcard/python_boot.log"

#ssh = SSHClientWrapper()
#print(f"Backend: {ssh._backend_type}")



def write_log(message, level="INFO"):
    """Schreibt eine Nachricht in die Log-Datei"""
    try:
        with open(LOG_FILE, "a") as f:  # "a" = append (anhängen)
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            f.write(f"{timestamp} - {level}: {message}\n")
        
        if JNIUS_AVAILABLE:
            PYTHONSERVICE.showLog(f"Python: {level}", message)
    except Exception as e:
        print(f"Log-Fehler: {e}")
        

# Log-Datei leeren beim Start
with open(LOG_FILE, "a") as f:
    f.write(f"=== Python gestartet: {datetime.datetime.now()} ===\n")


# 1. Pfad-Fix für Pydroid 3
#current_dir = os.path.dirname(os.path.abspath(__file__))
#if current_dir not in sys.path:
#    sys.path.append(current_dir)
    
# 1. Pfad-Korrektur: Sicherstellen, dass das App-Verzeichnis im Systempfad ist
app_path = os.path.dirname(os.path.abspath(__file__))
if app_path not in sys.path:
    sys.path.insert(0, app_path)


# 2. Modulare Pakete importieren
write_log("=== elemente laden ======")
import ui_elements
write_log("=== components laden ====")
#import components 
write_log("=== screen laden ========")
import screens
write_log("=======================")
    
# main.py - Ersetze den Import-Block damit
try:
    write_log("=== components laden ====")
    
    # ★ Spezieller Import mit SyntaxError-Fang
    try:
        import components
        write_log("✅ components erfolgreich geladen")
    except SyntaxError as e:
        # ★ SyntaxError speziell fangen!
        error_info = f"""
        ❌ SYNTAX-FEHLER in components!
        Datei: {e.filename}
        Zeile: {e.lineno}
        Text: {e.text}
        Fehler: {e.msg}
        Offset: {e.offset}
        """
        write_log(error_info)
        print(error_info)
        
        # In separate Datei schreiben
        with open("/sdcard/syntax_error.log", "w") as f:
            f.write(error_info)
            f.write("\n" + "="*60 + "\n")
            f.write(traceback.format_exc())
        
        raise  # Oder Fallback
        
    except IndentationError as e:
        # ★ IndentationError speziell fangen!
        error_info = f"""
        ❌ EINRÜCKUNGS-FEHLER in components!
        Datei: {e.filename}
        Zeile: {e.lineno}
        Text: {e.text}
        Fehler: {e.msg}
        """
        write_log(error_info)
        print(error_info)
        
        with open("/sdcard/indentation_error.log", "w") as f:
            f.write(error_info)
            f.write("\n" + "="*60 + "\n")
            f.write(traceback.format_exc())
        
        raise
        
    except Exception as e:
        # ★ Alle anderen Fehler
        error_info = traceback.format_exc()
        write_log(f"❌ import - ERROR:\n{error_info}")
        raise
        
except Exception as e:
    write_log(f"❌ components konnte nicht geladen werden: {e}")
    # App trotzdem starten (Fallback)
    components = None
    
    
    
_log = False
__version__ = "1.0.2"
__package__ = "loginapp2"

logging.debug(" ⚠️ alles importiert!!! ")

# ============================================================
# SSH-TEST
# ============================================================

from components.sidebar.pip_manager import SSHClientWrapper

# main.py - Nach dem SSH-Test
# main.py - Korrigierte SSH-Test-Funktion
def test_ssh_connection():
    """Testet die SSH-Verbindung und zeigt alle Sessions korrekt an"""
    write_log("=" * 60)
    write_log("🔍 Teste SSHClientWrapper...")
    write_log("=" * 60)
    
    try:
        ssh = SSHClientWrapper(
            host='localhost',
            port=2222,
            username='test',
            password='alpine'
        )
        write_log("✅ SSHClientWrapper erstellt")
        
        if ssh.connect():
            write_log("✅ SSH-Verbindung erfolgreich!")
            
            # ★ 1. Test-Befehl
            write_log("📝 Führe Test-Befehl aus...")
            result = ssh.cmd("echo 'Hallo vom SSH-Test!'")
            write_log(f"✅ Ergebnis: {result['stdout']}")
            
            # ★ 2. ALLE SESSIONS MIT PS (EINFACHE AUSGABE)
            write_log("\n" + "=" * 80)
            write_log("📋 ALLE PROZESSE (ps aux)")
            write_log("=" * 80)
            
            # Einfaches ps aux ohne Parsing - zeigt alles
            result = ssh.cmd("ps aux")
            if result['success']:
                lines = result['stdout'].split('\n')
                write_log(f"   Gesamt: {len(lines)} Zeilen")
                write_log("-" * 80)
                
                # Zeige ALLE Zeilen
                for line in lines:
                    if line.strip():
                        write_log(f"   {line}")
            else:
                write_log(f"   ❌ ps aux fehlgeschlagen: {result['stderr']}")
            
            write_log("=" * 80)
            
            # ★ 3. NUR BASH/SHELL PROZESSE
            write_log("\n" + "=" * 80)
            write_log("📋 SHELL-PROZESSE (bash/sh/zsh)")
            write_log("=" * 80)
            
            result = ssh.cmd("ps aux | grep -E 'bash|sh|zsh' | grep -v grep")
            if result['success'] and result['stdout']:
                for line in result['stdout'].split('\n'):
                    if line.strip():
                        write_log(f"   {line}")
            else:
                write_log("   Keine Shell-Prozesse gefunden")
            
            write_log("=" * 80)
            
            # ★ 4. NUR SSH-PROZESSE
            write_log("\n" + "=" * 80)
            write_log("📋 SSH-PROZESSE")
            write_log("=" * 80)
            
            result = ssh.cmd("ps aux | grep ssh | grep -v grep")
            if result['success'] and result['stdout']:
                for line in result['stdout'].split('\n'):
                    if line.strip():
                        write_log(f"   {line}")
            else:
                write_log("   Keine SSH-Prozesse gefunden")
            
            write_log("=" * 80)
            
            # ★ 5. ALLE TERMINALS (TTYs) mit who
            write_log("\n" + "=" * 80)
            write_log("📋 TERMINAL-SESSIONS (who)")
            write_log("=" * 80)
            
            result = ssh.cmd("who -u")
            if result['success'] and result['stdout']:
                for line in result['stdout'].split('\n'):
                    if line.strip():
                        write_log(f"   {line}")
            else:
                write_log("   Keine Terminal-Sessions gefunden")
                write_log("   (Versuche: who, w, last)")
            
            # ★ 6. Alternative: w (zeigt aktuelle Sessions)
            write_log("\n" + "=" * 80)
            write_log("📋 AKTUELLE SESSIONS (w)")
            write_log("=" * 80)
            
            result = ssh.cmd("w")
            if result['success'] and result['stdout']:
                for line in result['stdout'].split('\n'):
                    if line.strip():
                        write_log(f"   {line}")
            else:
                write_log("   Keine Sessions gefunden (w)")
            
            write_log("=" * 80)
            
            # ★ 7. PID, TTY, NAME mit ps (einfach)
            write_log("\n" + "=" * 80)
            write_log("📋 SESSIONS (PID | TTY | NAME)")
            write_log("=" * 80)
            
            result = ssh.cmd("ps -eo pid,tty,comm | grep -E 'bash|sh|zsh|ssh' | grep -v grep")
            if result['success'] and result['stdout']:
                for line in result['stdout'].split('\n'):
                    if line.strip():
                        write_log(f"   {line}")
            else:
                write_log("   Keine Sessions gefunden")
            
            write_log("=" * 80)
            
            # ★ 8. AKTUELLE SHELL-SESSION
            write_log("\n" + "=" * 80)
            write_log("📋 AKTUELLE SHELL-SESSION ($$)")
            write_log("=" * 80)
            
            result = ssh.cmd("echo 'PID der aktuellen Shell:' && echo $$ && ps -p $$")
            if result['success']:
                for line in result['stdout'].split('\n'):
                    if line.strip():
                        write_log(f"   {line}")
            
            write_log("=" * 80)
            
            # ★ 9. NACHRICHT AN ALLE TERMINALS
            write_log("\n📝 Sende Nachricht an alle Terminals...")
            
            # Methode 1: wall
            result = ssh.cmd("echo '🔔 Hallo von Pydroid3!' | wall")
            write_log(f"   wall: {result['stdout']}")
            
            # Methode 2: An alle TTYs schreiben
            result = ssh.cmd("who | awk '{print $2}'")
            if result['success'] and result['stdout']:
                ttys = result['stdout'].strip().split('\n')
                for tty in ttys:
                    if tty.strip():
                        ssh.cmd(f"echo '🔔 Hallo von Pydroid3!' > /dev/{tty}")
                        write_log(f"   ✅ Nachricht an {tty} gesendet")
            
            write_log("   ✅ Broadcast-Nachricht gesendet")
            
            ssh.close()
            write_log("\n🔌 Verbindung geschlossen")
            
        else:
            write_log("❌ Verbindung fehlgeschlagen!")
            write_log("   Tipp: Läuft SSHD im Proot?")
            
    except Exception as e:
        write_log(f"❌ Fehler: {e}")
        import traceback
        write_log(traceback.format_exc())
    
    write_log("=" * 60)
    
    
# ★ Test ausführen (nach den Imports)
test_ssh_connection()


class MainStructureScreen(MDScreen):
    pass
        
class MainApp(MDApp):
    def __init__(self, **kw):
        super().__init__(**kw)
        logging.debug(" ✅ MainApp init")
        # Design-Einstellungen
        self.theme_cls.theme_style = "Dark"
        self.theme_cls.primary_palette = "Blue"
        
        self.is_ready = False
        self.sidebar = None
        self.topapp = None
        self.status = None
        self.dropdown = None
        self.sm = None
        
        self.back_click_count = 0  # Der Zähler startet bei 0
        logging.debug(" ✅ MainApp init - end")
        
        
    def build(self):
        #build MDApp
        logging.debug(" ✅ MainApp build")
        
        # Root laden
        self.root = self.safe_load_kv("main_gui.kv")
        
        return self.root
        
    def safe_load_kv(self, kv_filename):
        '''Lädt eine KV-Datei, fängt Fehler ab und gibt sie weiß aus.'''
        
        logging.debug(" 🔍 safe load  aufgerufen")
        
        #verzeichnis von main.py
        #base_path = os.path.dirname(__file__)
        base_path= self.get_running_app().directory
        
        #path + kv_filename
        file_path = os.path.join(base_path, kv_filename)
        logging.debug(f" 🔍 file path : {file_path}")
    
        try:
            if os.path.exists(file_path):
                return Builder.load_file(file_path)
                
            else:
                sys.stdout.write(f"⚠️ INFO: Datei nicht gefunden: {file_path}\n")
                return MDLabel(text=
                f"File not Found: {file_path}"
                ) # Fallback
        except Exception:
            error_info = traceback.format_exc()
            # WICHTIG: Schreibe den Fehler ins Logcat, damit wir ihn lesen können!
            logging.error(f"❌ KV-PARSER-ERROR:\n{error_info}")
            
            # Gib ein Label zurück, das den Fehler auf dem Handy anzeigt
            return MDLabel(
                text=f"KLICK MICH FÜR DETAILS:\n{error_info[:500]}",
                md_bg_color="red",
                theme_text_color="Custom",
                text_color=(1, 1, 1, 1),
                halign="center"
            )
        finally:
            logging.debug(f" 🔍   safe load  : end")
        
    
    def on_key_down(self, window, key, scancode, codepoint, modifier):
        #taste betaetigt
        logging.debug(f" 🔍 Taste gedrückt : {key}")
        if key == 27: # Android Zurück / ESC
            return self.handle_back_button()
        return False
    
    def handle_back_button(self):
        # 1. Sicherheits-Check & Sidebar (wie gehabt)
        if not self.root or not hasattr(self.root, 'ids'):
            return False

        if 'nav_drawer' in self.root.ids:
            if self.root.ids.nav_drawer.state == "open":
                #self.root.ids.nav_drawer.set_state("close")
                return True

        # 2. Screen-Navigation
        if 'screen_manager' in self.root.ids:
            home_screens = ["terminal_setting_screen", "editor", "samples_screen" , "pip_manager_screen3" ]
            
            if self.sm.current in home_screens:
                # Zurück zum Home-Screen
                
                logging.debug(f" 🔍 Screen current : {self.sm.current}")
                
                self.sm.transition = FadeTransition(duration=.2)
                #self.sm.current = "ssh_terminal"
                logging.debug(f" 🔍 Screen current : {self.sm.current}")
                
                return True
                
                self.back_click_count = 0 # Zähler zurücksetzen, da wir navigiert haben
                return True
            
            # 3. Zähler-Logik auf dem Home-Screen
            self.back_click_count += 1
            
            logging.debug(f" 🔍 Klick : {self.back_click_count}")
                
            
            if self.back_click_count < 3: # Ändere die 3 auf 4, wenn du 4 Klicks willst
                
                
                logging.debug(f" 🔍 Noch : {3 - self.back_click_count} mal drücken zum Beenden")
                return True # App bleibt offen
        
        # Erst wenn der Zähler >= 3 ist, wird False zurückgegeben
        return False
        
    def toggle_status(self, *args):
        #animation height and opacity
        if not self.status:
            return
            
        # Zielwerte festlegen
        is_visible = self.status.height > 0
        target_h = 0 if is_visible else dp(40)
        target_o = 0 if is_visible else 1 # 0 = unsichtbar, 1 = sichtbar
        
        # Animation für Höhe UND Deckkraft
        anim = Animation(height=target_h, opacity=target_o, duration=0.3, t='out_quad')
        anim.start(self.status)
    
    def toggle_topbar(self, *args):
        #start animation
        if not self.status:
            return
    
        # Ziel-Höhe bestimmen: Wenn sie aktuell > 0 ist, fahre sie auf 0.
        # Sonst fahre sie auf die Standardhöhe (z.B. 56dp).
        target_height = 0 if self.status.height > 0 else dp(50)
            
        
        # Animation erstellen
        # duration: Zeit in Sekunden
        # t: 'transition' (in_out_cubic macht es schön weich)
        anim = Animation(height=target_height, duration=1.0, t='in_out_cubic')
        
        # Animation starten
        anim.start(self.status)
    

    def on_screen_switch(self,screen_name):
        #current change
        logging.debug(f" 🔍 Screen change switch - {screen_name}")
        if not self.sm:
            return # Abbrechen
        if self.sm.has_screen(screen_name):
            new_screen=self.sm.get_screen(screen_name)
            if hasattr(new_screen, 'screen_title'):
                self.topapp.title_text = new_screen.screen_title
                logging.debug(f" 🔍 Screen change switch  change:  {new_screen.screen_title} ")
                
        
    def on_start(self):
        
        logging.debug(" ✅ MainApp on_start")
        if not self.root:
            logging.debug(" ❌ Root noch nicht geladen!")
            return
        else:
            outer_sm = self.root.ids.main_content_sm
            
            for screen in outer_sm.screens:
                logging.debug(f" 🔍 outer noch{ screen} geladen!")
                
            if outer_sm:
                try:
                    self.main_structure= outer_sm.get_screen("main_content")
                    
                    #first topappbar find
                    if "shared_top_bar" in self.main_structure.ids:
                         self.topapp= self.main_structure.ids.shared_top_bar
                         #self.topapp.height = "10dp"
                         logging.debug(f"  🔍  shared_status_bar")
        
                         if "dot_button" in self.topapp.ids:
                             self.dropdown = self.topapp.ids.dot_button
                             logging.debug(f" 🔍  dropdown")
                         else:
                             logging.debug(" ❌ ID dropdown nicht gefunden!")
                    else:
                          logging.debug(" ❌ ID topapp nicht gefunden!")
                          
                    
                    if "screen_manager" in self.main_structure.ids:
                        self.sm = self.main_structure.ids.screen_manager
                        #alle screen on_start ausgefuhrt
                        for screen in self.sm.screens:
                            if hasattr(screen, "on_start"):
                                screen.on_start()
            
                        self.sm.transition = FadeTransition(duration=0.5) # 1.0 ist sehr langsam zum Testen
                        logging.debug(f" 🔍  sm aktiv")
                    else:
                        logging.debug(" ❌ ID 'screen_manager' nicht gefunden!")
                    
                    if "shared_status_bar" in self.main_structure.ids:
                         self.status =self.main_structure.ids.shared_status_bar
                    else:
                         logging.debug(" ❌ ID status nicht gefunden!")
                              
                except Exception as e:
                    error_detail = traceback.format_exc()
                    logging.debug(f" ❌ Kritischer Fehler im Screen-Pfad:\n{error_detail}")
                    logging.debug(f" ❌ Screen 'main_content' nicht gefunden: {e}")
            else:
                logging.debug(" ❌ Äußerer MDScreenManager nicht gefunden!")
            
            if 'nav_drawer' in self.root.ids:
                self.sidebar = self.root.ids.nav_drawer
                self.sidebar.opening_time = 0.8 # Etwas schneller ist oft angenehmer
                self.sidebar.closing_time = 0.2
                
                logging.debug(f"  🔍  sidebar")
            
            if "shared_status_bar" in self.main_structure.ids:
               self.status_bar = self.main_structure.ids.shared_status_bar
               if "status_bereit" in self.status_bar.ids:
                   self.statusbereit = self.status_bar.ids.status_bereit
                   self.statusbereit.text = "System bereit"
        
                
        # Zurück-Taste binden
        #Window.bind(on_keyboard=self.on_key_down)
        logging.debug("🔍 Window-Keyboard  ist on_start aktiv!")
        
        logging.debug("🚀  MainApp  on_start - ende")
        
    def get_sm(self):
        #werte abfragen
        return self.sm
        
    def get_topapp(self):
        return self.topapp
        
        
    @property
    def version(self):
        return __version__
    
    def toggle_sidebar(self, toggle):
        logging.debug(f"🚀 Open Sidebar : {toggle}")
        if self.sidebar:
            self.sidebar.set_state("toggle")

    #toggle dark - light
    def toggle_theme(self, condition):
        logging.debug(f"🚀 Change Theme : {condition}")
        #umschalten dark-light
        self.theme_cls.theme_style = "Dark" if self.theme_cls.theme_style == "Light" else "Light"
        
        #start animation
        #self.toggle_topbar()
        
        #start animation height/opacity
        self.toggle_status()
        
    def on_kv_post(self, base_widget):
        # ui aufgebaut
        logging.debug("🔍 Ui-fertig  gebaut !")
        
        self.is_ready = True
        
    def execute_terminal_command(command):
        """Führt einen Befehl im ReTerminal-Session aus"""
        try:
            TerminalSession = autoclass('com.termux.terminal.TerminalSession')
            TerminalEmulator = autoclass('com.termux.terminal.TerminalEmulator')
            
            # Eine neue Session erstellen
            session = TerminalSession(
                "/system/bin/sh",      # shellPath
                "/",                    # cwd
                [],                     # args
                [],                     # env
                2000,                   # transcriptRows
                None                    # client (TerminalSessionClient)
            )
            
            # Befehl schreiben
            session.write(command.encode() + b'\n')
            
            # Oder über den Emulator:
            # emulator = session.getEmulator()
            # emulator.append(command.encode(), len(command))
            
            print(f"✅ Befehl gesendet: {command}")
            return True
        except Exception as e:
            print(f"❌ Fehler: {e}")
            return False
    
    @run_on_ui_thread
    def open_terminal(self):
        print("Start Terminal")
        if platform != 'android':
            print("Terminal-Start nur auf Android verfügbar")
            return
        
        try:
            intent = INTENT(PYTHONACTIVITY.mActivity, TERMINALACTIVITY)
            PYTHONACTIVITY.mActivity.startActivity(intent)
            print("✅ ReTerminal gestartet!")
        except Exception as e:
            print(f"❌ Fehler: {e}")
            
    def navigate_to(self, screen_name):
        logging.debug("🔍 Change screen over navigate_to !")
        if isinstance (self.sm, MDScreenManager):
            self.sm.current = screen_name
            if self.sidebar:
                self.sidebar.set_state("close")

    def close(self):
        write_log("🔍 Close MDApp over Exit Button !")
        
        if JNIUS_AVAILABLE:
            try:
                # 1. Activity holen
                PythonActivity = autoclass('org.kivy.android.PythonActivity')
                activity = PythonActivity.mActivity
                write_log(f"📱 Activity: {activity}")
                
                # 2. Prüfen ob ReTerminal im Hintergrund ist
                is_in_background = self.check_if_in_background(activity)
                write_log(f"📊 ReTerminal im Hintergrund: {is_in_background}")
                
                if is_in_background:
                    # ★ ReTerminal in den Vordergrund holen
                    write_log("🔄 ReTerminal in den Vordergrund holen...")
                    self.bring_to_front(activity)
                    write_log("✅ ReTerminal im Vordergrund")
                else:
                    # ★ ReTerminal in den Hintergrund verschieben
                    write_log("📱 ReTerminal in den Hintergrund verschieben...")
                    activity.moveTaskToBack(True)
                    write_log("✅ ReTerminal im Hintergrund")
                    
            except Exception as e:
                write_log(f"❌ Fehler in JNIUS-Modus: {e}")
                write_log(traceback.format_exc())
                self.stop()
        else:
            write_log("📱 JNIUS nicht verfügbar - beende App (Pydroid3)")
            self.stop()


# ============================================================
# HILFSFUNKTIONEN (mit JNIUS_AVAILABLE-Prüfung)
# ============================================================

    def check_if_in_background(self, activity):
        """
        Prüft ob die App im Hintergrund ist.
        Gibt True zurück wenn im Hintergrund, False wenn im Vordergrund.
        """
        if not JNIUS_AVAILABLE:
            return False
        
        try:
            # ★ Methode 1: Über ActivityManager
            ActivityManager = autoclass('android.app.ActivityManager')
            am = activity.getSystemService('activity')
            
            # ★ Running Tasks prüfen
            tasks = am.getRunningTasks(1)
            if tasks and tasks.size() > 0:
                top_activity = tasks.get(0).topActivity
                if top_activity:
                    package_name = top_activity.getPackageName()
                    # Prüfen ob die App im Vordergrund ist
                    is_foreground = package_name == activity.getPackageName()
                    return not is_foreground
            return False
            
        except Exception as e:
            write_log(f"⚠️ check_if_in_background Fehler: {e}")
            # ★ Fallback: Über isFinishing()
            if hasattr(activity, 'isFinishing'):
                return activity.isFinishing()
            return False
    
    
    def bring_to_front(self, activity):
        """
        Holt die App in den Vordergrund.
        """
        if not JNIUS_AVAILABLE:
            return False
        
        try:
            # ★ Methode 1: FLAG_ACTIVITY_REORDER_TO_FRONT
            Intent = autoclass('android.content.Intent')
            intent = Intent(activity, activity.getClass())
            intent.setFlags(Intent.FLAG_ACTIVITY_REORDER_TO_FRONT)
            activity.startActivity(intent)
            write_log("✅ App in Vordergrund (FLAG_ACTIVITY_REORDER_TO_FRONT)")
            return True
            
        except Exception as e:
            write_log(f"⚠️ Methode 1 fehlgeschlagen: {e}")
            
            try:
                # ★ Methode 2: ActivityManager.moveToFront()
                ActivityManager = autoclass('android.app.ActivityManager')
                am = activity.getSystemService('activity')
                tasks = am.getAppTasks()
                
                for task in tasks:
                    base_activity = task.getTaskInfo().baseActivity
                    if base_activity and base_activity.getClassName() == activity.getClass().getName():
                        task.moveToFront()
                        write_log("✅ App in Vordergrund (moveToFront)")
                        return True
                        
            except Exception as e2:
                write_log(f"⚠️ Methode 2 fehlgeschlagen: {e2}")
                
                try:
                    # ★ Methode 3: Intent mit NEW_TASK
                    Intent = autoclass('android.content.Intent')
                    intent = Intent(activity, activity.getClass())
                    intent.setFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_RESET_TASK_IF_NEEDED)
                    activity.startActivity(intent)
                    write_log("✅ App in Vordergrund (NEW_TASK)")
                    return True
                    
                except Exception as e3:
                    write_log(f"❌ Alle Methoden fehlgeschlagen: {e3}")
                    return False




write_log("=======================")

# ... Deine MainApp Klasse ...
if __name__ == "__main__":
    
    if platform == 'android':
        pass
    # App starten
    try:
        logging.debug("🔍 start MainApp")
        write_log(" 🔍 start MainApp")
        MainApp().run()
    except Exception as e:
        logging.exception("⚠️ MainApp ist abgestürzt:")
        write_log(" ⚠️ MainApp ist abgestürzt:")
    
    write_log(" 🔍 MainApp programm beendet")
        
    


