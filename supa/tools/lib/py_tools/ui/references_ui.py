"""References Ui Module."""
import logging
from qtpy import QtGui, QtWidgets
from supa.tools.lib.py_tools.maya import references, selection
from supa.tools.lib.py_tools.pipe import tools
from supa.tools.lib.py_tools.qt import lib, qt_tools, smart_widgets as sw
from supa.tools.lib.py_tools.qt import dialogs, extendable_model, dockable_ui


class ReferencesUi(dockable_ui.DockableUi):
    """References Ui Class."""

    ui_name = 'reference_ui'

    def __init__(self, parent=None):
        """Constructor."""
        super(ReferencesUi, self).__init__(parent=parent)

        layout = QtWidgets.QVBoxLayout()

        # Buttons -------------------------------------------------------------
        h_btn_layout = QtWidgets.QHBoxLayout()
        callbacks = (
            (self._tidy_root_nodes, 'referenced_transform'),
            (self._rename_ref_nodes_from_namespace, 'reference'))
        for callback, icon in callbacks:
            h_btn_layout.addWidget(
                sw.SmartButton(callback=callback, icon=sw.SmartIcon(icon)))
        # ---------------------------------------------------------------------

        # Reference -----------------------------------------------------------
        ref_properties_group_box = QtWidgets.QGroupBox('Reference')
        ref_layout = QtWidgets.QVBoxLayout()

        settings = (
            ('Ref Node', QtWidgets.QComboBox),
            ('Namespace', QtWidgets.QLabel),
            ('Path', QtWidgets.QLabel),
        )
        lines = []
        properties_layout = QtWidgets.QGridLayout()
        properties_layout.setColumnMinimumWidth(0, 40)
        for i, (element, widget_type) in enumerate(settings):
            label = QtWidgets.QLabel('{}:'.format(element))
            widget = widget_type()
            properties_layout.addWidget(label, i, 0)
            properties_layout.addWidget(widget, i, 1)
            lines.append(widget)
        self.ref_combo_box = lines[0]
        self.current_ns_lbl = lines[1]
        self.file_path_lbl = lines[2]

        settings = (
            ('Asset', QtWidgets.QLineEdit),
            ('Id', QtWidgets.QSpinBox),
        )
        lines = []
        edit_layout = QtWidgets.QGridLayout()
        edit_layout.setColumnStretch(0, 90)
        edit_layout.setColumnStretch(1, 10)
        for i, (element, widget_type) in enumerate(settings):
            h_layout = QtWidgets.QHBoxLayout()
            label = QtWidgets.QLabel('{}:'.format(element))
            widget = widget_type()
            lines.append(widget)
            h_layout.addWidget(label)
            h_layout.addWidget(widget)
            edit_layout.addLayout(h_layout, 0, i)
        self.asset_line, self.id_line = lines

        ref_properties_group_box.setLayout(ref_layout)
        edit_ref_button = sw.SmartButton(callback=self._edit_reference)

        ref_layout.addLayout(properties_layout)
        ref_layout.addLayout(edit_layout)
        ref_layout.addWidget(edit_ref_button)
        # ---------------------------------------------------------------------

        layout.addLayout(h_btn_layout)
        layout.addWidget(ref_properties_group_box)
        layout.addStretch()

        self.setLayout(layout)

        self._initialize()

    def _initialize(self):
        self._fill_combo_box()
        self.ref_combo_box.currentIndexChanged[unicode].connect(
            self._update_properties)
        for i in (1, 0):
            self.ref_combo_box.setCurrentIndex(i)

    def _fill_combo_box(self):
        scene_references = references.get_ref_nodes()
        for ref in scene_references:
            self.ref_combo_box.addItem(ref)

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

        asset_name, asset_id = namespace.split('_id')
        self.asset_line.setText(asset_name)
        self.id_line.setValue(int(asset_id))

    def _tidy_root_nodes(selected_items):
        """Tidy selected asset root node under a proper asset group."""
        selected_items = selection.get_selected_transforms()
        if not selected_items:
            logging.error('Please select a root item first!')
        for item in selected_items:
            tools.tidy_asset(item)

    def _rename_ref_nodes_from_namespace(selected_items):
        """Rename selected ref nodes according to their associated namespace."""
        selected_items = selection.get_selected_reference()
        if not selected_items:
            logging.error('Please select a reference item first!')
            return
        for item in selected_items:
            references.rename_ref_node(item)

    def _get_new_namespace(self):
        return '_id'.join(
            [self.asset_line.text(), str(self.id_line.value())])

    def _get_new_node_name(self):
        return '{}RN'.format(self._get_new_namespace())

    def _get_new_file_path(self):
        ref_node = self.ref_combo_box.currentText()
        asset = self.asset_line.text()
        curr_file_path = self.file_path_lbl.text()
        asset_type = tools.get_scene_info('asset_type', path=curr_file_path)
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

        self.confirm_dialog = dialogs.ConfirmDialog(message)
        if self.confirm_dialog.exec_():
            references.edit_ref(
                ref_node=curr_node_name,
                file_path=new_file_path,
                namespace=new_namespace,
                node_name=new_node_name,
            )
        else:
            logging.warning('Cancelled by user.')