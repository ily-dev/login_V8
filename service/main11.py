# service/main.py
import sys
import time

try:
    from jnius import autoclass
    PythonService = autoclass('org.kivy.android.PythonService')
    PythonActivity = autoclass('org.kivy.android.PythonActivity')
    Intent = autoclass('android.content.Intent')
    
    def log(msg):
        PythonService.showLog("SERVICE", msg)
    JNIUS_OK = True
except:
    def log(msg):
        print(msg)
    JNIUS_OK = False

log("=== Service gestartet ===")

# ============================================================
# SERVICE-ARBEIT (z.B. entpacken, vorbereiten, etc.)
# ============================================================
log("Service arbeitet...")
# Deine Service-Logik hier
# z.B. Dateien kopieren, Daten laden, etc.
time.sleep(2)
log("Service Arbeit erledigt")

# ============================================================
# AM ENDE: Normale Kivy-App (main.pyc) starten
# ============================================================
if JNIUS_OK:
    try:
        # Context holen
        context = PythonService.mActivity
        
        if context:
            # Intent zur PythonActivity (startet main.pyc)
            intent = Intent(context, PythonActivity)
            intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            context.startActivity(intent)
            log("✅ Normale Kivy-App (main.pyc) wurde gestartet")
        else:
            log("❌ Kein Context verfügbar")
    except Exception as e:
        log(f"❌ Fehler: {e}")
else:
    log("❌ Jinius nicht verfügbar")

log("Service wird beendet")