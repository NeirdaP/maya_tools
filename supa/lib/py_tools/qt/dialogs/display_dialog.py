from qtpy import QtWidgets
from supa.lib.py_tools.qt.dialogs.maya_dialogs import MayaDockableDialog
from supa.lib.py_tools.features.rigging_dialog.view.tabs_widget.create_widget\
    import \
    display_widget
from supa.lib.py_tools.qt.widgets import resize_controller_ui as resize_ui
from supa.lib.py_tools.qt.widgets import set_members_display_ui


class DisplayDialogModel(object):
    def __init__(self):
        super(DisplayDialogModel, self).__init__()


class DisplayDialog(MayaDockableDialog):
    ui_name = 'Display_Dialog'

    def __init__(self, model, parent=None):
        self.model = model
        super(DisplayDialog, self).__init__(parent=parent)

        self.setLayout(QtWidgets.QVBoxLayout())

        # Resize Controller ---------------------------------------------------
        self.layout().addWidget(resize_ui.ResizeControllerLayout())

        # Shape Color Display -------------------------------------------------
        # layout.addWidget(shape_color_display_ui.ShapeColorDisplayUi())

        # Set Members Display -------------------------------------------------
        self.layout().addWidget(
            set_members_display_ui.SetMembersDisplayUi(model=self.model))
        self.layout().addWidget(display_widget.DisplayWidget())
        self.layout().addStretch(1)
