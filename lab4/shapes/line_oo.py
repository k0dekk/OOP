from shapes.shape import Shape
from shapes.line import LineShape
from shapes.ellipse import EllipseShape

RADIUS = 6


class LineOOShape(LineShape, EllipseShape):
    title = "Лінія з кружечками"
    outline = "#166534"
    fill = "#bbf7d0"

    def set_from_drag(self, xs, ys, xe, ye):
        Shape.set_from_drag(self, xs, ys, xe, ye)

    def show(self, canvas, rubber=False):
        x1, y1, x2, y2 = self.xs1, self.ys1, self.xs2, self.ys2
        LineShape.show(self, canvas, rubber)
        for x, y in ((x1, y1), (x2, y2)):
            with self.coords(x - RADIUS, y - RADIUS, x + RADIUS, y + RADIUS):
                EllipseShape.show(self, canvas, rubber)
