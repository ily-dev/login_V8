
from kivymd.uix.screen import MDScreen
from kivy.clock import Clock
from kivymd.app import MDApp
from kivy.uix.screenmanager import SlideTransition , FadeTransition, SwapTransition

from kivymd.uix.button import MDButton, MDButtonText

from kivymd.uix.dialog import (
    MDDialog,
    MDDialogHeadlineText,
    MDDialogContentContainer,
    MDDialogButtonContainer,
)
from kivymd.uix.list import (
    MDListItem,
    MDListItemHeadlineText,
    MDListItemTrailingCheckbox,
)
from kivymd.uix.boxlayout import MDBoxLayout
from kivy.metrics import dp

#popup - dialog Tab lenght auswaehlen
class TabLengthDialog:
    def __init__(self, callback, selected):
        self.callback = callback
        self.dialog = None
        #self.selected_value = "4 spaces"  # Standardwert vom Foto
        self.selected_value = selected

    def open(self):
        # Container für die Liste
        content_container = MDBoxLayout(
            orientation="vertical",
            adaptive_height=True,
        )

        options = ["1 spaces", "2 spaces", "3 spaces", "4 spaces", "5 spaces", "6 spaces"]

        for opt in options:
            # Erstelle das Listen-Element
            item = MDListItem(
                MDListItemHeadlineText(text=opt),
                # Checkbox auf der rechten Seite
                MDListItemTrailingCheckbox(
                    group="tabs",
                    active=(opt == self.selected_value)
                ),
                on_release=lambda x, val=opt: self.on_select(val),
                radius=[dp(12), dp(12), dp(12), dp(12)]
            )
            content_container.add_widget(item)

        # Dialog-Struktur M3
        self.dialog = MDDialog(
            MDDialogHeadlineText(text="Tab length"),
            MDDialogContentContainer(
                content_container,
                orientation="vertical",
            ),
            # Falls du noch einen Abbrechen-Button willst:
            MDDialogButtonContainer(
                MDButton(
                    MDButtonText(text="Cancel"),
                    style="text",
                    on_release=lambda x: self.dialog.dismiss()
                ),
                spacing="8dp",
            ),
        )
        self.dialog.open()
        
    def set_select(self, value):
    	self.selected_value = value
    	
    def on_select(self, value):
        self.selected_value = value
        # Schließe den Dialog
        self.dialog.dismiss()
        # Gib den Wert an die Haupt-App zurück
        self.callback(value)

class Editor(MDScreen):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.item = None
        self.selected_value = "4 spaces"  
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
    	screen = "setting_screen"
    	
    	self.sm.transition = FadeTransition(duration=.2)
    	self.sm.current = screen
    	
    def on_item_click(self, instance):
    	#Tabs laenge auswaehlen
    	self.item = instance
    	
    	if self.item.text == "Tab length":
    		print(f" {self.item.text} - geklickt" )
    		self.show_my_dialog(self.item.secondary_text)
    
    def get_selection(self, value):
        print(f"Der ausgewählte Wert ist: {value}")
        # Hier kannst du den Wert jetzt in deinem Editor nutzen
        self.item.secondary_text=value
        self.selected_value= value
        
    def show_my_dialog(self, *args):
        # Erstelle den Dialog und übergib die Funktion, die das Ergebnis erhält
        
        TabLengthDialog(self.get_selection, self.selected_value).open()
        
    
    

  
        
    