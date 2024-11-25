from qtpy.QtWidgets import QWidget

from supa.lib.py_tools.features.pymonk.view.body.lod_slider import LodSlider
from supa.lib.py_tools.features.pymonk.view._abstract_buttons_widget import AbstractButtonsWidget


class AnimPickerButtonsWidget(AbstractButtonsWidget):

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        self.lod_slider = LodSlider()
        self.lod_slider.setValue(3)

        grid_layout = self._add_grid_layout([('Lod', self.lod_slider),])
        self.layout().addLayout(grid_layout)

    def set_controller(self, ctrl):
        super().set_controller(ctrl)

        self.lod_slider.valueChanged.connect(ctrl.set_level_of_detail)
        self.lod_slider.setToolTip('Adjust the Level of Detail')
