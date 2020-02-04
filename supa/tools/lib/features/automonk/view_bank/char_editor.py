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
        self.body_preset_layout = QtWidgets.QHBoxLayout()
        self.body_preset_layout.setContentsMargins(0, 0, 0, 0)
        # self._body_preset_combo_box = QtWidgets.QComboBox()
        # self.body_preset_layout.addWidget(self._body_preset_combo_box)
        self._body_preset_group.setLayout(self.body_preset_layout)
        # self._body_preset_group.setEnabled(False)
        # ----------------------------------------------------------------------

        # Manual Edit Group ---------------------------------------------------
        manual_edit_group = QtWidgets.QGroupBox('Manual Edit')
        # manual_edit_group.setCheckable(True)
        # manual_edit_group.toggled.connect(self._set_manual_edit)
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

        delete_limbs_btn = buttons.RoundButton(
            self._delete_limbs, icon=sw.SmartIcon('delete'), label=True)

        manual_edit_layout.addLayout(add_limb_layout)
        manual_edit_layout.addWidget(parent_limbs_btn)
        manual_edit_layout.addWidget(delete_limbs_btn)

        manual_edit_group.setLayout(manual_edit_layout)
        # ----------------------------------------------------------------------

        save_load_group = QtWidgets.QGroupBox('Save/Load Config')
        blocks = {
            'Positions': (
                self._save_graph_config, self._load_graph_config),
            'Hierarchy': (
                self._save_hierarchy_config, self._load_hierarchy_config),
        }
        grid_layout = QtWidgets.QGridLayout()
        row = 0
        for label, callbacks in blocks.iteritems():
            q_label = QtWidgets.QLabel(label)
            grid_layout.addWidget(q_label, row, 0)
            col = 1
            for callback, icon in zip(callbacks, ('save', 'load')):
                grid_layout.addWidget(buttons.RoundButton(
                    callback, icon=sw.SmartIcon(icon), label=False), row, col)
                col += 1
            row += 1

        save_load_group.setLayout(grid_layout)

        build_button = buttons.BuildButton(self._build_rig)

        # Dev Layout
        dev_group = QtWidgets.QGroupBox('Dev')
        dev_group.setCheckable(True)
        dev_group.setChecked(True)
        dev_layout = QtWidgets.QGridLayout()
        dev_settings = (
            (self._print_char_dict, 'print'),
            (self._print_selected_limbs, 'select'),
            (self._draw_char, 'edit'),
            (self._print_nodes, 'node'),
            (self._apply_default_config, 'none'),
            (self._print_ancestors, 'ancestor'),
        )
        row = 0
        col = 0
        for callback, icon in dev_settings:
            if icon:
                icon = sw.SmartIcon(icon)
            dev_layout.addWidget(buttons.RoundButton(
                callback, icon=icon, label=False), row, col)
            if col < 2:
                col += 1
            else:
                row += 1
                col = 0

        dev_group.setLayout(dev_layout)
        layout.addWidget(self._body_preset_group)
        layout.addWidget(manual_edit_group)
        layout.addWidget(save_load_group)
        layout.addWidget(build_button)
        layout.addStretch()
        layout.addWidget(dev_group)

        self.setLayout(layout)

    @property
    def selected_limb_type(self):
        return self._limb_type_combo_box.currentText()

    # Private methods #########################################################
    # def _set_manual_edit(self, state):
    #     logging.debug("Turning manual editing '{}'.".format(state))
    #     self._body_preset_group.setDisabled(state)

    def _apply_preset(self, preset):
        """Apply a hierarchy preset."""
        self.controller.apply_preset(preset)

    def _apply_none_preset(self):
        self.controller.apply_preset('none')

    def _apply_biped_preset(self):
        self.controller.apply_preset('biped')

    def _apply_quadruped_preset(self):
        self.controller.apply_preset('quadruped')

    def _apply_insect_preset(self):
        self.controller.apply_preset('insect')

    def _apply_arachnid_preset(self):
        self.controller.apply_preset('arachnid')

    def _add_limb(self):
        """
        Add a new limb child, of selected type, to the last selected limb
        in the graph view
        """
        self.controller.add_limb()

    def _parent_limbs(self):
        """Parent every selected limb as children of the last selected limb."""
        self.controller.parent_limbs()

    def _delete_limbs(self):
        """Delete selected limbs."""
        self.controller.delete_selected_limbs()

    def _print_char_dict(self):
        """Print Character's config Dict"""
        self.controller.print_char_dict()

    def _save_graph_config(self):
        """Save current graph config to remember node's position."""
        self.controller.save_graph_config()

    def _load_graph_config(self):
        """Apply buffer graph config to node's position."""
        self.controller.load_graph_config()

    def _save_hierarchy_config(self):
        """Save current graph config to remember node's position."""
        self.controller.save_hierarchy_config()

    def _load_hierarchy_config(self):
        """Apply buffer graph config to node's position."""
        self.controller.load_hierarchy_config()

    def _print_selected_limbs(self):
        """Print the list of selected limbs in the graph."""
        self.controller.print_selected_limbs()

    def _draw_char(self):
        """Force re-drawing the character graph nodes."""
        self.controller.draw_char()

    def _print_nodes(self):
        """Print the list of all the nodes registered in the graph."""
        self.controller.print_nodes()

    def _apply_default_config(self):
        """Apply default config (root only) to current character."""
        self.controller.apply_default_hierarchy_config()

    def _print_ancestors(self):
        """Print Selected Limb's ancestors."""
        self.controller.print_ancestors()

    def _build_rig(self):
        self.controller.build_rig()

    # Public methods ##########################################################
    # def init_presets(self, presets):
    #     for preset in presets:
    #         self._body_preset_combo_box.addItem(sw.SmartIcon(preset), preset)
    #     self._body_preset_combo_box.activated[unicode].connect(
    #         self._apply_preset)

    def init_presets(self, presets):
        preset_callbacks = {
            'none': self._apply_none_preset,
            'biped': self._apply_biped_preset,
            'quadruped': self._apply_quadruped_preset,
            'insect': self._apply_insect_preset,
            'arachnid': self._apply_arachnid_preset,
        }
        for preset in presets:
            icon = sw.SmartIcon(preset)
            callback = preset_callbacks.get(preset)
            button = buttons.RoundButton(callback, icon=icon, label=False)
            self.body_preset_layout.addWidget(button)

    def init_limb_types(self, limb_types):
        for limb_type in sorted(limb_types):
            logging.debug('limb_type: {}'.format(limb_type))
            self._limb_type_combo_box.addItem(str(limb_type))

    def get_nodes(self):
        return self.graph.get_nodes()
