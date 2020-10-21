__author__ = 'Remy Dereux'
__refactor_date__ = 20180607
__refactor_author__ = "Juline"


from series.llc.maya.setup.rig_S3 import ReM_core, ReM_gui, ReM_lib
import os
import maya.cmds as mc
import maya.mel as mel
from PySide2.QtCore import Qt


root = os.path.dirname(__file__).replace('\\', '/')
ui_file = os.path.join(root + '/', 'ui/transferWeights.ui')
form_class, base_class = ReM_gui.load_ui(ui_file)


class TransferWeightsTool(form_class, base_class):

    def __init__(self, parent=ReM_gui.getMayaWindow()):

        # run ui
        super(TransferWeightsTool, self).__init__(parent)
        self.setWindowFlags(Qt.Window)
        self.setupUi(self)

        # actions
        self.btn_skin.clicked.connect(self.get_skin)
        self.btn_from.clicked.connect(lambda: self.get_joint(self.txt_from))
        self.btn_to.clicked.connect(lambda: self.get_joint(self.txt_to))
        self.btn_transfer.clicked.connect(self.transferWeights)

    def get_skin(self):
        """ get skincluster """
        selection = mc.ls(sl=True)
        # check selection
        if len(selection) != 1:
            ReM_gui.setLineInfo(self.line_info, 'Please, select one mesh or one skin ...', c='yellow')
            return
        # get skin
        if mc.objectType(selection[0]) == 'skinCluster':
            skin = selection[0]
        else:
            skin = mel.eval('findRelatedSkinCluster ' + selection[0])
        if not skin:
            ReM_gui.setLineInfo(self.line_info, 'No skin found ...', c='yellow')
            return
        # update ui
        self.txt_skin.setText(skin)
        self.txt_skin.setStyleSheet('color: rgb(255, 255, 255);')
        ReM_gui.clear_lineInfo(self.line_info)
        return skin

    def get_joint(self, line):
        """ get skincluster """
        selection = mc.ls(sl=True)
        # check selection
        if len(selection) != 1:
            ReM_gui.setLineInfo(self.line_info, 'Please, select one joint ...', c='yellow')
            return
        # get joint
        if not mc.objectType(selection[0]) == 'joint':
            ReM_gui.setLineInfo(self.line_info, 'Please, select one joint ...', c='yellow')
            return
        else:
            joint = selection[0]
        # update ui
        line.setText(joint)
        line.setStyleSheet('color: rgb(255, 255, 255);')
        ReM_gui.clear_lineInfo(self.line_info)
        return joint

    @ReM_core.undoable
    def transferWeights(self):
        """ transferWeights """
        # check skin
        skin = self.txt_skin.text()
        if not mc.objExists(skin):
            ReM_gui.setLineInfo(self.line_info, 'Please, select one skin ...', c='yellow')
            return
        # check from
        joint_from = self.txt_from.text()
        if not mc.objExists(joint_from):
            ReM_gui.setLineInfo(self.line_info, 'Please, select one joint for from ...', c='yellow')
            return
        # check to
        joint_to = self.txt_to.text()
        if not mc.objExists(joint_to):
            ReM_gui.setLineInfo(self.line_info, 'Please, select one joint for to ...', c='yellow')
            return
        # transfer weights
        skin = ReM_lib.SkinCluster(skin)
        skin.transfer_weights(joint_from, joint_to)
        # success info
        ReM_gui.setLineInfo(self.line_info, 'Weights transfer from {0} to {1} ...'.format(joint_from, joint_to), c='green')
