
from kivymd.uix.screen import MDScreen
from kivy.clock import Clock
from kivymd.app import MDApp
from kivy.uix.screenmanager import SlideTransition ,  ScreenManager, SwapTransition, FadeTransition
 # Import für die Animation,

class Terminal_SettingScreen(MDScreen):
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
        	pass
        	
        #normal weiter
        
    def on_item_click(self, text):
        #click item
        screen = None
        return None
        
        print(text)
        if text == "Editor":
        	screen = "editor"
        	pass
        elif text == "Appearance":
        	screen = "appearance"
        	pass
        else:
        	#falschre text
        	return None
        	
        try:
            self.sm.transition = FadeTransition( duration=0.2)
        
            if screen is not None:
        	    self.sm.current = screen
        except KeyError:
            print(f"Fehler: Die  ${screen} wurde in main.kv nicht gefunden!")
        #close Sifebar
        #self.set_state("close")
    	   	
        	
        
    
    

  
        
    