from qtpy import QtWidgets


class DefaultLimbLayout(QtWidgets.QGridLayout):
    def __init__(self, elements, side=None, *args, **kwargs):
        super(DefaultLimbLayout, self).__init__(*args, **kwargs)
        self.direction = (0, 1)
        self._elements = elements
        self._side = side

        for i, element in enumerate(self.elements):
            print('Adding element {}'.format(element))
            row, column = self.direction
            self.addWidget(
                QtWidgets.QPushButton(
                    '{}'.format(element)), row * i, column * i)

    @property
    def elements(self):
        return self._elements

    @property
    def side(self):
        return self._side
