from shapes.shape import Shape


class PointShape(Shape):
    title = "Крапка"
    click_only = True

    def show(self, canvas, rubber=False):
        canvas.create_rectangle(self.xs1 - 1, self.ys1 - 1, self.xs1 + 1, self.ys1 + 1,
                                outline=self.outline, fill=self.outline, tags="shape")
