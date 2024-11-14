from qtpy.QtCore import Qt
from qtpy.QtWidgets import QVBoxLayout, QLabel

from supa.lib.py_tools.projects.HPS.hps_autorig import HpsAutoRig
from supa.lib.py_tools.projects.HPS import hps_tools

from supa.lib.py_tools.qt import decorators
from supa.lib.py_tools.qt.dialogs.maya_dialog import MayaDialog
from supa.lib.py_tools.qt.widgets.item_input_widget import ItemInputWidget
from supa.lib.py_tools.qt.dialogs.info_dialog import InfoDialog
from supa.lib.py_tools.qt.widgets.buttons.smart_button import SmartButton
from supa.lib.py_tools.qt.widgets.icons import SmartIcon


class AutorigUi(MayaDialog):
    """Build Rigging Panel."""

    ui_name = 'Hps Autorig'

    def __init__(self):
        """Constructor."""
        super().__init__()

        layout = QVBoxLayout()

        self.setWindowIcon(SmartIcon('automonk', color='yellow'))

        # Update Model --------------------------------------------------------
        # self.models = models
        label = QLabel('Reference locator')
        label.setAlignment(Qt.AlignCenter)
        self.root_holder = ItemInputWidget(label=' ', item_type='locator',
                                           icon='locator')
        self.root_holder.set('Reference')

        mirror_radius_btn = SmartButton(self._mirror_radius,
                                        icon=SmartIcon('mirror'))
        set_roll_bones_btn = SmartButton(self._place_roll_bones,
                                         icon=SmartIcon('joint'))

        autorig_btn = SmartButton(self._run_autorig,
                                  icon=SmartIcon('automonk',
                                                 color='yellow'))

        for _ in (mirror_radius_btn, set_roll_bones_btn, label,
                  self.root_holder, autorig_btn):
            layout.addWidget(_)
        self.setLayout(layout)

    @property
    def root(self):
        return self.root_holder.get()

    @decorators.show_error_dialog
    def _mirror_radius(self):
        hps_tools.mirror_radius('Right', 'Left', ns='sk:')

    @decorators.show_error_dialog
    def _place_roll_bones(self):
        hps_tools.place_roll_bones(self.root)

    @decorators.show_error_dialog
    def _run_autorig(self):
        autorig = HpsAutoRig(self.root)
        autorig.run()
        info_dialog = InfoDialog('AutoRig performed successfully.')
        info_dialog.exec_()
