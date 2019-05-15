try:
    from shiboken import wrapInstance, getCppPointer
except ImportError:
    from shiboken2 import wrapInstance, getCppPointer

from qtpy import QtGui, QtCore, QtWidgets

import maya
from maya import OpenMayaUI as mui
from maya.app.general.mayaMixin import MayaQWidgetDockableMixin
import maya.cmds as cmds
import maya.mel as mel


class facialUI_dialog(MayaQWidgetDockableMixin, QtWidgets.QDialog):
    toolName = 'facialUI_Widget'

    def __init__(self, parent=None):
        self.deleteInstance()

        super(facialUI_dialog, self).__init__(parent= parent)
        mayaMainWindowPtr = mui.MQtUtil.mainWindow()
        self.mayaMainWindow = wrapInstance(long(mayaMainWindowPtr), QtWidgets.QMainWindow)
        self.setObjectName(self.__class__.toolName)  # Make this unique enough if using it to clear previous instance!

        self.resize(500, 600)
        self.setWindowTitle("Facial UI")
        self.setWindowFlags(QtCore.Qt.WindowStaysOnTopHint)
        self.setMouseTracking(True)
        self.installEventFilter(self)

        self.charChoice = QtWidgets.QLabel('Character Name')

        self.modelPanel = ''
        self.modEdName  = 'facialUI_modelEditor'
        self.cameraName = cmds.camera(n='facialUI_cam')[0]
        cmds.setAttr(self.cameraName + '.v', 0)
        self.camWid     = self.camLabel()
        self.charLyt    = self.charLayout()
        self.scriptLyt  = self.scriptLayout()
        self.viewLyt    = self.viewLayout()
        self.closeLyt   = self.closeLayout()

        self.mainLayout = QtWidgets.QVBoxLayout()
        self.mainLayout.setContentsMargins(5, 5, 5, 10)
        self.mainLayout.addLayout(self.charLyt)
        self.mainLayout.addLayout(self.scriptLyt)
        self.mainLayout.addLayout(self.viewLyt)
        self.mainLayout.addWidget(self.camWid)
        self.mainLayout.addLayout(self.closeLyt)

        self.setLayout(self.mainLayout)


    def charLayout(self):
        self.charChoice.setAlignment(QtCore.Qt.AlignCenter)
        self.charChoice.setFixedHeight(25)
        reloadBtn  = UI_utilities().button('R', 20, '')
        closeBtn   = UI_utilities().button('C', 20, '')

        charLayout = QtWidgets.QHBoxLayout()
        charLayout.addWidget(self.charChoice)
        charLayout.addWidget(reloadBtn)
        charLayout.addWidget(closeBtn)

        reloadBtn.clicked.connect(self.reloadFunc)
        closeBtn.clicked.connect(self.closeFunc)
        self.assignCharName()
        self.charChoice.setContextMenuPolicy(QtCore.Qt.CustomContextMenu)
        self.charChoice.customContextMenuRequested.connect(self.charMenu)

        return charLayout

    def scriptLayout(self):
        layout = QtWidgets.QHBoxLayout()
        btn    = QtWidgets.QPushButton('Focus Camera')

        layout.addWidget(btn)
        btn.clicked.connect(self.focusCam)

        return layout

    def viewLayout(self):
        viewLayout = QtWidgets.QVBoxLayout()
        viewLayout.setContentsMargins(0, 0, 0, 0)
        # need to set a name so it can be referenced by maya node path
        viewLayout.setObjectName('viewLayout')
        # First use shiboken to unwrap the layout into a pointer
        # Then get the full path to the UI in maya as a string
        layout = mui.MQtUtil.fullName(long(getCppPointer(viewLayout)[0]))
        paneLayoutName = cmds.paneLayout()
        # Find a pointer to the paneLayout that we just created
        ptr = mui.MQtUtil.findControl(paneLayoutName)
        # Wrap the pointer into a python QObject
        paneLayout = wrapInstance(long(ptr), QtWidgets.QWidget)

        modelPanelName = cmds.modelEditor(self.modEdName, cam=self.cameraName)
        cmds.modelEditor(modelPanelName, e=True,  hud=False, gr=False, m=True, dtx=True, dl='default', da='smoothShaded', ha=False, j=False)
        #cmds.modelEditor(modelPanelName, e=True, hud=False, gr=False, m=False, nc=True, dl=True, alo=False)
        # Find a pointer to the modelPanel that we just created
        ptr = mui.MQtUtil.findControl(modelPanelName)
        # Wrap the pointer into a python QObject
        self.modelPanel = wrapInstance(long(ptr), QtWidgets.QWidget)
        # add our QObject reference to the paneLayout to our layout
        paneLayout.setMinimumSize(300, 300)
        viewLayout.addWidget(paneLayout)


        self.isolateCamView(self.getPrefix())
        self.snapping(self.getPrefix(), 'front')
        self.createCamMenu(paneLayoutName)


        return viewLayout

    def focusCam(self):
        cmds.viewFit(self.cameraName, f=.5)

    def camLabel(self):
        label = QtWidgets.QLabel('FUI_Front')
        label.setAlignment(QtCore.Qt.AlignCenter)
        label.setFixedHeight(15)
        label.setMinimumWidth(300)
        return label

    def closeLayout(self):
        space = QtWidgets.QLabel('')
        reloadCamBtn = QtWidgets.QPushButton('Reload camera')
        closeBtn = QtWidgets.QPushButton('Close')

        layout = QtWidgets.QHBoxLayout()
        layout.addWidget(space)
        layout.addWidget(reloadCamBtn)
        layout.addWidget(closeBtn)

        reloadCamBtn.clicked.connect(self.reloadCam)
        closeBtn.clicked.connect(self.closeFunc)

        return layout

    def assignCharName(self):
        if self.listChars:
            self.charChoice.setText(self.listChars()[0])

    def reloadFunc(self):
        self.close()
        facialUI_dialog().show(dockable=True)

    def closeFunc(self):
        self.close()

    def reloadCam(self):
        self.snapping(self.getPrefix(), 'front')

    def snapping(self, char, position):
        cam     = self.cameraName
        snapper = char + 'facialUI_' + position
        aim     = char + 'facialUI_center'
        up      = ''

        if cmds.objExists(snapper):
            posT = cmds.xform(snapper, q=True, ws=True, t=True)

            if 'front' in snapper or 'right' in snapper or 'left' in snapper:
                up = char + 'facialUI_top'
            elif 'top' in snapper or 'bottom' in snapper:
                up = char + 'facialUI_front'

            cmds.xform(cam, ws=True, t=(posT[0], posT[1], posT[2]))
            if not 'camera' in snapper:
                cmds.aimConstraint(aim, cam, o=(0,0,0), w=1, aimVector=(0,0,-1), upVector=(0,1,0), worldUpType='object', worldUpObject=up)
                cmds.delete(cam + '_aimConstraint1')

            mel.eval('catchQuiet(`parent ' + cam + ' ' + aim + '`)')

            self.camWid.setText('FUI_' + position.title())

    def isolateCamView(self, char):
        setUI = char + 'facialUI_set'
        if not cmds.objExists(setUI):
            setUI = char + 'facial:UI_set'

        if cmds.objExists(setUI):
            cmds.modelEditor(self.modEdName, e=True, vs=False)

            cmds.select(setUI, r=True)
            cmds.modelEditor(self.modEdName, e=True, vs=True)
            cmds.select(cl=True)
        else:
            print char, ' FacialUI setup doesn\'t exists'

    def facialSetupScene(self):
        setupScene = cmds.ls('facialUI_center')
        return setupScene

    def listFacialSetup(self):
        facialCenter = []
        if self.facialSetupScene():
            facialCenter = self.facialSetupScene()
        else:
            facialCenter = cmds.ls('*:facialUI_center')

        return  facialCenter

    def listChars(self):
        facialCenter = self.listFacialSetup()
        chars        = []

        if (self.facialSetupScene() and facialCenter) or (not self.facialSetupScene() and not facialCenter):
            sceneName = cmds.file(q=True, sn=True)
            parts = sceneName.split('/')
            char  = parts[-1].split('_')[0]
            chars.append(char)
        else:
            for center in facialCenter :
                c = center.split(':')[0]
                chars.append(c)
        return chars

    def getPrefix(self):
        pfx = ''
        if self.facialSetupScene():
            pfx = ''
        else:
            pfx = self.charChoice.text() + ':'
        return pfx

    def charMenu(self):
        if not self.facialSetupScene():
            rightCMenu = QtWidgets.QMenu()
            for char in self.listChars():
                rightCMenu.addAction(char, lambda c=char: self.switchChar(c))
            rightCMenu.exec_(QtGui.QCursor.pos())

    def switchChar(self, char):
        actualChar = self.charChoice.text()
        if char != actualChar:
            self.snapping(char + ':', 'front')
            self.isolateCamView(char + ':')
            self.charChoice.setText(char)

    def showEvent(self, event):
        super(facialUI_dialog, self).showEvent(event)
        # maya can lag in how it repaints UI. Force it to repaint
        # when we show the window.
        self.modelPanel.repaint()

    def dockCloseEventTriggered(self):
        self.deleteInstance()


    def cleanForUI(self):
        for obj in ['facialUI_modelEditor', 'facialUI_cam1']:
            if cmds.objExists(obj):
                cmds.delete(obj)
            if cmds.modelEditor(obj, q=True, ex=True):
                cmds.deleteUI(obj)

    def deleteInstance(self):
        self.cleanForUI()

        mayaMainWindowPtr = mui.MQtUtil.mainWindow()
        mayaMainWindow    = wrapInstance(long(mayaMainWindowPtr), QtWidgets.QMainWindow)  # Important that it's QMainWindow, and not QWidget/QDialog

        # Go through main window's children to find any previous instances
        for obj in mayaMainWindow.children():
            if type(obj) == maya.app.general.mayaMixin.MayaQDockWidget:
                # if obj.widget().__class__ == self.__class__: # Alternatively we can check with this, but it will fail if we re-evaluate the class
                if obj.widget().objectName() == self.__class__.toolName:  # Compare object names
                    # If they share the same name then remove it
                    print ('Deleting instance {0}'.format(obj))
                    mayaMainWindow.removeDockWidget( obj)  # This will remove from right-click menu, but won't actually delete it! ( still under mainWindow.children() )
                    # Delete it for good
                    obj.setParent(None)
                    obj.deleteLater()
                    break


    def createCamMenu(self, panel):
        menu = cmds.popupMenu('facialUI_LC_MM', p=panel, mm=True, b=1, ctl=True)

        itemLabel = ['Persp', 'Camera', 'Right', 'Bottom', 'Front', 'Left', 'Top']
        itemPos   = ['N', 'NE', 'E', 'SE', 'S', 'W', 'NW']

        for i in range(len(itemLabel)):
            if itemLabel[i] == 'Camera':
                self.cameraChoiceMenu(menu)
            else:
                mn = cmds.menuItem(l='   ' + itemLabel[i] + '   ', rp=itemPos[i], p=menu)
                com = lambda cv=i, v=itemLabel[i]: self.camSnap(v)
                cmds.menuItem(mn, e=True, c=com)

    def camSnap(self, view):
        side = view.lower()

        if side == 'persp':
            self.snapping(self.getPrefix(), 'front')
            cmds.setAttr(self.cameraName + '.orthographic', 0)
        elif side.startswith('camera_id'):
            snapper = self.getPrefix() + 'facialUI_camera'
            mel.eval('catchQuiet(`delete ' + snapper + '_parentConstraint1`)')
            cmds.parentConstraint(view, snapper, w=1)

            self.snapping(self.getPrefix(), 'camera')
            cmds.setAttr(self.cameraName + '.orthographic', 0)

        else:
            self.snapping(self.getPrefix(), side)
            cmds.setAttr(self.cameraName + '.orthographic', 1)
            cmds.setAttr(self.cameraName + '.orthographicWidth', 100)
            self.camWid.setText('FUI_' + side.title() + '  orthographic')

    def cameraChoiceMenu(self, menu):
        allCam = self.findCam()
        if allCam:
            mn = cmds.menuItem(l='   Camera   ', rp='NE', sm=True, p=menu)

            for i in range(len(allCam)):
                command = lambda i, vi=allCam[i] : self.camSnap(vi)
                cmds.menuItem(l=allCam[i], c=command)

    def findCam(self):
        allCam = cmds.ls('Camera_id*:*', type='transform')
        return allCam


class UI_utilities:
    def button(self, *args):
        label, size, color = (var for var in args)
        button = QtWidgets.QPushButton(label)
        button.setFixedSize(size, size)
        return button


def run():
    facialUI_dialog().show(dockable=True)
