from qtpy import QtWidgets
from smks_core.logging import LOGGER
from .shape_scale_layout import ShapeScaleLayout
from supa.lib.py_tools.qt.combo_boxes import MirrorPlaneComboBox
from smks_core.utils.python.properties import ctrl_property
# from supa.lib.py_tools.qt.widgets.resize_controller_ui import ResizeControllerLayout
from supa.lib.py_tools.features.rigging_dialog.view.dialogs import ResizeDialog
from supa.lib.py_tools.qt.dialogs.color_dialog import ColorDialog
from supa.lib.py_tools.qt.smart_widgets import SmartButton
from supa.lib.py_tools.qt.smart_widgets import SmartIcon


class ScaleAndMirrorPlaneLayout(QtWidgets.QHBoxLayout):
    mirror_plane_index = ctrl_property('mirror_plane_index', 0)

    def __init__(self, *args, **kwargs):
        super(ScaleAndMirrorPlaneLayout, self).__init__(*args, **kwargs)
        self._controller = None

        self.shape_scale_layout = ShapeScaleLayout()
        self.addLayout(self.shape_scale_layout)

        tooltip = 'Auto Mirror across plane'
        self.mirror_plane_combo_box = MirrorPlaneComboBox()
        self.mirror_plane_combo_box.setToolTip(tooltip)

        self._anchor_widget = QtWidgets.QWidget()
        self.addWidget(self._anchor_widget)
        self.resize_dialog = ResizeDialog(self._anchor_widget)
        self.color_dialog = ColorDialog(self._anchor_widget)

        self._set_color_btn = SmartButton(icon=SmartIcon('set_color'),
                                          label=False)
        self._resize_btn = SmartButton(icon=SmartIcon('resize'), label=False)

        self.addStretch()
        self.addWidget(self.mirror_plane_combo_box)
        self.addWidget(QtWidgets.QLabel('Auto Mirror Plane'))
        self.addStretch()
        self.addWidget(self._set_color_btn)
        self.addWidget(self._resize_btn)
        # self.resize_controller_layout = ResizeControllerLayout()
        # self.addLayout(self.resize_controller_layout)

    @property
    def controller(self):
        return self._controller

    def _set_mirror_plane_index(self, index):
        self.mirror_plane_index = index
        LOGGER.info('self.mirror_plane_index: {}'.format(
            self.mirror_plane_index))

    def _show_resize_dialog(self):
        self.resize_dialog.show()

    def _show_color_dialog(self):
        self.color_dialog.exec_()

    def set_controller(self, controller):
        self._controller = controller

        self.shape_scale_layout.set_controller(self.controller)
        self.color_dialog.set_controller(self.controller)
        # self.resize_dialog.set_controller(self.controller)

        self.mirror_plane_combo_box.setCurrentIndex(self.mirror_plane_index)

        self.mirror_plane_combo_box.currentIndexChanged.connect(
            self._set_mirror_plane_index)
        self._set_color_btn.subscribe(self._show_color_dialog)
        self._resize_btn.subscribe(self._show_resize_dialog)
