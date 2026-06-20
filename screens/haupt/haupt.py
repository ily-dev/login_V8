import os
from kivymd.uix.screen import MDScreen
from kivymd.app import MDApp

class HauptBereich(MDScreen):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.app = None
        self.sm = None
        
    def on_start(self):
        try:
        	self.app = MDApp.get_running_app()
        	self.sm = self.app.root.ids.screen_manager
        	print(f"✅ {self.__class__.__name__} - ScreenManager geladen")
        	
        except Exception as e:
        	print(f"❌  {self.__class__.__name__}  Fehler in screens/login/on_start {e}")
        	pass
        	
        #normal weiter
        