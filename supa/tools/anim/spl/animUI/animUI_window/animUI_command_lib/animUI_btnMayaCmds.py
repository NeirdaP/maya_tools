import maya.cmds as cmds
import maya.mel  as mel

from ..animUI_utilities_lib.animUI_mayaUtilities   import  animUI_mayaUtilities  as mut


class animUI_btnMayaCmds:
    # SELECTION
    def get_mirrorCtrl(self, ctrl):
        parts = ctrl.split(':')
        name  = parts[-1]
        mirr  = ''
        if   name.startswith('l_'):
            mirr = 'r' + name[1:]
        elif name.startswith('r_'):
            mirr = 'l' + name[1:]
        elif 'lft' in name:
            mirr = name.replace('lft', 'rgt')
        elif 'rgt' in name:
            mirr = name.replace('rgt', 'lft')

        if mirr:
            parts[-1] = mirr
            return ':'.join(parts)
        else:
            return False

    def selection_mirrorReverse(self, mode, name=None, ns=None):
        mirror    = ''
        list_act, list_mirr = [], []
        if name:
            m      = self.get_mirrorCtrl(name)
            mirror = ns + m
            list_act.append(ns + name)
            list_mirr.append(mirror)
        else:
            sel = cmds.ls(sl=True)
            for obj in sel:
                mirror = self.get_mirrorCtrl(obj)
                if mirror:
                    list_act.append(obj)
                    list_mirr.append(mirror)


        if   mode == 'mirror':
            cmds.select(list_act, list_mirr, r=True)
        elif mode == 'reverse':
            cmds.select(list_mirr, r=True)

    ### Parent Switch
    def create_menuParentSwitch(self, menu_parent, anim=None, attr=None):
        if cmds.objExists(anim + '.' + attr):
            parents     = cmds.attributeQuery(attr, node=anim, le=True)[0]
            list_parent = parents.split(':')
            for i in range(len(list_parent)):
                menu_parent.addAction(list_parent[i], lambda val=i: self.switch_parent(anim=anim, attr=attr, switch_to=val))

    def switch_parent(self, anim=None, attr=None, switch_to=None):
        val = cmds.getAttr(anim + '.'  + attr)
        if not switch_to == val:
            transT = cmds.xform(anim, q=True, ws=True, t=True)
            transR = cmds.xform(anim, q=True, ws=True, ro=True)

            time = cmds.currentTime(q=True)
            cmds.setKeyframe(anim, t=time - 1)
            cmds.setAttr(anim + '.' + attr, switch_to)

            cmds.xform(anim, ws=True, t=(transT[0], transT[1], transT[2]))
            cmds.xform(anim, ws=True, ro=(transR[0], transR[1], transR[2]))
            cmds.setKeyframe(anim, t=time)

    ### KEY ALL
    def key_anim(self, mode, ns, ctrl=None):
        if mode == 'all':
            self.select_allCharControls(ns=ns)
            print('Key all controllers on character :  ', ns)
        elif mode == 'one':
            cmds.select(ns + ctrl, r=True)
            print('Key all controllers on  :  ', ns + ctrl)
        else:
            print('Key all controllers on  selected')
        cmds.setKeyframe()


    ### SELECT ALL CONTROLS
    def select_allCharControls(self, char=None, ns=None):
        charNS = ''
        if ns:
            charNS = ns
        else:
            charNS = mut().get_NS(char)

        if   cmds.objExists((charNS + 'controls_set')):
            cmds.select((charNS + 'controls_set'), r=True)
        elif cmds.objExists((charNS + 'anim_set')):
            cmds.select(charNS + 'anim_set', r=True)

    # SELECT ALL ANIM CURVES
    def select_allAnimCurves(self):
        mel.eval('source "T:/TOOLZ/SCRIPT/Maya/MAYA_2015/Scripts/ANIM/selectAllAnimButton.mel"; selectAllAnimButton();')
    # SELECT ALL CHAR CURVES
    def select_charAnimCurves(self, char=None, char_ns=None):
        if char_ns:
            ns  = char_ns
            print('search for', ns)
        else:
            ns  = mut().get_NS(char)

        self.select_allCharControls(ns=ns)
        all_anim = cmds.ls(sl=True)

        anim_crv = []
        for anim in all_anim:
            co = cmds.listConnections(anim, p=True, d=True)
            for node in co:
                parts = node.split('.')
                typ   = cmds.objectType(parts[0])
                if typ == 'animCurveTA' or typ == 'animCurveTL' or typ == 'animCurveTU' or typ == 'animCurveTT':
                    anim_crv.append(node)
        cmds.select(anim_crv)

        if ns == '':
            print('Selected all animation curves')
        else:
            print('Selected all animation curves for  ' , ns)

    # GRAPH EDITOR, RADIAL MENU
    def graphEdMenu(self):
        mel.eval('source "T:/TOOLZ/SCRIPT/Maya/MAYA_2015/Scripts/SETUP/amSrc.mel";')
        mel.eval('GraphEditor;')
        mel.eval('source "M:/KABARET_PROJECTS/MINUS/SYSTEM/TOOLS/SETUP/SCRIPTS/am/ui/amGraph_UI.mel";')

    # MOTION TRAIL
    def motionTrail(self):
        sel    = cmds.ls(sl=True)
        start  = cmds.playbackOptions(q=True, min=True)
        end    = cmds.playbackOptions(q=True, max=True)
        mt_crt = []
        mt_del = []

        for obj in sel:
            mtName = obj + '_motionTrail'
            if cmds.objExists(mtName + 'Handle'):
                cmds.delete(mtName + 'Handle')
                mt_del.append(obj)
            else:
                cmds.snapshot(obj, n=mtName, mt=1, i=1, st=start, et=end)
                mt_crt.append(obj)

        if len(mt_crt) > 0:
            print('Created Motion Trail on: ')
            for obj in mt_crt:
                print(('     ' + obj))
        if len(mt_del) > 0:
            print('Motion deleted on: ')
            for obj in mt_del:
                print(('     ' + obj))

    # TANGEANT MODE
    def tangeantMode(self, *args):
        mode = args[0]
        print('MODE TANGEANT ', mode)
        if mode == 0:
            cmds.keyTangent(itt='auto', ott='auto', an='keysOrObjects')
        elif mode == 1:
            cmds.keyTangent(itt='spline', ott='spline', an='keysOrObjects')
        elif mode == 2:
            cmds.keyTangent(itt='clamped', ott='clamped', an='keysOrObjects')
        elif mode == 3:
            cmds.keyTangent(itt='linear', ott='linear', an='keysOrObjects')
        elif mode == 4:
            cmds.keyTangent(itt='flat', ott='flat', an='keysOrObjects')
        elif mode == 5:
            cmds.keyTangent(ott='step', an='keysOrObjects')
        elif mode == 6:
            cmds.keyTangent(itt='plateau', ott='plateau', an='keysOrObjects')