# main.py - Nach dem SSH-Test
# main.py - Korrigierte SSH-Test-Funktion
def test_ssh_connection():
    """Testet die SSH-Verbindung und zeigt alle Sessions korrekt an"""
    write_log("=" * 60)
    write_log("🔍 Teste SSHClientWrapper...")
    write_log("=" * 60)
    
    try:
        ssh = SSHClientWrapper(
            host='localhost',
            port=2222,
            username='test',
            password='alpine'
        )
        write_log("✅ SSHClientWrapper erstellt")
        
        if ssh.connect():
            write_log("✅ SSH-Verbindung erfolgreich!")
            
            # ★ 1. Test-Befehl
            write_log("📝 Führe Test-Befehl aus...")
            result = ssh.cmd("echo 'Hallo vom SSH-Test!'")
            write_log(f"✅ Ergebnis: {result['stdout']}")
            
            # ★ 2. ALLE SESSIONS MIT PS (EINFACHE AUSGABE)
            write_log("\n" + "=" * 80)
            write_log("📋 ALLE PROZESSE (ps aux)")
            write_log("=" * 80)
            
            # Einfaches ps aux ohne Parsing - zeigt alles
            result = ssh.cmd("ps aux")
            if result['success']:
                lines = result['stdout'].split('\n')
                write_log(f"   Gesamt: {len(lines)} Zeilen")
                write_log("-" * 80)
                
                # Zeige ALLE Zeilen
                for line in lines:
                    if line.strip():
                        write_log(f"   {line}")
            else:
                write_log(f"   ❌ ps aux fehlgeschlagen: {result['stderr']}")
            
            write_log("=" * 80)
            
            # ★ 3. NUR BASH/SHELL PROZESSE
            write_log("\n" + "=" * 80)
            write_log("📋 SHELL-PROZESSE (bash/sh/zsh)")
            write_log("=" * 80)
            
            result = ssh.cmd("ps aux | grep -E 'bash|sh|zsh' | grep -v grep")
            if result['success'] and result['stdout']:
                for line in result['stdout'].split('\n'):
                    if line.strip():
                        write_log(f"   {line}")
            else:
                write_log("   Keine Shell-Prozesse gefunden")
            
            write_log("=" * 80)
            
            # ★ 4. NUR SSH-PROZESSE
            write_log("\n" + "=" * 80)
            write_log("📋 SSH-PROZESSE")
            write_log("=" * 80)
            
            result = ssh.cmd("ps aux | grep ssh | grep -v grep")
            if result['success'] and result['stdout']:
                for line in result['stdout'].split('\n'):
                    if line.strip():
                        write_log(f"   {line}")
            else:
                write_log("   Keine SSH-Prozesse gefunden")
            
            write_log("=" * 80)
            
            # ★ 5. ALLE TERMINALS (TTYs) mit who
            write_log("\n" + "=" * 80)
            write_log("📋 TERMINAL-SESSIONS (who)")
            write_log("=" * 80)
            
            result = ssh.cmd("who -u")
            if result['success'] and result['stdout']:
                for line in result['stdout'].split('\n'):
                    if line.strip():
                        write_log(f"   {line}")
            else:
                write_log("   Keine Terminal-Sessions gefunden")
                write_log("   (Versuche: who, w, last)")
            
            # ★ 6. Alternative: w (zeigt aktuelle Sessions)
            write_log("\n" + "=" * 80)
            write_log("📋 AKTUELLE SESSIONS (w)")
            write_log("=" * 80)
            
            result = ssh.cmd("w")
            if result['success'] and result['stdout']:
                for line in result['stdout'].split('\n'):
                    if line.strip():
                        write_log(f"   {line}")
            else:
                write_log("   Keine Sessions gefunden (w)")
            
            write_log("=" * 80)
            
            # ★ 7. PID, TTY, NAME mit ps (einfach)
            write_log("\n" + "=" * 80)
            write_log("📋 SESSIONS (PID | TTY | NAME)")
            write_log("=" * 80)
            
            result = ssh.cmd("ps -eo pid,tty,comm | grep -E 'bash|sh|zsh|ssh' | grep -v grep")
            if result['success'] and result['stdout']:
                for line in result['stdout'].split('\n'):
                    if line.strip():
                        write_log(f"   {line}")
            else:
                write_log("   Keine Sessions gefunden")
            
            write_log("=" * 80)
            
            # ★ 8. AKTUELLE SHELL-SESSION
            write_log("\n" + "=" * 80)
            write_log("📋 AKTUELLE SHELL-SESSION ($$)")
            write_log("=" * 80)
            
            result = ssh.cmd("echo 'PID der aktuellen Shell:' && echo $$ && ps -p $$")
            if result['success']:
                for line in result['stdout'].split('\n'):
                    if line.strip():
                        write_log(f"   {line}")
            
            write_log("=" * 80)
            
            # ★ 9. NACHRICHT AN ALLE TERMINALS
            write_log("\n📝 Sende Nachricht an alle Terminals...")
            
            # Methode 1: wall
            result = ssh.cmd("echo '🔔 Hallo von Pydroid3!' | wall")
            write_log(f"   wall: {result['stdout']}")
            
            # Methode 2: An alle TTYs schreiben
            result = ssh.cmd("who | awk '{print $2}'")
            if result['success'] and result['stdout']:
                ttys = result['stdout'].strip().split('\n')
                for tty in ttys:
                    if tty.strip():
                        ssh.cmd(f"echo '🔔 Hallo von Pydroid3!' > /dev/{tty}")
                        write_log(f"   ✅ Nachricht an {tty} gesendet")
            
            write_log("   ✅ Broadcast-Nachricht gesendet")
            
            ssh.close()
            write_log("\n🔌 Verbindung geschlossen")
            
        else:
            write_log("❌ Verbindung fehlgeschlagen!")
            write_log("   Tipp: Läuft SSHD im Proot?")
            
    except Exception as e:
        write_log(f"❌ Fehler: {e}")
        import traceback
        write_log(traceback.format_exc())
    
    write_log("=" * 60)
    
    
# ★ Test ausführen (nach den Imports)
#test_ssh_connection()