import logging, importlib
from kivy.factory import Factory
from kivymd.uix.screen import MDScreen

# --- KONFIGURATION (Nur diese zwei Zeilen anpassen) ---
MODULE_FILE = "sshclient" # Dateiname ohne .py
CLASS_NAME  = "SSHTerminalScreen" # Klassenname

try:
    # Dynamischer Import
    mod = importlib.import_module(f".{MODULE_FILE}", package=__package__)
    cls = getattr(mod, CLASS_NAME)
    
    Factory.register(CLASS_NAME, cls=cls)
    logging.info(f"✅ {CLASS_NAME} registriert.")

except Exception as e:
    logging.error(f"❌ FEHLER bei {CLASS_NAME}: {e}")
    # Fallback, damit die App nicht abstürzt
    class Fallback(MDScreen): pass
    Factory.register(CLASS_NAME, cls=Fallback)
    