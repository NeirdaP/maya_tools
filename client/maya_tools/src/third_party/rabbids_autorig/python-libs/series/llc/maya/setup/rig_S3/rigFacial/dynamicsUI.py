# -*- coding: utf-8 -*-
'''
Created on 14 oct. 2015

@author: ogeorges
'''
from functools import partial
from maya.OpenMayaUI import MQtUtil

from uas.common.ui.qt_abstraction import Qt, QRegExp
from uas.common.ui.qt_abstraction import QMainWindow, QFrame, QButtonGroup, QRegExpValidator
import shiboken2 as shiboken

import maya.cmds as cmds
from addColliders import Ui_frameAddColliders
from core import dynChain, control
from dynamicControls import Ui_frameDynamicControls
from dynamicRopes import Ui_frameDynamicRopes
from foundations.guiLib import QtUtils
from foundations import guiLib
from foundations.decorators import undoable


__author__ = "Olivier Georges"
__copyright__ = "Copyright (C) 2015 - UBISOFT MOTION PICTURES"
__maintainer__ = "Olivier Georges"
__email__ = "olivier.georges@ubisoft.com"
__status__ = "Alpha 0.1"
__refactor_date__ = 20180616
__refactor_author__ = "Juline"


class DynamicRopesUI(QFrame, Ui_frameDynamicRopes, QtUtils):
    """Class to handle the Ui of the dynamic ropes
    """
    def __init__(self, parent=None):
        """
        """
        parent = parent or shiboken.wrapInstance(long(MQtUtil.mainWindow()), QMainWindow)
        QFrame.__init__(self, parent)
        self.setupUi(self)
        if isinstance(parent, QMainWindow):
            self.setWindowFlags(Qt.Window)

        # Variables
        #
        self.fkBranchRoot = ''
        self.attributesNode = ''
        self.triggerNode = ''
        self.blendMethod = 'Global'
        self.stretch = True
        self.stretchMethod = 'Global'
        self.boneDirection = 'X'
        self.localSystem = True
        self.stretchAttr = 'stretch'
        self.squash = True
        self.squashAttr = 'squash'
        self.squashPower = .5
        self.squashPowerAttr = 'squashPower'
        # UI updates
        #
        # Creation of QGroupBox to manipulate radioButtons easily
        #
        self.blendMethodGrp = QButtonGroup(self)
        self.blendMethodGrp.addButton(self.radioButtonblendLocal)
        self.blendMethodGrp.addButton(self.radioButtonblendWorld)
        self.blendMethodGrp.addButton(self.radioButtonBlendable)
        self.blendMethodGrp.setExclusive(True)
        self.blendMethodGrp.setObjectName('buttonGroupBlendMethod')

        self.stretchMethodGrp = QButtonGroup(self)
        self.stretchMethodGrp.addButton(self.radioButtonLocal)
        self.stretchMethodGrp.addButton(self.radioButtonGlobal)
        self.stretchMethodGrp.setExclusive(True)
        self.stretchMethodGrp.setObjectName('buttonGroupStretchMethod')

        self.boneDirectionGrp = QButtonGroup(self)
        self.boneDirectionGrp.addButton(self.radioButtonX)
        self.boneDirectionGrp.addButton(self.radioButtonY)
        self.boneDirectionGrp.addButton(self.radioButtonZ)
        self.boneDirectionGrp.setExclusive(True)
        self.boneDirectionGrp.setObjectName('buttonGroupBoneDirection')

        # Only character for the name of the attributes
        #
        regExp = QRegExp('^[a-z]{1}([a-z]|[A-Z])*')
        validator = QRegExpValidator(regExp)
        self.lineEditStretchAttribute.setValidator(validator)
        self.lineEditSquashAttribute.setValidator(validator)
        self.lineEditSquashPowerAttribute.setValidator(validator)
        # callbacks
        #
        self.pushButtonSelectRoot.clicked.connect(partial(
            guiLib.selectNodeCallback, self.lineEditBranchRoot, 'fkBranchRoot', self))
        self.lineEditBranchRoot.textChanged.connect(partial(
            guiLib.lineEditTextChangedCallback, self.lineEditBranchRoot, 'fkBranchRoot', self))
        self.lineEditBranchRoot.textEdited.connect(partial(
            guiLib.lineEditTextEditedCallback, self.lineEditBranchRoot, 'fkBranchRoot', self))

        self.pushButtonAttributesNode.clicked.connect(partial(
            guiLib.selectNodeCallback, self.lineEditAttributesNode, 'attributesNode', self))
        self.lineEditAttributesNode.textChanged.connect(partial(
            guiLib.lineEditTextChangedCallback, self.lineEditAttributesNode, 'attributesNode', self))
        self.lineEditAttributesNode.textEdited.connect(partial(
            guiLib.lineEditTextEditedCallback, self.lineEditAttributesNode, 'attributesNode', self))

        self.pushButtonSelectTriggerNode.clicked.connect(partial(
            guiLib.selectNodeCallback, self.lineEditTriggerNode, 'triggerNode', self))
        self.lineEditTriggerNode.textChanged.connect(partial(
            guiLib.lineEditTextChangedCallback, self.lineEditTriggerNode, 'triggerNode', self))
        self.lineEditTriggerNode.textEdited.connect(partial(
            guiLib.lineEditTextEditedCallback, self.lineEditTriggerNode, 'triggerNode', self))

        self.blendMethodGrp.buttonClicked.connect(partial(
            guiLib.buttonGroupClickedCallback, self.blendMethodGrp, 'blendMethod', self))

        self.groupBoxStretch.clicked.connect(partial(
            guiLib.groupBoxClickedCallback, self.groupBoxStretch, 'stretch', self))

        self.stretchMethodGrp.buttonClicked.connect(partial(
            guiLib.buttonGroupClickedCallback, self.stretchMethodGrp, 'stretchMethod', self))

        self.boneDirectionGrp.buttonClicked.connect(partial(
            guiLib.buttonGroupClickedCallback, self.boneDirectionGrp, 'boneDirection', self))

        self.checkBoxLocalSystem.stateChanged.connect(partial(
            guiLib.checkBoxStateChangedCallback, self.checkBoxLocalSystem, 'localSystem', self))

        self.lineEditStretchAttribute.textChanged.connect(partial(
            guiLib.lineEditTextChangedCallback, self.lineEditStretchAttribute, 'stretchAttr', self))
        self.lineEditStretchAttribute.textEdited.connect(partial(
            guiLib.lineEditTextEditedCallback, self.lineEditStretchAttribute, 'stretchAttr', self))

        self.lineEditStretchAttribute.textChanged.connect(partial(
            guiLib.lineEditTextChangedCallback, self.lineEditStretchAttribute, 'squashAttr', self))
        self.lineEditStretchAttribute.textEdited.connect(partial(
            guiLib.lineEditTextEditedCallback, self.lineEditStretchAttribute, 'squashAttr', self))

        self.doubleSpinBoxSquashPower.valueChanged.connect(partial(
            guiLib.doubleSpinBoxValueChangedCallback, self.doubleSpinBoxSquashPower, 'squashPower', self))

        self.lineEditSquashPowerAttribute.textChanged.connect(partial(
            guiLib.lineEditTextChangedCallback, self.lineEditSquashPowerAttribute, 'squashPowerAttr', self))
        self.lineEditSquashPowerAttribute.textEdited.connect(partial(
            guiLib.lineEditTextEditedCallback, self.lineEditSquashPowerAttribute, 'squashPowerAttr', self))

        self.pushButtonCreateDynRope.clicked.connect(self.createRopeCallback)

    @undoable
    def createRopeCallback(self):
        """
        Callback to create a rope rig
        """
        dynChain.installBranchDynamic(self.fkBranchRoot, self.attributesNode, self.triggerNode,
                                      stretch=self.stretch, stretchMethod=self.stretchMethod, boneDirection=self.boneDirection, localSystem=self.localSystem,
                                      stretchAttr=self.stretchAttr, squash=self.squash, squashAttr=self.squashAttr, squashPower=self.squashPower, squashPowerAttr=self.squashPowerAttr,
                                      maxValue=1.0, space='world',
                                      verbose=False)


class DynamicControlsUI(QFrame, Ui_frameDynamicControls, QtUtils):
    """Class to handle the Ui of the dynamic controls
    """
    def __init__(self, parent=None):
        """
        """
        parent = parent or shiboken.wrapInstance(long(MQtUtil.mainWindow()), QMainWindow)
        QFrame.__init__(self, parent)
        self.setupUi(self)
        if isinstance(parent, QMainWindow):
            self.setWindowFlags(Qt.Window)

        # Variables
        #
        self.fkControl = ''
        self.attributesNode = ''
        self.stretch = True
        self.boneDirection = 'X'
        self.stretchAttr = 'stretch'
        self.squash = True
        self.squashAttr = 'squash'
        self.squashPower = .5
        self.squashPowerAttr = 'squashPower'
        self.applyOnBranch = False
        # UI updates
        #
        # Creation of QGroupBox to manipulate radioButtons easily
        #
        self.boneDirectionGrp = QButtonGroup(self)
        self.boneDirectionGrp.addButton(self.radioButtonX)
        self.boneDirectionGrp.addButton(self.radioButtonY)
        self.boneDirectionGrp.addButton(self.radioButtonZ)
        self.boneDirectionGrp.setExclusive(True)
        self.boneDirectionGrp.setObjectName('buttonGroupBoneDirection')
        # Only character for the name of the attributes
        #
        regExp = QRegExp('^[a-z]{1}([a-z]|[A-Z])*')
        validator = QRegExpValidator(regExp)
        self.lineEditStretchAttribute.setValidator(validator)
        self.lineEditSquashAttribute.setValidator(validator)
        self.lineEditSquashPowerAttribute.setValidator(validator)
        # callbacks
        #
        self.pushButtonSelectControl.clicked.connect(partial(
            guiLib.selectNodeCallback, self.lineEditControl, 'fkControl', self))
        self.lineEditControl.textChanged.connect(partial(
            guiLib.lineEditTextChangedCallback, self.lineEditControl, 'fkControl', self))
        self.lineEditControl.textEdited.connect(partial(
            guiLib.lineEditTextEditedCallback, self.lineEditControl, 'fkControl', self))

        self.pushButtonAttributesNode.clicked.connect(partial(
            guiLib.selectNodeCallback, self.lineEditAttributesNode, 'attributesNode', self))
        self.lineEditAttributesNode.textChanged.connect(partial(
            guiLib.lineEditTextChangedCallback, self.lineEditAttributesNode, 'attributesNode', self))
        self.lineEditAttributesNode.textEdited.connect(partial(
            guiLib.lineEditTextEditedCallback, self.lineEditAttributesNode, 'attributesNode', self))

        self.groupBoxStretch.clicked.connect(partial(
            guiLib.groupBoxClickedCallback, self.groupBoxStretch, 'stretch', self))

        self.boneDirectionGrp.buttonClicked.connect(partial(
            guiLib.buttonGroupClickedCallback, self.boneDirectionGrp, 'boneDirection', self))

        self.lineEditStretchAttribute.textChanged.connect(partial(
            guiLib.lineEditTextChangedCallback, self.lineEditStretchAttribute, 'stretchAttr', self))
        self.lineEditStretchAttribute.textEdited.connect(partial(
            guiLib.lineEditTextEditedCallback, self.lineEditStretchAttribute, 'stretchAttr', self))

        self.lineEditStretchAttribute.textChanged.connect(partial(
            guiLib.lineEditTextChangedCallback, self.lineEditStretchAttribute, 'squashAttr', self))
        self.lineEditStretchAttribute.textEdited.connect(partial(
            guiLib.lineEditTextEditedCallback, self.lineEditStretchAttribute, 'squashAttr', self))

        self.doubleSpinBoxSquashPower.valueChanged.connect(partial(
            guiLib.doubleSpinBoxValueChangedCallback, self.doubleSpinBoxSquashPower, 'squashPower', self))

        self.lineEditSquashPowerAttribute.textChanged.connect(partial(
            guiLib.lineEditTextChangedCallback, self.lineEditSquashPowerAttribute, 'squashPowerAttr', self))
        self.lineEditSquashPowerAttribute.textEdited.connect(partial(
            guiLib.lineEditTextEditedCallback, self.lineEditSquashPowerAttribute, 'squashPowerAttr', self))

        self.checkBoxApplyOnBranch.stateChanged.connect(partial(
            guiLib.checkBoxStateChangedCallback, self.checkBoxApplyOnBranch, 'applyOnBranch', self))

        self.pushButtonCreateDynControl.clicked.connect(self.createDynControlCallback)

    @undoable
    def createDynControlCallback(self):
        """
        Create the dyn control or the dyn branch controls
        """
        if not self.applyOnBranch:
            dynChain.installDynamicControl(self.fkControl, attributesNode=self.attributesNode, stretchyness=self.stretch, boneDirection=self.boneDirection,
                                           stretchAttr=self.stretchAttr, squash=self.squash, squashAttr=self.squashAttr, squashPower=self.squashPower, squashPowerAttr=self.squashPowerAttr,
                                           verbose=False)
        else:
            dynChain.installBranchDynamicControl(self.fkControl, attributesNode=self.attributesNode, stretchyness=self.stretch, boneDirection=self.boneDirection,
                                                 stretchAttr=self.stretchAttr, squash=self.squash, squashAttr=self.squashAttr, squashPower=self.squashPower, squashPowerAttr=self.squashPowerAttr,
                                                 verbose=False)


class AddCollidersUI(QFrame, Ui_frameAddColliders, QtUtils):
    """Class to handle the Ui of the colliders
    """
    def __init__(self, parent=None):
        """
        """
        parent = parent or shiboken.wrapInstance(long(MQtUtil.mainWindow()), QMainWindow)
        QFrame.__init__(self, parent)
        self.setupUi(self)
        if isinstance(parent, QMainWindow):
            self.setWindowFlags(Qt.Window)

        # Variables
        #
        self.dynamicControl = ''
        self.colliderMethod = 'Branch'
        self.colliderType = 'Sphere'
        # UI updates
        #
        # Creation of QGroupBox to manipulate radioButtons easily
        #
        self.colliderMethodGrp = QButtonGroup(self)
        self.colliderMethodGrp.addButton(self.radioButtonRopeCollider)
        self.colliderMethodGrp.addButton(self.radioButtonControlCollider)
        self.colliderMethodGrp.addButton(self.radioButtonBranchCollider)
        self.colliderMethodGrp.setExclusive(True)
        self.colliderMethodGrp.setObjectName('buttonGroupColliderMethod')

        self.colliderTypeGrp = QButtonGroup(self)
        self.colliderTypeGrp.addButton(self.radioButtonColliderSphere)
        self.colliderTypeGrp.addButton(self.radioButtonColliderBox)
        self.colliderTypeGrp.setExclusive(True)
        self.colliderTypeGrp.setObjectName('buttonGroupColliderType')
        # callbacks
        #
        self.pushButtonSelectDynamicControl.clicked.connect(partial(
            guiLib.selectNodeCallback, self.lineEditDynamicControl, 'dynamicControl', self))
        self.lineEditDynamicControl.textChanged.connect(partial(
            guiLib.lineEditTextChangedCallback, self.lineEditDynamicControl, 'dynamicControl', self))
        self.lineEditDynamicControl.textEdited.connect(partial(
            guiLib.lineEditTextEditedCallback, self.lineEditDynamicControl, 'dynamicControl', self))

        self.pushButtonAddCollider.clicked.connect(self.addColliderCallback)

    @undoable
    def addColliderCallback(self):
        """
        Call each time the Add collider button is pressed
        """
        if cmds.objExists(self.dynamicControl):
            ctrl = control.Control.getControlFromNode(self.dynamicControl)
            if cmds.objExists(ctrl):
                if self.colliderMethod == 'Control' or self.colliderMethod == 'Rope':
                    c = control.Control(ctrl)
                    if c.isDynamicControl():
                        dynChain.addControlColliders(ctrl, colliderType=self.colliderType, verbose=False)
                elif self.colliderMethod == 'Branch':
                    dynChain.addBranchControlColliders(ctrl, colliderType=self.colliderType, verbose=False)
            else:
                cmds.confirmDialog(title='Add Collider', icon='critical', message='Unable to find a control build with the nsTpl system from the node {0}'.format(self.dynamicControl), button='Ok', defaultButton='Ok', dismissString='Ok')
        else:
            cmds.confirmDialog(title='Add Collider', icon='critical', message='The dynamic control {0} does not exist'.format(self.dynamicControl), button='Ok', defaultButton='Ok', dismissString='Ok')

