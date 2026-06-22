# config.py - Im Projekt-Root (neben main.py)
import sys
import os
import datetime

# ============================================================
# ★★ PLATTFORM-ERKENNUNG ★★
# ============================================================

IS_ANDROID = 'android' in sys.platform or 'linux' in sys.platform
IS_PYDROID = 'pydroid' in sys.executable.lower() or 'ru.iiec' in sys.executable

# ★★ LOGGING ★★
LOG_FILE = "/sdcard/python_boot.log"


PYTHONSERVICE = None
PYTHONACTIVITY = None
TERMINALACTIVITY = None
INTENT = None


# ★★ JNIUS ★★
JNIUS_AVAILABLE = False

if IS_ANDROID and not IS_PYDROID:
    try:
        from jnius import autoclass
        from android.runnable import run_on_ui_thread
        
        JNIUS_AVAILABLE = True
        
        # Klasse laden
        PYTHONSERVICE = autoclass('org.kivy.android.PythonService')
        PYTHONACTIVITY = autoclass('org.kivy.android.PythonActivity')
        TERMINALACTIVITY = autoclass('com.rk.terminal.ui.activities.terminal.MainActivity')
        INTENT = autoclass('android.content.Intent')
    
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



def write_log(message, level="INFO"):
    """Schreibt eine Nachricht in die Log-Datei"""
    try:
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(LOG_FILE, "a") as f:
            f.write(f"{timestamp} - {level}: {message}\n")
    except Exception as e:
        print(f"Log-Fehler: {e}")