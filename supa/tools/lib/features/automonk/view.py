"""Automonk View."""
from qtpy import QtWidgets
from supa.tools.lib.py_tools.qt import dockable_ui
from supa.tools.lib.py_tools.qt import smart_widgets as sw
from .view_bank import buttons, char_editor, graph as graph_module
from .view_bank import lib, limb_editor as lb_ed, selected_limbs_label

print '(module) {}'.format(__name__)


class View(dockable_ui.DockableUi):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'AutomonkView'

    def __init__(self, controller, *args, **kwargs):
        """Create and Automonk View instance."""
        super(View, self).__init__(*args, **kwargs)

        self.controller = controller

        self.setWindowIcon(sw.SmartIcon('automonk_view'))

        # Qt Interface
        layout = QtWidgets.QVBoxLayout()

        # Character Panel #####################################################
        select_layout = QtWidgets.QGridLayout()
        for i, stretch in enumerate([0, 100, 0]):
            select_layout.setColumnStretch(i, stretch)

        selected_char_label = QtWidgets.QLabel('Character')
        self.chars_combo_box = QtWidgets.QComboBox()
        self.chars_combo_box.activated[unicode].connect(
            self._set_selected_char)

        create_char_btn = buttons.AddButton(self._create_char)

        select_layout.addWidget(selected_char_label, 0, 0)
        select_layout.addWidget(self.chars_combo_box, 0, 1)
        select_layout.addWidget(create_char_btn, 0, 2)
        #######################################################################

        # Character Edit ######################################################
        self.char_edit_widget = QtWidgets.QWidget()
        self.char_edit_widget.setEnabled(False)
        edit_layout = QtWidgets.QHBoxLayout()
        edit_layout.setContentsMargins(0, 0, 0, 0)

        # Graph Layout --------------------------------------------------------
        graph_layout = QtWidgets.QVBoxLayout()

        self.selected_limbs_label = selected_limbs_label.SelectedLimbsLabel(
            self.controller)

        widgets = []
        for widget in (
                char_editor.CharEditor,
                graph_module.GraphWidget,
                lb_ed.LimbEditor):
            new_widget = widget(self.controller)
            widgets.append(new_widget)
        self.char_editor, self.graph, self.limb_editor = widgets

        graph_layout.addWidget(self.graph)
        graph_layout.addWidget(self.selected_limbs_label)
        # ----------------------------------------------------------------------

        edit_layout.addWidget(self.char_editor)
        edit_layout.addLayout(graph_layout)
        edit_layout.addWidget(self.limb_editor)

        self.char_edit_widget.setLayout(edit_layout)
        #######################################################################

        layout.addLayout(select_layout)
        layout.addWidget(self.char_edit_widget)

        self.setLayout(layout)

    # Private Methods #########################################################
    def _create_char(self):
        """
        Create a new character.
        (Asset name from scene path will be used by default)
        """
        self.controller.create_char()

    def _set_selected_char(self):
        """Update current character from selected character in combo box."""
        self.controller.draw_char()

    # Public Methods ##########################################################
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

    def get_nodes_position(self):
        return self.graph.get_nodes_position()

    def get_selected_char_name(self):
        return self.chars_combo_box.currentText()

    # Graph methods ----------------------------------------------------------
    def draw_char(self, *args, **kwargs):
        """Draw selected Character."""
        self.graph.draw_char(*args, **kwargs)

    def get_selected_limb_instances(self):
        return self.graph.get_selected_limb_instances()

    # Char Editor methods -----------------------------------------------------
    def init_presets(self, *args, **kwargs):
        self.char_editor.init_presets(*args, **kwargs)

    def init_limb_types(self, *args, **kwargs):
        self.char_editor.init_limb_types(*args, **kwargs)

    def get_selected_limb_type(self):
        return self.char_editor.get_selected_limb_type()

    def get_nodes(self):
        return self.graph.nodes

    # Limb Editor methods -----------------------------------------------------
    def set_current_limbs(self, selected_limbs, limbs_dict):
        self.limb_editor.set_current_limbs(selected_limbs, limbs_dict)
        self.selected_limbs_label.set_selected_limbs(selected_limbs)

    def apply_graph_config(self, *args, **kwargs):
        self.graph.apply_graph_config(*args, **kwargs)

    def get_preset_config(self, preset):
        return lib.PRESETS.get(preset, {})
