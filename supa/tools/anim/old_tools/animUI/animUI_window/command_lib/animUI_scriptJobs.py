## SCRIPJOBS
import maya.cmds as cmds


class win_SJ:
    def selectChange(self):
        ## Fixing ctrl+z
        redoState = cmds.undoInfo(q=True, rqe=True)
        if redoState == 1:
            self.selectAnim()
            self.changeSelectColor()

        cmds.setFocus('MayaWindow')

    def selectAnim(self):
        # By selecting shapes, select related controler
        sel = cmds.ls(sl=True)
        for obj in sel:
            if obj.endswith('_select'):
                anim = obj.replace('_select', '')
                cmds.select(obj, d=True)
                if cmds.objExists(anim):
                    cmds.select(anim, tgl=True)

    def changeSelectColor(self):
        # List all selected controllers
        sel = cmds.ls(sl=True, type='transform')
        # For focused character, find namespace
        charNS = self.getSelectNS()
        # List all controllers shapes
        facialSlt = cmds.ls((charNS + 'facial:*_select'), type='transform')
        toDisable = cmds.ls((charNS + '*_select'), type='transform') + facialSlt
        # For selected controllers, change related shapes's color to green
        for obj in sel:
            if obj.endswith('anim'):
                selectCtl = obj + '_select'
                if cmds.objExists(selectCtl):
                    toDisable.remove(selectCtl)
                    selectShp = cmds.listRelatives(selectCtl, c=True, s=True)
                    cmds.setAttr((selectCtl + '.overrideEnabled'), 1)
                    cmds.setAttr((selectCtl + '.overrideColor'), 19)
                    for shp in selectShp:
                        cmds.setAttr((shp + '.overrideEnabled'), 0)
        # For other shapes, enable basic color
        for otherSelect in toDisable:
            shapesToDisable = cmds.listRelatives(otherSelect, c=True, s=True)
            cmds.setAttr((otherSelect + '.overrideEnabled'), 0)
            for shp in shapesToDisable:
                cmds.setAttr((shp + '.overrideEnabled'), 1)

    def getSelectNS(self):
        charNS  = ''
        ns      = cmds.text('animUI_text_char', q=True, l=True)
        animUIs = cmds.ls(ns + ':*_animUI_grp')

        if not animUIs:
            charNS = ''
        else:
            charNS = ns + ':'
        return charNS