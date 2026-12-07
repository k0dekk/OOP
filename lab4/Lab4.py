import tkinter as tk
import tkinter.messagebox
from my_editor import MyEditor
from toolbar import ToolBar
from shapes.point import PointShape
from shapes.line import LineShape
from shapes.rect import RectShape
from shapes.ellipse import EllipseShape
from shapes.line_oo import LineOOShape
from shapes.cube import CubeShape

TITLE = "Lab4"

ED = MyEditor()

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

    def on_create(self):
        self.create_menu()
        tools = []
        for index, (icon, shape_class) in enumerate(OBJECTS):
            tools.append((icon, shape_class.title, lambda i=index: self.choose_mode(i)))
        self.toolbar = ToolBar(self.root, tools)
        self.toolbar.pack(side="top", fill="x")
        self.canvas = tk.Canvas(self.root, bg="white", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        canvas = self.canvas
        canvas.bind("<ButtonPress-1>",   lambda e: ED.on_lbdown(canvas, e))
        canvas.bind("<ButtonRelease-1>", lambda e: ED.on_lbup(canvas, e))
        canvas.bind("<Motion>",          lambda e: ED.on_mouse_move(canvas, e))
        canvas.bind("<Configure>",       lambda e: ED.on_paint(canvas))

    def create_menu(self):
        menubar = tk.Menu(self.root)
        file_menu = tk.Menu(menubar, tearoff=False)
        file_menu.add_command(label="Вихід", command=self.root.destroy)
        self.checks = [tk.BooleanVar(value=False) for _ in OBJECTS]
        objects_menu = tk.Menu(menubar, tearoff=False, postcommand=self.on_init_menu_popup)
        for i, (_, shape_class) in enumerate(OBJECTS):
            objects_menu.add_checkbutton(label=shape_class.title, variable=self.checks[i],
                                         command=lambda i=i: self.choose_mode(i))
        help_menu = tk.Menu(menubar, tearoff=False)
        help_menu.add_command(label="Про програму", command=self.on_about)
        menubar.add_cascade(label="Файл", menu=file_menu)
        menubar.add_cascade(label="Об'єкти", menu=objects_menu)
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
        tk.messagebox.showinfo("Про програму", "Lab4: графічний редактор, множинне успадкування\nВаріант Ж = 17")

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    MainWindow().run()
