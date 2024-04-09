from qtpy.QtWidgets import QVBoxLayout
from supa.lib.py_tools.qt.dialogs.maya_dialogs import MayaDialog
from supa.lib.py_tools.features.rigging_dialog.view.tabs_widget.create_widget \
    import (DisplayWidget, )
from supa.lib.py_tools.qt.widgets.resize_controller_ui import (
    ResizeControllerLayout)
from supa.lib.py_tools.qt.widgets.set_members_display_ui import (
    SetMembersDisplayUi)


class DisplayDialogModel(object):
    def __init__(self):
        super().__init__()


class DisplayDialog(MayaDialog):
    ui_name = 'Display_Dialog'

    def __init__(self, model):
        self.model = model
        super().__init__()

        self.setLayout(QVBoxLayout())

        # Resize Controller ---------------------------------------------------
        self.layout().addLayout(ResizeControllerLayout())

        # Shape Color Display -------------------------------------------------
        # layout.addWidget(shape_color_display_ui.ShapeColorDisplayUi())

        # Set Members Display -------------------------------------------------
        self.layout().addWidget(SetMembersDisplayUi(model=self.model))
        self.layout().addWidget(DisplayWidget())
        self.layout().addStretch(1)
