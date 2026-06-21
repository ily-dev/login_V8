# test.py - Erweiterte Fehlerdiagnose für main.py
import sys
import os
import traceback
import datetime
import importlib

# ============================================================
# 1. PFAD SETZEN
# ============================================================
project_root = os.path.dirname(os.path.abspath(__file__))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# ============================================================
# 2. LOG-FUNKTION
# ============================================================
LOG_FILE = "/sdcard/syntax_test.log"

def write_log(message, level="INFO"):
    try:
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(LOG_FILE, "a") as f:
            f.write(f"{timestamp} - {level}: {message}\n")
    except Exception as e:
        print(f"Log-Fehler: {e}")

def clear_log():
    try:
        if os.path.exists(LOG_FILE):
            os.remove(LOG_FILE)
            print(f"🗑️ Alte Log-Datei gelöscht: {LOG_FILE}")
    except Exception as e:
        print(f"⚠️ Konnte Log-Datei nicht löschen: {e}")

# ============================================================
# 3. TEST: main.py mit vollständiger Fehlerdiagnose
# ============================================================

def test_import_main_full():
    """Testet main.py mit vollständiger Fehlerdiagnose"""
    
    write_log("=" * 70, "INFO")
    write_log("🔍 TEST: main.py vollständige Diagnose", "INFO")
    write_log("=" * 70, "INFO")
    
    try:
        # ★ 1. Versuche main.py zu importieren
        write_log("📦 Importiere main.py...", "INFO")
        import main
        write_log("✅ main.py erfolgreich importiert!", "INFO")
        write_log(f"   - Module: {main}", "INFO")
        write_log(f"   - Pfad: {main.__file__}", "INFO")
        return True
        
    except SyntaxError as e:
        write_log("❌ SYNTAX-FEHLER in main.py:", "ERROR")
        write_log(f"   Datei: {e.filename}", "ERROR")
        write_log(f"   Zeile: {e.lineno}", "ERROR")
        write_log(f"   Text: {e.text}", "ERROR")
        write_log(f"   Fehler: {e.msg}", "ERROR")
        write_log(traceback.format_exc(), "ERROR")
        return False
        
    except IndentationError as e:
        write_log("❌ EINRÜCKUNGS-FEHLER in main.py:", "ERROR")
        write_log(f"   Datei: {e.filename}", "ERROR")
        write_log(f"   Zeile: {e.lineno}", "ERROR")
        write_log(f"   Text: {e.text}", "ERROR")
        write_log(f"   Fehler: {e.msg}", "ERROR")
        write_log(traceback.format_exc(), "ERROR")
        return False
        
    except ImportError as e:
        write_log("❌ IMPORT-FEHLER in main.py:", "ERROR")
        write_log(f"   Fehlendes Modul: {e.name}", "ERROR")
        write_log(f"   Nachricht: {e.msg}", "ERROR")
        write_log("", "ERROR")
        write_log(traceback.format_exc(), "ERROR")
        return False
        
    except ModuleNotFoundError as e:
        write_log("❌ MODUL-NICHT-GEFUNDEN in main.py:", "ERROR")
        write_log(f"   Modul: {e.name}", "ERROR")
        write_log(f"   Nachricht: {e.msg}", "ERROR")
        write_log("", "ERROR")
        write_log(traceback.format_exc(), "ERROR")
        return False
        
    except NameError as e:
        write_log("❌ NAME-FEHLER in main.py:", "ERROR")
        write_log(f"   Name: {e.name}", "ERROR")
        write_log(f"   Nachricht: {e}", "ERROR")
        write_log("", "ERROR")
        write_log(traceback.format_exc(), "ERROR")
        return False
        
    except AttributeError as e:
        write_log("❌ ATTRIBUT-FEHLER in main.py:", "ERROR")
        write_log(f"   Objekt: {e.obj}", "ERROR")
        write_log(f"   Attribut: {e.name}", "ERROR")
        write_log(f"   Nachricht: {e}", "ERROR")
        write_log("", "ERROR")
        write_log(traceback.format_exc(), "ERROR")
        return False
        
    except TypeError as e:
        write_log("❌ TYP-FEHLER in main.py:", "ERROR")
        write_log(f"   Nachricht: {e}", "ERROR")
        write_log("", "ERROR")
        write_log(traceback.format_exc(), "ERROR")
        return False
        
    except ValueError as e:
        write_log("❌ WERT-FEHLER in main.py:", "ERROR")
        write_log(f"   Nachricht: {e}", "ERROR")
        write_log("", "ERROR")
        write_log(traceback.format_exc(), "ERROR")
        return False
        
    except KeyError as e:
        write_log("❌ KEY-FEHLER in main.py:", "ERROR")
        write_log(f"   Key: {e}", "ERROR")
        write_log("", "ERROR")
        write_log(traceback.format_exc(), "ERROR")
        return False
        
    except FileNotFoundError as e:
        write_log("❌ DATEI-NICHT-GEFUNDEN in main.py:", "ERROR")
        write_log(f"   Datei: {e.filename}", "ERROR")
        write_log(f"   Nachricht: {e}", "ERROR")
        write_log("", "ERROR")
        write_log(traceback.format_exc(), "ERROR")
        return False
        
    except PermissionError as e:
        write_log("❌ BERECHTIGUNGS-FEHLER in main.py:", "ERROR")
        write_log(f"   Datei: {e.filename}", "ERROR")
        write_log(f"   Nachricht: {e}", "ERROR")
        write_log("", "ERROR")
        write_log(traceback.format_exc(), "ERROR")
        return False
        
    except OSError as e:
        write_log("❌ SYSTEM-FEHLER in main.py:", "ERROR")
        write_log(f"   Nachricht: {e}", "ERROR")
        write_log("", "ERROR")
        write_log(traceback.format_exc(), "ERROR")
        return False
        
    except RuntimeError as e:
        write_log("❌ LAUFZEIT-FEHLER in main.py:", "ERROR")
        write_log(f"   Nachricht: {e}", "ERROR")
        write_log("", "ERROR")
        write_log(traceback.format_exc(), "ERROR")
        return False
        
    except RecursionError as e:
        write_log("❌ REKURSIONS-FEHLER in main.py:", "ERROR")
        write_log(f"   Nachricht: {e}", "ERROR")
        write_log("", "ERROR")
        write_log(traceback.format_exc(), "ERROR")
        return False
        
    except MemoryError as e:
        write_log("❌ SPEICHER-FEHLER in main.py:", "ERROR")
        write_log(f"   Nachricht: {e}", "ERROR")
        write_log("", "ERROR")
        write_log(traceback.format_exc(), "ERROR")
        return False
        
    except KeyboardInterrupt:
        write_log("⚠️ TEST MANUELL ABGEBROCHEN", "WARN")
        return False
        
    except SystemExit:
        write_log("⚠️ SYSTEM EXIT", "WARN")
        return False
        
    except Exception as e:
        # ★ Alle anderen Fehler
        write_log("❌ UNERWARTETER FEHLER in main.py:", "ERROR")
        write_log(f"   Fehlertyp: {type(e).__name__}", "ERROR")
        write_log(f"   Nachricht: {e}", "ERROR")
        write_log(f"   Argumente: {e.args}", "ERROR")
        write_log("", "ERROR")
        write_log(traceback.format_exc(), "ERROR")
        return False

# ============================================================
# 4. AUSFÜHREN
# ============================================================

if __name__ == "__main__":
    clear_log()
    
    write_log("=" * 70, "INFO")
    write_log("🚀 STARTE TEST.PY (VOLLSTÄNDIGE DIAGNOSE)", "INFO")
    write_log("=" * 70, "INFO")
    
    # ★ System-Info loggen
    write_log(f"📱 Python Version: {sys.version}", "INFO")
    write_log(f"📱 Plattform: {sys.platform}", "INFO")
    write_log(f"📱 Pfad: {os.getcwd()}", "INFO")
    
    success = test_import_main_full()
    
    if success:
        write_log("", "INFO")
        write_log("=" * 70, "INFO")
        write_log("✅ ALLE TESTS BESTANDEN! main.py kann importiert werden.", "INFO")
        write_log("=" * 70, "INFO")
        print("\n✅ ALLE TESTS BESTANDEN! main.py kann importiert werden.")
        print(f"📝 Log-Datei: {LOG_FILE}")
    else:
        write_log("", "INFO")
        write_log("=" * 70, "INFO")
        write_log("❌ TESTS FEHLGESCHLAGEN! main.py konnte nicht importiert werden.", "ERROR")
        write_log("=" * 70, "ERROR")
        print("\n❌ TESTS FEHLGESCHLAGEN! main.py konnte nicht importiert werden.")
        print(f"📝 Fehler im Log: {LOG_FILE}")
        sys.exit(1)