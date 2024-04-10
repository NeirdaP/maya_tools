import os
import traceback
from smks_core.logging import LOGGER, SPACE
from maya import cmds, mel
from qtpy import QtWidgets

from supa.lib.mel_tools.utils import convertListToMelStringArr
from supa.lib.py_tools.qt import smart_widgets as sw, holders
from smks_core.maya import hierarchy


class RigFingersMelUiModel(object):
    """Rig Fingers Mel Ui Model."""

    def __init__(self):
        """Constructor."""
        super(RigFingersMelUiModel, self).__init__()
        self.wrist_joint = ''
        self.elbow_joint = ''


class RigFingersMelUi(QtWidgets.QGroupBox):
    """Automonk Mel."""

    def __init__(self, model, parent=None):
        """Constructor."""
        super(RigFingersMelUi, self).__init__(title='Fingers', parent=parent)

        self.model = model

        layout = QtWidgets.QVBoxLayout()
        # layout.setSpacing(0)

        new_holders = []
        for joint in ('wrist', 'elbow'):
            item_type = '{} joint'.format(joint)
            holder = holders.SmartHolder(
                icon=joint, item_type='{} joint'.format(joint))
            holder.item_type = item_type
            new_holders.append(holder)
        self.wrist_joint_holder, self.elbow_joint_holder = new_holders

        layout.addWidget(self.wrist_joint_holder)
        layout.addWidget(self.elbow_joint_holder)

        for callback in (self._rig_fingers_mel, self._rig_fk_mel):
            button = sw.SmartButton(callback)
            layout.addWidget(button)
        layout.addStretch()

        self.setLayout(layout)

        self._initialize()

    def _initialize(self):
        self.wrist_joint_holder.set(self.controller.wrist_joint)
        self.elbow_joint_holder.set(self.controller.elbow_joint)

    def _get_inputs(self):
        self.controller.wrist_joint = self.wrist_joint_holder.get()
        self.controller.elbow_joint = self.elbow_joint_holder.get()
        LOGGER.debug(
            'self.controller.wrist_joint: {}'.format(self.controller.wrist_joint))
        LOGGER.debug(
            'self.controller.elbow_joint: {}'.format(self.controller.elbow_joint))

    def _rig_fingers_mel(self):
        '''Rig fingers from wrist joints hierarchy'''
        LOGGER.debug('{}\nrig_fingers_mel'.format('-' * 80))

        self._get_inputs()

        if all([self.controller.wrist_joint, self.controller.elbow_joint]):
            LOGGER.debug('Launching amRigFingers...')
            try:
                mel.eval(
                    'source "am/amRigFingers.mel"; amRigFingers("{}", "{}");'
                    .format(self.controller.wrist_joint, self.controller.elbow_joint))
            except Exception:
                MAYA_SCRIPT_PATH = os.environ.get("MAYA_SCRIPT_PATH", "")
                MAYA_SCRIPT_PATH = MAYA_SCRIPT_PATH.split(';')

                LOGGER.debug('MAYA_SCRIPT_PATH:')
                for path in MAYA_SCRIPT_PATH:
                    print('{}- {}'.format(SPACE, path))
                traceback.print_exc()

        else:
            LOGGER.error(
                'Please provide both a wrist and an elbow joint first.')

    def _rig_fk_mel(self):
        '''Apply FK Rigging to selected joint's hierarchy'''

        LOGGER.debug('{}\n_rig_fk_mel'.format('-' * 80))

        self._get_inputs()
        item_hierarchy = hierarchy.get_full_hierarchy(self.controller.wrist_joint)
        pure_hierarchy = cmds.ls(item_hierarchy, typ='joint')
        item_hierarchy_mel = convertListToMelStringArr(pure_hierarchy)
        mel.eval(
            'source "am/amRigFk.mel"; amRigFk({});'.format(item_hierarchy_mel))
