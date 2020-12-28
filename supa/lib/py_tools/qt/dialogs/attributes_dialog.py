# import logging
from qtpy import QtWidgets
from supa.lib.py_tools.qt import extendable_model, smart_dialogs
from supa.lib.py_tools.qt import smart_widgets as sw
from supa.lib.py_tools.qt.dialogs import reset_attributes_dialog
from supa.lib.py_tools.qt.widgets import report_attributes_widget as raw
from supa.lib.py_tools.qt.widgets import attributes_variations_widget as avw
from smks_core.utils.maya import attributes, selection


class AttributesDialogModel(extendable_model.ExtendableModel):
    """Attributes Dialog Model."""

    def __init__(self):
        """Constructor."""


class AttributesDialog(smart_dialogs.DockableDialog):
    """Attributes Dialog."""
    ui_name = 'Attributes Dialog'

    def __init__(self, model, *args, **kwargs):
        """Constructor."""
        super(AttributesDialog, self).__init__(*args, **kwargs)

        self.model = model
        self.model.extend_model(reset_attributes_dialog.ResetAttributesModel())

        # Layout ##############################################################
        self.setLayout(QtWidgets.QVBoxLayout())

        tab_widget = QtWidgets.QTabWidget()
        tab_widget.addTab(
            raw.ReportAttributesWidget(self.model),
            'Report Attributes',
        )
        tab_widget.addTab(
            avw.AttributesVariationsWidget(self.model),
            'Attributes Variations',
        )

        separator_button = sw.SmartButton(self._add_separator)

        self.layout().addWidget(tab_widget)
        # self.layout().addLayout(grid_layout)
        self.layout().addWidget(separator_button)
        self.layout().addWidget(reset_attributes_dialog.ResetAttributesDialog(
            model=self.model))
        self.layout().addStretch()

#  ____                            _   _
# |  _ \ _ __ ___  _ __   ___ _ __| |_(_) ___  ___
# | |_) | '__/ _ \| '_ \ / _ \ '__| __| |/ _ \/ __|
# |  __/| | | (_) | |_) |  __/ |  | |_| |  __/\__ \
# |_|   |_|  \___/| .__/ \___|_|   \__|_|\___||___/
#                 |_|
    @property
    def selected_attrs(self):
        return selection.get_selected_attributes()

    @property
    def selected_transforms(self):
        return selection.get_selected_transforms()

    def _query_name(self):
        """Ask User to Provide System Base Name."""
        my_instance = smart_dialogs.NameInputDialog(name='', parent=self)
        if my_instance.exec_():
            name = my_instance.textValue()
            return name

#  ____        _   _                 ____      _ _ _                _
# | __ ) _   _| |_| |_ ___  _ __    / ___|__ _| | | |__   __ _  ___| | _____
# |  _ \| | | | __| __/ _ \| '_ \  | |   / _` | | | '_ \ / _` |/ __| |/ / __|
# | |_) | |_| | |_| || (_) | | | | | |__| (_| | | | |_) | (_| | (__|   <\__ \
# |____/ \__,_|\__|\__\___/|_| |_|  \____\__,_|_|_|_.__/ \__,_|\___|_|\_\___/
    def _add_separator(self):
        if self.selected_transforms:
            name = self._query_name()
            for item in self.selected_transforms:
                attributes.add_attr(item, 'separator', name)
