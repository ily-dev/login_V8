# =============================      
#  Klasse SSHCLIENT erstatz ohne crytography
# =============================   

class SSHClient:
    """
    SSH Client Klasse Wrapper mit jinus 
    """
    
    def __init__(self, host='localhost', port=2222, username='test', password='alpine'):
        
        self.javaSSHClient = autoclass("com.meinname.ssh.SSHClient")
        self.client = self.javaSSHClient()
        self.host = host
        self.port = port
        self.username = username
        self.password = password
        
        self.sock = None
        self.session = None
        self.channel = None  # Entspricht paramiko.invoke_shell()
        self.sftp = None
        
        self.is_connected = False
        self.output_queue = queue.Queue()
        
    def connect(self):
        """Baut die SSH-Verbindung auf low-level Socket-Ebene auf"""
        try:
            # 1. TCP Socket erstellen & verbinden
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.settimeout(10)
            self.sock.connect((self.host, self.port))
            
            # 2. libssh2 Session initialisieren
            self.session = Session()
            self.session.handshake(self.sock)
            
            # 3. Authentifizierung
            self.session.userauth_password(self.username, self.password)
            
            self.is_connected = True
            print(f"✅ SSH verbunden: {self.username}@{self.host}:{self.port}")
            return True
        except Exception as e:
            print(f"❌ SSH Fehler: {e}")
            self.close()
            return False
    
    def cmd(self, command, timeout=30):
        """Führt einen Einzelbefehl aus (exec_command)"""
        if not self.is_connected:
            raise Exception("Keine SSH-Verbindung. Rufe zuerst connect() auf.")
        
        try:
            # Kanal für Einzelbefehl öffnen
            channel = self.session.open_session()
            channel.execute(command)
            
            # Ausgabe lesen
            stdout_bytes = b""
            size, data = channel.read()
            while size > 0:
                stdout_bytes += data
                size, data = channel.read()
                
            # Fehlerkanal lesen
            stderr_bytes = b""
            size, data = channel.read_stderr()
            while size > 0:
                stderr_bytes += data
                size, data = channel.read_stderr()
                
            channel.wait_closed()
            exit_code = channel.get_exit_status()
            channel.close()
            
            return {
                'stdout': stdout_bytes.decode('utf-8', errors='ignore'),
                'stderr': stderr_bytes.decode('utf-8', errors='ignore'),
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
        """Sendet einen Befehl an eine dauerhaft offene Shell"""
        if not self.is_connected:
            raise Exception("Keine SSH-Verbindung. Rufe zuerst connect() auf.")
        
        try:
            if not self.channel:
                self.channel = self.session.open_session()
                self.channel.request_pty()
                self.channel.shell()
                time.sleep(0.5)
                self._clear_buffer()
            
            # Befehl senden
            self.channel.write(command + '\n')
            time.sleep(0.3)
            
            # Blockierungsfrei lesen
            self.channel.set_blocking(False)
            output = ""
            
            # Kurzer Loop um auf Daten zu warten
            for _ in range(10):
                size, data = self.channel.read()
                if size > 0:
                    output += data.decode('utf-8', errors='ignore')
                else:
                    if output: break # Wenn Daten da waren und jetzt leer ist -> fertig
                time.sleep(0.1)
                
            self.channel.set_blocking(True)
            output = self._clean_output(output, command)
            return output
            
        except Exception as e:
            return f"Fehler: {e}"
    
    def _clear_buffer(self):
        """Leert den Shell-Eingabepuffer"""
        if self.channel:
            self.channel.set_blocking(False)
            size, data = self.channel.read()
            while size > 0:
                size, data = self.channel.read()
            self.channel.set_blocking(True)
    
    def _clean_output(self, output, command):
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
        """Führt interaktive Befehle (z.B. sudo) auf der Shell aus"""
        if not self.is_connected:
            raise Exception("Keine SSH-Verbindung")
        
        if not self.channel:
            self.channel = self.session.open_session()
            self.channel.request_pty()
            self.channel.shell()
            time.sleep(0.5)
            self._clear_buffer()
        
        self.channel.write(command + '\n')
        self.channel.set_blocking(False)
        
        output = ""
        start_time = time.time()
        
        while (time.time() - start_time) < 15: # 15s Sicherheits-Timeout
            size, data = self.channel.read()
            if size > 0:
                output += data.decode('utf-8', errors='ignore')
                
                if responses:
                    for prompt, answer in responses.items():
                        if prompt.lower() in output.lower():
                            self.channel.write(answer + '\n')
                            # Verhindert mehrfaches Senden der gleichen Antwort
                            responses = {k: v for k, v in responses.items() if k != prompt}
                            break
                            
                if responses and all(p.lower() in output.lower() for p in responses.keys()):
                    break
            time.sleep(0.1)
            
        self.channel.set_blocking(True)
        return output
    
    def cmd_async(self, command, callback=None):
        def execute():
            result = self.cmd(command)
            if callback:
                callback(result)
        
        thread = threading.Thread(target=execute)
        thread.daemon = True
        thread.start()
        return thread
    
    def upload_file(self, local_path, remote_path):
        """SFTP Upload via libssh2"""
        try:
            if not self.sftp:
                self.sftp = self.session.sftp_init()
                
            # Remote Datei im Schreibmodus öffnen/erstellen
            mode = LIBSSH2_FXF_WRITE | LIBSSH2_FXF_CREAT
            remote_file = self.sftp.open(remote_path, mode, 0o644)
            
            with open(local_path, 'rb') as local_file:
                for chunk in iter(lambda: local_file.read(65536), b''):
                    remote_file.write(chunk)
                    
            remote_file.close()
            return True
        except Exception as e:
            print(f"Upload Fehler: {e}")
            return False
    
    def download_file(self, remote_path, local_path):
        """SFTP Download via libssh2"""
        try:
            if not self.sftp:
                self.sftp = self.session.sftp_init()
                
            remote_file = self.sftp.open(remote_path, LIBSSH2_FXF_READ, 0)
            
            with open(local_path, 'wb') as local_file:
                size, data = remote_file.read()
                while size > 0:
                    local_file.write(data)
                    size, data = remote_file.read()
                    
            remote_file.close()
            return True
        except Exception as e:
            print(f"Download Fehler: {e}")
            return False
    
    def cmd_python(self, python_code):
        return self.cmd(f'python3 -c "{python_code}"')
    
    def close(self):
        """Schließt alle Kanäle und Sockets ordnungsgemäß"""
        try:
            if self.sftp:
                self.sftp = None # libssh2 bereinigt SFTP beim Session-Close
            if self.channel:
                self.channel.close()
                self.channel = None
            if self.sock:
                self.sock.close()
                self.sock = None
        except:
            pass
        self.is_connected = False
        print("🔌 SSH-Verbindung geschlossen")
    
    def __enter__(self):
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
        