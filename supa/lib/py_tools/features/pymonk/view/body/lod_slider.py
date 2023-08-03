from qtpy.QtWidgets import QSlider, QStyleOptionSlider
from qtpy.QtGui import QPainter
from qtpy.QtCore import Qt


class LodSlider(QSlider):
    def __init__(self, *args, **kwargs):
        super(LodSlider, self).__init__(*args, **kwargs)
        self.setOrientation(Qt.Horizontal)
        self.setRange(1, 3)
        self.setTickPosition(QSlider.TicksBelow)
        self.setTickInterval(1)
        self.setMaximumWidth(50)
        print(f'singleStep: {self.singleStep()}')
        print(f'tickInterval : {self.tickInterval ()}')

    def paintEvent(self, event):
        super().paintEvent(event)

        painter = QPainter(self)
        painter.setPen(Qt.black)
        pen_width = painter.pen().width()
        width = self.width()
        print(f'width: {width}')
        print(f'self.maximum(): {self.maximum()}')
        print(f'self.minimum(): {self.minimum()}')
        value_range = self.maximum() - self.minimum()
        print(f'value_range: {value_range}')

        manipulator_width = 3
        print(f'manipulator_width: {manipulator_width}')
        first_step = (manipulator_width // 2) + 3
        tick_width = width - (manipulator_width * 2)
        step = tick_width // value_range

        for i in range(0, value_range + 1, self.tickInterval()):
            x = first_step + (step * i)
            print(f'x: {x}')
            painter.drawLine(x, 0, x, self.height())
