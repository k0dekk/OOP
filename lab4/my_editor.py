class MyEditor:
    def __init__(self):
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

    def on_paint(self, canvas):
        canvas.delete("shape")
        for shape in self.shapes:
            shape.show(canvas)

    def add_shape(self, shape):
        self.shapes.append(shape)
