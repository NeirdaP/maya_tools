"""References Ui Module."""
import logging
from qtpy import QtGui, QtWidgets
from supa.tools.lib.py_tools.maya import references, selection
from supa.tools.lib.py_tools.pipe import tools
from supa.tools.lib.py_tools.qt import smart_widgets as sw


class ReferencesUi(QtWidgets.QWidget):
    """References Ui Class."""

    def __init__(self, parent=None):
        """Constructor."""
        super(ReferencesUi, self).__init__(parent=parent)

        layout = QtWidgets.QVBoxLayout()

        callbacks = (
            self._tidy_selected_asset_root_nodes,
            self._rename_selected_ref_nodes)
        for callback in callbacks:
            layout.addWidget(sw.SmartButton(callback=callback))
        layout.addStretch()
        self.setLayout(layout)

    @staticmethod
    def _tidy_selected_asset_root_nodes():
        selected_items = selection.get_selected_transforms()
        if not selected_items:
            logging.error('Please select a root item first!')
        else:
            for item in selected_items:
                tools.tidy_asset(item)

    @staticmethod
    def _rename_selected_ref_nodes():
        selected_items = selection.get_selected_transforms()
        if not selected_items:
            logging.error('Please select a root item first!')
        else:
            for item in selected_items:
                references.rename_ref_node(item)
