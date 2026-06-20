import os, sys
from kivy.lang import Builder
from kivy.clock import Clock
from kivymd.uix.screen import MDScreen
from kivymd.app import MDApp

import threading
import shlex
import subprocess
import logging


logging.basicConfig(
        stream=sys.stdout, 
        level=logging.DEBUG,
        format='%(levelname)s: %(message)s'
    )
def is_pydroid():
    # Prüft, ob der Pfad zu Pydroid 
    return "ru.iiec.pydroid3" in sys.executable or "ru.iiec.pydroid3" in os.environ.get("PATH", "")


class PipScreen(MDScreen):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.app = None
        self.sm = None
        
    def on_start(self):
        try:
        	self.app = MDApp.get_running_app()
        	self.sm = self.app.get_sm()
        	
        	print(f"✅ {self.__class__.__name__} - ScreenManager geladen")
        	
        except Exception as e:
        	print(f"❌  {self.__class__.__name__}  Fehler in screens/login/on_start {e}")
        	
    def start_install(self):
        #print("start install geklickt")
        
        cmd_text = self.ids.package_input.text.strip()
        if not cmd_text:
            return
            
        #start threading
        threading.Thread(target=self.run_command, args=(cmd_text,), daemon=True).start()
        
    def run_command(self, command):
        #testausgabe
        #send_to_session(24522, "ls -la")
        logging.debug(is_pydroid())
        if True:
            pass
            pass
            try:
                p = subprocess.Popen(
                    shlex.split(command), 
                    stdout=subprocess.PIPE, 
                    stderr=subprocess.STDOUT, 
                    text=True, 
                    bufsize=1
                )
                for line in iter(p.stdout.readline, ''):
                    if line:
                        Clock.schedule_once(lambda dt, l=line: self.append_text(l), 0)
            except Exception as e:
                Clock.schedule_once(lambda dt: self.append_text(str(e)), 0)
                
        return True
            
    
    def send_to_session(session_pid, command):
        """Sendet einen Befehl an eine bestehende Session"""
        try:
            # TTY des Prozesses finden
            tty_path = f"/proc/{session_pid}/fd/0"
            
            if os.path.exists(tty_path):
                with open(tty_path, 'w') as tty:
                    tty.write(command + '\n')
                    tty.flush()
                return True
            else:
                print(f"Kein TTY für PID {session_pid}")
                return False
        except Exception as e:
            print(f"Fehler: {e}")
            return False
            
    def append_text(self, text):
        self.ids.log.text += text
        