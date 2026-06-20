# Hier importierst du einfach nur die Unterordner
from . import sidebar
#from . import topselect
#from . import status
#from . import toptool

import os
import sys
import importlib
import inspect
import logging
import traceback
from kivy.lang import Builder
from kivy.factory import Factory
from kivy.uix.widget import Widget

from kivymd.uix.screen import MDScreen
from kivymd.uix.navigationdrawer import MDNavigationDrawer
from kivymd.uix.appbar import MDTopAppBar
from kivymd.uix.boxlayout import MDBoxLayout


def is_pydroid():
    # Prüft, ob der Pfad zu Pydroid 
    return "ru.iiec.pydroid3" in sys.executable or "ru.iiec.pydroid3" in os.environ.get("PATH", "")

def load_sidebar():
    """
    Sucht dynamisch nach Components, registriert die Python-Klassen in der Factory
    und lädt die zugehörigen .kv Dateien. Optimiert für APK und Pydroid3.
    """
    # 1. Pfade ermitteln (funktioniert in APK und Pydroid3)
    
    modules="sidebar"
    components_dir =os.path.join(os.path.dirname(os.path.abspath(__file__)), modules)
    
    package_name = os.path.basename(components_dir)
    
    #logging.info(f"🔍 SIDEBAR-LOADER: Suche in {components_dir} ")

    loaded_successfully = []

    if not os.path.exists(components_dir):
        logging.error(f"❌ SIDEBAR-LOADER: Verzeichnis existiert nicht!")
        return loaded_successfully

    # 2. Alle Unterordner durchlaufen
    try:
        items = os.listdir(components_dir)
        #logging.info(f" 🔍  Items: {items}")
    except Exception as e:
        logging.error(f"❌ SIDEBAR-LOADER: Zugriff verweigert: {e}")
        return []
        
    count = 0
    old_kv_file_path="None"
    kv_file_path="None"
    
     #logging.info(f"🔍  itemslange: {len(items)}")
    for item in items:
        # Ignoriere __pycache__, __init__.py und versteckte Dateien
        if item.startswith(("_", ".")):
            continue
        
        #item_path = os.path.join(components_dir, item)
        item_path=components_dir
        py_file_path="None"
        #logging.debug(f"🔍   {item}")
        
        if os.path.isdir(item_path):
            if is_pydroid():
                if item.endswith(".py"):
                    py_file_path = os.path.join(item_path, f"{item}")
            else:
                if item.endswith(".pyc"):
                    py_file_path = os.path.join(item_path, f"{item}")
            
            if item.endswith(".kv"):   
                kv_file_path = os.path.join(item_path, f"{item}")
            
            #logging.debug(f" 🔍  item:  {py_file_path}")

            # A) Python-Klasse registrieren
            if os.path.exists(py_file_path):
                try:
                    # Dynamischer Modulpfad, z.B. screens.login.login
                    if is_pydroid():
                         #endung .py
                         modul_item=item[:-3] # Entfernt ".py"
                    else:
                        modul_item=item[:-4] # Entfernt ".pyc"
                    module_path = f"components.{package_name}.{modul_item}"
                    #logging.debug(f" 🔍   module: {module_path} ")
                    
                    module = importlib.import_module(module_path)
                    
                    # Suche nach Klassen im Modul
                    for name, obj in inspect.getmembers(module):
                        if inspect.isclass(obj) and obj.__module__ == module.__name__:
                            
                            # Prüfung: Ist es ein MDScreen?
                            Kivy_Classes = (MDScreen, MDTopAppBar, MDNavigationDrawer, MDBoxLayout , MDBoxLayout , Widget)
                            
                            if issubclass(obj, Kivy_Classes):
                                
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
                    print("Fehler")

            #old
            if kv_file_path != old_kv_file_path:
                
                old_kv_file_path = kv_file_path
                
                # B) KV-Datei laden
                if os.path.exists(kv_file_path):
                    try:
                        Builder.load_file(kv_file_path)
                        logging.info(f"🎨 KV geladen: {item}")
                    except Exception as e:
                        logging.error(f"❌ Fehler in KV {item}: {e}")

    return loaded_successfully

# Automatisch ausführen
all_components = load_sidebar()


# Ausgabe für Android Logcat
logging.info(f"📦 SIDEBAR-LOADER: {len(all_components)} Components registriert: {all_components}")