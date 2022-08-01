from qtpy import QtWidgets

from supa.lib.py_tools.qt.dialogs import MayaDockableDialog
from .widgets import CreateFromComponentsWidget


class CreateFromComponentsDialog(MayaDockableDialog):
    ui_name = 'create_from_components_dialog'

    def __init__(self, *args, **kwargs):
        super(CreateFromComponentsDialog, self).__init__(*args, **kwargs)
        self.setLayout(QtWidgets.QVBoxLayout())
        self.widget = CreateFromComponentsWidget()
        self.layout().addWidget(self.widget)

    def set_controller(self, controller):
        self.widget.set_controller(controller)

    def get_base_name(self, *args, **kwargs):
        """

        :param args:
        :type args:
        :param kwargs:
        :type kwargs:
        :return:
        :rtype:
        """
        return self.widget.get_base_name(*args, **kwargs)
