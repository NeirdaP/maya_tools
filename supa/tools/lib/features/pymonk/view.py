"""Automonk View."""
from qtpy import QtWidgets
from supa.tools.lib.py_tools.qt import dockable_ui
from supa.tools.lib.py_tools.qt import smart_widgets as sw
from .view_bank import buttons, char_editor, graph as graph_module
from .view_bank import limb_editor as lb_ed, presets, selected_limbs_label

print '(module) {}'.format(__name__)


class View(dockable_ui.DockableUi):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'PyMonk - Python Autorig - by Simon Reynaud @ SupamonkS'

    def __init__(self, controller, *args, **kwargs):
        """Create and Automonk View instance."""
        super(View, self).__init__(*args, **kwargs)

        self.controller = controller

        self.setWindowIcon(sw.SmartIcon('pymonk'))

        # Qt Interface
        layout = QtWidgets.QVBoxLayout()

        # Character Panel #####################################################
        select_layout = QtWidgets.QGridLayout()
        select_layout.setContentsMargins(0, 0, 0, 0)
        for i, stretch in enumerate([0, 100, 0]):
            select_layout.setColumnStretch(i, stretch)

        # selected_char_label = QtWidgets.QLabel('Character')
        self.chars_combo_box = QtWidgets.QComboBox()
        self.chars_combo_box.activated[unicode].connect(self._draw_char)

        create_char_btn = buttons.GreenButton(
            self._create_char, icon='plus')

        # select_layout.addWidget(selected_char_label, 0, 0)
        select_layout.addWidget(self.chars_combo_box, 0, 1)
        select_layout.addWidget(create_char_btn, 0, 2)
        #######################################################################

        # Character Edit ######################################################
        self.char_edit_widget = QtWidgets.QWidget()
        self.char_edit_widget.setEnabled(False)
        edit_layout = QtWidgets.QGridLayout()
        edit_layout.setContentsMargins(0, 0, 0, 0)
        for col, stretch in enumerate([10, 10, 50]):
            edit_layout.setColumnStretch(col, stretch)

        self.char_editor = char_editor.CharEditor(self.controller)

        # Graph Layout --------------------------------------------------------
        graph_layout = QtWidgets.QVBoxLayout()
        graph_layout.setContentsMargins(0, 0, 0, 0)
        self.graph = graph_module.GraphWidget(self.controller)
        self.selected_limbs_label = selected_limbs_label.SelectedLimbsLabel(
            self.controller)
        graph_layout.addWidget(self.graph)
        graph_layout.addWidget(self.selected_limbs_label)
        # ----------------------------------------------------------------------

        self.limb_editor = lb_ed.LimbEditor(self.controller)

        edit_layout.addWidget(self.char_editor, 0, 0)
        edit_layout.addLayout(graph_layout, 0, 1)
        edit_layout.addWidget(self.limb_editor, 0, 2)

        self.char_edit_widget.setLayout(edit_layout)
        #######################################################################

        layout.addLayout(select_layout)
        layout.addWidget(self.char_edit_widget)

        self.setLayout(layout)

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    #
    @property
    def selected_char_name(self):
        return self.chars_combo_box.currentText()

    @property
    def selected_limb_type(self):
        return self.char_editor.selected_limb_type

    @property
    def nodes_position(self):
        return self.graph.nodes_position

    @property
    def nodes_size(self):
        return self.graph.nodes_size

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    #
    def _create_char(self):
        """
        Create a new character.
        (Asset name from scene path will be used by default)
        """
        self.controller.create_char()

    def _draw_char(self):
        """Update current character from selected character in combo box."""
        self.controller.draw_char()

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    #
    def init_selected_limb_buttons(self):
        self.limb_editor.init_selected_limb_buttons()

    def update_chars_combo_box(self, chars):
        """Update character instances combo box."""
        self.chars_combo_box.clear()
        self.chars_combo_box.addItems(chars)
        self.controller.update_char_edit_widget_display()

    def update_char_edit_widget_display(self, chars):
        if chars:
            self.char_edit_widget.setEnabled(True)
        else:
            self.char_edit_widget.setEnabled(False)

    #  __     __  ___           ___           ___ ___       __   __   __
    # |  \ | /__`  |   /\  |\ |  |      |\/| |__   |  |__| /  \ |  \ /__`
    # |__/ | .__/  |  /~~\ | \|  |      |  | |___  |  |  | \__/ |__/ .__/
    #
        #  __   __        __
        # / _` |__)  /\  |__) |__|
        # \__> |  \ /~~\ |    |  |
    def draw_char(self, *args, **kwargs):
        """Draw selected Character."""
        self.graph.draw_char(*args, **kwargs)

    def get_selected_limb_instances(self):
        return self.graph.get_selected_limb_instances()

    def get_nodes(self):
        return self.graph.nodes

    def get_limb_position(self, *args, **kwargs):
        return self.graph.get_limb_position(*args, **kwargs)

    def apply_graph_config(self, *args, **kwargs):
        self.graph.apply_graph_config(*args, **kwargs)

        #  __             __      ___  __    ___  __   __
        # /  ` |__|  /\  |__)    |__  |  \ |  |  /  \ |__)
        # \__, |  | /~~\ |  \    |___ |__/ |  |  \__/ |  \
    def init_presets(self, *args, **kwargs):
        self.char_editor.init_presets(*args, **kwargs)

    def init_limb_types(self, *args, **kwargs):
        self.char_editor.init_limb_types(*args, **kwargs)

        #               __      ___  __    ___  __   __
        # |    |  |\/| |__)    |__  |  \ |  |  /  \ |__)
        # |___ |  |  | |__)    |___ |__/ |  |  \__/ |  \
    def set_current_limbs(self, selected_limbs, limbs_dict):
        self.limb_editor.set_current_limbs(selected_limbs, limbs_dict)
        self.selected_limbs_label.set_selected_limbs(selected_limbs)

    #  __   __   ___  __   ___ ___           ___ ___       __   __   __
    # |__) |__) |__  /__` |__   |      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |___ .__/ |___  |      |  | |___  |  |  | \__/ |__/ .__/
    #
    def get_preset_config(self, preset):
        return presets.PRESETS.get(preset, {})
