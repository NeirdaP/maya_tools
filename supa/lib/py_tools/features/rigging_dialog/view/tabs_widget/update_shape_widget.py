import os
import traceback
from qtpy import QtWidgets
from smks_core.logging import LOGGER
from smks_core.pipe import path_tools
from smks_core.utils.maya import selection

# from smks_core.rigging import DEFAULT_TRANSFORM_TYPE
from smks_core.rigging import update_item_shape
from smks_core.rigging import curve_tools
# from smks_core.rigging import create
from supa.lib.py_tools.qt import decorators, smart_dialogs, extendable_model
from supa.lib.py_tools.qt import smart_widgets as sw, holders
from smks_core.utils.python.properties import ctrl_property


class UpdateShapeWidget(QtWidgets.QWidget):
    """
    UpdateShapeUi Class.

    Update (add/replace) selected item's shape.
    """

    def __init__(self, *args, **kwargs):
        """Constructor."""
        super(UpdateShapeWidget, self).__init__(*args, **kwargs)
        self._controller = None

        self.setLayout(QtWidgets.QVBoxLayout())

        update_shape_group_box = QtWidgets.QGroupBox('Update Shape')
        self.layout().addWidget(update_shape_group_box)

        update_shape_group_box.setLayout(QtWidgets.QVBoxLayout())

        # Replace check Box ---------------------------------------------------
        replace_shape_layout = QtWidgets.QHBoxLayout()

        self.replace_shape_check_box = QtWidgets.QCheckBox()
        self.replace_shape_check_box.setToolTip(
            'Check if you want any previous shape to be removed during the '
            'update\nUncheck if you want to keep previous shape during the '
            'update')

        replace_shape_label = QtWidgets.QLabel('Replace Shape')

        # Update from Selected ------------------------------------------------
        update_from_selected_layout = QtWidgets.QGridLayout()
        reverse_axis_label = QtWidgets.QLabel('Mirror Axis')
        self.reverse_axis_combo_box = QtWidgets.QComboBox()
        self.reverse_axis_combo_box.setToolTip(
            'Choose a local axis if you want to mirror the new updated shape '
            'along.')
        for axis in ('None', 'X', 'Y', 'Z'):
            self.reverse_axis_combo_box.addItem(axis)

        self.reverse_axis_combo_box.setCurrentIndex(0)
        # self.controller.shape_scale = (1, 1, 1)
        update_from_selected_layout.addWidget(reverse_axis_label, 0, 1)
        update_from_selected_layout.addWidget(self.reverse_axis_combo_box, 1, 1)
        # ----------------------------------------------------------------------

        replace_shape_layout.addWidget(self.replace_shape_check_box)
        replace_shape_layout.addWidget(replace_shape_label)
        replace_shape_layout.addLayout(update_from_selected_layout)
        replace_shape_layout.addStretch()
        # ----------------------------------------------------------------------

        # From options Layout -------------------------------------------------
        from_options_layout = QtWidgets.QHBoxLayout()

        self.controller_holder = holders.SmartHolder(
            icon='target', item_type='controller')

        self.from_shape_preset_btn = sw.SmartButton(icon=sw.SmartIcon('switch'))
        self.with_locator_shape_btn = sw.SmartButton(icon=sw.SmartIcon('locator'))
        self.from_last_selected_btn = sw.SmartButton(icon=sw.SmartIcon(
            'switch'))
        self.from_selected_vertices_btn = sw.SmartButton(icon=sw.SmartIcon('switch'))

        settings = (
            (
                self.from_shape_preset_btn,
                self.with_locator_shape_btn,
                self.from_last_selected_btn
            ),
            (
                self.controller_holder,
                self.from_selected_vertices_btn
            )
        )
        for widgets in settings:
            group_box = QtWidgets.QWidget()
            group_layout = QtWidgets.QVBoxLayout()
            group_layout.setContentsMargins(0, 0, 0, 0)
            for widget in widgets:
                group_layout.addWidget(widget)
            group_box.setLayout(group_layout)
            from_options_layout.addWidget(group_box)
        # ----------------------------------------------------------------------

        update_shape_group_box.layout().addLayout(replace_shape_layout)
        update_shape_group_box.layout().addLayout(from_options_layout)

        self.select_cvs_btn = sw.SmartButton()
        self.layout().addWidget(self.select_cvs_btn)

        h_layout = QtWidgets.QHBoxLayout()
        self.layout().addLayout(h_layout)

        self.export_shape_data_btn = sw.SmartButton(icon=sw.SmartIcon(
            'shape_export'))
        self.import_shape_data_btn = sw.SmartButton(icon=sw.SmartIcon(
            'shape_import'))
        h_layout.addWidget(self.export_shape_data_btn)
        h_layout.addWidget(self.import_shape_data_btn)

        self.layout().addStretch()

    # Read-only controller properties
    transform_type = ctrl_property('transform_type')
    shape_preset = ctrl_property('shape_preset')
    shape_direction = ctrl_property('shape_direction')
    selected_items = ctrl_property('selected_items')
    selected_curves = ctrl_property('selected_curves')
    # Read-wright controller properties
    replace_shape = ctrl_property('replace_shape', True)

    # @property
    # def replace_shape(self):
    #     return self.replace_shape_check_box.isChecked()

    # @property
    # def shape_scale(self):
    #     LOGGER.debug('self.controller.shape_scale: {}'.format(
    #         self.controller.shape_scale))
    #     return self.controller.shape_scale

    def set_controller(self, controller):
        self._controller = controller
        self.replace_shape_check_box.setChecked(self.replace_shape)
        self.replace_shape_check_box.stateChanged.connect(
            self.controller.set_replace_shape)
        self.reverse_axis_combo_box.currentIndexChanged[str].connect(
            self.controller.set_reverse_axis_combo_box)
        self.replace_shapes_btn.subscribe(self.controller.replace_shapes)

        self.from_shape_preset_btn.clicked.subscribe(
            self.controller.update_shape_from_shape_preset)
        self.with_locator_shape_btn.clicked.subscribe(
            self.controller.update_shape_with_locator_shape)
        self.from_last_selected.btn.clicked.subscribe(
            self.controller.update_shape_from_last_sele)
        self.from_selected_vertices_btn.clicked.subscribe(
            self.controller.update_shape_from_selected_vertices)
        self.select_cvs_btn.subscribe(self.controller.select_cvs)
        self.export_shape_data_btn.subscribe(self.controller.export_shape_data)
        self.import_shape_data_btn.subscribe(self.controller.import_shape_data)