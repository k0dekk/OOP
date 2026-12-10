import random
import tkinter as tk
import tkinter.messagebox
from msg import Mailbox, post

NAME = "object2"


class Object2:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Object2")
        self.root.geometry("560x480+80+80")
        self.box = Mailbox(NAME)
        if not self.box.open():
            tk.messagebox.showinfo("Object2", "Object2 уже запущено")
            self.root.destroy()
            raise SystemExit
        self.matrix = []
        self.on_create()

    def on_create(self):
        self.info = tk.Label(self.root, text="Очікую параметри від Lab6...", anchor="w")
        self.info.pack(fill="x", padx=6, pady=4)
        frame = tk.Frame(self.root)
        frame.pack(fill="both", expand=True)
        self.text = tk.Text(frame, wrap="none", font=("Courier New", 10), state="disabled")
        vs = tk.Scrollbar(frame, command=self.text.yview)
        hs = tk.Scrollbar(self.root, orient="horizontal", command=self.text.xview)
        self.text.configure(yscrollcommand=vs.set, xscrollcommand=hs.set)
        vs.pack(side="right", fill="y")
        self.text.pack(side="left", fill="both", expand=True)
        hs.pack(fill="x")
        self.box.attach(self.root, self.on_message)
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        post("lab6", "ready", sender=NAME)

    def on_message(self, sender, msg, data):
        if msg == "params":
            self.on_params(*data)
        elif msg == "place":
            x, y, w, h = data
            self.root.geometry(f"{w}x{h}+{x}+{y}")
            self.root.lift()
        elif msg == "quit":
            self.on_close()

    def on_params(self, n, lo, hi):
        self.matrix = [[random.randint(lo, hi) for _ in range(n)] for _ in range(n)]
        self.show(n, lo, hi)
        try:
            self.to_clipboard()
        except tk.TclError:
            post("lab6", "error", "Буфер обміну зайнятий", sender=NAME)
            return
        post("lab6", "matrix_ready", n, sender=NAME)

    def show(self, n, lo, hi):
        self.info.config(text=f"Матриця {n}x{n}, значення від {lo} до {hi}")
        width = max(len(str(v)) for row in self.matrix for v in row) + 2
        lines = ["".join(str(v).rjust(width) for v in row) for row in self.matrix]
        self.text.config(state="normal")
        self.text.delete("1.0", "end")
        self.text.insert("1.0", "\n".join(lines))
        self.text.config(state="disabled")

    def to_clipboard(self):
        text = "\n".join("\t".join(str(v) for v in row) for row in self.matrix)
        self.root.clipboard_clear()
        self.root.clipboard_append(text)

    def on_close(self):
        self.box.close()
        self.root.destroy()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    Object2().run()
