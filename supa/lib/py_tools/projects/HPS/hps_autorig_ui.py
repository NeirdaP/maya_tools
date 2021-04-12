from qtpy import QtWidgets, QtCore
from supa.lib.py_tools.qt import decorators
from supa.lib.py_tools.qt import holders
from supa.lib.py_tools.qt import smart_dialogs
from supa.lib.py_tools.qt import smart_widgets as sw
from supa.lib.py_tools.qt.dialogs._abstract_dialogs import MayaDockableDialog
from supa.lib.py_tools.projects.HPS import hps_tools, hps_autorig


class AutorigUi(MayaDockableDialog):
    """Build Rigging Panel."""

    ui_name = 'Hps Autorig'

    def __init__(self, parent=None):
        """Constructor."""
        super(AutorigUi, self).__init__(parent=parent)

        layout = QtWidgets.QVBoxLayout()

        self.setWindowIcon(sw.SmartIcon('automonk', color='yellow'))

        # Update Model --------------------------------------------------------
        # self.model = model
        label = QtWidgets.QLabel('Reference locator')
        label.setAlignment(QtCore.Qt.AlignCenter)
        self.root_holder = holders.SmartHolder(
            label=' ',
            item_type='locator',
            # callback=callback,
            icon='locator')
        self.root_holder.set('Reference')

        mirror_radius_btn = sw.SmartButton(
            self._mirror_radius, icon=sw.SmartIcon('mirror'))
        set_roll_bones_btn = sw.SmartButton(
            self._place_roll_bones, icon=sw.SmartIcon('joint'))

        autorig_btn = sw.SmartButton(self._run_autorig, icon=sw.SmartIcon(
            'automonk', color='yellow'))

        for _ in (
                mirror_radius_btn, set_roll_bones_btn, label,
                self.root_holder, autorig_btn):
            layout.addWidget(_)
        self.setLayout(layout)

    @property
    def root(self):
        return self.root_holder.get()

    @decorators.notify_user
    def _mirror_radius(self):
        hps_tools.mirror_radius('Right', 'Left', ns='sk:')

    @decorators.notify_user
    def _place_roll_bones(self):
        hps_tools.place_roll_bones(self.root)

    @decorators.notify_user
    def _run_autorig(self):
        autorig = hps_autorig.HpsAutoRig(self.root)
        autorig.run()
        info_dialog = smart_dialogs.InfoDialog(
            'AutoRig performed successfully.')
        info_dialog.exec_()
