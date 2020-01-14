import logging
from qtpy import QtWidgets
from supa.tools.lib.py_tools.qt import dialogs
from supa.tools.lib.py_tools.qt import smart_widgets as sw


class CharEditor(QtWidgets.QWidget):
    """Edit Panel Class."""

    def __init__(self, controller, *args, **kwargs):
        super(CharEditor, self).__init__(*args, **kwargs)

        self.controller = controller

        # Controls ------------------------------------------------------------
        layout = QtWidgets.QVBoxLayout()

        layout.setContentsMargins(0, 0, 0, 0)

        self.body_preset_group = QtWidgets.QGroupBox('body Preset')
        body_preset_layout = QtWidgets.QVBoxLayout()
        self.hierarchy_preset_combo_box = QtWidgets.QComboBox()
        body_preset_layout.addWidget(self.hierarchy_preset_combo_box)
        self.body_preset_group.setLayout(body_preset_layout)

        manual_edit_group = QtWidgets.QGroupBox('Manual Edit')
        manual_edit_group.setCheckable(True)
        manual_edit_group.setChecked(False)
        manual_edit_group.toggled.connect(self._set_manual_edit)
        manual_edit_layout = QtWidgets.QVBoxLayout()

        # Add Limb Layout
        add_limb_layout = QtWidgets.QHBoxLayout()
        self.new_limb_type_combo_box = QtWidgets.QComboBox()

        add_limb_layout.addWidget(self.new_limb_type_combo_box)
        add_limb_layout.addWidget(
            sw.SmartButton(self._add_limb, icon=sw.SmartIcon('new')))

        # Reparent Limb Function
        parent_limbs_btn = sw.SmartButton(self._parent_limbs)
        print_char_dict_btn = sw.SmartButton(self._print_char_dict)

        manual_edit_layout.addLayout(add_limb_layout)
        manual_edit_layout.addWidget(parent_limbs_btn)
        manual_edit_layout.addWidget(print_char_dict_btn)

        manual_edit_group.setLayout(manual_edit_layout)

        layout.addWidget(self.body_preset_group)
        layout.addWidget(manual_edit_group)

        layout.addStretch()

        self.setLayout(layout)

        self._initialize()

    def _initialize(self):
        self._update_limb_types()

    def init_presets(self, presets):
        for preset in presets:
            self.hierarchy_preset_combo_box.addItem(
                sw.SmartIcon(preset), preset)
        self.hierarchy_preset_combo_box.activated[unicode].connect(
            self.apply_preset)

    def _update_limb_types(self):
        """Update new limb valid types."""
        limb_types = self.controller.get_limb_types()
        if limb_types:
            for limb_type in limb_types:
                self.new_limb_type_combo_box.addItem(limb_type)

    def _set_manual_edit(self, state):
        logging.info('state: {}'.format(state))
        self.body_preset_group.setDisabled(state)

    def apply_preset(self, preset):
        message = (
            "You are about to apply the '{}' preset to this character and "
            "loose all the modifications previously made to it."
            "\nDo you still want to continue?".format(preset))
        warning_dialog = dialogs.WarningDialog(message)
        if warning_dialog.exec_():
            logging.info("Applying preset '{}'...".format(preset))

    # QPushButton clicked callbacks -------------------------------------------
    def _add_limb(self):
        """
        Add a new limb child, of selected type, to the last selected limb
        in the graph view
        """
        self.controller.add_limb()

    def _parent_limbs(self):
        """Parent every selected limb as children of the last selected limb."""
        self.controller.parent_limbs()

    def _print_char_dict(self):
        """Print Character's config Dict"""
        self.controller.print_char_dict()

    def get_new_limb_type(self):
        return self.new_limb_type_combo_box.currentText()
