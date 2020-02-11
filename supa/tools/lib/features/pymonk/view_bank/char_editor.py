import logging
from qtpy import QtWidgets
from . import buttons


class CharEditor(QtWidgets.QWidget):
    """Edit Panel Class."""

    def __init__(self, controller, *args, **kwargs):
        super(CharEditor, self).__init__(*args, **kwargs)

        self.controller = controller

        # Controls ------------------------------------------------------------
        layout = QtWidgets.QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)

        layout.addWidget(QtWidgets.QLabel('Test'))

        # Body Preset Group ---------------------------------------------------
        self.body_preset_layout = QtWidgets.QHBoxLayout()
        self.body_preset_layout.setContentsMargins(0, 0, 0, 0)
        self.body_preset_layout.setSpacing(2)
        # ----------------------------------------------------------------------

        # Manual Edit Group ---------------------------------------------------
        limbs_edit_layout = QtWidgets.QGridLayout()
        limbs_edit_layout.setColumnStretch(0, 100)
        # Add Limb Layout
        self._limb_type_combo_box = QtWidgets.QComboBox()

        limbs_edit_layout.addWidget(self._limb_type_combo_box, 0, 0)
        limbs_edit_layout.addWidget(buttons.GreenButton(
            self._add_limb, icon='plus', label=False), 0, 1)

        # Reparent Limb Function
        parent_limbs_btn = buttons.YellowButton(
            self._parent_limbs, icon='parent_limbs', label=False)
        delete_limbs_btn = buttons.RedButton(
            self._delete_limbs, icon='minus', label=False)
        limbs_edit_layout.addWidget(parent_limbs_btn, 1, 0)
        limbs_edit_layout.addWidget(delete_limbs_btn, 1, 1)
        # ----------------------------------------------------------------------

        save_load_group = QtWidgets.QGroupBox('Save/Load Config')
        blocks = {
            'Positions': (
                self._save_graph_config, self._load_graph_config),
            'Hierarchy': (
                self._save_hierarchy_config, self._load_hierarchy_config),
            'Both': (self._save_config, self._load_config),

        }
        grid_layout = QtWidgets.QGridLayout()
        row = 0
        for label, callbacks in sorted(blocks.iteritems()):
            q_label = QtWidgets.QLabel(label)
            grid_layout.addWidget(q_label, row, 0)
            col = 1
            for callback, icon in zip(callbacks, ('save', 'load')):
                grid_layout.addWidget(buttons.YellowButton(
                    callback, icon=icon, label=False), row, col)
                col += 1
            row += 1

        save_load_group.setLayout(grid_layout)

        layout.addLayout(self.body_preset_layout)
        layout.addLayout(limbs_edit_layout)
        layout.addWidget(save_load_group)

        # Build Buttons
        yellow_callbacks = (
            self._create_guides,
            self._create_base_joints,
            self._create_skin_joints,
            self._create_controllers,
        )
        for callback in yellow_callbacks:
            layout.addWidget(buttons.YellowButton(
                callback, icon='ref_position', label=True))

        build_button = buttons.GreenButton(
            self._build_rig, icon='tool', label=True)

        layout.addWidget(build_button)

        layout.addStretch()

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
            dev_layout.addWidget(buttons.YellowButton(
                callback, icon=icon, label=False), row, col)
            if col < 2:
                col += 1
            else:
                row += 1
                col = 0
        dev_group.setLayout(dev_layout)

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
        """
        Apply an empty preset to the current character with only a root limb.
        """
        self.controller.apply_preset('none')

    def _apply_biped_preset(self):
        """Apply a biped preset to the current character."""
        self.controller.apply_preset('biped')

    def _apply_quadruped_preset(self):
        """Apply a quadruped preset to the current character."""
        self.controller.apply_preset('quadruped')

    def _apply_insect_preset(self):
        """Apply an insect preset to the current character."""
        self.controller.apply_preset('insect')

    def _apply_arachnid_preset(self):
        """Apply an arachnid preset to the current character."""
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

    def _save_config(self):
        self._save_hierarchy_config()
        self._save_graph_config()

    def _load_config(self):
        self._load_hierarchy_config()
        self._load_graph_config()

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

    def _create_guides(self):
        self.controller.create_guides()

    def _create_base_joints(self):
        self.controller.create_base_joints()

    def _create_skin_joints(self):
        self.controller.create_skin_joints()

    def _create_controllers(self):
        self.controller.create_controllers()

    def _build_rig(self):
        self.controller.build_rig()

    # Public methods ##########################################################
    def init_presets(self, presets):
        preset_callbacks = {
            'none': self._apply_none_preset,
            'biped': self._apply_biped_preset,
            'quadruped': self._apply_quadruped_preset,
            'insect': self._apply_insect_preset,
            'arachnid': self._apply_arachnid_preset,
        }
        for i, preset in enumerate(presets):
            button_type = buttons.YellowButton
            if preset == 'none':
                button_type = buttons.RedButton
            callback = preset_callbacks.get(preset)
            button = button_type(callback, icon=preset, label=False)
            self.body_preset_layout.addWidget(button)

    def init_limb_types(self, limb_types):
        for limb_type in sorted(limb_types):
            logging.debug('limb_type: {}'.format(limb_type))
            self._limb_type_combo_box.addItem(str(limb_type))

    def get_nodes(self):
        return self.graph.get_nodes()
