import tkinter as tk
from gui import VirtualDeanApp


def main():
    root = tk.Tk()
    app = VirtualDeanApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()