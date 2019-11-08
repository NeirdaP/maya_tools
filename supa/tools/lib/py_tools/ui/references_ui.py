"""References Ui Module."""
import logging
from qtpy import QtCore, QtGui, QtWidgets
from supa.tools.lib.py_tools.maya import references, selection, name
from supa.tools.lib.py_tools.pipe import tools, lib as pipe_lib
from supa.tools.lib.py_tools.qt import lib, smart_widgets as sw
from supa.tools.lib.py_tools.qt import style, dockable_ui
from supa.tools.lib.ressources import ressources_manager

# reload(style)
Style = style.Style


class EditDialog(QtWidgets.QDialog):
    """Edit Dialog."""

    def __init__(
            self,
            parameters,
            *args,
            **kwargs):
        """Constructor."""
        super(EditDialog, self).__init__(*args, **kwargs)
        # self.setWindowFlags(QtCore.Qt.FramelessWindowHint)
        self.setModal(True)

        self.red = 'coral'
        self.green = 'palegreen'

        self.setStyleSheet(Style.get_style(font='bold'))

        self.layout = QtWidgets.QVBoxLayout()

        # Label
        label = QtWidgets.QLabel('You are about to edit a reference node')
        kwargs.get('curr_namespace', '')
        kwargs.get('curr_namespace', '')
        self.layout.addWidget(label)

        for label, (curr, new) in parameters:
            lbl_layout = QtWidgets.QHBoxLayout()
            title_lbl = QtWidgets.QLabel(label)
            if new != curr:
                value_lbl = QtWidgets.QLabel('{} (New)'.format(new))
                value_lbl.setStyleSheet('QLabel {color: %s}' % (self.green))
            else:
                value_lbl = QtWidgets.QLabel(new)
            lbl_layout.addWidget(title_lbl)
            lbl_layout.addWidget(value_lbl)
            self.layout.addLayout(lbl_layout)

        # Buttons
        self.buttons_widget = QtWidgets.QWidget()
        self.layout.addWidget(self.buttons_widget)

        self.buttons_layout = QtWidgets.QHBoxLayout()
        self.buttons_widget.setLayout(self.buttons_layout)

        self.accept_button = QtWidgets.QPushButton('Ok')
        self.accept_button.clicked.connect(self.accept)
        self.accept_button.setStyleSheet(
            Style.get_style(
                bg_color='green', text_color='dark grey', font='bold'))

        self.reject_button = QtWidgets.QPushButton('Cancel')
        self.reject_button.clicked.connect(self.reject)
        self.reject_button.setStyleSheet(
            Style.get_style(
                bg_color='red', text_color='dark grey', font='bold'))

        self.buttons_layout.addWidget(self.accept_button)
        self.buttons_layout.addWidget(self.reject_button)

        self.setLayout(self.layout)

        self.setWindowFlags(
            self.windowFlags() | QtCore.Qt.WindowStaysOnTopHint)


class ReferencesUi(dockable_ui.DockableUi):
    """References Ui Class."""

    ui_name = 'reference_ui'

    @staticmethod
    def _tidy_root_nodes():
        """Tidy selected asset root node under a proper asset group."""
        selected_items = selection.get_selected_transforms()
        if not selected_items:
            logging.error('Please select a root item first!')
        for item in selected_items:
            tools.tidy_asset(item)

    @staticmethod
    def _rename_ref_nodes_from_namespace():
        """Rename selected ref nodes according to their associated namespace."""
        selected_items = selection.get_selected_reference()
        if not selected_items:
            logging.error('Please select a reference item first!')
            return
        for item in selected_items:
            references.rename_ref_node(item)

    def __init__(self, parent=None):
        """Constructor."""
        super(ReferencesUi, self).__init__(parent=parent)

        self.setWindowIcon(sw.SmartIcon('reference'))

        self.auto_tidy_asset = True
        self.red = 'coral'
        self.green = 'palegreen'

        layout = QtWidgets.QVBoxLayout()

        # Reference -----------------------------------------------------------
        ref_properties_group_box = QtWidgets.QGroupBox()
        ref_layout = QtWidgets.QVBoxLayout()

        ref_nodes_layout = QtWidgets.QGridLayout()
        ref_nodes_layout.setColumnStretch(0, 100)

        self.ref_combo_box = QtWidgets.QComboBox()
        ref_nodes_layout.addWidget(self.ref_combo_box, 0, 0)

        settings = (
            (self._refresh_ref_nodes, 'refresh'),
            (self._select_ref_node, 'select')
        )
        for i, (callback, icon) in enumerate(settings):
            button = sw.SmartButton(
                callback=callback, label=False, icon=sw.SmartIcon(icon))
            ref_nodes_layout.addWidget(button, 0, i + 1)

        settings = (
            ('Ref Node', ref_nodes_layout),
            ('Namespace', QtWidgets.QLabel),
            ('Path', QtWidgets.QLabel),
            ('Asset', None),
            ('New Namespace', QtWidgets.QLabel),
            ('New Path', QtWidgets.QLabel)
        )
        lines = []
        properties_layout = QtWidgets.QGridLayout()
        properties_layout.setColumnStretch(1, 100)
        for i, (element, widget_type) in enumerate(settings):
            label = QtWidgets.QLabel('{}:'.format(element))
            properties_layout.addWidget(label, i, 0)
            if i:
                if widget_type:
                    widget = widget_type()
                    properties_layout.addWidget(widget, i, 1)
                    lines.append(widget)
            else:
                properties_layout.addLayout(widget_type , i, 1)
        self.current_ns_lbl = lines[0]
        self.file_path_lbl = lines[1]
        self.new_ns_lbl = lines[2]
        self.new_file_path_lbl = lines[3]

        settings = (
            QtWidgets.QComboBox,
            QtWidgets.QLineEdit,
            QtWidgets.QLabel,
            QtWidgets.QSpinBox)
        lines = []
        edit_layout = QtWidgets.QGridLayout()
        edit_layout.setColumnStretch(1, 80)
        edit_layout.setColumnStretch(3, 20)
        for i, widget_type in enumerate(settings):
            h_layout = QtWidgets.QHBoxLayout()
            label = QtWidgets.QLabel()
            if widget_type is QtWidgets.QLabel:
                widget = widget_type('_id')
            else:
                widget = widget_type()
                lines.append(widget)
            h_layout.addWidget(widget)
            edit_layout.addLayout(h_layout, 0, i)
        self.type_combo_box, self.asset_line, self.id_line = lines
        self.type_combo_box.addItems(pipe_lib.ASSET_TYPES)
        self.type_combo_box.currentIndexChanged[unicode].connect(
            self._update_asset_type)

        self.asset_line.textChanged.connect(self._update_asset_name)
        self.id_line.valueChanged.connect(self._update_id)

        properties_layout.addLayout(edit_layout, 3, 1)
        ref_properties_group_box.setLayout(ref_layout)

        self.edit_ref_button = sw.SmartButton(
            callback=self._edit_reference, icon=sw.SmartIcon('edit'))

        ref_layout.addLayout(properties_layout)

        ref_layout.addWidget(self.edit_ref_button)
        # ---------------------------------------------------------------------

        # Tool Buttons --------------------------------------------------------
        tools_layout = QtWidgets.QGridLayout()
        tools_label = QtWidgets.QLabel()
        tools_label.setToolTip('Tools')
        icon_path = ressources_manager.get_icon_path('tool')
        tools_pixmap = QtGui.QPixmap(icon_path)
        tools_label.setPixmap(tools_pixmap)
        tools_layout.addWidget(tools_label, 0, 0)
        callbacks = (
            (self._tidy_root_nodes, 'tidy'),
            (self._rename_ref_nodes_from_namespace, 'reference'),
            (self._list_root_nodes, 'root'))
        for i, (callback, icon) in enumerate(callbacks):
            column = i + 1
            tools_layout.addWidget(
                sw.SmartButton(callback=callback, icon=sw.SmartIcon(icon)),
                0, column)
            tools_layout.setColumnStretch(column, 33)
        # ---------------------------------------------------------------------

        layout.addWidget(ref_properties_group_box)
        layout.addLayout(tools_layout)
        layout.addStretch()

        self.setLayout(layout)

        self._initialize()

    def _initialize(self):
        self._refresh_ref_nodes()
        self.ref_combo_box.currentIndexChanged[unicode].connect(
            self._update_properties)
        for i in (1, 0):
            self.ref_combo_box.setCurrentIndex(i)

    def _check_file_path(self):
        new_file_path = self._get_new_file_path()
        logging.info('new_file_path: {}'.format(new_file_path))
        self.new_file_path_lbl.setText(new_file_path)
        state = tools.check_file(new_file_path)
        message = 'File {}exist{}.'.format(
            'does not ' * (1 - state), 's' * state)
        color = '{}'.format(self.green * state + self.red * (1 - state))
        self.new_file_path_lbl.setStyleSheet("QLabel{color: %s}" % (color))
        self.new_file_path_lbl.setToolTip(message)
        logging.info(message)
        return state

    def _check_namespace(self):
        new_namespace = self._get_new_namespace()
        logging.info('new_namespace: {}'.format(new_namespace))
        self.new_ns_lbl.setText(new_namespace)
        state = 1 - name.check_namespace(new_namespace)
        message = 'Namespace {} exist{}.'.format(
            'does not' * state + 'already' * (1 - state), 's' * (1 - state))
        color = '{}'.format(self.green * state + self.red * (1 - state))
        self.new_ns_lbl.setStyleSheet("QLabel{color: %s}" % (color))
        self.new_ns_lbl.setToolTip(message)
        logging.info(message)
        return state

    def _update_button_state(self):
        valid_path = self._check_file_path()
        valid_namespace = self._check_namespace()
        error = False
        if not self._check_file_path():
            logging.error('New file_path is not valid.')
            error = True
        if not self._check_namespace():
            logging.error('New namespace is not valid')
            error = True
        if error:
            self.edit_ref_button.setEnabled(False)
            return
        else:
            logging.info('Both file path and namespace are valid.')
            self.edit_ref_button.setEnabled(True)

    def _update_asset_name(self, asset_name):
        logging.info('asset_name is now: {}'.format(asset_name))
        self._update_button_state()

    def _update_asset_type(self, asset_type):
        logging.info('asset_type is now: {}'.format(asset_type))
        self._update_button_state()

    def _update_id(self, value):
        logging.info('asset_id is now: {}'.format(value))
        self._update_button_state()

    def _refresh_ref_nodes(self):
        """Refresh Reference Nodes."""
        scene_references = references.get_ref_nodes()
        self.ref_combo_box.clear()
        for ref in scene_references:
            self.ref_combo_box.addItem(sw.SmartIcon('reference'), ref)

    def _select_ref_node(self):
        """Select Ref Node."""
        selection.select_items([self.ref_combo_box.currentText()])

    def _list_root_nodes(self):
        ref_node = self.ref_combo_box.currentText()
        root_nodes = references.get_ref_root_nodes(ref_node)
        plural = False
        if root_nodes:
            if len(root_nodes):
                plural = True
        logging.info(
            "Reference '{}' has {} root node{}:".format(
                ref_node, len(root_nodes), plural * 's'))
        for root_node in root_nodes:
            logging.info('{}- {}'.format(root_node))


    def _get_asset_from_ref(self):
        ref_node = self.ref_combo_box.currentText()
        file_path = references.get_ref_file_path(ref_node)
        asset = tools.get_scene_info('asset', path=file_path)
        return asset

    def _update_properties(self, ref_node):
        # self.ref_node_lbl.setText(ref_node)

        namespace = references.get_ref_namespace(ref_node)
        logging.info('namespace: {}'.format(namespace))
        self.current_ns_lbl.setText(namespace)

        file_path = references.get_ref_file_path(ref_node)
        logging.info('file_path: {}'.format(file_path))
        self.file_path_lbl.setText(file_path)

        asset_type = tools.get_scene_info('asset_type', path=file_path)
        self.type_combo_box.setCurrentIndex(
            pipe_lib.ASSET_TYPES.index(asset_type))

        asset_name, asset_id = namespace.split('_id')
        self.asset_line.setText(asset_name)
        self.id_line.setValue(int(asset_id))

    def _get_new_namespace(self):
        return '_id'.join(
            [self.asset_line.text(), str(self.id_line.value())])

    def _get_new_node_name(self):
        return '{}RN'.format(self._get_new_namespace())

    def _get_new_file_path(self):
        ref_node = self.ref_combo_box.currentText()
        asset = self.asset_line.text()
        curr_file_path = self.file_path_lbl.text()
        asset_type = self.type_combo_box.currentText()
        new_file_path = tools.get_asset_file_path(asset, asset_type=asset_type)
        logging.info('new_file_path:{}'.format(new_file_path))
        return new_file_path

    def _edit_reference(self):
        """Replace selected reference with given Asset and Id."""
        curr_node_name = self.ref_combo_box.currentText()
        new_node_name = self._get_new_node_name()
        logging.info('curr_node_name: {}'.format(curr_node_name))
        logging.info('new_node_name: {}'.format(new_node_name))

        curr_file_path = self.file_path_lbl.text()
        new_file_path = self._get_new_file_path()
        logging.info('curr_file_path: {}'.format(curr_file_path))
        logging.info('new_file_path: {}'.format(new_file_path))

        curr_asset_type = tools.get_scene_info(
            'asset_type', path=curr_file_path)
        new_asset_type = tools.get_scene_info(
            'asset_type', path=new_file_path)

        current_namespace = self.current_ns_lbl.text()
        new_namespace = self._get_new_namespace()
        logging.info('current_namespace: {}'.format(current_namespace))
        logging.info('new_namespace: {}'.format(new_namespace))

        message = (
            "You are about to replace reference node '{}' with:"
            "\nnode_name: {}"
            "\nfile_path: {}"
            "\nnamespace: {}"
            "\n Do you want to continue?"
            .format(curr_node_name, new_node_name, new_file_path, new_namespace)
        )

        parameters = [
            ('Node name', (curr_node_name, new_node_name)),
            ('Namespace', (current_namespace, new_namespace)),
            ('File Path', (curr_file_path, new_file_path))]
        self.confirm_dialog = EditDialog(parameters)
        if self.confirm_dialog.exec_():
            new_ref_node = references.edit_ref(
                ref_node=curr_node_name,
                file_path=new_file_path,
                namespace=new_namespace,
                node_name=new_node_name,
            )
            if self.auto_tidy_asset:
                root_nodes = references.get_ref_root_nodes(new_ref_node)
                for root_node in root_nodes:
                    tools.tidy_asset(root_node)
        else:
            logging.warning('Cancelled by user.')
