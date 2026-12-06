import tkinter as tk
from tkinter import ttk


class MyTable:
    COLUMNS = ("Назва", "x1", "y1", "x2", "y2")

    def __init__(self, parent):
        self.parent = parent
        self.win = None
        self.tree = None
        self.rows = []
        self.on_select = None
        self.on_delete = None

    def is_open(self):
        return self.win is not None

    def toggle(self):
        if self.is_open():
            self.close()
        else:
            self.open()

    def open(self):
        if self.is_open():
            return
        self.win = tk.Toplevel(self.parent)
        self.win.title("Таблиця об'єктів")
        x = min(self.parent.winfo_rootx() + self.parent.winfo_width() + 4,
                self.parent.winfo_screenwidth() - 350)
        self.win.geometry(f"350x300+{x}+{self.parent.winfo_rooty()}")
        self.win.protocol("WM_DELETE_WINDOW", self.close)
        frame = tk.Frame(self.win)
        frame.pack(fill="both", expand=True)
        self.tree = ttk.Treeview(frame, columns=self.COLUMNS, show="headings", selectmode="browse")
        for name in self.COLUMNS:
            first = name == "Назва"
            self.tree.heading(name, text=name)
            self.tree.column(name, width=140 if first else 42, anchor="w" if first else "e")
        scroll = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.tree.pack(side="left", fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self._on_tree_select)
        buttons = tk.Frame(self.win)
        buttons.pack(fill="x")
        tk.Button(buttons, text="Видалити", command=self._on_delete_click).pack(side="left", padx=4, pady=4)
        tk.Button(buttons, text="Закрити", command=self.close).pack(side="right", padx=4, pady=4)
        self._fill()

    def close(self):
        if not self.is_open():
            return
        self.win.destroy()
        self.win = self.tree = None
        if self.on_select:
            self.on_select(None)

    def add(self, row):
        self.rows.append(tuple(row))
        if self.is_open():
            self.tree.insert("", "end", values=row)
            self.tree.yview_moveto(1.0)

    def remove(self, index):
        del self.rows[index]
        if self.is_open():
            self.tree.delete(self.tree.get_children()[index])

    def set_rows(self, rows):
        self.rows = [tuple(r) for r in rows]
        if self.is_open():
            self._fill()

    def _fill(self):
        self.tree.delete(*self.tree.get_children())
        for row in self.rows:
            self.tree.insert("", "end", values=row)

    def _index(self):
        sel = self.tree.selection()
        return self.tree.index(sel[0]) if sel else None

    def _on_tree_select(self, event):
        if self.on_select:
            self.on_select(self._index())

    def _on_delete_click(self):
        index = self._index()
        if index is not None and self.on_delete:
            self.on_delete(index)
