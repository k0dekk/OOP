from abc import ABC, abstractmethod
from contextlib import contextmanager

RUBBER_DASH = (4, 3)


class Shape(ABC):
    title = "Фігура"
    click_only = False
    outline = "black"
    fill = ""

    def __init__(self):
        self.xs1 = self.ys1 = self.xs2 = self.ys2 = 0

    def set(self, x1, y1, x2, y2):
        self.xs1, self.ys1, self.xs2, self.ys2 = x1, y1, x2, y2

    def set_from_drag(self, xs, ys, xe, ye):
        self.set(xs, ys, xe, ye)

    @contextmanager
    def coords(self, x1, y1, x2, y2):
        saved = (self.xs1, self.ys1, self.xs2, self.ys2)
        self.set(x1, y1, x2, y2)
        try:
            yield
        finally:
            self.set(*saved)

    def line_opts(self, rubber):
        if rubber:
            return dict(fill="black", dash=RUBBER_DASH, tags="rubber")
        return dict(fill=self.outline, tags="shape")

    def area_opts(self, rubber):
        if rubber:
            return dict(outline="black", fill="", dash=RUBBER_DASH, tags="rubber")
        return dict(outline=self.outline, fill=self.fill, tags="shape")

    @abstractmethod
    def show(self, canvas, rubber=False):
        pass
