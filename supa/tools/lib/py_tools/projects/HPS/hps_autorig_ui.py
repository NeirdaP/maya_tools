import logging
from qtpy import QtWidgets, QtCore
from supa.tools.lib.py_tools.qt import decorators, dialogs, dockable_ui
from supa.tools.lib.py_tools.qt import holders, smart_widgets as sw
from supa.tools.lib.py_tools.projects.HPS import hps_autorig


class AutorigUi(dockable_ui.DockableUi):
    """Build Rigging Panel."""

    ui_name = 'Hps Autorig'

    def __init__(self, parent=None):
        """Constructor."""
        super(AutorigUi, self).__init__(parent=parent)

        layout = QtWidgets.QVBoxLayout()

        # Update Model --------------------------------------------------------
        # self.model = model
        label = QtWidgets.QLabel('Reference locator')
        label.setAlignment(QtCore.Qt.AlignCenter)
        self.root_holder = holders.SmartHolder(
            label=' ',
            item_type='locator',
            # callback=callback,
            icon='locator')

        button = sw.SmartButton(self._run_autorig, icon=sw.SmartIcon(
            'automonk'))

        for _ in (label, self.root_holder, button):
            layout.addWidget(_)
        self.setLayout(layout)

    @property
    def root(self):
        return self.root_holder.get()

    @decorators.notify_user
    def _run_autorig(self):
        hps_autorig.AutoRig(self.root)
        info_dialog = dialogs.InfoDialog('AutoRig performed successfully.')
        info_dialog.exec_()
