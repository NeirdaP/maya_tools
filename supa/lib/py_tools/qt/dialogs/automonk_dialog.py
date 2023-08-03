"""Animation Ui Module."""
from collections import OrderedDict
from qtpy import QtWidgets
from supa.lib.py_tools.qt.dialogs.maya_dialogs import MayaDockableDialog
from supa.lib.py_tools.qt import smart_widgets as sw
import pprint

from smks_core.rigging.eye.exceptions import EditUvAlreadyActiveError
from smks_core.logging import LOGGER
from smks_core.utils.maya import selection
from supa.lib.py_tools.qt.styles import Style
from supa.lib.py_tools.qt import utils
from supa.lib.py_tools.qt import combo_boxes
from supa.lib.py_tools.qt import decorators
from supa.lib.py_tools.qt import holders


class AutomonkDialog(MayaDockableDialog):
    """Automonk Dialog."""

    # Make this unique enough if using it to clear previous instance!
    ui_name = 'Automonk Dialog'

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/

    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self, controller=None, parent=None):
        super(AutomonkDialog, self).__init__(parent=parent)
        self.setLayout(QtWidgets.QVBoxLayout())

        tab_widget = QtWidgets.QTabWidget()
        self.layout().addWidget(tab_widget)

        settings = (
            BodyTemplateWidget,
            EditBodyTemplateWidget,
            BuildRigWidget
        )
        for new_tab in settings:
            tab_widget.addTab(new_tab(), new_tab.__name__)

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/


class PresetComboBox(QtWidgets.QComboBox):
    def __init__(self, parent=None):
        super(PresetComboBox, self).__init__(parent=parent)
        self.presets = (
            'Biped', 'Quadruped', 'Insect', 'Arachnid', 'From Scene')
        self.addItems(self.presets)


class BodyTemplateLimbSettingsWidget(QtWidgets.QTabWidget):
    def __init__(self, parent=None):
        super(BodyTemplateLimbSettingsWidget, self).__init__(parent=parent)
        self.setTabPosition(self.TabPosition.West)
        # Settings

        settings = OrderedDict()

        settings = (
            [
                (
                    'core',
                    (
                        'root',
                        'pelvis',
                        'spine',
                        'tail',
                        'shoulders',
                        'neck',
                        'head'
                    ),
                ),
                (
                    'sub-head',
                    (
                        'eyebrow',
                        'eyebrows',
                        'eyes',
                        'eye',
                        'ear',
                        'ears',
                        'nose',
                        'noseCenter',
                        'teethHigh',
                        'teethHighCenter',
                        'tongue',
                        'teethLow',
                        'jaw',
                        'jawTweak'
                    ),
                ),
                (
                    'arm',
                    [
                        'clavicle',
                        'arm',
                        'hand',
                    ],
                ),
                (
                    'leg', (
                        'hip',
                        'leg',
                        'foot'
                        'toes',
                        'heel',
                        'rfIn',
                        'rfOut',
                    ),
                ),
            ],
        )
        pprint.pprint(settings)
        for part in ('metacarpal', 'finger'):
            for finger in ('Thumb', 'Index', 'Middle', 'Ring', 'Little'):
                settings['arm'].append('{}{}'.format(part, finger))

        # Qt
        # self.setColumnStretch(0, 0)

        row = 0
        for block, limbs in settings.items():
            block_widget = QtWidgets.QWidget()
            self.addTab(block_widget, block)
            block_widget.setLayout(QtWidgets.QVBoxLayout())
            grid_layout = QtWidgets.QGridLayout()
            grid_layout.setColumnStretch(0, 1)
            # self.addWidget(QtWidgets.QLabel(block), row, 0)
            row += 1

            for limb in limbs:
                grid_layout.addWidget(QtWidgets.QLabel(limb), row, 0)
                grid_layout.addWidget(QtWidgets.QSpinBox(), row, 1)
                grid_layout.addWidget(QtWidgets.QSpinBox(), row, 2)
                row += 1
            block_widget.layout().addLayout(grid_layout)
            block_widget.layout().addStretch()


class BodyTemplateWidget(QtWidgets.QWidget):
    """Animation UI."""

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/

    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self, controller=None, parent=None):
        super(BodyTemplateWidget, self).__init__(parent=parent)
        self.setLayout(QtWidgets.QVBoxLayout())

        preset_layout = QtWidgets.QGridLayout()
        preset_layout.addWidget(QtWidgets.QLabel('Preset'), 0, 0)
        preset_layout.addWidget(PresetComboBox(), 0, 1)
        # preset_layout.setColumnStretch(1, 1)

        self.layout().addLayout(preset_layout)
        self.layout().addWidget(BodyTemplateLimbSettingsWidget())
        self.layout().addWidget(sw.SmartButton(self._create_body_template))
        self.layout().addStretch()

        # self.setMaximumHeight(800)

    def _create_body_template(self):
        print('Create Body Template')


class EditBodyTemplateWidget(QtWidgets.QWidget):
    """Animation UI."""

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/

    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self, controller=None, parent=None):
        super(EditBodyTemplateWidget, self).__init__(parent=parent)
        self.setLayout(QtWidgets.QVBoxLayout())


class BuildRigWidget(QtWidgets.QWidget):
    """Animation UI."""

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/

    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self, controller=None, parent=None):
        super(BuildRigWidget, self).__init__(parent=parent)
        self.setLayout(QtWidgets.QVBoxLayout())
