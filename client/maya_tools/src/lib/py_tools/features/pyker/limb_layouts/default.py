from qtpy.QtWidgets import QGridLayout, QPushButton


class DefaultLimbLayout(QGridLayout):
    def __init__(self, elements, side=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.direction = (0, 1)
        self._elements = elements
        self._side = side

        for i, element in enumerate(self.elements):
            print('Adding element {}'.format(element))
            row, column = self.direction
            self.addWidget(QPushButton(f'{element}'), row * i, column * i)

    @property
    def elements(self):
        return self._elements

    @property
    def side(self):
        return self._side
