from PySide2.QtGui import QPixmap, QColor, QIcon

from smks_core.src.python.maths.tools import get_axis_from_vector
from supa.lib.py_tools.qt.widgets.combo_boxes.abstract_combo_box import \
    AbstractComboBox


class AbstractAxisComboBox(AbstractComboBox):
    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)
        self.axes = []
        self.axes_vec = []
        self.colors = []

    def _axis_combo_box_current_index_changed(self, axis):
        pass

    def set_items(self):
        self.items = list(self.axes)

        for item, color in zip(self.items, self.colors):
            pixmap = QPixmap(8, 5)
            q_color = QColor(*color)
            pixmap.fill(q_color)

            icon = QIcon(pixmap)

            self.addItem(icon, item.upper())

        self.currentIndexChanged[str].connect(
            self._axis_combo_box_current_index_changed)

    def get_axis_str(self):
        return self.currentText()

    def get_axis_vec(self):
        index = self.axes.index(self.currentText().lower())
        return self.axes_vec[index]

    def set_current_axis(self, axis_vector):
        """
        Set self.currentText from given vector axis ([1, 0, 0] -> 'x')
        :param axis_vector: 3D vector
        :type axis_vector: tuple, list
        """
        axis_from_vector = get_axis_from_vector(axis_vector)
        self.setCurrentText(axis_from_vector.upper())
