
import logging
import sys, os
import traceback
import datetime


PythonService = None
PythonActivity = None
Intent = None
activity = None
context = None


IS_ANDROID = 'android' in sys.platform or 'linux' in sys.platform

if IS_ANDROID:
    try:
        from jnius import autoclass
        #from android.runnable import run_on_ui_thread
        JNIUS_AVAILABLE = True
        
        # Klasse laden
        PythonService = autoclass('org.kivy.android.PythonService')
        PythonActivity = autoclass('org.kivy.android.PythonActivity')
        Intent = autoclass('android.content.Intent')
        
        # showLog aufrufen (static method)
        PythonService.showLog("PYTHON", "Hallo vom Python-Service!")
        
        # Mit verschiedenen Tags
        PythonService.showLog("Python: DEBUG", "Das ist eine Debug-Nachricht")
        
        PythonService.showLog("Python: ERROR", "Ein Fehler ist aufgetreten")
        
        PythonService.showLog("PythonService.show INFO", "Information")
        
        # Context holen (über PythonService)
        try:
            #activity = PythonActivity.mActivity
            pass
        except Exception:
            error_info = traceback.format_exc()
            PythonService.showLog(f"Python: , ❌ load jnius-ERROR:\n{error_info}")
            
    except ImportError:
        #Fallback wenn jinus nicht installiert
        def run_on_ui_thread(func):
            return func
        JNIUS_AVAILABLE = False
        
    except Exception:
        error_info = traceback.format_exc()
        # WICHTIG: Schreibe den Fehler ins Logcat, damit wir ihn lesen können!
        PythonService.show(f"Python: , ❌ load jnius-ERROR:\n{error_info}")
        JNIUS_AVAILABLE = False
        
else:
    JNIUS_AVAILABLE = False
    


# Globale Log-Datei
LOG_FILE = "/sdcard/python_boot.log"

def write_log(message, level="INFO"):
    """Schreibt eine Nachricht in die Log-Datei"""
    try:
        with open(LOG_FILE, "a") as f:  # "a" = append (anhängen)
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            f.write(f"{timestamp} - {level}: {message}\n")
        
        if JNIUS_AVAILABLE:
            PythonService.showLog(f"Python: {level}", message)
    except Exception as e:
        print(f"Log-Fehler: {e}")
        

#============================================================
# Function activity class
# ============================================================      

def write_activity_info(activity_class):
    """Schreibt alle Funktionen und Variablen einer Activity-Klasse in die Log-Datei"""
    try:
        write_log("=== Activity Info ===")
        
        # Alle Methoden (Funktionen)
        methods = [m for m in dir(activity_class) if not m.startswith('_')]
        write_log(f"Methoden ({len(methods)}):")
        for m in methods:
            write_log(f"  - {m}()")
        
        # Alle Variablen (Felder)
        for attr in dir(activity_class):
            if not attr.startswith('_') and not callable(getattr(activity_class, attr)):
                try:
                    val = getattr(activity_class, attr)
                    write_log(f"Variable: {attr} = {val}")
                except:
                    write_log(f"Variable: {attr} = [nicht lesbar]")
        
        # Instanz versuchen
        try:
            inst = activity_class.mActivity
            if inst:
                write_log("Aktuelle Instanz-Werte:")
                for attr in dir(inst):
                    if not attr.startswith('_') and not callable(getattr(inst, attr)):
                        try:
                            write_log(f"  {attr} = {getattr(inst, attr)}")
                        except:
                            pass
        except:
            write_log("Keine Instanz verfuegbar")
            
    except Exception as e:
        write_log(f"Fehler: {e}")

# ============================================================
# VERWENDUNG
# ============================================================

# Log-Datei leeren beim Start
with open(LOG_FILE, "a") as f:
    f.write(f"=== Python gestartet: {datetime.datetime.now()} ===\n")

# Überall schreiben
write_log("PYTHON STARTED!")
write_log(f"sys.path: {sys.path}")
write_log(f"argv: {sys.argv}")
write_log(f"cwd: {os.getcwd()}")

# Dein Code hier...
write_log("Meine Nachricht", "DEBUG")
write_log("Ein Fehler ist aufgetreten", "ERROR")

# Kein explizites Schließen nötig! (with-Context schließt automatisch)

try:
    import paramiko
except Exception:
        error_info = traceback.format_exc()
        # WICHTIG: Schreibe den Fehler ins Logcat, damit wir ihn lesen können!
        write_log(f"❌ load paramiko-ERROR:\n{error_info}")




# SCHREIBE SOFORT IN EINE DATEI (vor allen anderen Imports!)

write_log(f"PythonActivity {activity} wurde gestartet")
if True:
    write_log(f" content : {context} ")
    
    # Activity-Klasse richtig laden
    MyCustomActivity = autoclass("com.meinname.loginapp8.MyCustomActivity")
    
    write_log(f"MyCustomActivity  : {MyCustomActivity} ")
    
    #write_activity_info(MyCustomActivity)

    
    # Context von der Activity holen (wenn sie läuft
    context = None
    
    
    write_log(f"Service beendet!!! ")
    
    if context:
        write_log("✅ Context gefunden")
        # Intent erstellen
        Intent = autoclass('android.content.Intent')
        intent = Intent(context, MyCustomActivity)
        intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
        context.startActivity(intent)
    else:
        write_log("❌ Kein Context Activity läuft nicht ")
        
    
    
    try:
        Intent = autoclass('android.content.Intent')
        PythonActivity = autoclass('org.kivy.android.PythonActivity')
        TerminalActivity = autoclass('com.rk.terminal.ui.activities.terminal.MainActivity')
        
        intent = Intent(PythonActivity.mActivity, TerminalActivity)
        PythonActivity.mActivity.startActivity(intent)
        write_log("✅ ReTerminal gestartet!")
    except Exception as e:
        
        write_log(f"❌ Fehler: {e}")
            
        
        
        