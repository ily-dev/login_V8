from kivymd.uix.boxlayout import MDBoxLayout
from kivy.properties import StringProperty, OptionProperty

class TopSelect(MDBoxLayout):
    title = StringProperty("Titel")
    icon = StringProperty("menu")
    # Bestimmt, wo der Haupt-Button sitzt: 'left' oder 'right'
    side = OptionProperty("left", options=["left", "right"])
    # Wir registrieren das Event
    __events__ = ('on_action' ,)

    def on_action(self, *args):
        # Diese Funktion wird aufgerufen, wenn man auf den Button drückt
        #print(f"Button auf der Seite {self.side} wurde gedrückt!")
        pass
        
    # Diese Methode rufst du intern auf, wenn der Button gedrückt wird
    def press_button(self):
        self.dispatch('on_action')
        
