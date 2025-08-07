__author__ = 'Remy Dereux'
__refactor_date__ = 20180607
__refactor_author__ = "Juline"


from series.llc.maya.setup.rig_S3 import ReM_core, ReM_gui, ReM_lib
import os
import re
import maya.cmds as mc
from PySide2.QtCore import Qt
from functools import partial


root = os.path.dirname(__file__).replace('\\', '/')
icon_path = os.path.join(root + '/', 'icons/')
ui_file = os.path.join(root + '/', 'ui/controlsVisTool.ui')
form_class, base_class = ReM_gui.load_ui(ui_file, ip=icon_path)


class ControlsVisTool(form_class, base_class):

    def __init__(self, parent=ReM_gui.getMayaWindow()):
        # run ui
        super(ControlsVisTool, self).__init__(parent)
        self.setWindowFlags(Qt.Window)
        self.setupUi(self)

        # init
        self.controls = ControlsVis()
        ReM_gui.listWidget_addItems(self.lv_controls, self.controls.controls, clearBefore=True)
        # actions
        self.btn_add.clicked.connect(lambda: self.addControls(mc.ls(sl=True)))
        self.btn_remove.clicked.connect(lambda: self.removeControls(mc.ls(sl=True)))
        self.btn_refresh.clicked.connect(self.refresh)
        # filter listwidget
        self.txt_filter.textChanged.connect(self.filterSearch)
        # listwidget right click
        ReM_gui.contextMenu(self, self.lv_controls, 'controls',
                       [('Remove selected', partial(self.deleteItems, mode='selected')),
                        ('Remove all', partial(self.deleteItems, mode='all'))])
        # warning rigGroup
        if not self.controls.rigGroup:
            ReM_gui.setLineInfo(self.line_info, 'No rigGroup in this scene', c='yellow')

    def refresh(self):
        self.controls = ControlsVis()
        ReM_gui.listWidget_addItems(self.lv_controls, self.controls.controls, clearBefore=True)
        ReM_gui.setLineInfo(self.line_info, '')
        if not self.controls.rigGroup:
            ReM_gui.setLineInfo(self.line_info, 'No rigGroup in this scene', c='yellow')

    @ReM_core.undoable
    def addControls(self, *nodes):
        nodes = ReM_core.convertToList(nodes)
        self.controls.addControls(nodes)
        ReM_gui.listWidget_addItems(self.lv_controls, self.controls.controls, clearBefore=True)
        ReM_gui.setLineInfo(self.line_info, 'Controls added')

    @ReM_core.undoable
    def removeControls(self, *nodes):
        nodes = ReM_core.convertToList(nodes)
        self.controls.removeControls(nodes)
        ReM_gui.listWidget_addItems(self.lv_controls, self.controls.controls, clearBefore=True)
        ReM_gui.setLineInfo(self.line_info, 'Controls removed')

    def deleteItems(self, **kwargs):
        # init
        mode = ReM_core.getKwargs(kwargs, 'mode', 'm', 'items')
        if mode == 'selected':
            items = []
            for item in self.lv_controls.selectedItems():
                items.append(item.text())
            self.removeControls(items)
        elif mode == 'all':
            self.removeControls(self.controls.controls)

    def filterSearch(self, text):
        r = re.compile(text)
        filter_list = filter(r.match, self.controls.controls)
        ReM_gui.listWidget_addItems(self.lv_controls, filter_list, clearBefore=True)


class ControlsVis:

    def __init__(self):
        self.controls = []
        self.rigGroup = self.getRigGroup()
        if not self.rigGroup:
            return
        ReM_lib.addBool(self.rigGroup, n='controlsVisState', m='hidden', v=True)
        ReM_lib.addMulti(self.rigGroup, n='controlsVisList', m='hidden', t='message')
        self.controls = self.getControls()

    @staticmethod
    def getRigGroup():
        rigGroup = 'MOD:RIG'
        if not mc.objExists(rigGroup):
            rigGroup = 'rig'
        if not mc.objExists(rigGroup):
            mc.warning('[ControlsVis] - no rigGroup in this scene')
            rigGroup = None
        return rigGroup

    def getControls(self):
        self.controls = []
        self.controls = [o for o in mc.listConnections(self.rigGroup + '.controlsVisList') or []] or []
        return self.controls

    def getEmptyIndex(self):
        index = 0
        ids = mc.getAttr(self.rigGroup + '.controlsVisList', mi=True) or []
        for i in xrange(len(ids) + 1):
            if mc.listConnections(self.rigGroup + '.controlsVisList[{}]'.format(i)) is None:
                index = i
                break
        return index

    def getControlIndex(self, node):
        index = 0
        ids = mc.getAttr(self.rigGroup + '.controlsVisList', mi=True) or []
        for i, num in enumerate(ids):
            conn = mc.listConnections(self.rigGroup + '.controlsVisList[{}]'.format(num))
            if conn and conn[0] == node:
                index = i
                break
        return index

    def addControls(self, *nodes):
        nodes = ReM_core.convertToList(nodes)
        for node in nodes:
            if node not in self.controls:
                index = self.getEmptyIndex()
                mc.connectAttr(node + '.message', self.rigGroup + '.controlsVisList[{}]'.format(index), f=True)
                if mc.getAttr(self.rigGroup + '.controlsVisState'):
                    mc.setAttr(node + '.visibility', 1)
                else:
                    mc.setAttr(node + '.visibility', 0)
        self.controls = self.getControls()

    def removeControls(self, *nodes):
        nodes = ReM_core.convertToList(nodes)
        for node in nodes:
            if node in self.controls:
                index = self.getControlIndex(node)
                mc.disconnectAttr(node + '.message', self.rigGroup + '.controlsVisList[{}]'.format(index))
                mc.setAttr(node + '.visibility', 1)
        self.controls = self.getControls()
