
from kivymd.uix.boxlayout import MDBoxLayout

# Pfad zur zugehörigen .kv Datei ermitteln
#kv_path = os.path.join(os.path.#dirname(__file__), "toptool.kv")
#Builder.load_file(kv_path)

class Status(MDBoxLayout):
    
    # Wir registrieren das Event
    #__events__ = ('on_app_close',)
    
    #def on_app_close(self, *args):
        # Diese Methode muss existieren, kann aber leer sein.
        # Sie wird aufgerufen, wenn dispatch('on_app_close') ausgeführt wird.
      # pass
    
    def __init__(self, **kw):
        super().__init__(**kw)
        pass
        
        
    def print_hallo(self):
        print("Toptool-Logik hier!")
        
    
    

  
        
    