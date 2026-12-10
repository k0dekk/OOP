from fractions import Fraction
import tkinter as tk
import tkinter.messagebox
from msg import Mailbox, post

NAME = "object3"


def determinant(a):
    n = len(a)
    rows = [[Fraction(value) for value in row] for row in a]
    result = 1
    for col in range(n):
        pivot = col
        while pivot < n and rows[pivot][col] == 0:
            pivot += 1
        if pivot == n:
            return 0
        if pivot != col:
            rows[col], rows[pivot] = rows[pivot], rows[col]
            result = -result
        result *= rows[col][col]
        for i in range(col + 1, n):
            factor = rows[i][col] / rows[col][col]
            for j in range(col, n):
                rows[i][j] -= factor * rows[col][j]
    return int(result)


def parse_matrix(text):
    rows = [[int(v) for v in line.split("\t")] for line in text.strip().splitlines()]
    if not rows or any(len(r) != len(rows) for r in rows):
        raise ValueError("не квадратна матриця")
    return rows


class Object3:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Object3")
        self.root.geometry("360x240+660+80")
        self.box = Mailbox(NAME)
        if not self.box.open():
            tk.messagebox.showinfo("Object3", "Object3 уже запущено")
            self.root.destroy()
            raise SystemExit
        self.on_create()

    def on_create(self):
        self.info = tk.Label(self.root, text="Очікую команду від Lab6...", wraplength=330)
        self.info.pack(pady=(14, 4))
        self.result = tk.Label(self.root, text="", font=("Arial", 22, "bold"), wraplength=330)
        self.result.pack(expand=True)
        self.box.attach(self.root, self.on_message)
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        post("lab6", "ready", sender=NAME)

    def on_message(self, sender, msg, data):
        if msg == "calc":
            self.on_calc()
        elif msg == "place":
            x, y, w, h = data
            self.root.geometry(f"{w}x{h}+{x}+{y}")
            self.root.lift()
        elif msg == "quit":
            self.on_close()

    def on_calc(self):
        try:
            matrix = parse_matrix(self.root.clipboard_get())
        except (tk.TclError, ValueError):
            self.info.config(text="У буфері обміну немає матриці")
            self.result.config(text="")
            post("lab6", "error", "У буфері обміну немає матриці", sender=NAME)
            return
        det = determinant(matrix)
        self.info.config(text=f"Детермінант матриці {len(matrix)}x{len(matrix)} (з буфера обміну):")
        self.result.config(text=str(det))
        post("lab6", "done", str(det), sender=NAME)

    def on_close(self):
        self.box.close()
        self.root.destroy()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    Object3().run()
