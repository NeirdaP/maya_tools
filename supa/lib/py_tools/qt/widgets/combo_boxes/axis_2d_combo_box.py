from smks_core.src.python.maths.constants import ALL_AXES_2D, ALL_AXES_VEC_2D
from smks_core.src.python.maths.tools import get_axis_from_vector_2d
from supa.lib.py_tools.qt.widgets.combo_boxes.abstract_axis_combo_box import \
    AbstractAxisComboBox
from supa.lib.py_tools.qt.widgets.combo_boxes.constants import RG_COLORS


class Axis2DComboBox(AbstractAxisComboBox):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.axes = ALL_AXES_2D
        self.axes_vec = ALL_AXES_VEC_2D
        self.colors = RG_COLORS * 2
        self.set_items()

    def set_current_axis(self, axis_vector):
        """
        Set self.currentText from given vector axis ([1, 0] -> 'x')
        :param axis_vector: 3D vector
        :type axis_vector: tuple, list
        """
        axis_from_vector = get_axis_from_vector_2d(axis_vector)
        if axis_from_vector is None:
            axis_from_vector = 'x'
        self.setCurrentText(axis_from_vector.upper())
