import os
import subprocess
import sys
import tkinter as tk
import tkinter.messagebox
from msg import Mailbox, find, post

NAME = "lab6"
HERE = os.path.dirname(os.path.abspath(__file__))
TIMEOUT = 8000


class RunDialog(tk.Toplevel):
    def __init__(self, parent, on_ok):
        super().__init__(parent)
        self.title("Параметри")
        self.resizable(False, False)
        self.on_ok = on_ok
        self.vars = []
        for row, (label, value) in enumerate([("n (розмір матриці)", "4"), ("Min", "-9"), ("Max", "9")]):
            tk.Label(self, text=label).grid(row=row, column=0, sticky="w", padx=10, pady=4)
            var = tk.StringVar(value=value)
            entry = tk.Entry(self, textvariable=var, width=10)
            entry.grid(row=row, column=1, padx=10, pady=4)
            entry.bind("<FocusIn>", lambda e: e.widget.select_range(0, "end"))
            self.vars.append(var)
            if row == 0:
                entry.focus_set()
        buttons = tk.Frame(self)
        buttons.grid(row=3, column=0, columnspan=2, pady=8)
        tk.Button(buttons, text="Виконати", width=10, command=self.on_execute).pack(side="left", padx=6)
        tk.Button(buttons, text="Скасувати", width=10, command=self.destroy).pack(side="left", padx=6)
        self.bind("<Return>", lambda e: self.on_execute())
        self.bind("<Escape>", lambda e: self.destroy())
        self.transient(parent)
        self.grab_set()

    def on_execute(self):
        try:
            n, lo, hi = [int(v.get()) for v in self.vars]
            if not 1 <= n <= 20 or lo > hi:
                raise ValueError
        except ValueError:
            tk.messagebox.showerror("Помилка", "n - ціле від 1 до 20, Min і Max - цілі, Min <= Max", parent=self)
            return
        self.destroy()
        self.on_ok(n, lo, hi)


class MainWindow:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Lab6")
        self.root.geometry("420x480+20+40")
        self.box = Mailbox(NAME)
        if not self.box.open():
            tk.messagebox.showinfo("Lab6", "Lab6 уже запущено")
            self.root.destroy()
            raise SystemExit
        self.children = {}
        self.busy = False
        self.waiting = None
        self.watchdog = None
        self.on_create()

    def on_create(self):
        menubar = tk.Menu(self.root)
        file_menu = tk.Menu(menubar, tearoff=False)
        file_menu.add_command(label="Вихід", command=self.on_close)
        task_menu = tk.Menu(menubar, tearoff=False)
        task_menu.add_command(label="Матриця й детермінант...", command=self.on_task)
        menubar.add_cascade(label="Файл", menu=file_menu)
        menubar.add_cascade(label="Завдання", menu=task_menu)
        self.root.config(menu=menubar)
        tk.Label(self.root, text="Журнал обміну повідомленнями", anchor="w").pack(fill="x", padx=6, pady=4)
        frame = tk.Frame(self.root)
        frame.pack(fill="both", expand=True)
        self.log_text = tk.Text(frame, wrap="word", state="disabled", font=("Courier New", 9))
        scroll = tk.Scrollbar(frame, command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.log_text.pack(side="left", fill="both", expand=True)
        self.box.attach(self.root, self.on_message)
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def log(self, text):
        self.log_text.config(state="normal")
        self.log_text.insert("end", text + "\n")
        self.log_text.see("end")
        self.log_text.config(state="disabled")

    def on_task(self):
        if self.busy:
            self.log("! Завдання ще виконується")
            return
        RunDialog(self.root, self.start_task)

    def start_task(self, n, lo, hi):
        self.busy = True
        self.params = [n, lo, hi]
        self.log(f"=== Завдання: n={n}, Min={lo}, Max={hi}")
        self.ensure("object2", self.send_params)

    def ensure(self, name, then):
        if find(name):
            self.log(f"{name} уже працює")
            self.arm()
            then()
            return
        if getattr(sys, "frozen", False):
            folder = os.path.dirname(sys.executable)
            command = [os.path.join(folder, name.capitalize() + ".exe")]
        else:
            command = [sys.executable, os.path.join(HERE, name + ".py")]
        self.log(f"Запуск {name}")
        try:
            self.children[name] = subprocess.Popen(command, creationflags=subprocess.CREATE_NO_WINDOW)
        except OSError as error:
            self.log(f"Помилка запуску: {error}")
            self.finish()
            return
        self.waiting = (name, then)
        self.arm()

    def arm(self):
        if self.watchdog:
            self.root.after_cancel(self.watchdog)
        self.watchdog = self.root.after(TIMEOUT, self.on_timeout)

    def disarm(self):
        if self.watchdog:
            self.root.after_cancel(self.watchdog)
            self.watchdog = None

    def on_timeout(self):
        self.log("! Відповіді немає, завдання перервано")
        self.finish()

    def finish(self):
        self.disarm()
        self.waiting = None
        self.busy = False

    def send_params(self):
        self.log(f"-> object2: params {self.params}")
        post("object2", "params", self.params, sender=NAME)
        self.arm()

    def send_calc(self):
        self.log("-> object3: calc")
        post("object3", "calc", sender=NAME)
        self.arm()

    def on_message(self, sender, msg, data):
        self.log(f"<- {sender}: {msg}" + (f" {data}" if data is not None else ""))
        if msg == "ready":
            if self.waiting and self.waiting[0] == sender:
                then = self.waiting[1]
                self.waiting = None
                then()
        elif msg == "matrix_ready" and self.busy:
            self.ensure("object3", self.send_calc)
        elif msg == "done" and self.busy:
            self.log(f"Результат: детермінант = {data}")
            self.place_windows()
            self.finish()
        elif msg == "error":
            self.finish()

    def place_windows(self):
        width = self.root.winfo_screenwidth()
        height = self.root.winfo_screenheight()
        left = width // 3
        right = width - left - 36
        half = (height - 150) // 2
        self.root.geometry(f"{left - 28}x{2 * half}+8+32")
        post("object2", "place", [left + 8, 32, right, half], sender=NAME)
        post("object3", "place", [left + 8, half + 78, right, half], sender=NAME)
        self.root.lift()

    def on_close(self):
        self.disarm()
        for name in ("object2", "object3"):
            if not post(name, "quit", sender=NAME):
                child = self.children.get(name)
                if child and child.poll() is None:
                    child.terminate()
        self.box.close()
        self.root.destroy()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    MainWindow().run()
