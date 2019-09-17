"""Smart Arcs Ui Module."""
import logging
from qtpy import QtWidgets, QtCore
from supa.tools.lib.py_tools.rigging import smart_arcs
from supa.tools.lib.py_tools.qt import smart_widgets as sw
reload(smart_arcs)
reload(sw)


class SmartArcsUi(QtWidgets.QWidget):
    """Smart Arcs Ui."""

    def __init__(self, model=None,  *args, **kwargs):
        """Constructor."""
        super(SmartArcsUi, self).__init__(*args, **kwargs)
        if model:
            self.model = model
        layout = QtWidgets.QVBoxLayout()
        button = sw.SmartButton(callback=self._create_smart_arc, icon=sw.SmartIcon('smart_arc'))
        layout.addWidget(button)
        layout.addStretch()
        self.setLayout(layout)

    def _create_smart_arc(self):
        smart_arcs.create_smart_arcs(sides='lr')
