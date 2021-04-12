from qtpy import QtWidgets, QtCore
from supa.lib.py_tools.qt.dialogs._abstract_dialogs import MayaDockableDialog,
from supa.lib.py_tools.qt import smart_widgets as sw
from supa.lib.py_tools.qt import decorators
from smks_core.utils.maya import references


class CustomList(QtWidgets.QListWidget):
    def __init__(self, parent=None):
        """Constructor."""
        super(CustomList, self).__init__(parent=parent)

    # subclassed methods
    def sizeHint(self):
        size = QtCore.QSize()
        # initial_size_hint = super(QtWidgets.QListWidget, self).sizeHint()
        # size.setHeight(initial_size_hint.height())
        size.setWidth(self.sizeHintForColumn(0))
        size.setHeight(self.sizeHintForRow(-1))
        return size


class View(MayaDockableDialog):
    """Build Rigging Panel."""

    ui_name = 'Ref_Manager'

    def __init__(self, controller, model, parent=None):
        """Constructor."""
        super(View, self).__init__(parent=parent)
        self.setWindowIcon(sw.SmartIcon('reference'))

        self.controller = controller

        # Update Model --------------------------------------------------------
        self.model = model

        self.setLayout(QtWidgets.QHBoxLayout())
        # for column, stretch in enumerate([95, 5]):
        #     self.layout().setColumnStretch(column, stretch)

        properties_layout = QtWidgets.QVBoxLayout()

        self.list_view = CustomList()
        self.list_view.currentTextChanged.connect(self._update_ref_properties)

        rename_group = QtWidgets.QGroupBox('Rename')
        sr_grid_layout = QtWidgets.QGridLayout()
        rename_group.setLayout(QtWidgets.QVBoxLayout())

        self.namespace_display = QtWidgets.QLabel('')
        self.namespace_display.setStyleSheet(
            'QLabel {color: lime; font: bold}')
        self.namespace_display.setAlignment(QtCore.Qt.AlignCenter)

        namespace_group = QtWidgets.QGroupBox('Namespace')
        namespace_group.setLayout(QtWidgets.QVBoxLayout())
        namespace_group.layout().addWidget(self.namespace_display)

        namespace_layout = QtWidgets.QHBoxLayout()
        namespace_layout.addStretch()
        namespace_layout.addWidget(namespace_group)
        namespace_layout.addStretch()
        # rename_group.layout().addWidget(self.namespace_display, 0, 1)

        line_edits = []
        for col, field in enumerate(['Search', 'Replace']):
            field_layout = QtWidgets.QHBoxLayout()
            field_layout.addWidget(QtWidgets.QLabel(field))
            line_edit = QtWidgets.QLineEdit()
            field_layout.addWidget(line_edit)
            line_edits.append(line_edit)
            sr_grid_layout.addLayout(field_layout, 0, col)
            rename_group.layout().addLayout(sr_grid_layout)
        self.search_line, self.replace_line = line_edits

        refresh_btn = sw.SmartButton(
            self._refresh, icon=sw.SmartIcon('refresh'))
        rename_btn = sw.SmartButton(
            self._rename_ref, icon=sw.SmartIcon('rename'))

        rename_group.layout().addWidget(rename_btn)

        for _ in (namespace_group, rename_group):
            properties_layout.addWidget(_)

        v_layout = QtWidgets.QVBoxLayout()
        v_layout.addWidget(self.list_view)
        v_layout.addWidget(refresh_btn)

        self.layout().addLayout(v_layout)
        self.layout().addLayout(properties_layout)

        self._initialize()

    # Properties
    @property
    def ref_nodes(self):
        return references.get_references(2)

    @property
    def selected_items(self):
        return self.list_view.selectedItems()

    @property
    def selected_refs(self):
        refs = []
        for item in self.selected_items:
            refs.append(item.text())
        return refs

    @property
    def selected_ref(self):
        if self.selected_refs:
            return self.selected_refs[0]
        return ''

    @staticmethod
    def selected_ref_namespace(ref_node):
        if ref_node:
            return references.get_ref_namespace(ref_node)
        return ''

    @property
    def search(self):
        return self.search_line.text()

    @property
    def replace(self):
        return self.replace_line.text()

    # Private methods
    def _initialize(self):
        self._refresh()

    def _update_ref_properties(self, text):
        self.namespace_display.setText(self.selected_ref_namespace(text))

    @decorators.notify_user
    def _rename_ref(self):
        """
        Rename a selected reference node and associated namespace through
        search and replace method.
        """
        if not self.selected_refs:
            raise RuntimeError(
                'Please select a reference from the list first.')
        if len(self.selected_refs) > 1:
            raise RuntimeError(
                'Please select only one reference at a time for rename '
                'operations.')
        if not self.search:
            raise RuntimeError(
                'Please Specify at least a search string to rename selected '
                'reference.')
        references.rename_reference(
            self.selected_ref, self.search, self.replace)
        self._refresh()

    def _refresh(self):
        self.list_view.clear()
        self.list_view.addItems(self.ref_nodes)
        self.list_view.setMinimumWidth(self.list_view.sizeHintForColumn(0) + 5)
