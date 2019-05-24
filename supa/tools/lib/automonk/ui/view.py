import logging
from qtpy import QtGui, QtCore, QtWidgets
from supa.tools.lib.py_tools.ui.templates import dockable_ui
from supa.tools.lib.py_tools.qt import dialogs
from supa.tools.lib.py_tools.automonk.ui import graph as graph_module
reload(dockable_ui)
reload(dialogs)
reload(graph_module)


class AutomonkView(dockable_ui.DockableUi):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'automonk_ui'

    def __init__(self, controller, parent=None):

        logger = logging.getLogger('|')
        logger.setLevel(logging.INFO)

        self.controller = controller
        logger.debug(
            'self.controller: {}'.format(self.controller))

        logger.debug('parent: {}'.format(parent))

        # Delete any previous instances that is detected.
        # (Do this before parenting self to main window!)
        self.delete_instances()
        super(AutomonkView, self).__init__(parent)

        # Qt Interface
        layout = QtWidgets.QVBoxLayout()

        # Character Select ####################################################
        character_select_widget = QtWidgets.QWidget()
        select_layout = QtWidgets.QHBoxLayout()

        selected_character_label = QtWidgets.QLabel('Character')
        self.characters_combo_box = QtWidgets.QComboBox()
        self.characters_combo_box.currentIndexChanged[unicode].connect(
            self.characters_combo_box_current_text_changed)
        create_character_button = QtWidgets.QPushButton('Create Character')
        create_character_button.clicked.connect(
            self._create_character_button_clicked)

        select_layout.addWidget(selected_character_label)
        select_layout.addWidget(self.characters_combo_box)
        select_layout.addWidget(create_character_button)
        character_select_widget.setLayout(select_layout)

        # Character Edit ######################################################
        self.character_edit_widget = QtWidgets.QWidget()
        edit_layout = QtWidgets.QHBoxLayout()

        # Controls ------------------------------------------------------------
        controls_widget = QtWidgets.QWidget()
        controls_layout = QtWidgets.QVBoxLayout()
        controls_layout.setContentsMargins(0, 0, 0, 0)

        # Add Limb Function
        add_limb_layout = QtWidgets.QHBoxLayout()
        self.new_limb_type_combo_box = QtWidgets.QComboBox()

        add_limb_button = QtWidgets.QPushButton('Add Limb')
        add_limb_button.clicked.connect(self._add_limb_button_clicked)
        add_limb_button.setToolTip(
            'Add a new limb child, of selected type, to the last selected limb'
            ' in the graph view')
        add_limb_layout.addWidget(self.new_limb_type_combo_box)
        add_limb_layout.addWidget(add_limb_button)

        # Reparent Limb Function
        selected_limbs_layout = QtWidgets.QVBoxLayout()

        last_selected_limb_layout = QtWidgets.QHBoxLayout()
        self.selected_nodes_amount_label = QtWidgets.QLabel()
        label = QtWidgets.QLabel('Last selected limb:')
        self.last_selected_node_button = QtWidgets.QPushButton()
        self.last_selected_node_button.setDisabled(True)

        selected_limbs_layout.addWidget(self.selected_nodes_amount_label)
        last_selected_limb_layout.addWidget(label)
        last_selected_limb_layout.addWidget(self.last_selected_node_button)
        selected_limbs_layout.addLayout(last_selected_limb_layout)

        parent_button = QtWidgets.QPushButton('Parent Limbs')
        parent_button.setToolTip(
            'Parent every selected limb to the last selected limb')
        parent_button.clicked.connect(self._parent_button_clicked)

        print_char_dict_button = QtWidgets.QPushButton('Print Char Dict')
        print_char_dict_button.clicked.connect(
            self._print_char_dict_button_clicked)

        controls_layout.addLayout(selected_limbs_layout)
        controls_layout.addLayout(add_limb_layout)
        controls_layout.addWidget(parent_button)
        controls_layout.addWidget(print_char_dict_button)
        controls_layout.addStretch()
        controls_widget.setLayout(controls_layout)

        # View ----------------------------------------------------------------
        self.graph = graph_module.GraphWidget(self.controller)
        edit_layout.addWidget(controls_widget)
        edit_layout.addWidget(self.graph)
        self.character_edit_widget.setLayout(edit_layout)
        layout.addWidget(character_select_widget)
        layout.addWidget(self.character_edit_widget)
        self.setLayout(layout)
        self._initialize()

    def _initialize(self):
        self.update_characters_combo_box()
        self.update_new_limb_type_combo_box()
        self.set_selected_limbs([], [])

    def update_characters_combo_box(self):
        characters = self.controller.get_characters()
        self.characters_combo_box.clear()
        if characters:
            for character in characters:
                self.characters_combo_box.addItem(character)
        self._update_character_edit_widget_display()

    def update_new_limb_type_combo_box(self):
        limb_types = self.controller.get_limb_types()
        if limb_types:
            for limb_type in limb_types:
                self.new_limb_type_combo_box.addItem(limb_type)

    def _update_character_edit_widget_display(self):
        characters = self.controller.get_characters()
        if characters:
            self.character_edit_widget.setEnabled(True)
        else:
            self.character_edit_widget.setEnabled(False)

    # QPushButton clicked callbacks -------------------------------------------
    def _add_limb_button_clicked(self):
        selected_limb_instances = self.graph.get_selected_limb_instances()
        if not len(selected_limb_instances):
            logger = logging.getLogger(':')
            logger.setLevel(logging.INFO)
            logger.error("Please select a limb to add the new limb to.")
            return False
        new_limb_type = self.new_limb_type_combo_box.currentText()
        self.controller.add_limb(new_limb_type)

    def _parent_button_clicked(self):
        selected_limbs = self.graph.get_selected_limb_instances()
        if len(selected_limbs) < 2:
            logger = logging.getLogger(':')
            logger.error('Please Select at least two limbs')
            return False
        self.controller.parent_limb(
            child_limbs=selected_limbs[:-1], parent_limb=selected_limbs[-1])

    def _create_character_button_clicked(self):
        name_dialog = dialogs.NameInputDialog(parent=self)
        if name_dialog.exec_():
            character_name = name_dialog.textValue()
            self.controller.create_character(character_name)

    def _print_char_dict_button_clicked(self):
        self.draw_character()
    # --------------------------------------------------------------------------

    def get_selected_character(self):
        return self.characters_combo_box.currentText()

    def characters_combo_box_current_text_changed(self):
        selected_character = self.get_selected_character()
        self.graph.char_name = selected_character
        self.graph.draw_character(selected_character)

    def draw_character(self):
        self.graph.draw_character(self.get_selected_character())

    def set_selected_limbs(self, selected_limbs_name, selected_limbs_color):
        logger = logging.getLogger('set_selected_limbs')
        logger.setLevel(logging.DEBUG)
        logger.debug('selected_limbs_name: {}'.format(selected_limbs_name))
        amount = 0
        plural = ''
        if selected_limbs_name:
            amount = len(selected_limbs_name)
            if amount > 1:
                plural = 's'
            self.last_selected_node_button.setText(
                str(selected_limbs_name[-1]))
            palette = QtGui.QPalette()

            # q_color = QtGui.QColor(
            #     self.graph.get_q_color(selected_limbs_color[-1]))
            # palette.setColor(QtGui.QPalette.WindowText, QtCore.Qt.black)
            # palette.setColor(QtGui.QPalette.Background, q_color.lighter(200))
            logger.debug(
                'Setting styleSheet color: {}'.format(
                    selected_limbs_color[-1]))
            self.last_selected_node_button.setStyleSheet(
                'background-color: {}; color: black'.format(
                    selected_limbs_color[-1]))
            self.last_selected_node_button.setPalette(palette)
        else:
            self.last_selected_node_button.setText('')
            self.last_selected_node_button.setStyleSheet('')
        self.selected_nodes_amount_label.setText(
            '{} limb{} selected'.format(amount, plural))
        self.selected_nodes_amount_label.setToolTip(
            '\n'.join(selected_limbs_name))
        palette = QtGui.QPalette()
        palette.setColor(QtGui.QPalette.WindowText, QtGui.QColor(230, 100, 0))
        self.selected_nodes_amount_label.setPalette(palette)
