import sys
import logging
import traceback
import time
import kivy
from kivy.clock import Clock
from kivymd.uix.screen import MDScreen
from kivymd.uix.label import MDLabel
from kivymd.uix.scrollview import MDScrollView
from kivy.uix.textinput import TextInput
from kivymd.uix.textfield import MDTextField

IS_ANDROID = 'android' in sys.platform or 'linux' in sys.platform

if IS_ANDROID:
    try:
        from jnius import autoclass
        from android.runnable import run_on_ui_thread
        JNIUS_AVAILABLE = True
    except ImportError:
        #Fallback wenn jinus nicht installiert
        def run_on_ui_thread(func):
            return func
        JNIUS_AVAILABLE = False
        
    except Exception:
        error_info = traceback.format_exc()
        # WICHTIG: Schreibe den Fehler ins Logcat, damit wir ihn lesen können!
        logging.debug(f"❌ load jnius-ERROR:\n{error_info}")
        JNIUS_AVAILABLE = False
        
else:
    JNIUS_AVAILABLE = False
            

logger = logging.getLogger("termux_screen")

# Python-Logger konfigurieren: Alles nach stdout (für logcat)
logging.basicConfig(
        stream=sys.stdout, 
        level=logging.DEBUG,
        format='%(levelname)s: %(message)s'
    )
    

class TermuxScreen(MDScreen):
    #clasd TermuxScreen
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.session = None
        self.emulator = None
        self.client = None
        self.output_field = None
        self.output_text = ""
        
        # ========== NEU: Zeilen-Begregung
        self.max_zeilen = 100  
        self.log_zeilen = []   
        # ==========================

    def on_enter(self):
        Clock.schedule_once(self.build_ui, 0.5)

    def build_ui(self, dt):
        """Baut das UI für das Termux Terminal"""
        if hasattr(self, 'ids') and 'terminal_container' in self.ids:
            self.ids.terminal_container.clear_widgets()
            
            scroll = MDScrollView(
                size_hint=(1, 1),
                do_scroll_x=False,
                do_scroll_y=True,
                bar_width=10,
                bar_color=(0, 1, 0, 0.8),
                bar_inactive_color=(0, 0.5, 0, 0.5)
            )
            
            # MDLabel für kopierbaren Text
            self.output_field = MDLabel(
                text="=== Termux Terminal ===\n\n",
                size_hint_y=None,
                size_hint_x=1,
                font_size="12sp",
                theme_text_color="Custom",
                text_color=(0, 1, 0, 1),
                halign="left",
                valign="top"
            )
            
            # Höhe anpassen (für MDLabel)
            self.output_field.bind(text=self._update_label_height)
            self.output_field.bind(size=self._update_label_height)
            
            scroll.add_widget(self.output_field)
            
            self.ids.terminal_container.add_widget(scroll)
            
            self.log_zeilen = ["=== Termux Terminal ===", ""]
            self.output_text = "=== Termux Terminal ===\n\n"
            
            # Plattform-Info anzeigen
            if not IS_ANDROID:
                self.add_output("[INFO] Nicht auf Android - Terminal nur simuliert")
            elif not JNIUS_AVAILABLE:
                self.add_output("[INFO] jnius nicht verfügbar - Terminal nur simuliert")
            else:
                self.add_output("[INFO] Android erkannt - Terminal bereit")

    def _update_label_height(self, instance, value):
        Clock.schedule_once(lambda dt: self._set_label_height(instance), 0)

    def _set_label_height(self, instance):
        instance.text_size = (instance.width, None)
        instance.height = instance.texture_size[1]

    #@run_on_ui_thread
    def connect_terminal(self):
        
        try:
            
            TerminalSession = autoclass('com.termux.terminal.TerminalSession')
            SessionService = autoclass('com.rk.terminal.service.SessionService')
            TerminalScreen = autoclass("com.rk.terminal.ui.screens.terminal.TerminalScreenKt")
            
            terminal = TerminalScreen
            
            i =0
            for method in dir(TerminalScreen):
                # Alle get* Methoden anzeigen
                # "get"
                if method.startswith(''):
                    self.add_output(method)
                    logging.debug(f"Anzahl {i} : {method}")
                    i+=1
                '''
                if not method.startswith('_'):
                    #self.add_output(method)
                    logging.debug(f"Anzahl {i} : {method}")
                    i+=1
                '''
                
            
            return 
            
            if service:
                # Hole die Session
                session = service.getCurrentSession()
                
                if session:
                    # Methoden aufrufen
                    self.add_output(f"PID: {session.getPid()}")
                    self.add_output(f"Title: {session.getTitle()}")
                    self.add_output(f"Session Name: {session.getSessionName()}")
                    self.add_output(f"Running: {session.isRunning()}")
                    self.add_output(f"CWD: {session.getCwd()}")
                    self.add_output(f"JSON: {session.getSessionInfoJson()}")
        
        except Exception as e:
            self.add_output(f"Fehler beim Verbinden oder Auslesen: {e}")
        return
        
        """Verbindet mit einer bestehenden Termux-Session"""
        try:
            # TerminalSession Klasse laden
            TerminalSession = autoclass('com.termux.terminal.TerminalSession')
            TerminalEmulator = autoclass('com.termux.terminal.TerminalEmulator')
            
            # Hole alle laufenden Sessions
            sessions = TerminalSession.getPid()
            
            if sessions and sessions.size() > 0:
                # Erste Session nehmen
                self.session = sessions.get(0)
                self.add_output(f"✅ Verbunden mit Session: {self.session.getTitle()}")
                
                # Ausgabe lesen
                self.read_output()
            else:
                self.add_output("❌ Keine aktive Terminal-Session gefunden")
                self.create_new_session()
                
        except Exception as e:
            self.add_output(f"❌ Fehler: {e}")


    @run_on_ui_thread
    def start_terminal(self):
        """Startet die Termux Terminal Session"""
        self.add_output(f" Start Terminal")
        
        if not IS_ANDROID or not JNIUS_AVAILABLE:
            self.add_output("[INFO] Not Android")
            return
            
        self.add_output(f" Start Try")
        
        try:
            TerminalSession = autoclass('com.termux.terminal.TerminalSession')
            TerminalEmulator = autoclass('com.termux.terminal.TerminalEmulator')
            MkSession = autoclass('com.rk.terminal.ui.screens.terminal.MkSession')
            MainActivity = autoclass('com.rk.terminal.ui.activities.terminal.MainActivity')
            TerminalSessionClient = autoclass("com.termux.terminal.TerminalSessionClient")
            SessionService = autoclass("com.rk.terminal.service.SessionService")
            SessionBinder = autoclass("com.rk.terminal.service.SessionService$SessionBinder")
            SessionCompanion = autoclass("com.rk.terminal.service.SessionService$Companion")
            
            Intent = autoclass('android.content.Intent')
            
            PythonActivity = autoclass('org.kivy.android.PythonActivity')
            
            JNI = autoclass("com.termux.terminal.JNI")
            
            # 2. Context holen 
            #context = PythonActivity.mActivity
            
            # 3. Service starten (das ruft onCreate() auf!) 
            #intent = Intent(context, SessionService)
            #context.startService(intent)
            
            # 4. Kurz warten bis Service initialisiert ist
            #time.sleep(0.2)
            
         
            
            self.show_list(SessionCompanion)
            
            mainActivityActivity=MainActivity
            service = SessionService.Companion.getInstance() 
            self.add_output(f"service {service}")
            
            self.show_list(service)
            
            if service:
                # 2. Binder holen
                binder = service.binder
                self.add_output(f"binder {binder}")
                
                self.show_list(binder)
                
                if binder:
                    # 3. Session holen (z.B. "main")
                    self.session = binder.getSession("main")
                    if self.session is not None:
                        self.add_output(f"session {self.session}")
                        pid=self.session.getPid()
                        title=self.session.getTitle()
                        self.add_output(f"pid: {pid} - title: {title}")
                        
                    # Erste Session-ID aus sessionList
                    for session_id in service.sessionList :
                        self.add_output(f"Session ID: {session_id}")
            
            
                    #if session_ids: 
                    #    first_id = session_ids[0]
                    #    self.add_output(f"Erste Session: {first_id}")
                    
            
            command="apk add python3"
            data = command.encode() + b'\n'

            if self.session:
                try:
                    rueck=self.session.write(data, 0, len(data))
                    # Das ist ein byte-Array, also: command.encode() + b'\n'
                    if rueck:
                        self.add_output(f"$ {command}")
                    else:
                        self.add_output(f"Error :$ {command}")
                        
                except Exception as e:
                    self.add_output(f"[Fehler: {e}]")
            else:
                self.add_output("[Terminal nicht gestartet - Klicke zuerst auf Starten]")
                
            cwd =self.session.getCwd()
            self.add_output(f"cwd ID: {cwd}")
            
            
            return
                    
            #SessionBinder.terminateAllSessions()
            
            #service = SessionBinder.getSession("main")
            
            self.show_list(service)

            # Prüfe jede Stufe einzeln
            if mainActivityActivity:
                self.add_output(f"mainActivityActivity: {mainActivityActivity}")
                #self.add_output(f"binder: {binder}")
                return 
                
                self.add_output(f"sessionBinder: {str(mainActivityActivity.sessionBinder)}")
                
                if mainActivityActivity.sessionBinder is not None:
                    
                    
                    service = mainActivityActivity.sessionBinder.getService()
                    if service:
                        self.add_output(f"service: {service}")
                        
                        if service.currentSession:
                            self.add_output(f"currentSession: {service.currentSession}")
                            
                            if service.currentSession.value:
                                self.add_output(f"value: {service.currentSession.value}")
                                
                                self.title = service.currentSession.value.first
                            else:
                                self.add_output("currentSession.value ist None")
                        else:
                            self.add_output("service.currentSession ist None")
                    else:
                        self.add_output("service ist None")
                else:
                    self.add_output("sessionBinder ist None")
            else:
                self.add_output("mainActivityActivity ist None")
            
            #self.title=mainActivityActivity.sessionBinder.getService().currentSession.value.first
            
            #logging.error(f"title: {self.title}")
            #self.add_output(f"title : {self.title}")
            
            
            # Dein PROOT-Pfad
            proot_root = "/data/user/0/com.meinname.loginapp9.debug/local/alpine"
            
            # Die Shell im PROOT-Rootfs
            shell_path = f"{proot_root}/bin/sh"  # oder /bin/bash
            
            self.add_output(f"✅ Start Session")
            
            
            #session_client = TerminalSessionClient
            activity = None
            session_client = None
            
            session_id = "main"
            working_mode=0
            
            # Direkter Aufruf (funktioniert nicht ohne Client) INSTANCE
            MkSession.INSTANCE.createSession(
    activity,    # 1. activity
    session_client,  # 2. sessionClient
    session_id,      # 3. session_id
    working_mode     # 4. workingMode
)
            
            self.add_output(f"✅ End Session")
            
            return True
        except Exception as e:
            self.add_output(f"❌ Fehler: {e}")
            traceback.print_exc()
            
            
        self.add_output(f"✅ Session beendet")
        return
            
        try:
            # 1. Session erstellen
            self.session = TerminalSession(
                shell_path,  # shellPath
                "/",         # cwd
                [],                # args
                [],                # env
                2000,              # transcriptRows
                None               # client
            )
            
            # Session initialisieren (wichtig!)
            #self.session.updateSize(80, 24, 10, 10)  # columns, rows, cellWidth, cellHeight
            
            command="apk add python3"
            data = command.encode() + b'\n'

            if self.session:
                try:
                    self.session.write(data, 0, len(data))
                    # Das ist ein byte-Array, also: command.encode() + b'\n'
                    
                    self.add_output(f"$ {command}")
                except Exception as e:
                    self.add_output(f"[Fehler: {e}]")
            else:
                self.add_output("[Terminal nicht gestartet - Klicke zuerst auf Starten]")
            
            # self.show_session_methods()
            
            
            # 2. WICHTIG: Session initialisieren (Größe setzen)!
            #self.session.updateSize(80, 24, 10, 10)
            
            # 3. Jetzt haben wir richtige Werte
            pid = self.session.getPid()
            title = self.session.getTitle()
            
            session_name = self.session.mSessionName

            is_running = self.session.isRunning()
            cwd = self.session.getCwd()
            
            
            self.add_output(f"Session: PID={pid}  title : {title}")
            self.add_output(f"Session Name: {session_name}")
            self.add_output(f"Running: {is_running}, CWD: {cwd}")
            
            
            self.add_output(f"✅ Session gestartet")
            return True
            
        
        except Exception as e:
            self.add_output(f"❌ Fehler: {e}")
            traceback.print_exc()
            return 
        
        

    def show_list(self, classes):
        """Zeigt alle verfügbaren get* Methoden der Session an"""
        if not classes:
            self.add_output("❌ Keine Class vorhanden")
            return
        #get
        methods = [m for m in dir(classes) if m.startswith("get") and not m.startswith('__')]
        
        self.add_output(f"📋 Gefundene  Methoden ({len(methods)}):")
        for method in methods:
            self.add_output(f"   - {method}()")
            
    def create_new_session(self):
        self.add_output(f" create Session")
        try:
            # Klassen laden
            MkSession = autoclass('com.rk.terminal.ui.screens.terminal.MkSession')
            MainActivity = autoclass('com.rk.terminal.ui.activities.terminal.MainActivity')
            PythonActivity = autoclass('org.kivy.android.PythonActivity')
            
            # Activity Instanz holen
            activity = PythonActivity.mActivity
            
            # SessionClient (None wenn nicht verfügbar)
            sessionClient = None
            session_id = "main"
            working_mode = 0
            
            # Neue Session erstellen
            terminal_session = MkSession.INSTANCE.createSession(
                activity,      # MainActivity
                sessionClient, # TerminalSessionClient (oder None)
                session_id,    # String
                working_mode   # Int (0, 1, 2...)
            )
            
            if terminal_session:
                self.add_output(f"✅ Session erstellt: {session_id}")
                self.add_output(f"   PID: {terminal_session.getPid()}")
                self.add_output(f"   Title: {terminal_session.getTitle()}")
                self.session = terminal_session
            else:
                self.add_output("❌ Session konnte nicht erstellt werden")
                
        except Exception as e:
            self.add_output(f"❌ Fehler: {e}")
            traceback.print_exc()
            
            

    def show_session_methods(self):
        """Zeigt alle verfügbaren get* Methoden der Session an"""
        if not self.session:
            self.add_output("❌ Keine Session verbunden")
            return
        
        methods = [m for m in dir(self.session) if m.startswith('get') and not m.startswith('__')]
        
        self.add_output(f"📋 Gefundene get* Methoden ({len(methods)}):")
        for method in methods:
            self.add_output(f"   - {method}()")
        
        # Zusätzlich: Aufruf einiger wichtiger Methoden
        self.add_output("\n📊 Werte einiger Methoden:")
        
        important = ['getPid', 'getTitle', 'getSessionName', 'isRunning', 'getCwd']
        for method in important:
            if hasattr(self.session, method):
                try:
                    value = getattr(self.session, method)()
                    self.add_output(f"   {method} = {value}")
                except:
                    self.add_output(f"   {method} = [Fehler]")    
        
    
    def start_terminal1(self):
        """Startet die Termux Terminal Session"""
        if not IS_ANDROID or not JNIUS_AVAILABLE:
            self.add_output("[INFO] Terminal Simulation - Befehl würde hier ausgeführt werden")
            return
        
        try:
            TerminalSession = autoclass('com.termux.terminal.TerminalSession')
            
            self.session = TerminalSession(
                "/system/bin/sh",
                "/",
                [],
                [],
                2000,
                None
            )
            
            TerminalEmulator = autoclass('com.termux.terminal.TerminalEmulator')
            self.emulator = TerminalEmulator(
                self.session,
                "/system/bin/sh",
                80,
                40
            )
            
            self.add_output("[Terminal gestartet]")
            
        except Exception as e:
            self.add_output(f"[Fehler beim Start: {e}]")

    def execute_command(self, command):
        """Führt einen Befehl aus"""
        logging.debug(f"🔍 execute_command -{command}")
        
        if hasattr(self.ids, 'command_input'):
            #Eingabe leeren
            self.ids.command_input.text = "" 
        
        """Führt einen Befehl aus"""
        if not IS_ANDROID or not JNIUS_AVAILABLE:
            # Simulation für Pydroid3 oder andere Plattformen
            self.add_output(f"$ {command}")
            self.add_output(f"[Simuliert: {command}]")
            return
        
        if self.session:
            try:
                self.session.write(command.encode() + b'\n')
                self.add_output(f"$ {command}")
            except Exception as e:
                self.add_output(f"[Fehler: {e}]")
        else:
            self.add_output("[Terminal nicht gestartet - Klicke zuerst auf Starten]")

    def on_output(self, text):
        """Callback für Terminal-Ausgabe"""
        Clock.schedule_once(lambda dt, t=text: self.add_output(t), 0)

    def add_output(self, text):
        # Mehrere Prüfungen
        if text is None:
            logging.debug("add_output: text ist None")
            return
        
        if not isinstance(text, str):
            logging.debug(f"add_output: text ist kein String, sondern {type(text)}")
            return
        
        if text == "":
            logging.debug("add_output: text ist leer")
            return
    
        # Jetzt sicher mit String arbeiten
        neue_zeilen = text.split('\n')
            
        for zeile in neue_zeilen:
            if zeile.strip() != "":
                self.log_zeilen.append(zeile)
        
        if len(self.log_zeilen) > self.max_zeilen:
            ueberschuss = len(self.log_zeilen) - self.max_zeilen
            self.log_zeilen = self.log_zeilen[-self.max_zeilen:]
            # Hinweis einfügen dass Zeilen gelöscht wurden
            self.log_zeilen.insert(0, f"... [{ueberschuss} Zeilen gelöscht] ...")
        
        # Text aus den Zeilen bauen
        self.output_text = '\n'.join(self.log_zeilen)
        
        if self.output_field:
            self.output_field.text = self.output_text
            Clock.schedule_once(lambda dt: self.scroll_to_bottom(), 0.1)


    def scroll_to_bottom(self):
        """Scrollt zum Ende"""
        if hasattr(self, "output_field") and self.output_field:
            if self.output_field.parent:
                self.output_field.parent.scroll_y = 0
            
            
    @run_on_ui_thread
    def open_terminal(self):
        #start ReTerminal
        
        if not IS_ANDROID or not JNIUS_AVAILABLE:
            self.add_output("Terminal-Start nur auf Android verfügbar")
            return
        
        try:
            Intent = autoclass('android.content.Intent')
            PythonActivity = autoclass('org.kivy.android.PythonActivity')
            TerminalActivity = autoclass('com.rk.terminal.ui.activities.terminal.MainActivity')
            
            intent = Intent(PythonActivity.mActivity, TerminalActivity)
            PythonActivity.mActivity.startActivity(intent)
            #self.add_output(f"✅ ReTerminal gestartet! {intent}")
            
            # Alles ausgeben
            self.add_output(f"Intent Object: {intent}")
            self.add_output(f"Component: {intent.getComponent()}")
            self.add_output(f"Action: {intent.getAction()}")
            self.add_output(f"Data: {intent.getData()}")
            self.add_output(f"Type: {intent.getType()}")
            self.add_output(f"Flags: {intent.getFlags()}")
            self.add_output(f"Package: {intent.getPackage()}")
        except Exception as e:
            self.add_output(f"❌ Fehler: {e}")

    def stop_terminal(self):
        """Beendet die Terminal Session"""
        if self.session:
            try:
                self.session.finish()
                self.add_output("[Terminal beendet]")
            except Exception as e:
                self.add_output(f"[Fehler beim Beenden: {e}]")
            finally:
                self.session = None
                self.emulator = None
        else:
            self.add_output("[Terminal nicht aktiv]")
            
            
    def read_output(self):
        """Liest die Terminal-Ausgabe"""
        if self.session:
            try:
                # Text aus der Session lesen
                text = self.session.getTranscriptText()
                logging.debug(f"Ausgabe: {text}")
                return text
            except Exception as e:
                logging.debug(f"Lesefehler: {e}")
    
    def send_command(self, command):
        """Sendet einen Befehl an die Session"""
        if self.session:
            try:
                self.session.write(command.encode() + b'\n')
                logging.debug(f"✅ Befehl gesendet: {command}")
            except Exception as e:
                logging.debug(f"❌ Fehler: {e}")   


    def clear(self):
        
        self.log_zeilen = ["=== Termux Terminal ===", ""]
        self.output_text = '\n'.join(self.log_zeilen)
        if self.output_field:
            self.output_field.text = self.output_text
    
    
    def on_leave(self):
        """Beim Verlassen des Screens"""
        self.stop_terminal()