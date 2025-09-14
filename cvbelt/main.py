import tkinter as tk
from gui import LegoApp

if __name__ == "__main__":
    root = tk.Tk()
    app = LegoApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_close)
    root.mainloop()
