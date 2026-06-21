# test.py - Im Projekt-Root (neben main.py)
import sys
import os
import traceback
import importlib
import datetime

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
    """Schreibt eine Nachricht in die Log-Datei"""
    try:
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(LOG_FILE, "a") as f:
            f.write(f"{timestamp} - {level}: {message}\n")
    except Exception as e:
        print(f"Log-Fehler: {e}")

def clear_log():
    """Löscht die alte Log-Datei"""
    try:
        if os.path.exists(LOG_FILE):
            os.remove(LOG_FILE)
            print(f"🗑️ Alte Log-Datei gelöscht: {LOG_FILE}")
    except Exception as e:
        print(f"⚠️ Konnte Log-Datei nicht löschen: {e}")

# ============================================================
# 3. FEHLERFANGER FÜR IMPORT
# ============================================================

def test_import_main():
    """Testet den Import von main.py mit detailliertem Fehlerreport"""
    
    # ★ Log-Header
    write_log("=" * 70, "INFO")
    write_log("🔍 TEST: main.py importieren", "INFO")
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
        # ★ SyntaxError (z.B. falsche Einrückung)
        write_log("❌ SYNTAX-FEHLER in main.py:", "ERROR")
        write_log(f"   Datei: {e.filename}", "ERROR")
        write_log(f"   Zeile: {e.lineno}", "ERROR")
        write_log(f"   Text: {e.text}", "ERROR")
        write_log(f"   Fehler: {e.msg}", "ERROR")
        write_log(f"   Offset: {e.offset}", "ERROR")
        write_log("", "ERROR")
        write_log(traceback.format_exc(), "ERROR")
        return False
        
    except IndentationError as e:
        # ★ IndentationError (falsche Einrückung)
        write_log("❌ EINRÜCKUNGS-FEHLER in main.py:", "ERROR")
        write_log(f"   Datei: {e.filename}", "ERROR")
        write_log(f"   Zeile: {e.lineno}", "ERROR")
        write_log(f"   Text: {e.text}", "ERROR")
        write_log(f"   Fehler: {e.msg}", "ERROR")
        write_log("", "ERROR")
        write_log(traceback.format_exc(), "ERROR")
        return False
        
    except ImportError as e:
        # ★ ImportError (Modul nicht gefunden)
        write_log("❌ IMPORT-FEHLER in main.py:", "ERROR")
        write_log(f"   Fehlendes Modul: {e.name}", "ERROR")
        write_log(f"   Nachricht: {e.msg}", "ERROR")
        write_log("", "ERROR")
        write_log(traceback.format_exc(), "ERROR")
        return False
        
    except NameError as e:
        # ★ NameError (Variable nicht definiert)
        write_log("❌ NAME-FEHLER in main.py:", "ERROR")
        write_log(f"   Name: {e.name}", "ERROR")
        write_log(f"   Nachricht: {e}", "ERROR")
        write_log("", "ERROR")
        write_log(traceback.format_exc(), "ERROR")
        return False
        
    except AttributeError as e:
        # ★ AttributeError (Attribut nicht gefunden)
        write_log("❌ ATTRIBUT-FEHLER in main.py:", "ERROR")
        write_log(f"   Objekt: {e.obj}", "ERROR")
        write_log(f"   Attribut: {e.name}", "ERROR")
        write_log(f"   Nachricht: {e}", "ERROR")
        write_log("", "ERROR")
        write_log(traceback.format_exc(), "ERROR")
        return False
        
    except TypeError as e:
        # ★ TypeError (falscher Typ)
        write_log("❌ TYP-FEHLER in main.py:", "ERROR")
        write_log(f"   Nachricht: {e}", "ERROR")
        write_log("", "ERROR")
        write_log(traceback.format_exc(), "ERROR")
        return False
        
    except ValueError as e:
        # ★ ValueError (falscher Wert)
        write_log("❌ WERT-FEHLER in main.py:", "ERROR")
        write_log(f"   Nachricht: {e}", "ERROR")
        write_log("", "ERROR")
        write_log(traceback.format_exc(), "ERROR")
        return False
        
    except Exception as e:
        # ★ Alle anderen Fehler
        write_log("❌ UNERWARTETER FEHLER in main.py:", "ERROR")
        write_log(f"   Fehlertyp: {type(e).__name__}", "ERROR")
        write_log(f"   Nachricht: {e}", "ERROR")
        write_log("", "ERROR")
        write_log(traceback.format_exc(), "ERROR")
        return False

# ============================================================
# 4. AUSFÜHREN
# ============================================================

if __name__ == "__main__":
    # ★ Log-Datei leeren
    clear_log()
    
    write_log("=" * 70, "INFO")
    write_log("🚀 STARTE TEST.PY", "INFO")
    write_log("=" * 70, "INFO")
    
    success = test_import_main()
    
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