from supa.lib.py_tools.features.pymonk.view.dialogs.confirm_dialog import (
    ConfirmDialog)
from qtpy.QtWidgets import QLabel, QCheckBox


class MirrorLimbsDialog(ConfirmDialog):
    """Confirm Dialog."""

    def __init__(self, *args, **kwargs):
        """Constructor."""
        super(MirrorLimbsDialog, self).__init__(*args, **kwargs)

        self.layout().addWidget(QLabel('Mirror Direction'))
        self.custom_shapes_check_box = QCheckBox('Custom Shapes')
        self.layout().addWidget(self.custom_shapes_check_box)
