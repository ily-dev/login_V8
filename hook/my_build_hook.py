import os
import shutil

print("==============================",flush=True )
print("= P4A HOOK: Starte automatische Modul-Patches =" ,flush=True )
print("==============================",flush=True)
    
def before_apk_assemble(toolchain):
    """
    Diese Funktion wird aufgerufen, NACHDEM das dist-Verzeichnis erstellt wurde,
    aber BEVOR Gradle den Compiler anwirft. Perfekt für unsere Patches!
    """
    # Wir holen uns den Context aus der Toolchain
    ctx = toolchain.ctx
    #projekt source path ermitteln
    
    source_dir = "/root/boot_log_screen/test/proj-kivymd6"
    
    try:
        pfad = os.getcwd()
        basis_pfad, package_name = os.path.split(pfad)
        
        
    except Exception as e:
        print(f"[HOOK] Fehler: {e}", flush=True)
    
    print(f"source_dir:  {source_dir} , name: {package_name}" , flush=True)
    
    source_core_dir = os.path.join(source_dir, 'core')
    print(f"source_core_dir: {source_core_dir} ", flush=True )
    
    # Pfad zu deinem echten Quellcode (passe diesen Pfad an!)
    target_package_dir = os.path.join(ctx.dist_dir, package_name )
    target_core_dir = os.path.join(target_package_dir, "core" )
    
    print(f"target_core_dir: {target_core_dir}" ,flush=True)
    
    # 2. Den core-Ordner in das dist kopieren, falls er noch nicht da ist
    if os.path.exists(source_dir):
        print(f"source_dir exists", flush=True )
        if os.path.exists(target_core_dir):
            print("Targetcore schon vorhanden",flush=True )
            return
            
            pass
            #shutil.rmtree(target_core_dir)
        try:
            shutil.copytree(source_core_dir,target_core_dir )
            print(f" SUCCESS: :core-Ordner wurde erfolgreich in {package_name} injiziert!",flush=True )
        except Exception as e:
            print(f" ERROR beim Kopieren: {e}",flush=True )
    else:
        print(f"-> FEHLER: Quellordner {source_dir} nicht gefunden!" ,flush=True )
        return

    # 3. Jetzt schreiben wir die local.properties DIREKT ins Untermodul
    #emulator_prop_path = os.path.join(target_core_dir, 'terminal-emulator', 'local.properties')
    
    #print(f"-> Erstelle separate local.properties in {emulator_prop_path}")
    #with open(emulator_prop_path, 'w') as f:
        #f.write('sdk.dir=/root/.buildozer/android/platform/android-sdk\n')
        # Wichtig: kein abschließendes \n nach der letzten Zeile, um Gradle/p4a-Parser nicht zu triggern!
        #f.write('ndk.dir=/root/.buildozer/android/platform/android-ndk-r29')
        
    print("==================================================",flush=True)
    print("=== P4A HOOK: Patches erfolgreich angewendet! ===",flush=True)
    print("==================================================",flush=True)
    
