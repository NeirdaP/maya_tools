"""References Ui Module."""
import logging
from qtpy import QtGui, QtWidgets
from supa.tools.lib.py_tools.maya import references, selection
from supa.tools.lib.py_tools.pipe import tools
from supa.tools.lib.py_tools.qt import smart_widgets as sw
from supa.tools.lib.py_tools.qt import extendable_model, dockable_ui


class ReferencesUi(dockable_ui.DockableUi):
    """References Ui Class."""

    ui_name = 'reference_ui'

    def __init__(self, parent=None):
        print 'self.ui_name: {}'.format(self.ui_name)
        """Constructor."""
        super(ReferencesUi, self).__init__(parent=parent)

        layout = QtWidgets.QVBoxLayout()

        callbacks = (
            (self._tidy_root_nodes, 'referenced_transform'),
            (self._rename_ref_nodes, 'reference'))
        for callback, icon in callbacks:
            layout.addWidget(
                sw.SmartButton(callback=callback, icon=sw.SmartIcon(icon)))

        combo_box = QtWidgets.QComboBox()
        layout.addwidget(combo_box)
        layout.addStretch()
        self.setLayout(layout)

    def on_selection(func):
        """Decorator that checks selection first."""
        def wrapper(*args, **kwargs):
            selected_items = selection.get_selected_transforms()
            if not selected_items:
                logging.error('Please select a root item first!')
            return func(selected_items)
        wrapper.__name__ = func.__name__
        wrapper.__doc__ = func.__doc__
        return wrapper

    def on_selected_references(func):
        """Decorator that checks selection first."""
        def wrapper(*args, **kwargs):
            selected_items = selection.get_selected_reference()
            if not selected_items:
                logging.error('Please select a reference item first!')
            return func(selected_items)
        wrapper.__name__ = func.__name__
        wrapper.__doc__ = func.__doc__
        return wrapper

    @on_selection
    def _tidy_root_nodes(selected_items):
        """Tidy selected asset root node under a proper asset group."""
        selected_items = selection.get_selected_transforms()
            if not selected_items:
                logging.error('Please select a root item first!')
        for item in selected_items:
            tools.tidy_asset(item)

    @on_selected_references
    def _rename_ref_nodes(selected_items):
        """Rename selected ref nodes according to their associated namespace."""
        selected_items = selection.get_selected_reference()
        if not selected_items:
            logging.error('Please select a reference item first!')
            return
        for item in selected_items:
            references.rename_ref_node(item)
