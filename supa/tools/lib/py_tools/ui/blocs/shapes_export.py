
"""Shapes Export."""
from qtpy import QtWidgets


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
            button = sw.SmartButton(
                callback=callback, icon=sw.SmartIcon(icon))
            h_layout.addWidget(button)
        layout.addLayout(h_layout)
        layout.addStretch()
        self.setLayout(layout)
