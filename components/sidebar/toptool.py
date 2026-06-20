import os
from kivy.lang import Builder
from kivy.clock import Clock

from kivy.properties import StringProperty
from kivymd.uix.menu import MDDropdownMenu
from kivymd.app import MDApp

from kivymd.uix.appbar import (
    MDTopAppBar, 
    MDTopAppBarLeadingButtonContainer,
    MDTopAppBarTrailingButtonContainer,
    MDTopAppBarTitle
)


from kivymd.uix.button import MDIconButton


# Pfad zur zugehörigen .kv Datei ermitteln
#kv_path = os.path.join(os.path.#dirname(__file__), "toptool.kv")
#Builder.load_file(kv_path)

class TopTool(MDTopAppBar):
    
    title_text = StringProperty("Mein Projekt")
    # Wir registrieren das Event
    #__events__ = ('on_app_close',  )
    
    #def on_app_close(self, *args):
        # Diese Methode muss existieren, kann aber leer sein.
        # Sie wird aufgerufen, wenn dispatch('on_app_close') ausgeführt wird.
        #pass
        
    #def on_action_button(self, *args):
    
    def __init__(self, **kw):
        super().__init__(**kw)
        
        Clock.schedule_once(self.setup_menu)
     
    def setup_menu(self, dt):
        # Jetzt sind self.ids verfügbar!
        self.app = MDApp.get_running_app()
        self.manager = self.app.root
        #print(dir(self.ids))
        button_node = self.ids.dot_button
        
        # Liste mit Text und Icon-Namen
        items = [
            ("Setting" , "cog"),
            ("About", "information-outline"),
            ("Info", "help-circle-outline"),
            ("Contact", "account-circle"),
            ("Login", "login"),
            ("Exit", "exit-to-app"),
        ]
        
        menu_items = [
            {
                "text": text, 
                #"text_color":  [1,1,1,1],
                 "theme_bg_color" : "Custom" ,
                 "trailing_color_text": self.theme_cls.primaryColor ,
                 "leading_icon": icon,  # In KivyMD 2.0 heißt es meist leading_icon
                 #"leading_icon_color" : [1,1,1,1],
                 "trailng_icon_color": [1,1,1,1],
                 "on_release": lambda x=text: self.menu_callback(x),
               
            } for text, icon in items
        ]
        # Das Menü-Objekt einmalig vorbereiten
        self.menu = MDDropdownMenu(
        caller=button_node,
        items=menu_items,
        width="200dp", # Direkte Angabe statt Multiplikator
        )
        
    def on_menu_action(self):
        print("Menü gedrückt!")
        # Hier könnte man auf den NavigationDrawer zugreifen:
        # app = MDApp.get_running_app()
        # app.root.nav_drawer.set_state("toggle")
        
    def open_menu(self, button):
        self.menu.caller = button
        self.menu.open()
        self.menu.x += 80
        self.menu.y += 100
        
    def menu_callback(self, text):
        #DropDownMenu
       
        if text == "Exit":
            #self.dispatch('on_app_close')
            self.app.close()
            self.menu.dismiss()
        else:
        	print("do nothing")
        
    

  
        
    