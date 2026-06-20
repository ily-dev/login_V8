import os
from kivymd.uix.screen import MDScreen
from kivymd.app import MDApp
from kivy.properties import StringProperty

class LoginScreen(MDScreen):
    screen_title = StringProperty("")
    
    def __init__(self, **kw):
        full_path = __file__ 
        filename = os.path.basename(full_path)
        #clean_name = file_name.replace(".py", "").replace("_", " ").title()
        name_only, extension = os.path.splitext(filename)
        
        self.screen_title = name_only
        self.name = name_only
        
        super().__init__(**kw)
        
        self.app = None
        self.sm = None
        
    def on_start(self):
        try:
        	self.app = MDApp.get_running_app()
        	self.sm = self.app.get_sm()
        	
        	print(f"✅ {self.__class__.__name__} - ScreenManager geladen")
        	self.topapp=self.app.get_topapp()
        	
        	self.topapp.title_text=self.screen_title
        	
        	
        except Exception as e:
        	print(f"❌  {self.__class__.__name__}  Fehler in screens/login/on_start {e}")
        	pass

        #normal weiter
        
        
        
        
        