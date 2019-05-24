from qtpy import QtGui, QtWidgets
from supa.tools.lib.py_tools.ui.blocs import display_ui, resize_controller_ui as resize_ui
from supa.tools.lib.py_tools.ui.blocs import set_members_display_ui, shape_color_display_ui

reload(display_ui)
reload(resize_ui)
reload(set_members_display_ui)
reload(shape_color_display_ui)


class ShapeAspectWidget(QtWidgets.QWidget):
    def __init__(self, model, parent=None):
        super(ShapeAspectWidget, self).__init__(parent=parent)
        self.model = model

        layout = QtWidgets.QVBoxLayout()

        # Resize Controller ---------------------------------------------------
        layout.addWidget(resize_ui.ResizeControllerUi(model=self.model))

        # Shape Color Display -------------------------------------------------
        layout.addWidget(
            shape_color_display_ui.ShapeColorDisplayUi(model=self.model))

        # Set Members Display -------------------------------------------------
        layout.addWidget(
            set_members_display_ui.SetMembersDisplayUi(model=self.model))
        layout.addWidget(display_ui.DisplayUi())
        layout.addStretch(1)
        self.setLayout(layout)
