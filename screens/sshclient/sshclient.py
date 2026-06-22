# components/sshclient/sshclient.py
import threading
import time
import logging
import os, sys
import datetime

from kivy.clock import Clock
from kivy.properties import ObjectProperty, StringProperty, BooleanProperty
from kivy.metrics import dp

from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.textfield import MDTextField
from kivymd.uix.button import MDButton, MDButtonText
from kivymd.uix.label import MDLabel
from kivymd.uix.card import MDCard
from kivymd.uix.scrollview import MDScrollView

# Dein SSH-Client importieren
from components.sidebar.pip_manager import SSHClientWrapper, SSHManager

# ★★ Projekt-Root zum Pfad hinzufügen ★★
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if project_root not in sys.path:
    sys.path.insert(0, project_root)
    
logging.error(f" 🎾 sshclient {project_root} main??? ")

# ★★ write_log importieren ★★
try:
    # ★★ Projekt-Root zum Pfad hinzufügen 
    from config import IS_ANDROID, IS_PYDROID, JNIUS_AVAILABLE, LOG_FILE, write_log

except ImportError:
    # Fallback
    def write_log(message, level="INFO"):
        print(f"[{level}] {message}")
        

write_log("🎾 sshclient showlog geladen! ")    
class SSHTerminalScreen(MDScreen):
    """
    SSH Terminal Screen für KivyMD
    Integriert SSH-Client mit Terminal-Emulator
    """
    
    # Properties für KV-Zugriff
    ssh_client = ObjectProperty(None)
    is_connected = BooleanProperty(False)
    status_text = StringProperty('🔴 Getrennt')
    output_text = StringProperty('')
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        
        # ★ SSHManager verwenden (Singleton)
        self.ssh_manager = SSHManager()
        self.ssh_client = self.ssh_manager.get_client()
        
        self.name = "ssh_terminal"
        self.screen_title = "SSH Terminal"
        
        # Status-Updates
        #Clock.schedule_interval(self.update_status, 1.0)
    
    
    def on_start(self):
        #beim start testen ob ssh verbindung vorhanden
        logging.debug(" 🔴 🔴   start on_start sshclient")
        try:
        	self.app = MDApp.get_running_app()
        	self.sm = self.app.get_sm()
        	
        	#Verbindung zum ssh aufbauen
        	if self.ssh_client and not self.ssh_client.is_connected():
        	    if self.ssh_client.connect():
        	        self.append_output("✅ SSH-Verbindung erfolgreich!\n")
        	        self.is_connected = True
        	        self.status_text = '🟢 Verbunden'
        	        return True
        	    else:  
        	        self.is_connected = False
        	        self.status_text = '🔴 Getrennt'
        	        self.append_output("❌ Verbindung fehlgeschlagen!\n")
        	        return False
                
        except Exception as e:
        	logging.error(f"❌  {self.__class__.__name__}  Fehler in sshclient/login/on_start {e}")
        	
    
    def update_status(self, dt):
        """Aktualisiert den Verbindungsstatus"""
        if self.ssh_client and self.ssh_client.is_connected():
            self.is_connected = True
            self.status_text = '🟢 Verbunden'
        else:
            self.is_connected = False
            self.status_text = '🔴 Getrennt'
    
    '''
    def connect_ssh(self):
        #Verbindet SSH-Server
        if self.ssh_client and not self.ssh_client.is_connected():
            if self.ssh_client.connect():
                self.append_output("✅ SSH-Verbindung erfolgreich!\n")
                #self.ids.terminal_output.text = ""
                return True
            else:
                self.append_output("❌ Verbindung fehlgeschlagen!\n")
                return False
        return True
       ''' 
    
    def connect_ssh(self):
        """Verbindet SSH-Server (über SSHManager)"""
        if self.ssh_manager.connect():
            self.append_output("✅ SSH-Verbindung erfolgreich!\n")
            #client neu laden
            self.ssh_client = self.ssh_manager.get_client()
            
            #self.ids.terminal_output.text = ""
            return True
        else:
            self.append_output("❌ Verbindung fehlgeschlagen!\n")
            return False
    '''
    def disconnect_ssh(self):
        #Trennt SSH-Verbindung
        if self.ssh_client and self.ssh_client.is_connected():
            self.ssh_client.close()
            self.append_output("🔌 Verbindung getrennt\n")
            return True
        return False
        '''
    
    def disconnect_ssh(self):
        """Trennt SSH-Verbindung (über SSHManager)"""
        if self.ssh_manager.disconnect():
            self.append_output("🔌 Verbindung getrennt\n")
            return True
        else:
            self.append_output("⚠️ Keine aktive Verbindung\n")
            return False
    
    def send_command(self):
        """Sendet Befehl an SSH-Server"""
        
        write_log(f"ssh_client: {self.ssh_client} - is_connected: {self.ssh_client.is_connected()}")
        if not self.ssh_client or not self.ssh_client.is_connected():
            self.append_output("❌ Keine SSH-Verbindung!\n")
            return
        
        cmd = self.ids.cmd_input.text.strip()
        if not cmd:
            return
        
        # Befehl anzeigen
        self.append_output(f"\n$ {cmd}\n")
        self.ids.cmd_input.text = ""
        
        # Befehl in Thread ausführen (GUI nicht blockieren)
        threading.Thread(
            target=self._execute_command,
            args=(cmd,),
            daemon=True
        ).start()
    
    def _execute_command(self, cmd):
        """Führt Befehl im Hintergrund aus"""
        try:
            result = self.ssh_client.cmd(cmd)
            
            # Ergebnis im Haupt-Thread anzeigen
            if result['success']:
                if result['stdout']:
                    self.append_output(result['stdout'] + "\n")
                else:
                    self.append_output("✅ OK\n")
            else:
                self.append_output(f"❌ {result['stderr']}\n")
                
        except Exception as e:
            self.append_output(f"❌ Fehler: {e}\n")
    
    def append_output(self, text):
        """Fügt Text zum Terminal hinzu (Thread-sicher)"""
        def _append(dt):
            if hasattr(self, 'ids') and 'terminal_output' in self.ids:
                self.ids.terminal_output.text += text
                # Auto-Scroll nach unten
                if hasattr(self.ids, 'terminal_scroll'):
                    self.ids.terminal_scroll.scroll_y = 0
        
        Clock.schedule_once(_append, 0)
    
    def clear_output(self):
        """Löscht Terminal-Ausgabe"""
        if hasattr(self, 'ids') and 'terminal_output' in self.ids:
            self.ids.terminal_output.text = ""
    
    def on_enter(self):
        """Wird aufgerufen wenn Screen angezeigt wird"""
        # Automatisch verbinden (optional)
        # self.connect_ssh()
        pass
    
    def on_leave(self):
        """Wird aufgerufen wenn Screen verlassen wird"""
        pass