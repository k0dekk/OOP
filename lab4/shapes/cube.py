from shapes.line import LineShape
from shapes.rect import RectShape


class CubeShape(LineShape, RectShape):
    title = "Каркас куба"
    outline = "#1d4ed8"

    def show(self, canvas, rubber=False):
        x1, x2 = sorted((self.xs1, self.xs2))
        y1, y2 = sorted((self.ys1, self.ys2))
        d = min(x2 - x1, y2 - y1) // 3
        front = (x1, y1 + d, x2 - d, y2)
        back = (x1 + d, y1, x2, y2 - d)
        for rect in (front, back):
            with self.coords(*rect):
                RectShape.show(self, canvas, rubber)
        edges = ((front[0], front[1], back[0], back[1]),
                 (front[2], front[1], back[2], back[1]),
                 (front[0], front[3], back[0], back[3]),
                 (front[2], front[3], back[2], back[3]))
        for edge in edges:
            with self.coords(*edge):
                LineShape.show(self, canvas, rubber)
