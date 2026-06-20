
from kivymd.uix.screen import MDScreen
from kivy.clock import Clock
from kivymd.app import MDApp
from kivy.uix.screenmanager import SlideTransition , FadeTransition


class Appearance(MDScreen):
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
        	
        
    def go_back(self, text ):
   	 screen = "setting_screen"
   	 self.sm.transition = FadeTransition( duration=0.2)
   	 self.sm.current = screen
    	
    	
    def print_hallo(self):
        print("Appearance-Logik hier!")
        
    
    

  
        
    