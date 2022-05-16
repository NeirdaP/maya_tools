from smks_core.logging import LOGGER
from qtpy import QtWidgets
from .. import buttons
from supa.lib.py_tools.qt import decorators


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
                callback, icon='ref_position', label=-1))

        build_button = buttons.GreenButton(
            self._build_rig, icon='tool', label=-1)

        layout.addWidget(build_button)

        layout.addStretch()

        self.setLayout(layout)

    @property
    def selected_limb_type(self):
        return self._limb_type_combo_box.currentText()

    # Private methods #########################################################
    # def _set_manual_edit(self, state):
    #     LOGGER.debug("Turning manual editing '{}'.".format(state))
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

    @decorators.notify_user
    def _parent_limbs(self):
        """Parent every selected limb as children of the last selected limb."""
        self.controller.parent_limbs()

    @decorators.notify_user
    def _delete_limbs(self):
        """Delete selected limbs."""
        self.controller.delete_selected_limbs()

    @decorators.notify_user
    def _save_graph_config(self):
        """Save current graph config to remember node's position."""
        self.controller.save_graph_config()

    @decorators.notify_user
    def _load_graph_config(self):
        """Apply buffer graph config to node's position."""
        self.controller.load_graph_config()

    @decorators.notify_user
    def _save_hierarchy_config(self):
        """Save current graph config to remember node's position."""
        self.controller.save_hierarchy_config()

    @decorators.notify_user
    def _load_hierarchy_config(self):
        """Apply buffer graph config to node's position."""
        self.controller.load_hierarchy_config()

    @decorators.notify_user
    def _save_config(self):
        self._save_hierarchy_config()
        self._save_graph_config()

    @decorators.notify_user
    def _load_config(self):
        self._load_hierarchy_config()
        self._load_graph_config()

    @decorators.notify_user
    def _create_guides(self):
        self.controller.create_guides()

    @decorators.notify_user
    def _create_base_joints(self):
        self.controller.create_base_joints()

    @decorators.notify_user
    def _create_skin_joints(self):
        self.controller.create_skin_joints()

    @decorators.notify_user
    def _create_controllers(self):
        self.controller.create_controllers()

    @decorators.notify_user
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
            LOGGER.debug('limb_type: {}'.format(limb_type))
            self._limb_type_combo_box.addItem(str(limb_type))

    def get_nodes(self):
        return self.graph.get_nodes()
