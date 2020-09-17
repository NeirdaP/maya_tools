from qtpy import QtWidgets
from supa.tools.lib.py_tools.ui.blocs import display_ui
from supa.tools.lib.py_tools.ui.blocs import resize_controller_ui as resize_ui
from supa.tools.lib.py_tools.ui.blocs import set_members_display_ui
# from supa.tools.lib.py_tools.ui.blocs import shape_color_display_ui


class ShapeAspectModel(object):
    def __init__(self):
        super(ShapeAspectModel, self).__init__()


class ShapeAspectWidget(QtWidgets.QWidget):
    def __init__(self, model, parent=None):
        self.model = model
        super(ShapeAspectWidget, self).__init__(parent=parent)

        layout = QtWidgets.QVBoxLayout()

        # Resize Controller ---------------------------------------------------
        layout.addWidget(resize_ui.ResizeControllerUi())

        # Shape Color Display -------------------------------------------------
        # layout.addWidget(shape_color_display_ui.ShapeColorDisplayUi())

        # Set Members Display -------------------------------------------------
        layout.addWidget(
            set_members_display_ui.SetMembersDisplayUi(model=self.model))
        layout.addWidget(display_ui.DisplayUi())
        layout.addStretch(1)
        self.setLayout(layout)
