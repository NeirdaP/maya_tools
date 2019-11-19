import os
import traceback
import logging
import maya.utils
from qtpy import QtGui, QtWidgets
import maya.mel
from supa.tools.lib.py_tools.qt import smart_widgets as sw, holders
from supa.tools.lib.py_tools.maya import hierarchy
from supa.tools.lib.mel_tools import utils
from supa.tools.lib.py_tools.maya import lists

# reload(sw)
# reload(holders)
# reload(hierarchy)
# reload(utils)
# reload(lists)

SPACE = ' ' * 4

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)
handler = maya.utils.MayaGuiLogHandler()
formatter = logging.Formatter("%(asctime)s %(message)s")
handler.setFormatter(formatter)
logger.addHandler(handler)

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

        holders = []
        for joint in ('wrist', 'elbow'):
            item_type = '{} joint'.format(joint)
            holder = holders.SmartHolder(
                icon=joint, item_type='{} joint'.format(joint))
            holder.item_type = item_type
            holders.append(holder)
        self.wrist_joint_holder, self.elbow_joint_holder = holders

        layout.addWidget(self.wrist_joint_holder)
        layout.addWidget(self.elbow_joint_holder)

        for callback in (self._rig_fingers_mel, self._rig_fk_mel):
            button = sw.SmartButton(callback)
            layout.addWidget(button)
        layout.addStretch()

        self.setLayout(layout)

        self._initialize()

    def _initialize(self):
        self.wrist_joint_holder.set(self.model.wrist_joint)
        self.elbow_joint_holder.set(self.model.elbow_joint)


    def _get_inputs(self):
        self.model.wrist_joint = self.wrist_joint_holder.get()
        self.model.elbow_joint = self.elbow_joint_holder.get()
        logger.info(
            'self.model.wrist_joint: {}'.format(self.model.wrist_joint))
        logger.info(
            'self.model.elbow_joint: {}'.format(self.model.elbow_joint))


    def _rig_fingers_mel(self):
        '''Rig fingers from wrist joints hierarchy'''
        logger.info('{}\nrig_fingers_mel'.format('-' * 80))

        self._get_inputs()

        if all([self.model.wrist_joint, self.model.elbow_joint]):
            logger.info('Launching amRigFingers...')
            try:
                maya.mel.eval(
                    'source "am/amRigFingers.mel"; amRigFingers("{}", "{}");'
                    .format(self.model.wrist_joint, self.model.elbow_joint))
            except Exception:
                MAYA_SCRIPT_PATH = os.environ.get("MAYA_SCRIPT_PATH", "")
                MAYA_SCRIPT_PATH = MAYA_SCRIPT_PATH.split(';')

                logger.info('MAYA_SCRIPT_PATH:')
                for path in MAYA_SCRIPT_PATH:
                    print '{}- {}'.format(SPACE, path)
                traceback.print_exc()

        else:
            logger.error(
                'Please provide both a wrist and an elbow joint first.')

    def _rig_fk_mel(self):
        '''Apply FK Rigging to selected joint's hierarchy'''

        logger.info('{}\n_rig_fk_mel'.format('-' * 80))

        self._get_inputs()
        item_hierarchy = hierarchy.get_full_hierarchy(self.model.wrist_joint)
        pure_hierarchy = lists.list_items(item_hierarchy, typ='joint')
        item_hierarchy_mel = utils.convertListToMelStringArr(pure_hierarchy)
        maya.mel.eval(
            'source "am/amRigFk.mel"; amRigFk({});'.format(item_hierarchy_mel))
