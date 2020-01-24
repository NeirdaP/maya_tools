import logging
from qtpy import QtWidgets
from . import buttons
from supa.tools.lib.py_tools.qt import smart_widgets as sw


class CharEditor(QtWidgets.QWidget):
    """Edit Panel Class."""

    def __init__(self, controller, *args, **kwargs):
        super(CharEditor, self).__init__(*args, **kwargs)

        self.controller = controller

        # Controls ------------------------------------------------------------
        layout = QtWidgets.QVBoxLayout()

        layout.setContentsMargins(0, 0, 0, 0)

        # Body Preset Group ---------------------------------------------------
        self._body_preset_group = QtWidgets.QGroupBox('body Preset')
        body_preset_layout = QtWidgets.QVBoxLayout()
        self._body_preset_combo_box = QtWidgets.QComboBox()
        body_preset_layout.addWidget(self._body_preset_combo_box)
        self._body_preset_group.setLayout(body_preset_layout)
        self._body_preset_group.setEnabled(False)
        # ----------------------------------------------------------------------

        # Manual Edit Group ---------------------------------------------------
        manual_edit_group = QtWidgets.QGroupBox('Manual Edit')
        manual_edit_group.setCheckable(True)
        manual_edit_group.toggled.connect(self._set_manual_edit)
        # manual_edit_group.setChecked(True)
        manual_edit_layout = QtWidgets.QVBoxLayout()

        # Add Limb Layout
        add_limb_layout = QtWidgets.QHBoxLayout()
        self._limb_type_combo_box = QtWidgets.QComboBox()

        add_limb_layout.addWidget(self._limb_type_combo_box)
        add_limb_layout.addWidget(buttons.AddButton(self._add_limb))

        # Reparent Limb Function
        parent_limbs_btn = buttons.RoundButton(
            self._parent_limbs, icon=sw.SmartIcon('parent_limbs'), label=True)

        manual_edit_layout.addLayout(add_limb_layout)
        manual_edit_layout.addWidget(parent_limbs_btn)

        manual_edit_group.setLayout(manual_edit_layout)
        # ----------------------------------------------------------------------

        layout.addWidget(self._body_preset_group)
        layout.addWidget(manual_edit_group)

        # Dev Layout
        callbacks = (
            self._print_char_dict,
            self._save_graph_config,
            self._apply_graph_config,
            self._print_selected_limbs,
            self._draw_char,
            self._print_nodes,
        )
        for callback in callbacks:
            layout.addWidget(buttons.RoundButton(callback))

        layout.addStretch()

        self.setLayout(layout)

    # Private methods #########################################################
    def _set_manual_edit(self, state):
        logging.debug("Turning manual editing '{}'.".format(state))
        self._body_preset_group.setDisabled(state)

    def _apply_preset(self, preset):
        self.controller.apply_preset(preset)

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

    def _save_graph_config(self):
        """Save current graph config to remember node's position."""
        self.controller.save_graph_config()

    def _apply_graph_config(self):
        """Apply buffer graph config to node's position."""
        self.controller.apply_graph_config()

    def _print_selected_limbs(self):
        self.controller.print_selected_limbs()

    def _draw_char(self):
        self.controller.draw_char()

    def _print_nodes(self):
        self.controller.print_nodes()

    # Public methods ##########################################################
    def init_presets(self, presets):
        for preset in presets:
            self._body_preset_combo_box.addItem(sw.SmartIcon(preset), preset)
        self._body_preset_combo_box.activated[unicode].connect(
            self._apply_preset)

    def init_limb_types(self, limb_types):
        for limb_type in sorted(limb_types):
            logging.debug('limb_type: {}'.format(limb_type))
            self._limb_type_combo_box.addItem(str(limb_type))
            # sw.SmartIcon(limb_type), limb_type)
        # self._limb_type_combo_box.activated[unicode].connect()

    def get_selected_limb_type(self):
        return self._limb_type_combo_box.currentText()

    def get_nodes(self):
        return self.graph.get_nodes()
