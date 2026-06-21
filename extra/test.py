# test.py - Im Projekt-Root (neben main.py)
import sys
import os
import traceback
import importlib

# ============================================================
# 1. PFAD SETZEN
# ============================================================
project_root = os.path.dirname(os.path.abspath(__file__))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# ============================================================
# 2. FEHLERFANGER FÜR IMPORT
# ============================================================

def test_import_main():
    """Testet den Import von main.py mit detailliertem Fehlerreport"""
    
    print("=" * 70)
    print("🔍 TEST: main.py importieren")
    print("=" * 70)
    
    try:
        # ★ 1. Versuche main.py zu importieren
        print("📦 Importiere main.py...")
        import main
        print("✅ main.py erfolgreich importiert!")
        print(f"   - Module: {main}")
        print(f"   - Pfad: {main.__file__}")
        return True
        
    except SyntaxError as e:
        # ★ SyntaxError (z.B. falsche Einrückung)
        print("\n❌ SYNTAX-FEHLER in main.py:")
        print(f"   Datei: {e.filename}")
        print(f"   Zeile: {e.lineno}")
        print(f"   Text: {e.text}")
        print(f"   Fehler: {e.msg}")
        print(f"   Offset: {e.offset}")
        print("\n" + "=" * 70)
        print(traceback.format_exc())
        return False
        
    except IndentationError as e:
        # ★ IndentationError (falsche Einrückung)
        print("\n❌ EINRÜCKUNGS-FEHLER in main.py:")
        print(f"   Datei: {e.filename}")
        print(f"   Zeile: {e.lineno}")
        print(f"   Text: {e.text}")
        print(f"   Fehler: {e.msg}")
        print("\n" + "=" * 70)
        print(traceback.format_exc())
        return False
        
    except ImportError as e:
        # ★ ImportError (Modul nicht gefunden)
        print("\n❌ IMPORT-FEHLER in main.py:")
        print(f"   Fehlendes Modul: {e.name}")
        print(f"   Nachricht: {e.msg}")
        print("\n" + "=" * 70)
        print(traceback.format_exc())
        return False
        
    except NameError as e:
        # ★ NameError (Variable nicht definiert)
        print("\n❌ NAME-FEHLER in main.py:")
        print(f"   Name: {e.name}")
        print(f"   Nachricht: {e}")
        print("\n" + "=" * 70)
        print(traceback.format_exc())
        return False
        
    except AttributeError as e:
        # ★ AttributeError (Attribut nicht gefunden)
        print("\n❌ ATTRIBUT-FEHLER in main.py:")
        print(f"   Objekt: {e.obj}")
        print(f"   Attribut: {e.name}")
        print(f"   Nachricht: {e}")
        print("\n" + "=" * 70)
        print(traceback.format_exc())
        return False
        
    except TypeError as e:
        # ★ TypeError (falscher Typ)
        print("\n❌ TYP-FEHLER in main.py:")
        print(f"   Nachricht: {e}")
        print("\n" + "=" * 70)
        print(traceback.format_exc())
        return False
        
    except ValueError as e:
        # ★ ValueError (falscher Wert)
        print("\n❌ WERT-FEHLER in main.py:")
        print(f"   Nachricht: {e}")
        print("\n" + "=" * 70)
        print(traceback.format_exc())
        return False
        
    except Exception as e:
        # ★ Alle anderen Fehler
        print("\n❌ UNERWARTETER FEHLER in main.py:")
        print(f"   Fehlertyp: {type(e).__name__}")
        print(f"   Nachricht: {e}")
        print("\n" + "=" * 70)
        print(traceback.format_exc())
        return False

# ============================================================
# 3. AUSFÜHREN
# ============================================================

if __name__ == "__main__":
    success = test_import_main()
    
    if success:
        print("\n" + "=" * 70)
        print("✅ ALLE TESTS BESTANDEN! main.py kann importiert werden.")
        print("=" * 70)
    else:
        print("\n" + "=" * 70)
        print("❌ TESTS FEHLGESCHLAGEN! main.py konnte nicht importiert werden.")
        print("=" * 70)
        sys.exit(1)