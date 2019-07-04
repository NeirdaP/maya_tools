import os
import traceback
import logging
from qtpy import QtGui, QtWidgets
import maya.mel
# from supa.tools.lib.py_tools.qt.templates import dockable_ui
from supa.tools.lib.py_tools.qt.templates import smart_widgets as sw

# reload(dockable_ui)
reload(sw)

# from supa.tools.lib.py_tools.qt.templates import smart_widgets as sw
# from supa.tools.lib.ressources import ressources_manager
# from supa.tools.lib.py_tools.qt.tools import utils
# from supa.tools.lib.py_tools.maya import selection
# from supa.tools.lib.py_tools.rigging import rig_wheel

# reload(ressources_manager)
# reload(utils)
# reload(selection)
# reload(rig_wheel)

SPACE = ' ' * 4


class RigFingersMelUiModel(object):
    def __init__(self):
        super(RigFingersMelUiModel, self).__init__()
        self.wrist_joint = ''
        self.elbow_joint = ''


class RigFingersMelUi(QtWidgets.QGroupBox):
    '''
        Automonk Mel
    '''
    def __init__(self, model, parent=None):
        super(RigFingersMelUi, self).__init__(title='Fingers', parent=parent)

        self.model = model

        layout = QtWidgets.QVBoxLayout()
        # layout.setSpacing(0)

        holders = []
        for joint in ('wrist', 'elbow'):
            item_type = '{} joint'.format(joint)
            holder = sw.SmartHolder(
                icon=joint, item_type='{} joint'.format(joint))
            holder.item_type = item_type
            holders.append(holder)
        self.wrist_joint_holder, self.elbow_joint_holder = holders

        layout.addWidget(self.wrist_joint_holder)
        layout.addWidget(self.elbow_joint_holder)

        for callback in (self._rig_fingers_mel, ):
            button = sw.SmartButton(callback)
            layout.addWidget(button)
        layout.addStretch()

        self.setLayout(layout)

        self._initialize()

    def _initialize(self):
        self.wrist_joint_holder.set(self.model.wrist_joint)
        self.elbow_joint_holder.set(self.model.elbow_joint)


    def _rig_fingers_mel(self):
        '''Rig fingers from wrist joints hierarchy'''
        logger.info('{}\nrig_fingers_mel'.format('-' * 80))

        self.model.wrist_joint = self.wrist_joint_holder.get()
        self.model.elbow_joint = self.elbow_joint_holder.get()
        logger.info(
            'self.model.wrist_joint: {}'.format(self.model.wrist_joint))
        logger.info(
            'self.model.elbow_joint: {}'.format(self.model.elbow_joint))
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
