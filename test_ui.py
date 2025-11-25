import tkinter as tk
from ui import CalendarUI
from events import EventManager
import time
import threading

def test_ui():
    print("Starting UI smoke test...")
    root = tk.Tk()
    event_manager = EventManager()
    
    try:
        app = CalendarUI(root, event_manager)
        print("CalendarUI instantiated successfully.")
        
        # Simulate running for 2 seconds
        def close_app():
            time.sleep(2)
            print("Closing app...")
            root.destroy()
            
        threading.Thread(target=close_app).start()
        root.mainloop()
        print("UI smoke test passed.")
    except Exception as e:
        print(f"UI smoke test failed: {e}")
        exit(1)

if __name__ == "__main__":
    test_ui()
