from qtpy import QtCore, QtGui, QtWidgets

import maya.cmds as cmds
import maya.OpenMayaUI as mui

try:
    from shiboken import wrapInstance
except ImportError:
    from shiboken2 import wrapInstance

from .facialUI_setup import facialUI_setupCam as face
from maya.app.general.mayaMixin import MayaQWidgetDockableMixin

class facialUI_setupWin(QtWidgets.QDialog):
    def __init__(self, parent):
        self.deleteInstance()

        super(facialUI_setupWin, self).__init__(parent)

        self.setWindowTitle("Facial UI - SETUP")
        self.setFixedSize(250, 220)

        self.horizontalLine = QtWidgets.QFrame()
        self.horizontalLine.setFrameStyle(QtWidgets.QFrame.HLine)
        self.horizontalLine.setSizePolicy(QtWidgets.QSizePolicy.Minimum, QtWidgets.QSizePolicy.Expanding)


        self.head, self.centerHead, self.parent1, self.parent2 = \
            QtWidgets.QLineEdit(), QtWidgets.QLineEdit(), QtWidgets.QLineEdit(), QtWidgets.QLineEdit()

        self.createSetup = QtWidgets.QPushButton('Create Setup')
        self.tempLayout = self.formSetup([self.head, self.centerHead], ['head_facial_dialog', 'Selection Head Center'], self.createSetup)

        self.confirmSetup = QtWidgets.QPushButton('CONFIRM Setup')
        self.setupLayout = self.formSetup([self.parent1, self.parent2], ['c_neck_1_anim', 'c_head_anim'], self.confirmSetup)

        self.mainLayout = QtWidgets.QVBoxLayout()
        self.mainLayout.setContentsMargins(10, 10, 10, 15)
        self.mainLayout.addLayout(self.tempLayout)
        self.mainLayout.addWidget(self.horizontalLine)
        self.mainLayout.addLayout(self.setupLayout)
        self.setLayout(self.mainLayout)

        self.createSetup.clicked.connect(self.doCreateSetup)
        self.confirmSetup.clicked.connect(self.doConfirmSetup)


    def doCreateSetup(self):
        print('\nCreating facial setup for UI')
        face(self.head.text()).createTemp(self.centerHead.text())
        print('>> Temporary setup DONE\n')


    def doConfirmSetup(self):
        print('\nConfirming facial setup for UI')
        face(self.head.text()).validateSetup(self.parent1.text(), self.parent2.text())
        print('>> Facial setup for UI DONE\n')
        self.close()



    def formSetup(self, toFill, indication, finalBtn):
        partLayout = QtWidgets.QVBoxLayout()
        for i in range(len(toFill)):
            layout = QtWidgets.QHBoxLayout()
            btn    = QtWidgets.QPushButton('<-')
            btn.setFixedSize(20,15)

            toFill[i].setText(indication[i])
            toFill[i].setReadOnly(True)

            layout.addWidget(toFill[i])
            layout.addWidget(btn)

            partLayout.addLayout(layout)

            btn.clicked.connect(lambda line=toFill[i]: self.fillWithSel(line))

        partLayout.addWidget(finalBtn)

        return partLayout



    def fillWithSel(self, line):
        sel = self.getRealSel()
        if sel:
            if len(sel) == 1 :
                line.setText(sel[0])
            elif len(sel) > 1:
                line.setText(str(sel))

    def getRealSel(self):
        sel = cmds.ls(sl=True)
        if len(sel)>1:
            lastVG = sel[-1]
            lastV = (lastVG.split(':'))[-1].replace(']', '')

            firstVG = sel[0]
            firstV = sel[0].split(':')

            sel = [':'.join([firstV[0], lastV + ']'])]
        return sel


    def dockCloseEventTriggered(self):
        self.deleteInstance()

    def deleteInstance(self):
        import maya.app
        mayaMainWindowPtr = mui.MQtUtil.mainWindow()
        mayaMainWindow = wrapInstance(int(mayaMainWindowPtr), QtWidgets.QMainWindow)  # Important that it's QMainWindow, and not QWidget/QDialog

        # Go through main window's children to find any previous instances
        for obj in mayaMainWindow.children():
            if type(obj) == maya.app.general.mayaMixin.MayaQDockWidget:
                # if obj.widget().__class__ == self.__class__: # Alternatively we can check with this, but it will fail if we re-evaluate the class
                if obj.widget().objectName() == self.__class__.toolName:  # Compare object names
                    # If they share the same name then remove it
                    print(('Deleting instance {0}'.format(obj)))
                    mayaMainWindow.removeDockWidget( obj)  # This will remove from right-click menu, but won't actually delete it! ( still under mainWindow.children() )
                    # Delete it for good
                    obj.setParent(None)
                    obj.deleteLater()


def show():
    # get a pointer to the maya main window
    ptr = mui.MQtUtil.mainWindow()
    # use shiboken to wrap the pointer into a QObject
    win = wrapInstance(int(ptr), QtWidgets.QWidget)
    d = facialUI_setupWin(win)
    d.show()

    return d