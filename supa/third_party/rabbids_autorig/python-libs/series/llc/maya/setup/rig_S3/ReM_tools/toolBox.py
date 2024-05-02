__author__ = 'Remy Dereux'
__refactor_date__ = 20180607
__refactor_author__ = "Juline"

from series.llc.maya.setup.rig_S3 import ReM_lib, ReM_gui
import os
import maya.cmds as mc
import maya.mel as mel
from PySide2.QtCore import Qt, QTimer, QCoreApplication
from PySide2.QtWidgets import QMainWindow

from functools import partial

import smks_core.maya.deformers.skin_clusters.tools

root = os.path.dirname(__file__).replace('\\', '/')
icon_path = os.path.join(root + '/', 'icons')
ui_file = os.path.join(root + '/', 'ui/toolBox.ui')
form_class, base_class = ReM_gui.load_ui(ui_file, ip=icon_path)


class ToolBox(form_class, base_class):
    """ ToolBox UI """

    def __init__(self, parent=None):
        #
        # run ui
        self.parent = parent or ReM_gui.getMayaWindow()
        super(ToolBox, self).__init__(self.parent)
        self.setupUi(self)
        if isinstance(self.parent, QMainWindow):
            self.setWindowFlags(Qt.Window)
        #
        # init
        self._ui = {}
        self.options = {}
        #
        # -------------------------------------------------------------------------------------------
        # TABS
        # -------------------------------------------------------------------------------------------
        #
        ReM_lib.saveOptionToPrefs('ReM_toolBox_tab', 0, overwrite=False)
        self.tabWidget.currentChanged.connect(self.tabChanged)
        self.tabWidget.setCurrentIndex(mc.optionVar(q='ReM_toolBox_tab'))
        self.setFrameButton([(self.btn_rigActions, self.frame_rigActionsContent),
                             (self.btn_rigColors, self.frame_rigColorsContent),
                             (self.btn_rigConstraints, self.frame_rigConstraintsContent),
                             (self.btn_rigObjects, self.frame_rigObjectsContent),
                             (self.btn_rigShapes, self.frame_rigShapesContent),
                             (self.btn_rigTools, self.frame_rigToolsContent),
                             (self.btn_skinActions, self.frame_skinActionsContent),
                             (self.btn_skinTools, self.frame_skinToolsContent),
                             (self.btn_miscUbi, self.frame_miscUbiContent)])
        ReM_gui.setTabSizePolicy(self.tabWidget, mc.optionVar(q='ReM_toolBox_tab'))
        #
        # -------------------------------------------------------------------------------------------
        # RIG
        # -------------------------------------------------------------------------------------------
        #
        # locator
        locatorMenu = ReM_gui.ContextMenu(self.btn_locator)
        locatorMenu.addRadiosGroup('center', 'pivot', 'component', 'shell',
                                   title='Align', checked='center', sepDown=True,
                                   command=lambda action:ReM_lib.saveOptionToPrefs('ReM_toolBox_locatorAlign', action.text()))
        locatorMenu.addRadiosGroup('world', 'parent', 'node', 'insert', 'tpl',
                                   title='Parent', checked='world', sepDown=True,
                                   command=lambda action:ReM_lib.saveOptionToPrefs('ReM_toolBox_locatorParent', action.text()))
        ReM_lib.saveOptionToPrefs('ReM_toolBox_locatorAlign', 'center', overwrite=False)
        ReM_lib.saveOptionToPrefs('ReM_toolBox_locatorParent', 'world', overwrite=False)
        if mc.optionVar(q='ReM_toolBox_locatorAlign') in locatorMenu.items:
            locatorMenu.items[mc.optionVar(q='ReM_toolBox_locatorAlign')].setChecked(True)
        if mc.optionVar(q='ReM_toolBox_locatorParent') in locatorMenu.items:
            locatorMenu.items[mc.optionVar(q='ReM_toolBox_locatorParent')].setChecked(True)
        self.btn_locator.clicked.connect(lambda: ReM_lib.createDagNode(mc.ls(sl=True, fl=True),
                                                                       type='locator',
                                                                       align=mc.optionVar(q='ReM_toolBox_locatorAlign'),
                                                                       parent=mc.optionVar(q='ReM_toolBox_locatorParent')))
        #
        # transform
        transformMenu = ReM_gui.ContextMenu(self.btn_transform)
        transformMenu.addRadiosGroup('center', 'pivot', 'component', 'shell',
                                     title='Align', checked='pivot', sepDown=True,
                                     command=lambda action:ReM_lib.saveOptionToPrefs('ReM_toolBox_transformAlign', action.text()))
        transformMenu.addRadiosGroup('world', 'parent', 'node', 'insert',
                                     title='Parent', checked='insert', sepDown=True,
                                     command=lambda action:ReM_lib.saveOptionToPrefs('ReM_toolBox_transformParent', action.text()))
        ReM_lib.saveOptionToPrefs('ReM_toolBox_transformAlign', 'pivot', overwrite=False)
        ReM_lib.saveOptionToPrefs('ReM_toolBox_transformParent', 'insert', overwrite=False)
        if mc.optionVar(q='ReM_toolBox_transformAlign') in transformMenu.items:
            transformMenu.items[mc.optionVar(q='ReM_toolBox_transformAlign')].setChecked(True)
        if mc.optionVar(q='ReM_toolBox_transformParent') in transformMenu.items:
            transformMenu.items[mc.optionVar(q='ReM_toolBox_transformParent')].setChecked(True)
        self.btn_transform.clicked.connect(lambda: ReM_lib.createDagNode(mc.ls(sl=True, fl=True),
                                                                         type='transform',
                                                                         align=mc.optionVar(q='ReM_toolBox_transformAlign'),
                                                                         parent=mc.optionVar(q='ReM_toolBox_transformParent')))
        #
        # hook
        self.btn_hook.clicked.connect(lambda: ReM_lib.createHook(mc.ls(sl=True)))
        #
        # joint
        jointMenu = ReM_gui.ContextMenu(self.btn_joint)
        jointMenu.addRadiosGroup('center', 'pivot', 'component', 'shell',
                                 title='Align', checked='center', sepDown=True,
                                 command=lambda action:ReM_lib.saveOptionToPrefs('ReM_toolBox_jointAlign', action.text()))
        jointMenu.addRadiosGroup('world', 'parent', 'node', 'insert',
                                 title='Parent', checked='world', sepDown=True,
                                 command=lambda action:ReM_lib.saveOptionToPrefs('ReM_toolBox_jointParent', action.text()))
        jointMenu.addRadiosGroup('none', 'jnt', 'sk', 'tpl',
                                 title='Prefixe', checked='none', sepDown=True,
                                 command=lambda action:ReM_lib.saveOptionToPrefs('ReM_toolBox_jointType', action.text()))
        ReM_lib.saveOptionToPrefs('ReM_toolBox_jointAlign', 'center', overwrite=False)
        ReM_lib.saveOptionToPrefs('ReM_toolBox_jointParent', 'world', overwrite=False)
        ReM_lib.saveOptionToPrefs('ReM_toolBox_jointType', 'jnt', overwrite=False)
        if mc.optionVar(q='ReM_toolBox_jointAlign') in jointMenu.items:
            jointMenu.items[mc.optionVar(q='ReM_toolBox_jointAlign')].setChecked(True)
        if mc.optionVar(q='ReM_toolBox_jointParent') in jointMenu.items:
            jointMenu.items[mc.optionVar(q='ReM_toolBox_jointParent')].setChecked(True)
        if mc.optionVar(q='ReM_toolBox_jointType') in jointMenu.items:
            jointMenu.items[mc.optionVar(q='ReM_toolBox_jointType')].setChecked(True)
        self.btn_joint.clicked.connect(lambda: ReM_lib.createDagNode(mc.ls(sl=True, fl=True),
                                                                     type='joint',
                                                                     align=mc.optionVar(q='ReM_toolBox_jointAlign'),
                                                                     parent=mc.optionVar(q='ReM_toolBox_jointParent'),
                                                                     prefixe=mc.optionVar(q='ReM_toolBox_jointType')))
        #
        # others
        self.btn_hierarchy.clicked.connect(lambda: ReM_lib.createHierarchy(mc.ls(sl=True)))
        self.btn_cluster.clicked.connect(lambda: ReM_lib.createClusters(mc.ls(sl=True)))
        self.btn_rigBase.clicked.connect(ReM_lib.rigBase)
        self.btn_squash.clicked.connect(lambda: ReM_lib.squashControl(mc.ls(sl=True)))
        #
        # -------------------------------------------------------------------------------------------
        # SHAPES
        # -------------------------------------------------------------------------------------------
        #
        # axis
        ReM_lib.saveOptionToPrefs('ReM_toolBox_shapeAxis', 'Y', overwrite=False)
        if mc.optionVar(q='ReM_toolBox_shapeAxis') == 'X':
            self.comb_shapeAxis.setCurrentIndex(0)
        elif mc.optionVar(q='ReM_toolBox_shapeAxis') == 'Y':
            self.comb_shapeAxis.setCurrentIndex(1)
        elif mc.optionVar(q='ReM_toolBox_shapeAxis') == 'Z':
            self.comb_shapeAxis.setCurrentIndex(2)
        self.comb_shapeAxis.currentIndexChanged[str].connect(
            lambda: ReM_lib.saveOptionToPrefs('ReM_toolBox_shapeAxis', self.comb_shapeAxis.currentText()))
        #
        # replace
        ReM_lib.saveOptionToPrefs('ReM_toolBox_shapeReplace', False, overwrite=False)
        self.chk_shapeReplace.setChecked(mc.optionVar(q='ReM_toolBox_shapeReplace'))
        self.chk_shapeReplace.stateChanged.connect(
            lambda: ReM_lib.saveOptionToPrefs('ReM_toolBox_shapeReplace', self.chk_shapeReplace.isChecked()))
        #
        # instance
        ReM_lib.saveOptionToPrefs('ReM_toolBox_shapeInstance', False, overwrite=False)
        self.chk_shapeInstance.setChecked(mc.optionVar(q='ReM_toolBox_shapeInstance'))
        self.chk_shapeInstance.stateChanged.connect(
            lambda: ReM_lib.saveOptionToPrefs('ReM_toolBox_shapeInstance', self.chk_shapeInstance.isChecked()))
        #
        # first
        ReM_lib.saveOptionToPrefs('ReM_toolBox_shapeFirst', False, overwrite=False)
        self.chk_shapeFirst.setChecked(mc.optionVar(q='ReM_toolBox_shapeFirst'))
        self.chk_shapeFirst.stateChanged.connect(
            lambda: ReM_lib.saveOptionToPrefs('ReM_toolBox_shapeFirst', self.chk_shapeFirst.isChecked()))
        #
        # move
        ReM_lib.saveOptionToPrefs('ReM_toolBox_shapeMove', False, overwrite=False)
        self.chk_shapeMove.setChecked(mc.optionVar(q='ReM_toolBox_shapeMove'))
        self.chk_shapeMove.stateChanged.connect(
            lambda: ReM_lib.saveOptionToPrefs('ReM_toolBox_shapeMove', self.chk_shapeMove.isChecked()))
        #
        # parentShape
        self.btn_parentShape.clicked.connect(
            lambda: ReM_lib.attachShape(mc.ls(sl=True),
                                       replace=mc.optionVar(q='ReM_toolBox_shapeReplace'),
                                       instance=mc.optionVar(q='ReM_toolBox_shapeInstance'),
                                       first=mc.optionVar(q='ReM_toolBox_shapeFirst'),
                                       move=mc.optionVar(q='ReM_toolBox_shapeMove')))
        #
        # create shapes
        all_shapes = [self.btn_circle, self.btn_sphere, self.btn_square, self.btn_roundedSquare, self.btn_cube, self.btn_cross,
                      self.btn_line, self.btn_singleArrow1, self.btn_singleArrow2, self.btn_singleArrow3,
                      self.btn_doubleArrow1, self.btn_doubleArrow2, self.btn_singleCurvedArrow1,
                      self.btn_singleCurvedArrow2, self.btn_doubleCurvedArrow1, self.btn_doubleCurvedArrow2,
                      self.btn_quadrupleArrow1, self.btn_quadrupleArrow2, self.btn_rigAdd, self.btn_empty,
                      self.btn_singleHandle, self.btn_doubleHandle, self.btn_quadrupleHandle]
        for shape in all_shapes:
            f = shape.objectName().split('_')[-1]
            shape.clicked.connect(
                lambda f=f: ReM_lib.createCurve(
                    mc.ls(sl=True),
                    form=f,
                    axis=mc.optionVar(q='ReM_toolBox_shapeAxis'),
                    replace=mc.optionVar(q='ReM_toolBox_shapeReplace'),
                    instance=mc.optionVar(q='ReM_toolBox_shapeInstance'),
                    move=mc.optionVar(q='ReM_toolBox_shapeMove')
                )
            )
        #
        # -------------------------------------------------------------------------------------------
        # COLORS
        # -------------------------------------------------------------------------------------------
        #
        self.btn_default.clicked.connect(lambda: ReM_lib.setNodeColor(mc.ls(sl=True), default=0))
        self.btn_blue.clicked.connect(lambda: ReM_lib.setNodeColor(mc.ls(sl=True), colorIndex=6))
        self.btn_yellow.clicked.connect(lambda: ReM_lib.setNodeColor(mc.ls(sl=True), colorIndex=17))
        self.btn_green.clicked.connect(lambda: ReM_lib.setNodeColor(mc.ls(sl=True), colorIndex=14))
        self.btn_red.clicked.connect(lambda: ReM_lib.setNodeColor(mc.ls(sl=True), colorIndex=13))
        self.btn_colorTool.clicked.connect(lambda: self.launchPythonUi('ReM_tools', 'ColorTool'))
        #
        # -------------------------------------------------------------------------------------------
        # CONSTRAINTS
        # -------------------------------------------------------------------------------------------
        #
        self.btn_curveAttach.clicked.connect(lambda: ReM_lib.curveAttach(mc.ls(sl=True)[-1], mc.ls(sl=True)[0:-1]))
        surfAttachMenu = ReM_gui.ContextMenu(self.btn_surfaceAttach)
        surfAttachMenu.addCheckBoxs(('scale', lambda checked:ReM_lib.saveOptionToPrefs('ReM_toolBox_surfAttachScale', checked)))
        ReM_lib.saveOptionToPrefs('ReM_toolBox_surfaceAttachScale', 1, overwrite=False)
        surfAttachMenu.items['scale'].setChecked(mc.optionVar(q='ReM_toolBox_surfAttachScale'))
        self.btn_surfaceAttach.clicked.connect(lambda: ReM_lib.surfaceAttach(mc.ls(sl=True, fl=True), scale=mc.optionVar(q='ReM_toolBox_surfAttachScale')))
        #
        # -------------------------------------------------------------------------------------------
        # ACTIONS
        # -------------------------------------------------------------------------------------------
        #
        self.btn_autoSetCtrls.clicked.connect(ReM_lib.autoSetCtrls)
        self.btn_jointDisplay.clicked.connect(lambda: ReM_lib.jointsDisplay(mc.ls(sl=True)))
        self.btn_handleDisplay.clicked.connect(lambda: ReM_lib.handleDisplay(mc.ls(sl=True)))
        self.btn_localAxisDisplay.clicked.connect(lambda: ReM_lib.localAxisDisplay(mc.ls(sl=True)))
        self.btn_curveOnClusters.clicked.connect(
            lambda: ReM_lib.autoWeightCurveOnClusters(mc.ls(sl=True)[-1], mc.ls(sl=True)[0:-1]))
        self.btn_setBindPose.clicked.connect(lambda: ReM_lib.setBindPose(mc.ls(sl=True)))
        #
        # -------------------------------------------------------------------------------------------
        # TOOLS
        # -------------------------------------------------------------------------------------------
        #
        self.btn_wireTool.clicked.connect(lambda: self.launchPythonUi('ReM_tools', 'WireTool'))
        self.btn_attributeTool.clicked.connect(lambda: self.launchPythonUi('ReM_tools', 'AttributeTool'))
        self.btn_controlsVisTool.clicked.connect(lambda: self.launchPythonUi('ReM_tools', 'ControlsVisTool'))
        #
        # -------------------------------------------------------------------------------------------
        # SKIN
        # -------------------------------------------------------------------------------------------
        #
        self.btn_copySkin.clicked.connect(self.copySkin)
        self.btn_resetSkin.clicked.connect(self.resetSkin)
        self.btn_transferWeights.clicked.connect(lambda: self.launchPythonUi('ReM_tools', 'TransferWeightsTool'))
        self.btn_labelJoints.clicked.connect(lambda: ReM_lib.label_joints(mc.ls(sl=True)))
        self.btn_lockJoints.clicked.connect(self.lockJoints)
        self.btn_makeLocal.clicked.connect(self.makeLocal)
        self.btn_skinPaster.clicked.connect(
            lambda: self.execMelScript('ReM_tools', 'qa_skinPasterUI', 'qa_skinPasterUI;'))
        #
        # -------------------------------------------------------------------------------------------
        # UBISOFT
        # -------------------------------------------------------------------------------------------
        #
        self.btn_geoShapes.clicked.connect(ReM_lib.showHideGeoShapes)
        self.btn_ctrlSetInTrash.clicked.connect(ReM_lib.removeCtrlSetFromTrash)
        self.btn_prepareUvStp.clicked.connect(ReM_lib.prepareUvStp)
        self.btn_valuesOnCtrl.clicked.connect(ReM_lib.sendCtrlValueOnRoot)
        self.btn_updateFromUV.clicked.connect(ReM_lib.updateFromUV)
        self.btn_rangeStpRig.clicked.connect(lambda: ReM_lib.rangeSTPRig(mc.ls(sl=True)))
        self.btn_patchAutoRig.clicked.connect(ReM_lib.patchAutoRig)
        self.btn_finalizePuppet.clicked.connect(ReM_lib.finalizePuppet)

    # -------------------------------------------------------------------------------------------
    # UI
    # -------------------------------------------------------------------------------------------

    def resizeWindow(self):
        """ resize window """
        QCoreApplication.processEvents()
        self.resize(self.frameSize().width(), self.sizeHint().height())
        if not isinstance(self.parent, QMainWindow):
            self.parent.resize(self.frameSize().width(), self.sizeHint().height())

    def tabChanged(self, integer):
        """
        actions when tab changed
        :param integer: tab index
        """
        ReM_gui.setTabSizePolicy(self.tabWidget, integer)
        ReM_lib.saveOptionToPrefs('ReM_toolBox_tab', self.tabWidget.currentIndex())
        QTimer.singleShot(10, self.resizeWindow)

    def setFrameButton(self, frameWidgets):
        """
        set frame button to show hide groups
        :param frameWidgets:
        """
        for widget in frameWidgets:
            name = str(widget[0].objectName()).partition('_')[2]
            if not mc.optionVar(ex='ReM_liTools_' + name):
                mc.optionVar(iv=('ReM_liTools_' + name, 1))
            widget[0].toggled.connect(partial(ReM_lib.saveOptionToPrefs, 'ReM_liTools_' + name))
            widget[0].setChecked(mc.optionVar(q='ReM_liTools_' + name))
            if not widget[0].isChecked():
                widget[1].hide()
            widget[0].clicked.connect(lambda: QTimer.singleShot(10, self.resizeWindow))
            # set layout spacing for 2014
            if mc.about(version=True) == '2014':
                widget[1].layout().setSpacing(0)

    # -------------------------------------------------------------------------------------------
    # ACTIONS
    # -------------------------------------------------------------------------------------------

    def launchPythonUi(self, package, function):
        """
        launch python ui
        :param package: package
        :param function: class ui
        """
        name = 'ReM_' + function
        if self._ui.get(name):
            self._ui[name].close()
        p = __import__(package)
        self._ui[name] = getattr(p, function)()
        self._ui[name].show()

    @staticmethod
    def execMelScript(package, script, function):
        """
        execute a mel script
        :param function: function
        :param script: script
        :param package: package
        """
        path = os.path.join(os.path.dirname(root) + '/', package)
        mel.eval('source "{0}{1}"'.format(path + '/', script + '.mel'))
        mel.eval(function)

    # -------------------------------------------------------------------------------------------
    # SKIN ACTIONS
    # -------------------------------------------------------------------------------------------

    @staticmethod
    def resetSkin():
        """ reset skinCluster """
        for node in mc.ls(sl=True, fl=True):
            skincluster = mel.eval('findRelatedSkinCluster ' + node)
            if skincluster:
                smks_core.maya.deformers.skin_clusters.tools.reset_skin()

    @staticmethod
    def copySkin():
        """ copy skinCluster """
        if mc.ls(sl=True):
            skincluster = mel.eval('findRelatedSkinCluster ' + mc.ls(sl=True, fl=True)[0])
            if skincluster:
                smks_core.maya.deformers.skin_clusters.tools.copy_skin(mc.ls(sl=True, fl=True)[1::])

    @staticmethod
    def lockJoints():
        """ lock joints """
        for node in mc.ls(sl=True, fl=True):
            skincluster = mel.eval('findRelatedSkinCluster ' + node)
            if skincluster:
                ReM_lib.SkinCluster(skincluster).lock_influences(t=True)

    @staticmethod
    def makeLocal():
        """ make skincluster local """
        for node in mc.ls(sl=True, fl=True):
            skincluster = mel.eval('findRelatedSkinCluster ' + node)
            if skincluster:
                ReM_lib.SkinCluster(skincluster).makeLocal()
