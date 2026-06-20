import os
from kivy.lang import Builder
from kivymd.uix.screen import MDScreen
from kivymd.app import MDApp

class ShowcaseScreen(MDScreen):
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

    def jump_to_slide(self, index):
        self.ids.carousel_main.index = index

    def on_carousel_move(self, carousel_main):
        if not hasattr(self.ids, 'indicator'): return
        n_slides = len(carousel_main.slides)
        if n_slides <= 1: return

        offset_frac = -carousel_main._offset / carousel_main.width
        current_pos = (carousel_main.index + offset_frac)
        idx_start = max(0, min(int(current_pos), n_slides - 1))
        idx_next = min(idx_start + 1, n_slides - 1)
        
        btn_start = self.ids[f"tab_btn_{idx_start}"]
        btn_next = self.ids[f"tab_btn_{idx_next}"]
        ratio = current_pos - idx_start

        self.ids.indicator.x = btn_start.x + (btn_next.x - btn_start.x) * ratio
        self.ids.indicator.width = btn_start.width + (btn_next.width - btn_start.width) * ratio

        progress = current_pos / (n_slides - 1)
        inverted_scroll = 1 - progress
        self.ids.tab_scroll.scroll_x = max(0, min(1, inverted_scroll))
        self.ids.carousel_sync._offset = carousel_main._offset
        self.ids.carousel_sync.index = carousel_main.index
        