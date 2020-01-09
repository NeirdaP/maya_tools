import logging
from qtpy import QtGui, QtWidgets
from supa.tools.lib.py_tools.qt import dockable_ui, dialogs
from supa.tools.lib.py_tools.qt import smart_widgets as sw
from . import graph as graph_module


class AutomonkView(dockable_ui.DockableUi):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'Automonk'

    def __init__(self, controller, parent=None):
        """Create and AutomonkView instance."""
        logging.debug('parent: {}'.format(parent))

        super(AutomonkView, self).__init__(parent)

        self.controller = controller

        logging.debug(
            'self.controller: {}'.format(self.controller))

        # Qt Interface
        layout = QtWidgets.QVBoxLayout()

        # Character Select ####################################################
        select_layout = QtWidgets.QGridLayout()
        for i, stretch in enumerate([10, 80, 10]):
            select_layout.setColumnStretch(i, stretch)

        selected_char_label = QtWidgets.QLabel('Character')
        self.char_combo_box = QtWidgets.QComboBox()
        self.char_combo_box.currentIndexChanged[unicode].connect(
            self._update_current_char)

        create_char_btn = sw.SmartButton(
            self._create_new_char)

        select_layout.addWidget(selected_char_label, 0, 0)
        select_layout.addWidget(self.char_combo_box, 0, 1)
        select_layout.addWidget(create_char_btn, 0, 2)

        # Character Edit ######################################################
        self.char_edit_widget = QtWidgets.QWidget()
        edit_layout = QtWidgets.QHBoxLayout()

        # Controls ------------------------------------------------------------
        controls_widget = QtWidgets.QWidget()
        controls_layout = QtWidgets.QVBoxLayout()
        controls_layout.setContentsMargins(0, 0, 0, 0)

        # Add Limb Function
        add_limb_layout = QtWidgets.QHBoxLayout()
        self.new_limb_type_combo_box = QtWidgets.QComboBox()

        add_limb_btn = sw.SmartButton(self._add_limb)
        add_limb_layout.addWidget(self.new_limb_type_combo_box)
        add_limb_layout.addWidget(add_limb_btn)

        # Reparent Limb Function
        selected_limbs_layout = QtWidgets.QVBoxLayout()

        last_selected_limb_layout = QtWidgets.QHBoxLayout()
        self.selected_nodes_amount_label = QtWidgets.QLabel()
        label = QtWidgets.QLabel('Last selected limb:')
        self.last_selected_node_btn = QtWidgets.QPushButton()
        self.last_selected_node_btn.setDisabled(True)

        selected_limbs_layout.addWidget(self.selected_nodes_amount_label)
        last_selected_limb_layout.addWidget(label)
        last_selected_limb_layout.addWidget(self.last_selected_node_btn)
        selected_limbs_layout.addLayout(last_selected_limb_layout)

        parent_btn = QtWidgets.QPushButton('Parent Limbs')
        parent_btn.setToolTip(
            'Parent every selected limb to the last selected limb')
        parent_btn.clicked.connect(self._parent_btn_clicked)

        print_char_dict_btn = sw.SmartButton(self._print_char_dict)

        controls_layout.addLayout(selected_limbs_layout)
        controls_layout.addLayout(add_limb_layout)
        controls_layout.addWidget(parent_btn)
        controls_layout.addWidget(print_char_dict_btn)
        controls_layout.addStretch()
        controls_widget.setLayout(controls_layout)

        # View ----------------------------------------------------------------
        self.graph = graph_module.GraphWidget(self.controller)
        edit_layout.addWidget(controls_widget)
        edit_layout.setContentsMargins(0, 0, 0, 0)
        edit_layout.addWidget(self.graph)
        self.char_edit_widget.setLayout(edit_layout)

        layout.addLayout(select_layout)
        layout.addWidget(self.char_edit_widget)

        self.setLayout(layout)

        self._initialize()

    def _update_chars(self):
        """Update character instances combo box."""
        chars = self.controller.get_chars()
        self.char_combo_box.clear()
        if chars:
            for char in chars:
                self.char_combo_box.addItem(char)
        self._update_char_edit_widget_display()

    def _update_limb_types(self):
        """Update new limb valid types."""
        limb_types = self.controller.get_limb_types()
        if limb_types:
            for limb_type in limb_types:
                self.new_limb_type_combo_box.addItem(limb_type)

    def set_current_limb(self, selected_limbs_name, selected_limbs_color):
        logging.debug('selected_limbs_name: {}'.format(selected_limbs_name))
        amount = 0
        plural = ''
        if selected_limbs_name:
            amount = len(selected_limbs_name)
            if amount > 1:
                plural = 's'
            self.last_selected_node_btn.setText(
                str(selected_limbs_name[-1]))
            palette = QtGui.QPalette()

            # q_color = QtGui.QColor(
            #     self.graph.get_q_color(selected_limbs_color[-1]))
            # palette.setColor(QtGui.QPalette.WindowText, QtCore.Qt.black)
            # palette.setColor(QtGui.QPalette.Background, q_color.lighter(200))
            logging.debug(
                'Setting styleSheet color: {}'.format(
                    selected_limbs_color[-1]))
            self.last_selected_node_btn.setStyleSheet(
                'background-color: {}; color: black'.format(
                    selected_limbs_color[-1]))
            self.last_selected_node_btn.setPalette(palette)
        else:
            self.last_selected_node_btn.setText('')
            self.last_selected_node_btn.setStyleSheet('')
        self.selected_nodes_amount_label.setText(
            '{} limb{} selected'.format(amount, plural))
        self.selected_nodes_amount_label.setToolTip(
            '\n'.join(selected_limbs_name))
        palette = QtGui.QPalette()
        palette.setColor(QtGui.QPalette.WindowText, QtGui.QColor(230, 100, 0))
        self.selected_nodes_amount_label.setPalette(palette)

    def _initialize(self):
        self._update_chars()
        self._update_limb_types()
        self.set_current_limb([], [])

    def _update_char_edit_widget_display(self):
        chars = self.controller.get_chars()
        if chars:
            self.char_edit_widget.setEnabled(True)
        else:
            self.char_edit_widget.setEnabled(False)

    # QPushButton clicked callbacks -------------------------------------------
    def _add_limb(self):
        """
        Add a new limb child, of selected type, to the last selected limb
        in the graph view
        """
        selected_limb_instances = self.graph.get_selected_limb_instances()
        if not len(selected_limb_instances):
            logging.setLevel(logging.INFO)
            logging.error("Please select a limb to add the new limb to.")
            return False
        new_limb_type = self.new_limb_type_combo_box.currentText()
        self.controller.add_limb(new_limb_type)

    def _parent_btn_clicked(self):
        selected_limbs = self.graph.get_selected_limb_instances()
        if len(selected_limbs) < 2:
            logging.error('Please Select at least two limbs')
            return False
        self.controller.parent_limb(
            child_limbs=selected_limbs[:-1], parent_limb=selected_limbs[-1])

    def _create_new_char(self):
        """Create a new char instance."""
        asset = self.controller.get_asset()
        name_dialog = dialogs.NameInputDialog(name=asset, parent=self)
        if name_dialog.exec_():
            self.controller.create_char(name_dialog.textValue())

    def _get_selected_char(self):
        return self.char_combo_box.currentText()

    def draw_char(self):
        self.graph.draw_char(self._get_selected_char())

    def _print_char_dict(self):
        """Print Character's config Dict"""
        self.draw_char()
    # --------------------------------------------------------------------------

    def _update_current_char(self):
        """Update current character from selected character in combo box."""
        self.graph.char_name = self._get_selected_char()
        self.draw_char()
