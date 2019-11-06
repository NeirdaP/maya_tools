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
        print 'self.ui_name: {}'.format(self.ui_name)
        """Constructor."""
        super(ReferencesUi, self).__init__(parent=parent)

        layout = QtWidgets.QVBoxLayout()

        h_btn_layout = QtWidgets.QHBoxLayout()
        callbacks = (
            (self._tidy_root_nodes, 'referenced_transform'),
            (self._rename_ref_nodes_from_namespace, 'reference'))
        for callback, icon in callbacks:
            h_btn_layout.addWidget(
                sw.SmartButton(callback=callback, icon=sw.SmartIcon(icon)))

        self.ref_combo_box = QtWidgets.QComboBox()
        self._fill_combo_box()

        ref_properties_group_box = QtWidgets.QGroupBox('Reference Properties')

        settings = ('Current Namespace', 'File Path')
        lines = []
        v_layout = QtWidgets.QVBoxLayout()
        for element in settings:
            curr_ns_group_box = QtWidgets.QGroupBox(element)
            curr_ns_layout = QtWidgets.QVBoxLayout()
            curr_ns_layout.setContentsMargins(1, 1, 1, 1)
            line = QtWidgets.QLineEdit()
            line.setReadOnly(True)
            line.setPalette(qt_tools.CustomPalette(lib.GREY).get())
            curr_ns_layout.addWidget(line)
            curr_ns_group_box.setLayout(curr_ns_layout)
            v_layout.addWidget(curr_ns_group_box)
            lines.append(line)
        print 'lines:'
        print lines

        self.current_ns_lbl, self.file_path_lbl = lines

        ref_properties_group_box.setLayout(v_layout)

        edit_ref_group_box = QtWidgets.QGroupBox('Edit Reference')
        edit_ref_layout = QtWidgets.QVBoxLayout()
        settings = (('asset', 80), ('id', 20))
        grid_layout = QtWidgets.QGridLayout()
        line_edits = []
        for i, (element, stretch) in enumerate(settings):
            group_box = QtWidgets.QGroupBox(element.capitalize())
            element_layout = QtWidgets.QVBoxLayout()
            element_layout.setContentsMargins(1, 1, 1, 1)
            element_layout.addStretch(stretch)
            line_edit = QtWidgets.QLineEdit()
            element_layout.addWidget(line_edit)
            line_edits.append(line_edit)
            group_box.setLayout(element_layout)
            grid_layout.addWidget(group_box, 0, i)
            grid_layout.setColumnStretch(i, stretch)


        self.asset_line, self.id_line = line_edits
        self.id_line.setValidator(QtGui.QIntValidator())

        edit_ref_button = sw.SmartButton(callback=self._edit_reference)
        edit_ref_layout.addLayout(grid_layout)
        edit_ref_layout.addWidget(edit_ref_button)
        edit_ref_layout.addStretch()

        edit_ref_group_box.setLayout(edit_ref_layout)

        layout.addLayout(h_btn_layout)
        layout.addWidget(self.ref_combo_box)
        layout.addWidget(ref_properties_group_box)
        layout.addWidget(edit_ref_group_box)
        layout.addStretch()

        self.setLayout(layout)

        self._initialize()

    def _initialize(self):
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
        namespace = references.get_ref_namespace(ref_node)
        logging.info('namespace: {}'.format(namespace))
        self.current_ns_lbl.setText(namespace)

        file_path = references.get_ref_file_path(ref_node)
        logging.info('file_path: {}'.format(file_path))
        self.file_path_lbl.setText(file_path)

        asset_name, asset_id = namespace.split('_id')
        self.asset_line.setText(asset_name)
        self.id_line.setText(asset_id)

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
        return '_id'.join([self.asset_line.text(), self.id_line.text()])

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