from pathlib import Path
from tempfile import NamedTemporaryFile


SAVE_FILE = Path(__file__).resolve().with_name("shapes.txt")


class MyEditor:
    _instance = None

    def __init__(self):
        raise TypeError("Використовуйте MyEditor.get_instance()")

    def __copy__(self):
        raise TypeError("MyEditor не можна копіювати")

    def __deepcopy__(self, memo):
        raise TypeError("MyEditor не можна копіювати")

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            editor = object.__new__(cls)
            editor._setup()
            cls._instance = editor
        return cls._instance

    def _setup(self):
        self.selected = None
        self.types = {}
        self.listeners = {"added": [], "removed": [], "reset": []}
        self.shapes = []
        self.shape_class = None
        self.preview = None
        self.start_x = self.start_y = 0

    def start(self, shape_class, canvas):
        self.shape_class = shape_class
        self.preview = None
        canvas.delete("rubber")

    def on_lbdown(self, canvas, event):
        if self.shape_class is None:
            return

        shape = self.shape_class()
        if shape.click_only:
            shape.set(event.x, event.y, event.x, event.y)
            self.add_shape(shape)
            self.on_paint(canvas)
            return

        self.start_x, self.start_y = event.x, event.y
        self.preview = shape

    def on_mouse_move(self, canvas, event):
        if self.preview is None:
            return

        canvas.delete("rubber")
        self.preview.set_from_drag(self.start_x, self.start_y, event.x, event.y)
        self.preview.show(canvas, rubber=True)

    def on_lbup(self, canvas, event):
        if self.preview is None:
            return

        canvas.delete("rubber")
        shape = self.preview
        self.preview = None
        if (event.x, event.y) != (self.start_x, self.start_y):
            shape.set_from_drag(self.start_x, self.start_y, event.x, event.y)
            self.add_shape(shape)
        self.on_paint(canvas)

    def register_types(self, shape_classes):
        self.types = {shape_class.__name__: shape_class for shape_class in shape_classes}

    def subscribe(self, event, callback):
        self.listeners[event].append(callback)

    def notify(self, event, data):
        for callback in self.listeners[event]:
            callback(data)

    def on_paint(self, canvas):
        canvas.delete("shape")
        canvas.delete("selection")
        bounds = None
        for index, shape in enumerate(self.shapes):
            if index == self.selected:
                before = len(canvas.find_all())
                shape.show(canvas)
                items = canvas.find_all()[before:]
                if items:
                    bounds = canvas.bbox(*items)
            else:
                shape.show(canvas)

        if bounds:
            x1, y1, x2, y2 = bounds
            canvas.create_rectangle(x1 - 4, y1 - 4, x2 + 4, y2 + 4,
                                    outline="red", width=2, tags="selection")
        canvas.tag_raise("rubber")

    def select(self, index):
        self.selected = index

    def coordinates(self, shape):
        return shape.xs1, shape.ys1, shape.xs2, shape.ys2

    def row(self, shape):
        return (shape.title, *self.coordinates(shape))

    def add_shape(self, shape):
        new_shapes = self.shapes + [shape]
        self.save(new_shapes)
        self.shapes = new_shapes
        self.notify("added", self.row(shape))

    def remove_shape(self, index):
        if not 0 <= index < len(self.shapes):
            return

        new_shapes = self.shapes.copy()
        del new_shapes[index]
        self.save(new_shapes)
        self.shapes = new_shapes
        self.selected = None
        self.notify("removed", index)

    def save(self, shapes):
        temp_path = None
        try:
            with NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=SAVE_FILE.parent, delete=False
            ) as file:
                temp_path = Path(file.name)
                for shape in shapes:
                    fields = (type(shape).__name__, *map(str, self.coordinates(shape)))
                    file.write("\t".join(fields) + "\n")


            temp_path.replace(SAVE_FILE)
        finally:
            if temp_path is not None:
                temp_path.unlink(missing_ok=True)

    def load(self, path):
        path = Path(path).resolve()
        shapes = []
        bad_rows = 0

        with path.open(encoding="utf-8-sig") as file:
            for line in file:
                if not line.strip():
                    continue
                try:
                    name, x1, y1, x2, y2 = line.rstrip("\r\n").split("\t")
                    shape = self.types[name]()
                    shape.set(int(x1), int(y1), int(x2), int(y2))
                except (KeyError, ValueError):
                    bad_rows += 1
                    continue
                shapes.append(shape)

        if bad_rows and not shapes:
            raise ValueError("У файлі немає коректних записів про фігури.")

        if path != SAVE_FILE:
            self.save(shapes)
        self.shapes = shapes
        self.selected = None
        self.preview = None
        self.notify("reset", [self.row(shape) for shape in shapes])
        return len(shapes), bad_rows
