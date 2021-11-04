from smks_core.utils.python import logging_tools
from qtpy import QtWidgets, QtCore
from smks_core.utils.maya import selection
from supa.lib.py_tools.qt.dialogs import MayaDockableDialog
from supa.lib.py_tools.qt import combo_boxes
from supa.lib.py_tools.qt import decorators
from supa.lib.py_tools.qt import extendable_model
from supa.lib.py_tools.qt import smart_widgets as sw
from smks_core.rigging import guides, orient

LOGGER = logging_tools.get_smks_core_logger()
SPACE = ' ' * 4


class GuidesDialogModel(extendable_model.ExtendableModel):
    """Rig Ik Chain Ui Model."""

    def __init__(self):
        """Constructor."""


class GuidesDialog(MayaDockableDialog):
    """Generate From Curve Ui Class."""

    # Make this unique enough if using it to clear previous instance!
    ui_name = 'Guides_Dialog'

    def __init__(self, model=None, parent=None):
        """Constructor."""
        self.model = model

        super(GuidesDialog, self).__init__(parent=parent)

        self.setObjectName(self.__class__.ui_name)
        self.setWindowTitle(self.__class__.ui_name)

        layout = QtWidgets.QVBoxLayout()
        # layout.setContentsMargins(0, 0, 0, 0)
        # layout.setSpacing(0)

        # Options
        option_group = QtWidgets.QGroupBox('Options')
        options_layout = QtWidgets.QGridLayout()
        option_group.setLayout(options_layout)

        axis_combo_boxes = []
        for i, param in enumerate(['aim', 'up']):
            label = QtWidgets.QLabel(param)
            label.setAlignment(QtCore.Qt.AlignCenter)
            axis_combo_box = combo_boxes.AxisComboBox()

            options_layout.addWidget(label, 0, i)
            options_layout.addWidget(axis_combo_box, 1, i)
            axis_combo_boxes.append(axis_combo_box)
        self.aim_combo_box, self.up_combo_box = axis_combo_boxes

        # Button
        btns = []
        btn_callbacks = (
            self._guide_item, self._guide_items, self._unguide_items,
            self._orient_item)
        for callback in btn_callbacks:
            icon_name_parts = callback.__name__.split('_')
            icon_name = '_'.join(icon_name_parts[1:])
            LOGGER.info("icon_name = '{}'".format(icon_name))
            btn = sw.SmartButton(callback, icon=sw.SmartIcon(icon_name))
            btns.append(btn)

        guide_item_btn, guide_items_btn, unguide_items_btn, orient_btn = btns

        guide_layout = QtWidgets.QHBoxLayout()
        guide_layout.addWidget(guide_item_btn)
        guide_layout.addWidget(guide_items_btn)

        layout.addWidget(option_group)
        layout.addLayout(guide_layout)
        layout.addWidget(unguide_items_btn)
        layout.addWidget(orient_btn)
        self.setLayout(layout)

    @property
    def selected_transforms(self):
        return selection.get_selected_transforms()

    @property
    def aim_axis_vec(self):
        return self.aim_combo_box.get_axis_vec()

    @property
    def up_axis_vec(self):
        return self.up_combo_box.get_axis_vec()

    @decorators.notify_user
    def _guide_item(self):
        """
        Guide single item toward another guide. Ideal for clavicles or
        metacarpals
        """
        guides.guide_item(
            *self.selected_transforms,
            aim_axis=self.aim_axis_vec, up_axis=self.up_axis_vec)

    @decorators.notify_user
    def _guide_items(self):
        """
        Guide multiple items in a single chain. Ideal for limbs like Spine,
        Arms, Legs, Fingers or Tails
        """
        guides.guide_items(
            self.selected_transforms,
            aim_axis=self.aim_axis_vec, up_axis=self.up_axis_vec)

    @decorators.notify_user
    def _unguide_items(self):
        """Unguide selected items"""
        guides.unguide_items(self.selected_transforms)

    @decorators.notify_user
    def _orient_item(self):
        """
        Orient first selected item to aim toward second selected item along his
        aim_axis and point toward third selected item along his up axis.
        """
        orient.reorient_items(
            *self.selected_transforms,
            aim_axis=self.aim_axis_vec, up_axis=self.up_axis_vec)
