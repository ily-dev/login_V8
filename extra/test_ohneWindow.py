# test.py - Headless-Modus
import os
os.environ['KIVY_HEADLESS'] = '1'  # ★ Headless-Modus
os.environ['KIVY_NO_ARGS'] = '1'
os.environ['KIVY_WINDOW'] = 'headless'

# ★ Jetzt main.py importieren
try:
    import main
    print("✅ main.py erfolgreich importiert!")
except Exception as e:
    print(f"❌ Fehler: {e}")
    import traceback
    traceback.print_exc()