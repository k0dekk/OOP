from shapes.shape import Shape


class RectShape(Shape):
    title = "Прямокутник"
    fill = ""

    def show(self, canvas, rubber=False):
        canvas.create_rectangle(self.xs1, self.ys1, self.xs2, self.ys2, **self.area_opts(rubber))
