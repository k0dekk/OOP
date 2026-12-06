from pathlib import Path
import tkinter as tk

ICON_DIR = Path(__file__).resolve().parent / "icons"


class ToolTip:
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tip = None
        self.job = None
        widget.bind("<Enter>", self.on_enter, add="+")
        widget.bind("<Leave>", self.on_leave, add="+")
        widget.bind("<ButtonPress>", self.on_leave, add="+")

    def on_enter(self, event):
        self.job = self.widget.after(450, self.show)

    def on_leave(self, event=None):
        if self.job is not None:
            self.widget.after_cancel(self.job)
            self.job = None
        if self.tip:
            self.tip.destroy()
            self.tip = None

    def show(self):
        self.job = None
        x = self.widget.winfo_rootx() + 4
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 4
        self.tip = tk.Toplevel(self.widget)
        self.tip.wm_overrideredirect(True)
        self.tip.wm_geometry(f"+{x}+{y}")
        tk.Label(self.tip, text=self.text, background="#ffffe1",
                 relief="solid", borderwidth=1, padx=4, pady=1).pack()


class ToolBar(tk.Frame):
    def __init__(self, parent, tools):
        super().__init__(parent, relief="raised", borderwidth=1)
        self.buttons = []
        self.icons = []

        for icon_name, text, command in tools:
            icon = tk.PhotoImage(master=self, file=str(ICON_DIR / f"{icon_name}.png"))
            self.icons.append(icon)
            button = tk.Button(self, image=icon, command=command, borderwidth=2)
            button.pack(side="left", padx=1, pady=1)
            self.buttons.append(button)
            ToolTip(button, text)

    def press_button(self, index):
        for i, button in enumerate(self.buttons):
            button.config(relief="sunken" if i == index else "raised")
