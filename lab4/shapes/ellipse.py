from shapes.shape import Shape


class EllipseShape(Shape):
    title = "Еліпс"
    fill = "#c0c0c0"

    def set_from_drag(self, xs, ys, xe, ye):
        self.set(2 * xs - xe, 2 * ys - ye, xe, ye)

    def show(self, canvas, rubber=False):
        canvas.create_oval(self.xs1, self.ys1, self.xs2, self.ys2, **self.area_opts(rubber))
