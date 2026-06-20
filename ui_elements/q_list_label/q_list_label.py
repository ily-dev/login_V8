from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.label  import MDLabel
from kivy.properties import StringProperty, ColorProperty

class QListLabel(MDLabel):
    """
    Logik-Klasse für ein Listen-Sektions-Label.
    Das Design wird automatisch über den Loader aus der q_list_label.kv geladen.
    """
    
    # Diese Properties können im KV-File oder beim Erstellen des 
    # Widgets in Python gesetzt werden.
    text = StringProperty("Sektion")
    text_color = ColorProperty([0, 1, 0, 1])  # Standardmäßig das KivyMD-Grün

    def __init__(self, **kwargs):
        """
        Initialisiert das Widget. Da das Design im KV-File definiert ist,
        muss hier keine manuelle Widget-Erstellung (add_widget) erfolgen.
        """
        super().__init__(**kwargs)
        
        # Falls du später Logik hinzufügen willst, die beim Start 
        # passieren soll, kommt sie hierhin.
