from smks_studio.client.td_view import TDTool, QtGui, QtCore

import kabaret.client.qt.widgets.canvas.view as viewCmds

from animUI_shapes_controls import *
import animUI_shapes_scene


import maya.cmds as cmds
import maya.mel as mel


class canvas_custom(viewCmds.CanvasView):
    def focusInEvent(self, event):
        # Never focus the view
        self.clearFocus()

class animUI_MyCanvasWidget(QtGui.QWidget):
    def __init__(self, wid_main):
        '''
        Widget du canvas
        Creation des graphics scenes dans cette class
        :param wid_main:
         parent du widget
        '''
        self.wid_main   = wid_main
        self.all_scenes = {}
        self.asset      = ''
        super(animUI_MyCanvasWidget, self).__init__()
        self.setAttribute(QtCore.Qt.WA_DeleteOnClose)
        self.layout_main = QtGui.QVBoxLayout(self)
        self.layout_main.setContentsMargins(0,0,0,0)
        self.setLayout(self.layout_main)

        self.canvas = canvas_custom(self)#viewCmds.CanvasView(self)
        # -------
        self.layout_main.addWidget(self.canvas)
        # -------
        self.scene_None = self.create_scene('None', allow_menu=0)
        self.scene_Cust = self.create_scene('custom', allow_menu=0)

        self.sj = animUI_selection_sj()


    def create_scene(self, name, allow_menu=1):
        '''
        Creation des graphics scenes
        :param name:
        Nom connecte au widget de la scene
        :param allow_menu:
        Autorise ou non le menu click droit en mode interactif
        :return:
        '''
        objName = 'scene_' + name
        scene   = animUI_shapes_scene.animUI_MyScene()
        scene.setObjectName(objName)
        scene.register_item_type(animUI_MyControl)
        scene.register_item_type(animUI_MyControl_select)
        scene.register_item_type(animUI_MyControl_grp)
        scene.register_item_type(animUI_MyControl_custom)
        scene.register_item_type(animUI_MyControl_AWShow)
        scene.set_my_bg_light_color('lightsteelblue')
        scene.set_bg_color('dimgray')

        scene.set_allow_menu(allow_menu)

        scene.register_shape_name('Cross', scene._create_cross_shape)
        scene.register_shape_name('Etoile', scene._create_etoile_shape)
        scene.register_shape_name('IK', scene._create_ik_shape)
        scene.register_shape_name('FK', scene._create_fk_shape)
        scene.register_shape_name('Fingers', scene._create_fingers_shape)
        scene.register_shape_name('FLY', scene._create_fly_shape)

        self.canvas.setScene(scene)
        self.all_scenes[objName] = scene
        scene.set_asset(self.wid_main.actual_namespace)
        return scene

    def set_asset(self, name):
        '''
        :param name:
        text du btn_char
        :return:
        '''
        self.canvas.scene().set_asset(name)

    def showEvent(self, event):
        self.sj.set_allow(1)
        self.sj.set_wid(self.canvas)
        self.sj.do_sj()
        print 'SHOW CanvasView  ', self
    def hideEvent(self, event):
        self.sj.set_allow(0)
        sel = cmds.ls(sl=True)
        #cmds.select(cl=True)
        if sel:
            cmds.select(sel, r=True)
        print 'HIDE CanvasView  ', self


class animUI_selection_sj:
    def __init__(self):
        self.allow = 0
        self.wid   = None

    def set_allow(self, val):
        self.allow = val

    def set_wid(self, wid):
        self.wid = wid

    def do_sj(self):
        if self.allow:
            cmds.scriptJob(runOnce=True, e=["SelectionChanged", self._lastCheck])

    def _lastCheck(self):
        try:
            self.what_toDo()
            self.set_allow(1)
        except Exception, err:
            err_name = str(err)
            if 'Internal C++ object ' in err_name and 'already deleted' in err_name:
                self.set_allow(0)
                return
            else:
                raise

        if self.allow:
            self.do_sj()

    def what_toDo(self):
        sel   = cmds.ls(sl=True)
        if not sel:
            return

        scene = self.wid.scene()
        grps  = scene._root.childItems()
        ns    = self.wid.scene().get_asset()

        for g in grps:
            items = g._child_controls
            for it in items:
                typ = it.item_type_name()
                realName = ''
                if typ == 'animUI_MyControl_select':
                    realName = ns + it._control_id
                elif typ == 'animUI_MyControl_custom':
                    realName = it._control_id

                if realName in sel:
                    it.set_highlight(True)
                else:
                    it.set_highlight(False)
