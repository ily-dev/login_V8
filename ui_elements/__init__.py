import os
import importlib
import inspect
import traceback
import sys
import logging
from kivy.lang import Builder
from kivy.factory import Factory

from . import q_list_label

def load_elements(base_path=None, package_prefix="ui_elements"):
    if base_path is None:
        base_path = os.path.dirname(__file__)

    loaded_successfully = []

    for item in os.listdir(base_path):
        if item.startswith(("_", ".")):
            continue

        item_path = os.path.join(base_path, item)

        if os.path.isdir(item_path):
            py_file_name = f"{item}.pyc"
            py_file_path = os.path.join(item_path, py_file_name)

            if os.path.exists(py_file_path):
                try:
                    # Dynamischer Import-Pfad
                    # Errechnet den Modulpfad relativ zum Projekt-Root
                    # z.B. "components.sidebar.sidebar"
                    module_path = f"{package_prefix}.{item}.{item}"
                    module = importlib.import_module(module_path)
                    
                    # 1. Klassen in der Factory registrieren
                    for name, obj in inspect.getmembers(module):
                        if inspect.isclass(obj) and obj.__module__ == module.__name__:
                            Factory.register(name, cls=obj)
                            loaded_successfully.append(name)
                    
                    # 2. Zugehörige KV-Datei laden
                    kv_file_path = os.path.join(item_path, f"{item}.kv")
                    if os.path.exists(kv_file_path):
                        Builder.load_file(kv_file_path)
                        
                except Exception as e:
                    # Detaillierte Fehleranalyse für den automatischen Loader
                    exc_type, exc_value, exc_traceback = sys.exc_info()
                    tb = traceback.extract_tb(exc_traceback)[-1]
                    
                    logging.error("\n" + "X" * 60)
                    logging.error(f"❌ FEHLER BEIM LADEN DER UI_ELEMENTS [{item.upper()}]")
                    logging.error(f"📍 Datei: {tb.filename}")
                    logging.error(f"📍 Zeile: {tb.lineno} in {tb.name}")
                    logging.error(f"📝 {exc_type.__name__}: {e}")
                    logging.error("X" * 60 + "\n")
            
            # Rekursive Suche für tiefere Verschachtelungen
            sub_loaded = load_elements(item_path, f"{package_prefix}.{item}")
            loaded_successfully.extend(sub_loaded)
            
    return loaded_successfully

# Initialer Aufruf startet den Prozess
all_ui_elements= load_elements()
logging.info(f"📦 SYSTEM: {len(all_ui_elements)} Elemente;:;UI_ELEMENTS/Elemente erfolgreich registriert.")


