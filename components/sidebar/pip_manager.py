import subprocess
import requests
import json
import os
import sys
import logging
import datetime

from typing import Optional

# import paramiko

#ersatz fur pamiko
import socket
import queue
import time
import traceback

#Import Wrapoer mit jinus
import threading
from typing import Optional, Dict, Callable, Any
from kivy.properties import (
    StringProperty,    # ← Für host, port, username, password
    BooleanProperty,   # ← Für is_connected
    ObjectProperty,    # ← Für andere Objekte
    NumericProperty  # Port Zahl integer
)

from packaging import version 

from kivy.app import App
from kivy.clock import Clock
from kivy.lang import Builder

from kivy.animation import Animation
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.widget import Widget

from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivymd.uix.list import MDListItem, MDListItemHeadlineText, MDListItemSupportingText
from kivy.uix.widget import Widget # Wichtig für den Spacer
from kivymd.uix.divider import MDDivider
from kivymd.uix.dialog import (
    MDDialog,
    MDDialogHeadlineText,
    MDDialogSupportingText,
    MDDialogButtonContainer
)
from kivymd.uix.button import MDButton, MDButtonText


# ★ Logger für SSHManager
logger = logging.getLogger(__name__)


# ★★ Projekt-Root zum Pfad hinzufügen ★★
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


if project_root not in sys.path:
    sys.path.insert(0, project_root)


logging.error(f" 🟢 pipmanager {project_root} main??? ")
# ★★ write_log importieren ★★
try:
    # ★★ Projekt-Root zum Pfad hinzufügen 
    from config import IS_ANDROID, IS_PYDROID, JNIUS_AVAILABLE, LOG_FILE, write_log

except ImportError:
    # Fallback
    def write_log(message, level="INFO"):
        print(f"[{level}] {message}")
        
# ★ Jetzt verwendbar:
write_log("pip_manager geladen", "INFO")


# get_ssh_client() wird benötigt, damit alle Teile deiner App die gleiche SSH-Verbindung nutzen und nicht jede Komponente eine eigene Verbindung aufbaut.

'''
def get_ssh_client():
    #Gibt den globalen SSH-Client zurück (Singleton)
    global _ssh_client
    if _ssh_client is None:
        _ssh_client = SSHClientWrapper()
    return _ssh_client
    
'''
    
# =============================      
#  Klasse PipManager (Version 1) - UNVERÄNDERT
# =============================       
class PipManager(MDScreen):
    carousel = ObjectProperty(None)
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.app = None
        self.sm = None
    
# =============================      
#  Klasse PipManager 2 - UNVERÄNDERT
# =============================       
class PipManager2(MDScreen):
    carousel = ObjectProperty(None)
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.app = None
        self.sm = None
        

class SSHManager:
    """Singleton-Manager für SSH-Client"""
    
    _instance = None
    _ssh_client = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not hasattr(self, '_initialized'):
            self._initialized = True
            write_log("🔧 SSHManager initialisiert")
    
    def get_client(self):
        """Gibt den globalen SSH-Client zurück"""
        if self._ssh_client is None:
            write_log("📦 Erstelle neuen SSH-Client")
            self._ssh_client = SSHClientWrapper()
        return self._ssh_client
        
    def _reset_client(self):
        """Setzt den Client zurück"""
        if self._ssh_client is not None:
            try:
                self._ssh_client.close()
            except:
                pass
            self._ssh_client = None
            self._is_connected = False
            write_log("🔄 Client zurückgesetzt")
    
    def reset_client(self):
        """Setzt den Client zurück"""
        if self._ssh_client is not None:
            try:
                self._ssh_client.close()
                write_log("🔌 Alter Client geschlossen")
            except Exception as e:
                write_log(f"⚠️ Fehler beim Schließen: {e}")
            self._ssh_client = None
            write_log("🔄 Client zurückgesetzt")
        return self.get_client()
    

    def connect(self) -> bool:
        """Verbindet SSH (mehrmals aufrufbar)"""
        try:
            # ★ 1. Prüfen ob schon verbunden
            if self._ssh_client is not None and self._ssh_client.is_connected():
                write_log("ℹ️ SSH ist bereits verbunden")
                return True
            
            # ★ 2. Client zurücksetzen (falls vorhanden)
            self._reset_client()
            
            # ★ 3. Neuen Client erstellen und verbinden
            client = self.get_client()
            write_log("🔌 Verbinde SSH...")
            
            if client.connect():
                write_log("✅ SSH verbunden")
                # ★ ★ ★ is_connected auf True setzen ★ ★ ★
                self._is_connected = True
                return True
            else:
                write_log("❌ SSH Verbindung fehlgeschlagen")
                self._ssh_client = None
                self._is_connected = False
                return False
                
        except Exception as e:
            write_log(f"❌ Fehler beim Connect: {e}")
            self._ssh_client = None
            self._is_connected = False
            return False
        
        
    
    def disconnect(self) -> bool:
        """Trennt SSH-Verbindung (Client bleibt erhalten)"""
        client = self.get_client()
        
        if client.is_connected():
            client.close()
            write_log("🔌 SSH getrennt (Client bleibt erhalten)")
            return True
        else:
            write_log("ℹ️ SSH ist bereits getrennt")
            return False
    
    def reconnect(self) -> bool:
        """Trennt und verbindet neu"""
        write_log("🔄 Reconnect...")
        self.disconnect()
        self.reset_client()
        return self.connect()
    
    def is_connected(self) -> bool:
        """Prüft ob SSH verbunden ist"""
        client = self.get_client()
        return client.is_connected()
    
    def get_status(self) -> str:
        """Gibt den Status zurück"""
        client = self.get_client()
        return "🟢 Verbunden" if client.is_connected() else "🔴 Getrennt"
    
    def get_status_dict(self) -> dict:
        """Gibt den Status als Dictionary zurück"""
        client = self.get_client()
        return {
            'connected': client.is_connected(),
            'status_text': self.get_status(),
            'host': client.host,
            'port': client.port,
            'username': client.username
        }



# ============================================================
# ★ KOMPATIBILITÄT: Alte Funktionen (für bestehenden Code)
# ============================================================

_ssh_manager = SSHManager()

def get_ssh_client():
    """Kompatibilitätsfunktion: Gibt den Client zurück"""
    return _ssh_manager.get_client()

def connect_ssh():
    """Kompatibilitätsfunktion: Verbindet SSH"""
    return _ssh_manager.connect()

def disconnect_ssh():
    """Kompatibilitätsfunktion: Trennt SSH"""
    return _ssh_manager.disconnect()

def reconnect_ssh():
    """Kompatibilitätsfunktion: Reconnect"""
    return _ssh_manager.reconnect()

def is_ssh_connected():
    """Kompatibilitätsfunktion: Prüft Verbindung"""
    return _ssh_manager.is_connected()

def get_ssh_status():
    """Kompatibilitätsfunktion: Gibt Status zurück"""
    return _ssh_manager.get_status()
    
# =============================      
#  Klasse SSHClientWrapper:  mit  jinus
# =============================   

class SSHClientWrapper(Widget):
    """
    SSH-Client Wrapper mit automatischer Erkennung:
    - In Pydroid3: Verwendet paramiko (reines Python)
    - In Android-APK: Verwendet pyjnius + JSch (Java)
    - Jetzt auch als Kivy-Widget für KV-Integration!
    """
    
    # =================================
    # KIVY PROPERTIES (für KV-Zugriff)
    # ==================================
    
    host = StringProperty('localhost')
    port = NumericProperty(2222)
    username = StringProperty('test')
    password = StringProperty('alpine')
    is_connected = BooleanProperty(False)
    status_text = StringProperty('🔴 Getrennt')
    
    # ==================================
    # INIT
    # ==================================
    
    def __init__(self, host='localhost', port=2222, username='test', password='alpine', **kwargs):
        """  # ← Docstring EINRÜCKEN!
        Initialisiert den Wrapper.
        Die Backend-Wahl erfolgt automatisch.
        """
        # ★ Wichtig: super() zuerst aufrufen (für Kivy-Properties)
        super().__init__(**kwargs)  # ← 4 Leerzeichen Einrückung!
        
        # ★ Deine existierende Logik bleibt komplett erhalten!
        self.host = host  # ← 4 Leerzeichen Einrückung!
        self.port = port  # ← 4 Leerzeichen Einrückung!
        self.username = username  # ← 4 Leerzeichen Einrückung!
        self.password = password  # ← 4 Leerzeichen Einrückung!
        
        # Backend-Typ bestimmen
        self._backend_type = self._detect_backend()  # ← 4 Leerzeichen Einrückung!
        self._client = None  # ← 4 Leerzeichen Einrückung!
        self._is_connected = False  # ← 4 Leerzeichen Einrückung!
        
        print(f"🔍 Backend erkannt: {self._backend_type}")  # ← 4 Leerzeichen Einrückung!
        
        # ★ Dein Code bleibt unverändert!
        # Backend initialisieren
        if self._backend_type == 'pydroid3':  # ← 4 Leerzeichen Einrückung!
            self._init_paramiko()  # ← 8 Leerzeichen Einrückung!
        elif self._backend_type == 'android':  # ← 4 Leerzeichen Einrückung!
            self._init_jnius()  # ← 8 Leerzeichen Einrückung!
        else:  # ← 4 Leerzeichen Einrückung!
            # Fallback: Versuche paramiko
            try:  # ← 8 Leerzeichen Einrückung!
                self._init_paramiko()  # ← 12 Leerzeichen Einrückung!
                self._backend_type = 'paramiko_fallback'  # ← 12 Leerzeichen Einrückung!
                print("ℹ️ Fallback zu Paramiko (kein Android/Pydroid erkannt)")  # ← 12 Leerzeichen Einrückung!
            except ImportError:  # ← 8 Leerzeichen Einrückung!
                raise RuntimeError("Kein SSH-Backend verfügbar. Installiere paramiko oder verwende pyjnius.")  # ← 12 Leerzeichen Einrückung!
            
    def _detect_backend(self) -> str:
        """Erkennt automatisch die Umgebung"""
        # 1. Prüfe ob Pydroid3
        if "ru.iiec.pydroid3" in sys.executable:
            return "pydroid3"
        
        # 2. Prüfe Pydroid3 über PATH
        if "ru.iiec.pydroid3" in os.environ.get("PATH", ""):
            return "pydroid3"
        
        # 3. Prüfe auf Pydroid3-spezifische Umgebungsvariablen
        if os.environ.get("PYDROID3") == "1":
            return "pydroid3"
        
        # 4. Prüfe ob auf Android (pyjnius verfügbar)
        try:
            from jnius import autoclass
            return "android"
        except ImportError:
            pass
        
        # 5. Fallback: Unbekannt
        return "unknown"
    
    def _init_paramiko(self):
        """Initialisiert das Paramiko-Backend (für Pydroid3)"""
        try:
            import paramiko
            self._paramiko = paramiko
            self._client = paramiko.SSHClient()
            self._client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            self._ssh = None  # Wird bei connect() erstellt
            print("✅ Paramiko-Backend initialisiert")
        except ImportError as e:
            raise ImportError(f"Paramiko nicht installiert: {e}\nInstalliere mit: pip install paramiko")
    
    def _init_jnius(self):
        """Initialisiert das JNius/JSch-Backend (für Android-APK)"""
        try:
            from jnius import autoclass
            self._java_ssh_client = autoclass('com.meinname.ssh.SSHClient')
            self._java_command_result = autoclass('com.meinname.ssh.SSHClient$CommandResult')
            self._client = None  # Wird bei connect() erstellt
            print("✅ JNius/JSch-Backend initialisiert")
        except ImportError as e:
            raise ImportError(f"JNius nicht verfügbar: {e}")
        except Exception as e:
            raise RuntimeError(f"Fehler beim Laden der Java-Klasse: {e}")
    
    # ============================================================
    # CONNECT
    # ============================================================
    
    def connect(self) -> bool:
        """Baut die SSH-Verbindung auf"""
        try:
            if self._backend_type in ['pydroid3', 'paramiko_fallback']:
                return self._connect_paramiko()
            elif self._backend_type == 'android':
                return self._connect_jnius()
            else:
                raise RuntimeError(f"Unbekanntes Backend: {self._backend_type}")
        except Exception as e:
            write_log(f"❌ Verbindungsfehler: {e}")
            return False
    
    def _connect_paramiko(self) -> bool:
        """Verbindet mit Paramiko (Pydroid3)"""
        try:
            self._client.connect(
                hostname=self.host,
                port=self.port,
                username=self.username,
                password=self.password,
                timeout=10
            )
            self._is_connected = True
            write_log(f"✅ SSH verbunden (Paramiko): {self.username}@{self.host}:{self.port}")
            return True
        except Exception as e:
            write_log(f"❌ SSH Fehler (Paramiko): {e}")
            self._is_connected = False
            return False
    
    def _connect_jnius(self) -> bool:
        """Verbindet mit JSch (Android)"""
        try:
            self._client = self._java_ssh_client(
                self.host,
                self.port,
                self.username,
                self.password
            )
            result = self._client.connect()
            self._is_connected = result
            if result:
                write_log(f"✅ SSH verbunden (JSch): {self.username}@{self.host}:{self.port}")
            return result
        except Exception as e:
            write_log(f"❌ SSH Fehler (JSch): {e}")
            self._is_connected = False
            return False
    
    # ============================================================
    # CMD (Einzelbefehle)
    # ============================================================
    
    def cmd(self, command: str, timeout: int = 30) -> Dict[str, Any]:
        """Führt einen Einzelbefehl aus"""
        if not self._is_connected:
            raise RuntimeError("Keine SSH-Verbindung. Rufe zuerst connect() auf.")
        
        if self._backend_type in ['pydroid3', 'paramiko_fallback']:
            return self._cmd_paramiko(command, timeout)
        elif self._backend_type == 'android':
            return self._cmd_jnius(command, timeout)
        else:
            raise RuntimeError(f"Unbekanntes Backend: {self._backend_type}")
    
    def _cmd_paramiko(self, command: str, timeout: int = 30) -> Dict[str, Any]:
        """Führt Befehl mit Paramiko aus"""
        try:
            stdin, stdout, stderr = self._client.exec_command(command, timeout=timeout)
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
    
    def _cmd_jnius(self, command: str, timeout: int = 30) -> Dict[str, Any]:
        """Führt Befehl mit JSch aus"""
        try:
            if timeout == 30:
                java_result = self._client.cmd(command)
            else:
                java_result = self._client.cmd(command, timeout)
            
            return {
                'stdout': java_result.getStdout(),
                'stderr': java_result.getStderr(),
                'exit_code': java_result.getExitCode(),
                'success': java_result.isSuccess()
            }
        except Exception as e:
            return {
                'stdout': '',
                'stderr': str(e),
                'exit_code': -1,
                'success': False
            }
    
    # ============================================================
    # CMD_WRITE (Dauerhafte Shell)
    # ============================================================
    
    def cmd_write(self, command: str, wait_for_prompt: bool = True, timeout: int = 30) -> str:
        """Sendet Befehl an dauerhafte Shell"""
        if not self._is_connected:
            raise RuntimeError("Keine SSH-Verbindung. Rufe zuerst connect() auf.")
        
        if self._backend_type in ['pydroid3', 'paramiko_fallback']:
            return self._cmd_write_paramiko(command, wait_for_prompt, timeout)
        elif self._backend_type == 'android':
            return self._cmd_write_jnius(command, wait_for_prompt, timeout)
        else:
            raise RuntimeError(f"Unbekanntes Backend: {self._backend_type}")
    
    def _cmd_write_paramiko(self, command: str, wait_for_prompt: bool = True, timeout: int = 30) -> str:
        """Dauerhafte Shell mit Paramiko (benötigt invoke_shell)"""
        try:
            # Paramiko hat keine einfache persistente Shell wie JSch
            # Verwende exec_command für Einzelbefehle
            result = self._cmd_paramiko(command, timeout)
            return result['stdout'] if result['success'] else result['stderr']
        except Exception as e:
            return f"Fehler: {e}"
    
    def _cmd_write_jnius(self, command: str, wait_for_prompt: bool = True, timeout: int = 30) -> str:
        """Dauerhafte Shell mit JSch"""
        try:
            return self._client.cmdWrite(command, wait_for_prompt, timeout)
        except Exception as e:
            return f"Fehler: {e}"
    
    # ============================================================
    # CMD_INTERACTIVE (Interaktive Befehle)
    # ============================================================
    
    def cmd_interactive(self, command: str, responses: Dict[str, str], timeout: int = 15) -> str:
        """Führt interaktive Befehle aus (sudo, passwd)"""
        if not self._is_connected:
            raise RuntimeError("Keine SSH-Verbindung. Rufe zuerst connect() auf.")
        
        if self._backend_type in ['pydroid3', 'paramiko_fallback']:
            return self._cmd_interactive_paramiko(command, responses, timeout)
        elif self._backend_type == 'android':
            return self._cmd_interactive_jnius(command, responses, timeout)
        else:
            raise RuntimeError(f"Unbekanntes Backend: {self._backend_type}")
    
    def _cmd_interactive_paramiko(self, command: str, responses: Dict[str, str], timeout: int = 15) -> str:
        """Interaktiver Befehl mit Paramiko (vereinfacht)"""
        try:
            # Paramiko hat keine einfache interaktive Unterstützung
            # Verwende exec_command mit kombinierter Eingabe
            combined = f"echo '{command}' | /bin/bash -s"
            result = self._cmd_paramiko(combined, timeout)
            return result['stdout'] if result['success'] else result['stderr']
        except Exception as e:
            return f"Fehler: {e}"
    
    def _cmd_interactive_jnius(self, command: str, responses: Dict[str, str], timeout: int = 15) -> str:
        """Interaktiver Befehl mit JSch"""
        try:
            from jnius import autoclass
            java_map = autoclass('java.util.HashMap')()
            for key, value in responses.items():
                java_map.put(key, value)
            
            return self._client.cmdInteractive(command, java_map, timeout)
        except Exception as e:
            return f"Fehler: {e}"
    
    # ============================================================
    # SFTP (Dateiübertragung)
    # ============================================================
    
    def upload_file(self, local_path: str, remote_path: str) -> bool:
        """Lädt Datei per SFTP hoch"""
        if not self._is_connected:
            raise RuntimeError("Keine SSH-Verbindung. Rufe zuerst connect() auf.")
        
        if self._backend_type in ['pydroid3', 'paramiko_fallback']:
            return self._upload_paramiko(local_path, remote_path)
        elif self._backend_type == 'android':
            return self._upload_jnius(local_path, remote_path)
        else:
            raise RuntimeError(f"Unbekanntes Backend: {self._backend_type}")
    
    def _upload_paramiko(self, local_path: str, remote_path: str) -> bool:
        """SFTP Upload mit Paramiko"""
        try:
            sftp = self._client.open_sftp()
            sftp.put(local_path, remote_path)
            sftp.close()
            return True
        except Exception as e:
            write_log(f"Upload Fehler (Paramiko): {e}")
            return False
    
    def _upload_jnius(self, local_path: str, remote_path: str) -> bool:
        """SFTP Upload mit JSch"""
        try:
            return self._client.uploadFile(local_path, remote_path)
        except Exception as e:
            write_log(f"Upload Fehler (JSch): {e}")
            return False
    
    def download_file(self, remote_path: str, local_path: str) -> bool:
        """Lädt Datei per SFTP herunter"""
        if not self._is_connected:
            raise RuntimeError("Keine SSH-Verbindung. Rufe zuerst connect() auf.")
        
        if self._backend_type in ['pydroid3', 'paramiko_fallback']:
            return self._download_paramiko(remote_path, local_path)
        elif self._backend_type == 'android':
            return self._download_jnius(remote_path, local_path)
        else:
            raise RuntimeError(f"Unbekanntes Backend: {self._backend_type}")
    
    def _download_paramiko(self, remote_path: str, local_path: str) -> bool:
        """SFTP Download mit Paramiko"""
        try:
            sftp = self._client.open_sftp()
            sftp.get(remote_path, local_path)
            sftp.close()
            return True
        except Exception as e:
            write_log(f"Download Fehler (Paramiko): {e}")
            return False
    
    def _download_jnius(self, remote_path: str, local_path: str) -> bool:
        """SFTP Download mit JSch"""
        try:
            return self._client.downloadFile(remote_path, local_path)
        except Exception as e:
            write_log(f"Download Fehler (JSch): {e}")
            return False
    
    # ============================================================
    # HILFSMETHODEN
    # ============================================================
    
    def cmd_python(self, python_code: str) -> Dict[str, Any]:
        """Führt Python-Code auf dem Remote-System aus"""
        if self._backend_type in ['pydroid3', 'paramiko_fallback']:
            return self.cmd(f"python3 -c \"{python_code}\"")
        elif self._backend_type == 'android':
            try:
                java_result = self._client.cmdPython(python_code)
                return {
                    'stdout': java_result.getStdout(),
                    'stderr': java_result.getStderr(),
                    'exit_code': java_result.getExitCode(),
                    'success': java_result.isSuccess()
                }
            except Exception as e:
                return {
                    'stdout': '',
                    'stderr': str(e),
                    'exit_code': -1,
                    'success': False
                }
        else:
            raise RuntimeError(f"Unbekanntes Backend: {self._backend_type}")
    
    def cmd_sudo(self, command: str) -> Dict[str, Any]:
        """Führt Befehl mit sudo aus"""
        return self.cmd_interactive(
            f"sudo {command}",
            {"password": self.password}
        )
    
    def is_connected(self) -> bool:
        """Prüft ob Verbindung besteht"""
        return self._is_connected
    
    def close(self):
        """Schließt die SSH-Verbindung"""
        if self._backend_type in ['pydroid3', 'paramiko_fallback']:
            if self._client:
                try:
                    self._client.close()
                except:
                    pass
        elif self._backend_type == 'android':
            if self._client:
                try:
                    self._client.close()
                except:
                    pass
        
        self._is_connected = False
        self._client = None
        write_log("🔌 SSH-Verbindung geschlossen")
    
    def __enter__(self):
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
    
# =============================      
#  Klasse PipManager 3 (Optimiert mit Connection Check)
# =============================       
class PipManager3(MDScreen):
    carousel = ObjectProperty(None)
    _pending_refresh = False 
    packages = []
    JSON_FILE = "installed_packages.json"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.dialog = None
        self.dialog_text = None
        self.app = None
        self.sm = None
        
        #SSH Client holen
        self.ssh = get_ssh_client()
        
        Clock.schedule_once(self._set_initial_state)
        Clock.schedule_once(self._setup_theme_monitor)
        
        
    def on_start(self):
        #beim start testen ob ssh verbindung vorhanden
        write_log(" 🚆🚆 start on_start pipmanager3")
        try:
        	self.app = MDApp.get_running_app()
        	self.sm = self.app.get_sm()
        	
        	#Verbindung zum ssh aufbauen
        	if self.ssh_client and not self.ssh_client.is_connected():
        	    if self.ssh_client.connect():
        	        write_log("✅ SSH-Verbindung 🚆🚆 erfolgreich!\n")
        	        self.is_connected = True
        	        self.status_text = '🟢 Verbunden'
        	        return True
        	    else:  
        	        self.is_connected = False
        	        self.status_text = '🔴 Getrennt'
        	        write_log("❌ Verbindung 🚆🚆  fehlgeschlagen!\n")
        	        return False
                
        except Exception as e:
        	write_log(f"❌  {self.__class__.__name__}  Fehler in pipmanager3/on_start {e}")


    # --- Hilfsmethode für Fehlermeldungen (Internet etc.) ---
    def _show_error_dialog(self, title, message):
        self.dialog = MDDialog(
            MDDialogHeadlineText(text=title),
            MDDialogSupportingText(text=message),
            MDDialogButtonContainer(
                BoxLayout(size_hint_x=0.5),
                MDButton(
                    MDButtonText(text="Ok1"),
                    style="tonal",
                    on_release=lambda x: self.dialog.dismiss()
                ),
                BoxLayout(size_hint_x=0.5),
            ),
        )
        self.dialog.open()

    def save_installed_to_json(self, packages_list):
        data = {}
        logging.debug(f" 🔍 save_json {packages_list}  ")
        for pkg in packages_list:
            if '==' in pkg:
                name, ver = pkg.split('==')
                data[name.lower().strip()] = ver.strip()
            else:
                data[pkg.lower().strip()] = "unknown"
        with open(self.JSON_FILE, "w") as f:
            json.dump(data, f)

    def get_local_packages(self):
        if os.path.exists(self.JSON_FILE):
            try:
                with open(self.JSON_FILE, "r") as f:
                    return json.load(f)
            except: return {}
        return {}

    # --- Suche mit Internet-Prüfung ---
    def search_library(self):
        if 'search_input' not in self.ids: return
        query = self.ids.search_input.text.strip().lower()
        if not query: return
        
        # Verbindung im Thread prüfen, um UI nicht zu blockieren
        print("kein Internet")
        threading.Thread(target=self._check_connection ,  args=(query,), daemon=True).start()
        
        #search text in api
        self._execute_pypi_api(query)
        
    def _check_connection(self, query=None):
        #check homrpage von pypi.org
        try:
            requests.get("http://pypi.org", timeout=2)
            
        except (requests.ConnectionError, requests.Timeout):
            # Wenn kein Internet, Fehler-Dialog anzeigen
            Clock.schedule_once(lambda dt: self._show_dialog(
                "Keine Verbindung", 
                "Es konnte keine Internetverbindung hergestellt werden. Bitte prüfe deine Einstellungen."
            ))
            return False
            
#===== search pypi api =============    

    def _execute_pypi_api(self, query):
        
        pass
        
        try:
            
            url = f"https://pypi.org/pypi/{query}/json"
            response = requests.get(url, timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                print(f" laenge query search found in pypi {len(data)}  Anzahl ")
                if True:
                    info = data.get('info', {})
                    name = info.get('name', 'Unbekannt')
                    version_pypi = info.get('version', '0.0.0')
                    summary = info.get('summary', 'Keine Beschreibung verfügbar.')
                    Clock.schedule_once(lambda dt: self._add_search_result(name, version_pypi, summary))
            else:
                Clock.schedule_once(lambda dt: self._show_dialog("Suche", f"Paket '{query}' wurde nicht gefunden."))
        except Exception as e:
            print(f"API Fehler: {e}")
            
            
    def _add_search_result(self, name, online_version, summary):
        container = self.ids.search_container
        
        local_pkgs = self.get_local_packages()
        clean_name = name.lower().strip()
        
        btn_text = "SELECT"
        btn_disabled = False
        status_color = "#888888"
        status_text = "Not Installed"
        is_update = False

        if clean_name in local_pkgs:
            local_ver = local_pkgs[clean_name]
            try:
                if local_ver != "unknown" and version.parse(online_version) > version.parse(local_ver):
                    btn_text = "UPDATE"
                    status_text = f"Installed: {local_ver} (Update!)"
                    status_color = "#ffcc00"
                    is_update = True
                else:
                    btn_text = "INSTALLED"
                    btn_disabled = True
                    status_text = f"Installed: {local_ver} (aktuell)"
                    status_color = "#1fd11f"
            except:
                btn_text = "INSTALLED"
                btn_disabled = True
                status_text = "Installed"
                status_color = "#1fd11f"

        item = MDListItem(height="110dp", ripple_effect=False)
        item.add_widget(MDListItemHeadlineText(text=f"[b]{name}[/b] (v{online_version})", markup=True))
        item.add_widget(MDListItemSupportingText(text=f"[color={status_color}]{status_text}[/color]", markup=True))
        
        desc = (summary[:65] + '...') if len(summary) > 65 else summary
        item.add_widget(MDListItemSupportingText(text=desc))

        btn_box = BoxLayout(orientation='horizontal', size_hint=(None, None), size=("90dp", "50dp"), padding=(0,  0 ,0, "30dp"))
        
        btn = MDButton(
            MDButtonText(text=btn_text,
            padding=("-1dp" , "-1dp", "-1dp", "-1dp"), 
            ),
            style="tonal",
            disabled=btn_disabled,
            on_release=lambda x, n=name, v=online_version, u=is_update: self._transfer_to_install(n, v, u)
        )
        btn_box.add_widget(btn)
        item.add_widget(btn_box)

        container.add_widget(item)
        container.add_widget(MDDivider())

    def _transfer_to_install(self, package_name, online_version, is_update):
        if 'install_input' in self.ids:
            if is_update:
                self.ids.install_input.text = f"{package_name}=={online_version}"
            else:
                self.ids.install_input.text = package_name
                
            if 'carousel' in self.ids:
                self.ids.carousel.index = 2

    def install_library(self):
        #check first internet connection
        response=self._check_connection()
        if response is False:
            print ("break internet")
            return None
        print("install packages")
        
        package_name = self.ids.install_input.text.strip()
        if not package_name:
            return None
        
        title= "Installation"
        full_command = f"pip install {package_name}"
        message=f"Befehl: {full_command}\nStatus: Läuft..." 
        
        auto_dismiss=False
        
        self._show_dialog(
        title,
        message,
        None,
        None )
        
        threading.Thread(target=self._execute_install, args=(package_name,), daemon=True).start()

    def _execute_install(self, pkg_string):
        #
        # Der Pfad, in dem der Befehl ausgefuehrt werden soll
        pass
        
        # "-m" , "pip", "install" , pkg_string
        try:
            # 1. Existiert der Pfad überhaupt?
            logging.debug(f" 🔍  _execute_install  ..{pkg_string}..")
                
            if IS_PYDROID:
                process = subprocess.Popen([sys.executable, "-m", "pip" , "install" , pkg_string], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True )
            else:
                pass
            
            
            output, _ = process.communicate()
            self._pending_refresh = True
            
            Clock.schedule_once(lambda dt: self._check_text(output ))
            
        except Exception as e:
            Clock.schedule_once(lambda dt:  self._check_text(f"Fehler : {str(e)}\n ")
            )
            
        pass
        
        
    def _check_text(self, text):
        if self.dialog:
            self.dialog.dismiss()
            
            lines = text.splitlines()
            display_text = ""
            if "Successfully installed" in text:
                success_line = [l for l in lines if "Successfully installed" in l]
                display_text = f"[color=#1fd11f][b]SUCCESSFUL[/b][/color]\n\n" + "\n".join(success_line)
                
            elif "error" in text.lower() or "failed" in text.lower():
                error_lines = [l for l in lines if "ERROR:" in l or "RuntimeError:" in l]
                if not error_lines: error_lines = lines[-5:]
                display_text = f"[color=#ff4444][b]ERROR[/b][/color]\n\n" + "\n".join(error_lines)
            else:
                display_text = text[-300:]
                
            #Ausgabe Dialog
            #self.dialog_text.markup = True
            
            Clock.schedule_once(lambda dt: self._show_dialog(
            "Installation",
            display_text,
            "Neustart",
            self._close_popup_and_refresh
            ))
            
    def _close_popup_and_refresh(self, *args):
        if self.dialog:
            self.dialog.dismiss()
            self.dialog = None
        #self._refresh_library_list()

    def _setup_theme_monitor(self, dt):
        app = MDApp.get_running_app()
        app.theme_cls.bind(theme_style=self._force_ui_update)

    def _force_ui_update(self, instance, mode):
        if hasattr(self, 'ids') and 'carousel' in self.ids:
            self._update_tab_ui(self.ids.carousel.index)

    def _set_initial_state(self, dt):
        start_index = 0 
        if 'carousel' in self.ids:
            self.ids.carousel.index = start_index
        self._update_tab_ui(start_index)

    def on_carousel_index(self, instance, value):
        self._update_tab_ui(value)
        logging.debug(f" 🔍  on_carousel_index  ..{value}..")
        self._pending_refresh = True
        
        if value == 0:
            if self._pending_refresh or len(self.ids.container.children) == 0:
                self._pending_refresh = False
                self._refresh_library_list()

    def _refresh_library_list(self):
        #scan pip freeze
        logging.debug(" 🔍 scan packages  ....")
        
        self.ids.container.clear_widgets()
        logging.debug(" 🔍 clear widgets  ....")
        self.ids.loading_spinner.active = True
        logging.debug(" 🔍 spinner active  ....")
        self.ids.loading_spinner.opacity = 1
        logging.debug(" 🔍 spinner  opacity  ....")
        threading.Thread(target=self._list_installed_packages, daemon=True).start()
        logging.debug(" 🔍 start thread  ....")

    def _list_installed_packages(self):
        import sys
        try:
            logging.debug(" 🔍 list  _list_installed_packages  ")
            
            if IS_PYDROID:
                output = subprocess.check_output([sys.executable, '-m', 'pip', 'freeze']).decode('utf-8')
            else:
                
                pass
                
            self.packages = output.splitlines()
            self.save_installed_to_json(self.packages)
            logging.debug(f" 🔍 _list_installed_packages {output}  ")
        
            Clock.schedule_once(lambda dt: self.after_scan_cleanup(self.packages))
        except:
            Clock.schedule_once(lambda dt: self.stop_loading_animation())

    def after_scan_cleanup(self, packages):
        logging.debug(f" 🔍 stop animation {packages}  ")
        self.stop_loading_animation()
        for index, pkg in enumerate(packages):
            Clock.schedule_once(lambda dt, p=pkg: self.add_package_to_list(p), index * 0.005)
        
        logging.debug(f" 🔍 fertig add packages ")

    def stop_loading_animation(self, dt=0):
        self.ids.loading_spinner.active = False
        self.ids.loading_spinner.opacity = 0

    def add_package_to_list(self, pkg_name):
        logging.debug(f" 🔍 add packages {pkg_name}  ")
        container = self.ids.container
        clean_name = pkg_name.split('==')[0] if '==' in pkg_name else pkg_name
        item = MDListItem(ripple_effect=False)
        item.add_widget(MDListItemHeadlineText(text=pkg_name))
        btn = MDButton(style="tonal", pos_hint={"center_y": .5})
        btn.add_widget(MDButtonText(text="Delete"))
        btn.bind(on_release=lambda x, p=clean_name: self.uninstall_package(p))
        item.add_widget(btn)
        container.add_widget(item)
        container.add_widget(MDDivider())

    # --- Deinstallation mit Bestätigung und Rückmeldung ---
    def uninstall_package(self, pkg_name):
        # 1. Sicherheitsabfrage
        self.dialog = MDDialog(
            MDDialogHeadlineText(text="Paket löschen?"),
            MDDialogSupportingText(text=f"Möchtest du {pkg_name} wirklich deinstallieren?"),
            MDDialogButtonContainer(
                MDButton(MDButtonText(text="Abbrechen"), on_release=lambda x: self.dialog.dismiss()),
                MDButton(MDButtonText(text="Löschen"), style="tonal", on_release=lambda x: self._start_uninstall_process(pkg_name)),
                spacing="8dp",
            ),
        )
        self.dialog.open()

    def _start_uninstall_process(self, pkg_name):
        if self.dialog:
            self.dialog.dismiss()
        
        full_command = f"pip uninstall -y {pkg_name}"
        self.dialog_text = MDDialogSupportingText(text=f"Befehl: {full_command}\nStatus: Deinstalliere...")
        self.dialog = MDDialog(MDDialogHeadlineText(text="Deinstallation"), self.dialog_text, auto_dismiss=False)
        self.dialog.open()
        threading.Thread(target=self._execute_uninstall, args=(pkg_name,), daemon=True).start()

    def _execute_uninstall(self, pkg_name):
        import sys
        try:
            pass
            if IS_PYDROID:
                process = subprocess.Popen([sys.executable, '-m', 'pip', 'uninstall', '-y', pkg_name], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            else:
                pass
                
            output, _ = process.communicate()
            Clock.schedule_once(lambda dt: self._show_dialog(output, None, "ok"))
        except Exception as e:
            Clock.schedule_once(lambda dt: self._show_dialog(f"Fehler: {str(e)}", None, "ok"))

    def _show_dialog(self, title, message=None, button=None, onrelease=None):
        # 1. Den alten Dialog (Lade-Animation) schließen, falls er noch offen ist
        if self.dialog:
            self.dialog.dismiss()
    
        # 2. Status und Farben basierend auf dem Output festlegen
        if message is None:
            release=self._close_popup_and_refresh
            if "Successfully uninstalled" in title:
                title = "Erfolg"
                msg = "[color=#1fd11f][b]Erfolgreich deinstalliert![/b][/color]"
            else:
                title = "Fehler"
                msg = "[color=#ff4444]Deinstallation fehlgeschlagen oder Paket nicht gefunden.[/color]"
                
        else:
            title=title
            msg=message
            if onrelease is not None:
                release=onrelease
        
        
        # --- LOGIK FÜR DEN BUTTON ---
        items = []
        # Nur wenn 'button' nicht None oder leer ist
        if button:
            button_text=button
            items = [
            MDDialogButtonContainer(
                Widget(),  # Spacer
                MDButton(
                    MDButtonText(text=button),
                    style="tonal",
                    on_release=release
                ),
                spacing="8dp",
            )
            ]
    
        # 3. Den Dialog mit dem richtigen Layout-Gerüst neu erstellen
        self.dialog = MDDialog(
            # Der Header (Oben)
            MDDialogHeadlineText(
                text=title,
            ),
            # Der Haupttext (Mitte)
            MDDialogSupportingText(
                text=msg,
                markup=True, # Ermöglicht die Farben via [color]
            ),
            # Der Button-Bereich (Unten)
            # Wir übergeben die Liste 'items' mit dem Stern-Operator (*), 
            # damit sie als einzelne Argumente ausgepackt wird.
            # Ist die Liste leer, wird einfach kein Button-Container hinzugefügt. 
            *items
        )
        
        # 4. Den fertig aufgebauten Dialog anzeigen
        self.dialog.open()

    def _update_tab_ui(self, active_index):
        if not self.ids or 'btn_0' not in self.ids: return
        tabs = [self.ids[f'btn_{i}'] for i in range(6)]
        theme = MDApp.get_running_app().theme_cls
        active_color = [1, 1, 1, 1] if theme.theme_style == "Light" else [0, 0, 0, 1]
        inactive_color = [1, 1, 1, 0.5] if theme.theme_style == "Light" else [0, 0, 0, 0.5]
        for i, tab in enumerate(tabs):
            is_active = (i == active_index)
            for child in tab.children:
                if isinstance(child, MDButtonText):
                    child.theme_text_color = "Custom"
                    child.text_color = active_color if is_active else inactive_color
            tab.indicator_color = [1, 0, 0, 1] if is_active else [1, 0, 0, 0]
        self.scroll_to_center(tabs[active_index])

    def scroll_to_center(self, target):
        scroll_view = self.ids.nav_scroll
        container = self.ids.tab_container
        if container.width > scroll_view.width:
            scroll_pos = (target.center_x - (scroll_view.width / 2)) / (container.width - scroll_view.width)
            Animation(scroll_x=max(0, min(1, scroll_pos)), t='out_quad', d=0.3).start(scroll_view)
