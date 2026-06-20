

from kivy.properties import ObjectProperty
from kivymd.uix.navigationdrawer import MDNavigationDrawer
from kivy.clock import Clock
from kivymd.app import MDApp
from kivy.uix.screenmanager import SlideTransition # Import für die Animation
from kivy.factory import Factory
from kivy.properties import StringProperty

# Pfad zur zugehörigen .kv Datei ermitteln
#kv_path = os.path.join(os.path.#dirname(__file__), "toptool.kv")
#Builder.load_file(kv_path)

class CustomSidebar(MDNavigationDrawer):
    # Wir erstellen eine Referenz, die wir später im KV-File zuweisen
    screen_manager = ObjectProperty()

    # Wir registrieren das Event
    __events__ = ('on_item_clicked',)
    
    def on_item_clicked(self, *args):
        # Diese Methode muss existieren, kann aber leer sein.
        # Sie wird aufgerufen, wenn dispatch('on_app_close') ausgeführt wird
        pass
    
    def __init__(self, **kw):
        super().__init__(**kw)
        Clock.schedule_once(self.starting)
        pass
        
    def starting(self, dt):
    	self.app = MDApp.get_running_app()
    	self.sm = self.app.get_sm()
    	
    def on_item_click(self, instanz):
    	#check
    	text = instanz.text
    	print(text)
    	screen=None
    	if text == "Settings":
    		screen="setting_screen"
    	elif text == "Terminal_settings":
    		screen = "terminal_setting_screen"
    	elif text == "Samples":
    		screen = "samples_screen"
    	elif text == "Pip":
    		screen = "pip_manager_screen3"
    		
    		
    	#umschaltrn wenn nicht None
    	if screen is not None:
    		self.sm.transition = SlideTransition(direction="left", duration=0.5)
    		self.navigate_to( screen )
    		
    		
    		
    def print_hallo(self):
        print("Sidebar-Logik hier!")
        

    def navigate_to(self, screen_name):
        """Wechselt den Screen und schließt die Sidebar."""
        if self.sm:
            self.sm.current = screen_name
            self.set_state("close")

        
    
    

  
        
    