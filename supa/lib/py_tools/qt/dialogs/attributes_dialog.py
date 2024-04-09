from qtpy.QtWidgets import QVBoxLayout, QTabWidget

import smks_core.maya.attributes.add
from smks_core.pipe.attributes import get_vray_attr_value
from smks_core.utils.maya.selection import (get_selected_attributes,
                                            get_selected_transforms, )
from supa.lib.py_tools.qt.dialogs.maya_dialogs import MayaDialog
from supa.lib.py_tools.qt.dialogs.reset_attributes_dialog import (
    ResetAttributesDialog, ResetAttributesModel, )
from supa.lib.py_tools.qt.input_dialogs.bank import NameInputDialog
from supa.lib.py_tools.qt.smart_dialogs import InfoDialog
from supa.lib.py_tools.qt import decorators
from supa.lib.py_tools.qt import extendable_model
from smks_core.pipe import VRAY_ATTR
from supa.lib.py_tools.qt.smart_widgets import SmartButton, SmartIcon
from supa.lib.py_tools.qt.widgets.attributes_variations_widget import (
    AttributesVariationsWidget)
from supa.lib.py_tools.qt.widgets.report_attributes_widget import (
    ReportAttributesWidget)


class AttributesDialogModel(extendable_model.ExtendableModel):
    """Attributes Dialog Model."""

    def __init__(self):
        """Constructor."""


class AttributesDialog(MayaDialog):
    """Attributes Dialog."""
    ui_name = 'Attributes Dialog'

    def __init__(self, model):
        """Constructor."""
        super().__init__()

        self.model = model
        self.model.extend_model(ResetAttributesModel())

        # Layout ##############################################################
        self.setLayout(QVBoxLayout())

        settings = ([ReportAttributesWidget, 'Report Attributes'],
                    [AttributesVariationsWidget, 'Attributes Variations'],
                    [ResetAttributesDialog, 'Reset Attributes'])
        tab_widget = QTabWidget()
        for widget, label in settings:
            tab_widget.addTab(widget(self.model), label)
        self.layout().addWidget(tab_widget)

        for callback, icon_name in (
                [self._add_separator_attribute, 'separator'],
                [self._update_vray_user_attribute, 'update'],
                [self._get_vray_user_attribute, 'get']):
            button = SmartButton(callback, icon=SmartIcon(icon_name,
                                                          color='yellow'))
            self.layout().addWidget(button)
        self.layout().addStretch()

#  ____                            _   _
# |  _ \ _ __ ___  _ __   ___ _ __| |_(_) ___  ___
# | |_) | '__/ _ \| '_ \ / _ \ '__| __| |/ _ \/ __|
# |  __/| | | (_) | |_) |  __/ |  | |_| |  __/\__ \
# |_|   |_|  \___/| .__/ \___|_|   \__|_|\___||___/
#                 |_|
    @property
    def selected_attrs(self):
        return get_selected_attributes()

    @property
    def selected_transforms(self):
        if not get_selected_transforms():
            raise RuntimeError('Please select at least one transform first.')
        return get_selected_transforms()

    def _query_name(self):
        """Ask User to Provide System Base Name."""
        my_instance = NameInputDialog(name='', parent=self)
        if my_instance.exec_():
            name = my_instance.textValue()
            return name

#  ____        _   _                 ____      _ _ _                _
# | __ ) _   _| |_| |_ ___  _ __    / ___|__ _| | | |__   __ _  ___| | _____
# |  _ \| | | | __| __/ _ \| '_ \  | |   / _` | | | '_ \ / _` |/ __| |/ / __|
# | |_) | |_| | |_| || (_) | | | | | |__| (_| | | | |_) | (_| | (__|   <\__ \
# |____/ \__,_|\__|\__\___/|_| |_|  \____\__,_|_|_|_.__/ \__,_|\___|_|\_\___/
    @decorators.notify_user
    def _add_separator_attribute(self):
        if self.selected_transforms:
            name = self._query_name()
            for item in self.selected_transforms:
                smks_core.maya.attributes.add.add_attr(item, 'separator', name)

    @decorators.notify_user
    def _update_vray_user_attribute(self):
        """
        Create a new vrayUserAttributes, or update its value for selected items
        """
        for transform in self.selected_transforms:
            update_vray_attr_from_asset(transform)

    @decorators.notify_user
    def _get_vray_user_attribute(self):
        """Shows the value of select items' vrayUserAttributes."""
        message = []
        for transform in self.selected_transforms:
            message.append('- {}.{}:\n{}{}'.format(
                str(transform), VRAY_ATTR, ' ' * 8,
                get_vray_attr_value(transform)))
        info_dialog = InfoDialog('\n'.join(message))
        info_dialog.exec_()
