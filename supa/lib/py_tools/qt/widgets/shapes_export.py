
"""Shapes Export."""
from qtpy import QtWidgets

import supa.lib.py_tools.qt.widgets.buttons.smart_button
import supa.lib.py_tools.qt.widgets.icons


class ShapesExport(QtWidgets.QWidget):
    """Shapes Export."""

    ui_name = 'ShapesExport'

    def __init__(self, model, *args, **kwargs):
        """Constructor."""
        super(ShapesExport, self).__init__(*args, **kwargs)
        self.model = model

        layout = QtWidgets.QVBoxLayout()
        h_layout = QtWidgets.QHBoxLayout()

        settings = (
            (self.export_shape_data, 'shape_export'),
            (self.import_shape_data, 'shape_import')
        )
        for callback, icon in settings:
            button = supa.lib.py_tools.qt.widgets.buttons.smart_button.SmartButton(
                callback=callback, icon=supa.lib.py_tools.qt.widgets.icons.SmartIcon(icon))
            h_layout.addWidget(button)
        layout.addLayout(h_layout)
        layout.addStretch()
        self.setLayout(layout)
