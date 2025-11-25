import tkinter as tk
from ui import CalendarUI
from events import EventManager
from config import *

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Pi Calendar")
        self.configure(bg=BACKGROUND_COLOR)
        
        # Fullscreen configuration
        self.attributes("-fullscreen", True)
        self.bind("<Escape>", lambda e: self.destroy()) # Exit on Esc

        # Initialize Logic
        self.event_manager = EventManager()

        # Initialize UI
        self.ui = CalendarUI(self, self.event_manager)

if __name__ == "__main__":
    app = App()
    app.mainloop()
