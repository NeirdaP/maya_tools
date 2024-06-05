from qtpy.QtWidgets import QVBoxLayout, QTabWidget

from supa.lib.py_tools.qt.dialogs.maya_dialogs import MayaDialog
from supa.lib.py_tools.qt.dialogs.reset_attributes_dialog import (
    ResetAttributesDialog, ResetAttributesModel, )
from supa.lib.py_tools.qt.extendable_model import ExtendableModel
from supa.lib.py_tools.qt.widgets.buttons.smart_button import SmartButton
from supa.lib.py_tools.qt.widgets.icons import SmartIcon
from supa.lib.py_tools.qt.widgets.attributes_variations_widget import (
    AttributesVariationsWidget)
from supa.lib.py_tools.qt.widgets.report_attributes_widget import (
    ReportAttributesWidget)


class AttributesDialogModel(ExtendableModel):
    """Attributes Dialog Model."""

    def __init__(self):
        """Constructor."""


class AttributesDialog(MayaDialog):
    """Attributes Dialog."""
    ui_name = 'Attributes Dialog'

    def __init__(self, model):
        """Constructor."""
        super().__init__()
        self._controller = None
        self._model = model

        self.model.extend_model(ResetAttributesModel())

        # Layout ##############################################################
        self.setLayout(QVBoxLayout())

        settings = ([ReportAttributesWidget, 'Report Attributes'],
                    [AttributesVariationsWidget, 'Attributes Variations'],
                    [ResetAttributesDialog, 'Reset Attributes'])
        tab_widget = QTabWidget()
        self.widgets = []
        for widget_class, label in settings:
            widget = widget_class(self.model)
            self.widgets.append(widget)
            tab_widget.addTab(widget, label)
        self.layout().addWidget(tab_widget)

        self.add_separator_btn = SmartButton(icon=SmartIcon('separator',
                                                            color='yellow'))
        self.layout().addWidget(self.add_separator_btn)
        self.layout().addStretch()

#  ____                            _   _
# |  _ \ _ __ ___  _ __   ___ _ __| |_(_) ___  ___
# | |_) | '__/ _ \| '_ \ / _ \ '__| __| |/ _ \/ __|
# |  __/| | | (_) | |_) |  __/ |  | |_| |  __/\__ \
# |_|   |_|  \___/| .__/ \___|_|   \__|_|\___||___/
#                 |_|
    @property
    def controller(self):
        return self._controller

    @property
    def model(self):
        return self._model

    def set_controller(self, controller):
        self._controller = controller
        self.add_separator_btn.subscribe(controller.add_separator_attribute)

        for widget in self.widgets:
            widget.set_controller(controller)
