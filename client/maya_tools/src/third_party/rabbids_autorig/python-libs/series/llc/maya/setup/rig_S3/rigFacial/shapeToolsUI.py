# -*- coding: utf-8 -*-
'''
Created on 24 sept. 2014

@author: ogeorges
'''
from functools import partial
import os.path as path
# from pysideloadui import loadUiType
try:
    from uas.common.ui.qt_abstraction import QMainWindow, QDialog
    from maya.OpenMayaUI import MQtUtil
    #import shiboken
except:
    pass


# build, widget = loadUiType(path.join(path.dirname(__file__), "ui/createSeparationScene.ui"))
import maya.cmds as cmds
from foundations import nameLib
import shapeTools
from createSeparationScene import Ui_CreateSeparationDialog

__refactor_date__ = 20180616
__refactor_author__ = "Juline"

class ShapeToolsUI(QDialog, Ui_CreateSeparationDialog):
    # class ShapeToolsUI(build, widget):
    def __init__(self, parent=None):
        parent = parent #or shiboken.wrapInstance(long(MQtUtil.mainWindow()), QMainWindow)
        # widget.__init__(self, parent)
        QDialog.__init__(self, parent)
        self.setupUi(self)
        # Fill the UI with the default values
        #
        if cmds.optionVar(exists='targetsFile'):
            self.targetsFile = cmds.optionVar(query='targetsFile')
        else:
            self.targetsFile = ''
        self.chooseTargetSceneLineEdit.setText(self.targetsFile)

        if cmds.optionVar(exists='shapeDecriptionFile'):
            self.shapeDecriptionFile = cmds.optionVar(query='shapeDecriptionFile')
        else:
            self.shapeDecriptionFile = ''
        self.shapeDescriptionLineEdit.setText(self.shapeDecriptionFile)

        # Create the clicked callbacks
        #
        self.chooseTargetScenePushButton.clicked.connect(self.chooseTargetScenePushButtonClicked)
        self.chooseTargetSceneLineEdit.textChanged.connect(partial(self.updatePathOptionVar, 'targetsFile'))
        self.referenceTargetSceneButton.clicked.connect(self.referenceTargetSceneButtonClicked)
        self.shapeDescriptionPushButton.clicked.connect(self.chooseShapeDescriptionFilePushButtonClicked)
        self.shapeDescriptionLineEdit.textChanged.connect(partial(self.updatePathOptionVar, 'shapeDecriptionFile'))
        self.chooseHeadObjectPushButton.clicked.connect(self.chooseHeadObjectPushButtonClicked)
        self.createSeparationPushButton.clicked.connect(self.createSeparationPushButtonClicked)

    def updatePathOptionVar(self, optionVar, value):
        '''
        '''
        if cmds.optionVar(exists=optionVar):
            cmds.optionVar(stringValue=[optionVar, value])

    def chooseTargetScenePushButtonClicked(self):
        '''
        '''
        if cmds.optionVar(exists='targetsFile'):
            targetsFile = cmds.optionVar(query='targetsFile')
            targetsFilePath = path.dirname(targetsFile)
        else:
            targetsFilePath = cmds.internalVar(userWorkspaceDir=True)

        multipleFilters = "Maya Files (*.ma *.mb);;Maya ASCII (*.ma);;Maya Binary (*.mb);;All Files (*.*)"
        targetsFiles = cmds.fileDialog2(caption='Choose Targets File', startingDirectory=targetsFilePath, fileFilter=multipleFilters, selectFileFilter='ma', fileMode=1, dialogStyle=2, okCaption='Reference')
        if targetsFiles:
            self.targetsFile = targetsFiles[0]
            self.chooseTargetSceneLineEdit.setText(self.targetsFile)
            cmds.optionVar(stringValue=['targetsFile', self.targetsFile])

    def referenceTargetSceneButtonClicked(self):
        '''
        '''
        self.targetsFile = self.chooseTargetSceneLineEdit.text()
        if not path.isfile(self.targetsFile):
            raise ValueError('[ShapeToolsUI] The supplied targets scene {0} does not exist'.format(self.targetsFile))

        referenceGroupName = self.referenceGroupNameLineEdit.text()
        if nameLib.isValidObjectName(referenceGroupName):
            result = cmds.confirmDialog(title='Confirm', message='The current Scene will be lost\nAre you sure?', button=['Yes', 'No'], defaultButton='No', cancelButton='No', dismissString='No')
            if result == 'Yes':
                cmds.file(force=True, new=True)
                cmds.file(self.targetsFile, reference=True, groupReference=True, groupName=referenceGroupName, namespace='trgts')
                meshes = cmds.filterExpand(ex=True, sm=12) or []
                for mesh in meshes:
                    self.otherObjectsListWidget.addItem(mesh)
                self.createSeparationPushButton.setEnabled(True)

    def chooseShapeDescriptionFilePushButtonClicked(self):
        '''
        '''
        if cmds.optionVar(exists='shapeDecriptionFile'):
            self.shapeDecriptionFile = cmds.optionVar(query='shapeDecriptionFile')
            shapeDecriptionFilePath = path.dirname(self.shapeDecriptionFile)
        else:
            shapeDecriptionFilePath = cmds.internalVar(userWorkspaceDir=True)

        shapeDecriptionFiles = cmds.fileDialog2(caption='Choose ShapeDecription File', startingDirectory=shapeDecriptionFilePath, fileFilter="*.json", selectFileFilter='json', fileMode=1, dialogStyle=2, okCaption='Choose')
        if shapeDecriptionFiles:
            self.shapeDecriptionFile = shapeDecriptionFiles[0]
            self.shapeDescriptionLineEdit.setText(self.shapeDecriptionFile)
            cmds.optionVar(stringValue=['shapeDecriptionFile', self.shapeDecriptionFile])

    def chooseHeadObjectPushButtonClicked(self):
        '''
        '''
        items = self.otherObjectsListWidget.selectedItems()
        if items:
            self.chooseHeadObjectLineEdit.setText(items[0].text())

    def createSeparationPushButtonClicked(self):
        '''
        '''
        headObject = self.chooseHeadObjectLineEdit.text()
        otherObjects = [item.text() for item in self.otherObjectsListWidget.selectedItems()]
        shapesDescriptionFile = self.shapeDescriptionLineEdit.text()
        referenceGroupName = self.referenceGroupNameLineEdit.text()
        separationGroupBaseName = self.separationGroupBaseNameLineEdit.text()
        shapeTools.createSeparationScene(headObject, otherObjects, shapesDescriptionFile, referenceGroupName, separationGroupBaseName, verbose=False)
        self.close()


if __name__ == "__main__":
    import sys
    from PySide2.QtGui import QApplication
    import pysideuic
    pysideuic.compileUi(open(path.join(path.dirname(__file__),
                                       "ui/createSeparationScene.ui")), open(path.join(path.dirname(__file__),
                                                                                       "createSeparationScene.py"), 'w'))
    app = QApplication(sys.argv)
    ui = ShapeToolsUI()
    ui.show()
    sys.exit(app.exec_())



