
from kivymd.uix.screen import MDScreen
from kivy.clock import Clock
from kivymd.app import MDApp
from kivy.uix.screenmanager import SlideTransition ,  ScreenManager, SwapTransition, FadeTransition

class SettingScreen(MDScreen):
    
    # Wir registrieren das Event
    #__events__ = ('on_app_close',)
    
    #def on_app_close(self, *args):
        # Diese Methode muss existieren, kann aber leer sein.
        # Sie wird aufgerufen, wenn dispatch('on_app_close') ausgeführt wird.
      # pass
    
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
        
    def go_back(self, text ):
    	
    	screen = "login"
    	if False:
    		self.sm.transition = SlideTransition(direction="right", duration=0.5)
    		print(f"go back : {screen} right ")
    	
    	#self.sm.current = screen
    	#self.app.root.ids.screen_manager.current = screen
    	self.sm.current=screen
	    
    def on_item_click(self, instanz):
        #click item
        text = instanz.text
        screen = None
        if text == "Editor":
        	screen = "editor"
        	pass
        elif text == "Appearance":
        	screen = "appearance"
        	pass
        elif text == "System":
        	screen = "system"
        	pass
        elif text == "Code_analysis":
        	screen = "code_analysis"
        	pass
        elif text == "About_Legal":
        	screen = "about_legal"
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
    