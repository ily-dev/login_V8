import logging
import traceback
import sys

try:
    from .q_list_label import QListLabel
    print("✅ Modul q_list_label: QListLabel erfolgreich registriert.")
except Exception as e:
    # Den vollständigen Traceback extrahieren
    exc_type, exc_value, exc_traceback = sys.exc_info()
    
    # Die letzte Zeile im Traceback finden (dort wo der Fehler passierte)
    # Wir nehmen den letzten Eintrag [-1]
    details = traceback.extract_tb(exc_traceback)[-1]
    file_name = details.filename
    line_number = details.lineno
    func_name = details.name
    
    print("-" * 50)
    print(f"❌ IMPORT-FEHLER in: {file_name}")
    print(f"📍 Zeile: {line_number} (in Funktion: {func_name})")
    print(f"⚠️ Fehler-Typ: {exc_type.__name__}")
    print(f"📝 Nachricht: {e}")
    print("-" * 50)

    # Dummy-Klasse, damit Kivy beim Laden des KV-Files nicht abstürzt
    # (Kivy sucht nach der Klasse, wenn es 'QListLabel:' liest)
    from kivymd.uix.boxlayout import MDBoxLayout
    class QListLabel(MDBoxLayout):
        def __init__(self, **kwargs):
            super().__init__(**kwargs)
            from kivymd.uix.label import MDLabel
            self.add_widget(MDLabel(text="⚠️ Widget Fehler", theme_text_color="Error"))
            