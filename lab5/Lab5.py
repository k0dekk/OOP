import tkinter as tk
import tkinter.messagebox
import tkinter.filedialog
from my_editor import MyEditor, SAVE_FILE
from my_table import MyTable
from toolbar import ToolBar
from shapes.point import PointShape
from shapes.line import LineShape
from shapes.rect import RectShape
from shapes.ellipse import EllipseShape
from shapes.line_oo import LineOOShape
from shapes.cube import CubeShape

TITLE = "Lab5"

ED = MyEditor.get_instance()

OBJECTS = [
    ("point", PointShape),
    ("line", LineShape),
    ("rect", RectShape),
    ("ellipse", EllipseShape),
    ("lineoo", LineOOShape),
    ("cube", CubeShape),
]


class MainWindow:
    def __init__(self):
        self.mode = -1
        self.root = tk.Tk()
        self.root.title(TITLE)
        self.root.geometry("900x600")
        self.on_create()
        if SAVE_FILE.is_file():
            self.read_shapes(SAVE_FILE)

    def on_create(self):
        self.table = MyTable(self.root)
        self.connect_table()
        self.create_menu()
        tools = []
        for index, (icon, shape_class) in enumerate(OBJECTS):
            tools.append((icon, shape_class.title, lambda i=index: self.choose_mode(i)))
        self.toolbar = ToolBar(self.root, tools)
        self.toolbar.pack(side="top", fill="x")
        self.canvas = tk.Canvas(self.root, bg="white", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        canvas = self.canvas
        canvas.bind("<ButtonPress-1>",   self.on_lbdown)
        canvas.bind("<ButtonRelease-1>", self.on_lbup)
        canvas.bind("<Motion>",          lambda e: ED.on_mouse_move(canvas, e))
        canvas.bind("<Configure>",       lambda e: ED.on_paint(canvas))

    def on_lbdown(self, event):
        try:
            ED.on_lbdown(self.canvas, event)
        except OSError as error:
            tk.messagebox.showerror("Помилка запису", str(error), parent=self.root)

    def on_lbup(self, event):
        try:
            ED.on_lbup(self.canvas, event)
        except OSError as error:
            tk.messagebox.showerror("Помилка запису", str(error), parent=self.root)

    def connect_table(self):
        ED.register_types([shape_class for _, shape_class in OBJECTS])
        ED.subscribe("added", self.table.add)
        ED.subscribe("removed", self.table.remove)
        ED.subscribe("reset", self.table.set_rows)
        self.table.on_select = self.on_table_select
        self.table.on_delete = self.on_table_delete

    def on_table_select(self, index):
        ED.select(index)
        ED.on_paint(self.canvas)

    def on_table_delete(self, index):
        try:
            ED.remove_shape(index)
        except OSError as error:
            tk.messagebox.showerror("Помилка запису", str(error), parent=self.root)
            return
        ED.on_paint(self.canvas)

    def on_open_file(self):
        path = tk.filedialog.askopenfilename(title="Відкрити файл об'єктів",
                                             filetypes=[("Текстові файли", "*.txt"), ("Усі файли", "*.*")])
        if path:
            self.read_shapes(path, show_result=True)

    def read_shapes(self, path, show_result=False):
        try:
            count, bad = ED.load(path)
        except (OSError, ValueError) as error:
            tk.messagebox.showerror("Помилка завантаження", str(error), parent=self.root)
            return
        self.canvas.delete("rubber")
        ED.on_paint(self.canvas)
        if show_result or bad:
            tk.messagebox.showinfo(
                "Завантаження",
                f"Завантажено об'єктів: {count}\nПропущено рядків: {bad}",
                parent=self.root,
            )

    def create_menu(self):
        menubar = tk.Menu(self.root)
        file_menu = tk.Menu(menubar, tearoff=False)
        file_menu.add_command(label="Відкрити файл...", command=self.on_open_file)
        file_menu.add_separator()
        file_menu.add_command(label="Вихід", command=self.root.destroy)
        self.checks = [tk.BooleanVar(value=False) for _ in OBJECTS]
        objects_menu = tk.Menu(menubar, tearoff=False, postcommand=self.on_init_menu_popup)
        for i, (_, shape_class) in enumerate(OBJECTS):
            objects_menu.add_checkbutton(label=shape_class.title, variable=self.checks[i],
                                         command=lambda i=i: self.choose_mode(i))
        self.table_var = tk.BooleanVar(value=False)
        window_menu = tk.Menu(menubar, tearoff=False,
                              postcommand=lambda: self.table_var.set(self.table.is_open()))
        window_menu.add_checkbutton(label="Таблиця об'єктів", variable=self.table_var,
                                    command=self.table.toggle)
        help_menu = tk.Menu(menubar, tearoff=False)
        help_menu.add_command(label="Про програму", command=self.on_about)
        menubar.add_cascade(label="Файл", menu=file_menu)
        menubar.add_cascade(label="Об'єкти", menu=objects_menu)
        menubar.add_cascade(label="Вікно", menu=window_menu)
        menubar.add_cascade(label="Довідка", menu=help_menu)
        self.root.config(menu=menubar)

    def choose_mode(self, index):
        ED.start(OBJECTS[index][1], self.canvas)
        self.mode = index
        self.toolbar.press_button(index)

    def on_init_menu_popup(self):
        for i, var in enumerate(self.checks):
            var.set(i == self.mode)

    def on_about(self):
        tk.messagebox.showinfo("Про програму", "Lab5: графічний редактор, Singleton, вікно таблиці\nВаріант Ж = 17")

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    MainWindow().run()
