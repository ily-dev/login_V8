# =============================      
#  Klasse SSHCLIENT
# =============================   

class SSHClient:
    """
    #SSH Client Klasse für dauerhafte Verbindung
    """
    
    def __init__(self, host='localhost', port=2222, username='test', password='alpine'):
        """
        #Initialisiert die SSH-Verbindung
        
        #Args:
       #     host: Server-Adresse (default: localhost)
       #      port: SSH-Port (default: 2222)
       #    username: Benutzername (default: test)
       #    password: Passwort (default: alpine)
        """
        self.host = host
        self.port = port
        self.username = username
        self.password = password
        self.ssh = None
        self.shell = None
        self.is_connected = False
        self.output_queue = queue.Queue()
        
    def connect(self):
        # Baut die SSH-Verbindung auf
        try:
            self.ssh = paramiko.SSHClient()
            self.ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            self.ssh.connect(
                hostname=self.host,
                port=self.port,
                username=self.username,
                password=self.password,
                timeout=10
            )
            self.is_connected = True
            print(f"✅ SSH verbunden: {self.username}@{self.host}:{self.port}")
            return True
        except Exception as e:
            print(f"❌ SSH Fehler: {e}")
            return False
    
    def cmd(self, command, timeout=30):
        """
        #Führt einen Befehl aus und gibt die Ausgabe zurück
        
        #Args:
        #     command: Der auszuführende Befehl
        #    timeout: Timeout in Sekunden
            
        # Returns:
        #   dict mit 'stdout', 'stderr', 'exit_code'
        """
        if not self.is_connected:
            raise Exception("Keine SSH-Verbindung. Rufe zuerst connect() auf.")
        
        try:
            stdin, stdout, stderr = self.ssh.exec_command(command, timeout=timeout)
            
            stdout_text = stdout.read().decode('utf-8', errors='ignore')
            stderr_text = stderr.read().decode('utf-8', errors='ignore')
            exit_code = stdout.channel.recv_exit_status()
            
            return {
                'stdout': stdout_text,
                'stderr': stderr_text,
                'exit_code': exit_code,
                'success': exit_code == 0
            }
        except Exception as e:
            return {
                'stdout': '',
                'stderr': str(e),
                'exit_code': -1,
                'success': False
            }
    
    def cmd_write(self, command, wait_for_prompt=True, timeout=30):
        """
        #Sendet einen Befehl (hintereinander ausführbar)
        
        #Args:
        #    command: Der auszuführende Befehl
        #     wait_for_prompt: Ob auf Prompt gewartet werden soll
        #   timeout: Timeout in Sekunden
            
        # Returns:
        #   Ausgabe des Befehls
        """
        if not self.is_connected:
            raise Exception("Keine SSH-Verbindung. Rufe zuerst connect() auf.")
        
        try:
            # Shell öffnen (falls nicht vorhanden)
            if not self.shell:
                self.shell = self.ssh.invoke_shell()
                time.sleep(0.5)
                self._clear_buffer()
            
            # Befehl senden
            self.shell.send(command + '\n')
            time.sleep(0.3)
            
            # Ausgabe lesen
            output = ""
            while self.shell.recv_ready():
                output += self.shell.recv(65535).decode('utf-8', errors='ignore')
            
            # Prompt entfernen
            output = self._clean_output(output, command)
            
            return output
            
        except Exception as e:
            return f"Fehler: {e}"
    
    def _clear_buffer(self):
        #Leert den Eingabepuffer
        if self.shell:
            while self.shell.recv_ready():
                self.shell.recv(65535)
    
    def _clean_output(self, output, command):
        #Entfernt den gesendeten Befehl aus der Ausgabe
        lines = output.split('\n')
        cleaned = []
        skip_cmd = True
        
        for line in lines:
            if skip_cmd and command in line:
                skip_cmd = False
                continue
            if not skip_cmd:
                cleaned.append(line)
        
        return '\n'.join(cleaned).strip()
    
    def cmd_interactive(self, command, responses=None):
        
        Führt interaktive Befehle aus (z.B. sudo, passwd)
        
        #Args:
        #    command: Der Befehl
        #     responses: Dict mit erwarteten Prompts und Antworten
        #               z.B. {'password:': 'alpine', 'yes/no:': 'yes'}
        
        #Returns:
        #    Ausgabe
        
        if not self.is_connected:
            raise Exception("Keine SSH-Verbindung")
        
        if not self.shell:
            self.shell = self.ssh.invoke_shell()
            time.sleep(0.5)
            self._clear_buffer()
        
        self.shell.send(command + '\n')
        
        output = ""
        while True:
            if self.shell.recv_ready():
                output += self.shell.recv(65535).decode('utf-8', errors='ignore')
                
                # Prüfe auf erwartete Prompts
                if responses:
                    for prompt, answer in responses.items():
                        if prompt.lower() in output.lower():
                            self.shell.send(answer + '\n')
                            break
                
                # Wenn keine weiteren Prompts erwartet werden
                if all(prompt.lower() in output.lower() for prompt in responses.keys()):
                    break
            
            time.sleep(0.1)
        
        return output
    
    def cmd_async(self, command, callback=None):
        """
        #Asynchroner Befehl (in eigenem Thread)
        
        #Args:
        #      command: Der Befehl
        #      callback: Callback-Funktion, die mit dem Ergebnis aufgerufen wird
        """
        def execute():
            result = self.cmd(command)
            if callback:
                callback(result)
        
        thread = threading.Thread(target=execute)
        thread.daemon = True
        thread.start()
        return thread
    
    def upload_file(self, local_path, remote_path):
        #Uploadet eine Datei
        try:
            sftp = self.ssh.open_sftp()
            sftp.put(local_path, remote_path)
            sftp.close()
            return True
        except Exception as e:
            print(f"Upload Fehler: {e}")
            return False
    
    def download_file(self, remote_path, local_path):
        # Downloadet eine Datei
        try:
            sftp = self.ssh.open_sftp()
            sftp.get(remote_path, local_path)
            sftp.close()
            return True
        except Exception as e:
            print(f"Download Fehler: {e}")
            return False
    
    def cmd_python(self, python_code):
        #Führt Python-Code direkt aus
        return self.cmd(f'python3 -c "{python_code}"')
    
    def close(self):
        #Schließt die SSH-Verbindung
        if self.shell:
            self.shell.close()
        if self.ssh:
            self.ssh.close()
        self.is_connected = False
        print("🔌 SSH-Verbindung geschlossen")
    
    def __enter__(self):
        #Für 'with' Statement
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        #Automatisch schließen bei 'with
        self.close()

            
#====================================
# BENUTZUNG
#====================================

if __name__ == "__main__":
    # Beispiel 1: Mit 'with' Statement (automatische Verbindung + Schließen)
    with SSHClient() as ssh:
        result = ssh.cmd('whoami')
        print(f"Benutzer: {result['stdout'].strip()}")
        
        result = ssh.cmd('python3 --version')
        print(f"Python: {result['stdout'].strip()}")
    
    # Beispiel 2: Manuelle Steuerung
    ssh = SSHClient(host='localhost', port=2222, username='test', password='alpine')
    
    if ssh.connect():
        # Einfache Befehle
        result = ssh.cmd('ls -la')
        print(result['stdout'])
        
        # Interaktiver Befehl
        output = ssh.cmd_interactive('sudo whoami', responses={'password:': 'alpine'})
        print(output)
        
        # Asynchroner Befehl
        ssh.cmd_async('sleep 5 && echo "Fertig"', callback=lambda x: print(x))
        
        # Python-Code ausführen
        result = ssh.cmd_python('print(2+2)')
        print(result['stdout'])
        
        ssh.close()

