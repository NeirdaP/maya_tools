from qtpy import QtWidgets

from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.pymel.core.nodes.dag.shapes.utils import get_ghost_shapes

from maya_tools.src.lib.py_tools.base_mvc_pattern.view import (
    BaseMVCMayaWidget, BaseMVCWidget)
from smks_core.src.maya.core.nodes.dag.shapes.uvs import (SAMPLE_SPACE_LABELS,
                                                          TRANSFER_UVS_LABELS)

from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class UvDialog(BaseMVCMayaWidget):
    ui_name = 'uv_dialog'
    icon_name = 'uv'

    def __init__(self):
        super().__init__()
        self.setLayout(QtWidgets.QVBoxLayout())
        self.widget = UvWidget()
        self.layout().addWidget(self.widget)


class UvWidget(BaseMVCWidget):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.setWindowIcon(SmartIcon('uv'))

        layout = QtWidgets.QVBoxLayout()
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(5)

        # Options
        options_group_box = QtWidgets.QGroupBox('Options')
        options_layout = QtWidgets.QVBoxLayout()
        options_layout.setContentsMargins(0, 0, 0, 0)

        combo_boxes_layout = QtWidgets.QGridLayout()
        combo_boxes = []
        for col, label_name in enumerate(['Sample Space', 'Transfer UVs']):
            sub_layout = QtWidgets.QHBoxLayout()
            label = QtWidgets.QLabel(label_name)
            combo_box = QtWidgets.QComboBox()
            sub_layout.addStretch()
            sub_layout.addWidget(label)
            sub_layout.addWidget(combo_box)
            sub_layout.addStretch()
            combo_boxes_layout.addLayout(sub_layout, 0, col)
            combo_boxes.append(combo_box)

        self.sample_space_combo_box, self.transfer_uvs_combo_box = combo_boxes

        check_boxes_layout = QtWidgets.QHBoxLayout()
        self.del_history_check_box = QtWidgets.QCheckBox('delete_history')
        self.del_history_check_box.setToolTip(
            'Check this box to automatically delete the transferAttribute node '
            'and allow to delete the source mesh and optimize performances.')
        self.re_lock_check_box = QtWidgets.QCheckBox('Re-Lock')
        self.re_lock_check_box.setToolTip(
            'Locked nodes will be automatically unlocked when necessary. Check'
            ' this box if you want them to get automatically re-locked '
            'afterwards.')
        check_boxes_layout.addStretch()
        check_boxes_layout.addWidget(self.del_history_check_box)
        check_boxes_layout.addWidget(self.re_lock_check_box)
        check_boxes_layout.addStretch()

        options_layout.addLayout(combo_boxes_layout)
        options_layout.addLayout(check_boxes_layout)

        options_group_box.setLayout(options_layout)

        buttons_layout = QtWidgets.QHBoxLayout()
        self._get_ghost_shapes_btn = SmartButton()
        self._transfer_uvs_btn = SmartButton()
        buttons_layout.addWidget(self._get_ghost_shapes_btn)
        buttons_layout.addWidget(self._transfer_uvs_btn)

        # layout.addLayout(holders_layout)
        layout.addWidget(options_group_box)
        layout.addLayout(buttons_layout)

        self.setLayout(layout)

    def set_controller(self, controller):
        super().set_controller(controller)
        self._initialize()

    def _set_sample_space(self, index):
        try:
            self.controller.set_sample_space(index)
        except ValueError as e:
            LOGGER.error(str(e))
            self.sample_space_combo_box.setCurrentIndex(self.model.sample_space)

    def _initialize(self):
        self.sample_space_combo_box.addItems(SAMPLE_SPACE_LABELS)
        self.transfer_uvs_combo_box.addItems(TRANSFER_UVS_LABELS)

        self.sample_space_combo_box.currentIndexChanged.connect(
            self._set_sample_space)
        self.transfer_uvs_combo_box.currentIndexChanged.connect(
            self.controller.set_transfer_uvs)
        self._get_ghost_shapes_btn.subscribe(get_ghost_shapes)
        self._transfer_uvs_btn.subscribe(self.controller.transfer_uvs)

        self.sample_space_combo_box.setCurrentIndex(
            self.controller.sample_space)
        self.transfer_uvs_combo_box.setCurrentIndex(
            self.controller.uv_transfer_mode)
        self.del_history_check_box.setChecked(self.controller.delete_history)
        self.re_lock_check_box.setChecked(self.controller.re_lock)
