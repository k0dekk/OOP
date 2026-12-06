from shapes.shape import Shape


class LineShape(Shape):
    title = "Лінія"
    def show(self, canvas, rubber=False):
        canvas.create_line(self.xs1, self.ys1, self.xs2, self.ys2, **self.line_opts(rubber))
