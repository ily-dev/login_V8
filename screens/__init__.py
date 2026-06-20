import os
import sys
import importlib
import inspect
import logging
import traceback
from kivy.lang import Builder
from kivy.factory import Factory
from kivymd.uix.screen import MDScreen
#from . import is_pydroid

def is_pydroid():
    # Prüft, ob der Pfad zu Pydroid 
    return "ru.iiec.pydroid3" in sys.executable or "ru.iiec.pydroid3" in os.environ.get("PATH", "")


def load_screens():
    """
    Sucht dynamisch nach Screens, registriert die Python-Klassen in der Factory
    und lädt die zugehörigen .kv Dateien. Optimiert für APK und Pydroid3.
    """
    # 1. Pfade ermitteln (funktioniert in APK und Pydroid3)
    screens_dir = os.path.dirname(os.path.abspath(__file__))
    package_name = os.path.basename(screens_dir)
    
    logging.info(f"🔍 SCREEN-LOADER: Suche in {screens_dir}")

    loaded_successfully = []

    if not os.path.exists(screens_dir):
        logging.error(f"❌ SCREEN-LOADER: Verzeichnis existiert nicht!")
        return loaded_successfully

    # 2. Alle Unterordner durchlaufen
    try:
        items = os.listdir(screens_dir)
    except Exception as e:
        logging.error(f"❌ SCREEN-LOADER: Zugriff verweigert: {e}")
        return []

    old_kv_file_path="None"
    
    for item in items:
        # Ignoriere __pycache__, __init__.py und versteckte Dateien
        if item.startswith(("_", ".")):
            continue

        item_path = os.path.join(screens_dir, item)

        if os.path.isdir(item_path):
            if is_pydroid():
                py_file_path = os.path.join(item_path, f"{item}.py")
            else:
                py_file_path = os.path.join(item_path, f"{item}.pyc")
                
            kv_file_path = os.path.join(item_path, f"{item}.kv")

            # A) Python-Klasse registrieren
            if os.path.exists(py_file_path):
                try:
                    # Dynamischer Modulpfad, z.B. screens.login.login
                    module_path = f"{package_name}.{item}.{item}"
                    module = importlib.import_module(module_path)
                    
                    
                    # Suche nach Klassen im Modul
                    for name, obj in inspect.getmembers(module):
                        if inspect.isclass(obj) and obj.__module__ == module.__name__:
                            
                            # Prüfung: Ist es ein MDScreen?
                            logging.debug(f"obj: {issubclass(obj, MDScreen) }")
                            if issubclass(obj, MDScreen):
                                # Falls schon in Factory (z.B. durch manuelle Imports), 
                                # löschen wir es kurz, um die neue Klasse zu erzwingen
                                if name in Factory.classes:
                                    logging.info(f"♻️  Aktualisiere Factory: {name}")
                                    # Factory.unregister(name) # Optional, meist reicht überschreiben
                                
                                Factory.register(name, cls=obj)
                                loaded_successfully.append(name)
                                logging.info(f"✅ Klasse registriert: {name}")

                except Exception as e:
                    logging.error(f"❌ Fehler beim Import von {item}: {e}\n{traceback.format_exc()}")

            #old
            if kv_file_path != old_kv_file_path:
                
                old_kv_file_path = kv_file_path
                
                # B) KV-Datei laden
                if os.path.exists(kv_file_path):
                    try:
                        Builder.load_file(kv_file_path)
                        logging.info(f"🎨 KV geladen: {item}.kv")
                    except Exception as e:
                        logging.error(f"❌ Fehler in KV {item}: {e}")

    return loaded_successfully

# Automatisch ausführen
all_screens = load_screens()


# Ausgabe für Android Logcat
logging.info(f"📦 SCREEN-LOADER: {len(all_screens)} Screens registriert: {all_screens}")