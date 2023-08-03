from smks_core.logging import LOGGER
from qtpy import QtWidgets
from supa.lib.py_tools.qt.dialogs.maya_dialogs import MayaDockableDialog
from supa.lib.py_tools.qt import holders, smart_widgets as sw
from smks_core.utils.maya import selection
from smks_core.utils.python import list_tools


class ListsDialog(MayaDockableDialog):
    ui_name = 'Shaders_Dialog'

    def __init__(self, parent=None):
        super(ListsDialog, self).__init__(parent=parent)

        self.setLayout(QtWidgets.QVBoxLayout())

        grid_layout = QtWidgets.QGridLayout()
        self.list1_holder = holders.SmartHolder(
            label='list1', item_type='item', multi=True)
        self.list2_holder = holders.SmartHolder(
            label='list2', item_type='item', multi=True)
        self.items1_wid = QtWidgets.QListWidget()
        self.items2_wid = QtWidgets.QListWidget()

        grid_layout.addWidget(self.list1_holder, 0, 0)
        grid_layout.addWidget(self.list2_holder, 0, 1)
        grid_layout.addWidget(self.items1_wid, 1, 0)
        grid_layout.addWidget(self.items2_wid, 1, 1)
        grid_layout.addWidget(sw.SmartButton(self._select_items1), 2, 0)
        grid_layout.addWidget(sw.SmartButton(self._select_items2), 2, 1)

        self.layout().addLayout(grid_layout)
        self.layout().addWidget(sw.SmartButton(self._compare_lists))

    @property
    def list1(self):
        return self.list1_holder.get()

    @property
    def list2(self):
        return self.list2_holder.get()

    def _select_items1(self):
        """Select items listed in the list above."""
        selection.select_items(list(self.items1_wid.items()))

    def _select_items2(self):
        """Select items listed in the list above."""
        selection.select_items(list(self.items2_wid.items()))

    def _compare_lists(self):
        """
        Compare the gwo given selection lists to identify mismatching items
        among them.
        """
        mismatching_items = list_tools.get_mismatching_items(
            self.list1, self.list2)
        LOGGER.info('mismatching_items: {}'.format(mismatching_items))
