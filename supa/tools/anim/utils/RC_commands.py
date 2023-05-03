import sys
import maya.cmds as cmds
import maya.mel as mel

# exec(compile(open('L:/SCRIPTBANK/Maya/SetupLIB/_Scripts/setupUtilities/mirrorReversePose.py').read(), 'L:/SCRIPTBANK/Maya/SetupLIB/_Scripts/setupUtilities/mirrorReversePose.py', 'exec'))
# exec(compile(open('L:/SCRIPTBANK/Maya/SetupLIB/_Scripts/setupUtilities/mirrorReverseSel.py').read(), 'L:/SCRIPTBANK/Maya/SetupLIB/_Scripts/setupUtilities/mirrorReverseSel.py', 'exec'))
# exec(compile(open('L:/SCRIPTBANK/Maya/SetupLIB/_Scripts/setupUtilities/switchIKFK.py').read(), 'L:/SCRIPTBANK/Maya/SetupLIB/_Scripts/setupUtilities/switchIKFK.py', 'exec'))
from supa.lib.py_tools._archive.cgirard_utilities.mirrorReverse_pose import mirrorReverse_pose
from supa.tools.anim.spl.utilities_lib.commands_utilities.switchIKFK import switchIKFK
from supa.tools.anim.spl.utilities_lib.commands_utilities.mirrorReverse.mirrorReverse_selection import mirrorReverse_selection

class rightClic_commands:
    # UTILITIES
    def getSelectNS(self):
        lastSelect = cmds.ls(sl=True)[-1]
        parts = lastSelect.split(':')
        ns = ''

        if len(parts) > 1:
            ns = parts[0]

        return ns

    def getActualProject(self):
        sn    = cmds.file(q=True, sn=True)
        parts = sn.split('/')
        return parts[2]

    ## RADIAL MENU
    def mirrorReversePose(self, mode):
        if self.getActualProject() == 'BDS':
            if   mode == 'mirror':
                mel.eval("mirrorSel()")
            elif mode == 'flip':
                mel.eval("reverseSel()")
        else:
            #OLD: mirrorReversePose(mode)
            if   mode == 'mirror':
                mirrorReverse_pose().mirrorReverse(False, True, False)
            elif mode == 'flip':
                mirrorReverse_pose().mirrorReverse(True, False, False)

    def mirrorReverseSel(self, mode):
        # OLD: mirrorReverseSel(mode)
        if(mode=='flip'):
            mirrorReverse_selection(False, True)
        elif(mode=='mirror'):
            mirrorReverse_selection(True, False)

    def switchIKFK(self):
        if self.getActualProject() == 'BDS':
            sys.path.append('L:/SCRIPTBANK/Maya/SetupLIB/_Scripts/animUI')
            exec(compile(open('L:/SCRIPTBANK/Maya/SetupLIB/_Scripts/animUI/animUI_window/projectScripts_lib/BDS/BDS_switchIKFK.py').read(), 'L:/SCRIPTBANK/Maya/SetupLIB/_Scripts/animUI/animUI_window/projectScripts_lib/BDS/BDS_switchIKFK.py', 'exec'))
        else:
            switchIKFK().switch()

    #LIST MENU
    def resetAttributs(self):
        #exec(compile(open('L:/SCRIPTBANK/Maya/SetupLIB/_Scripts/reset_attribut/resetAttr.py').read(), 'L:/SCRIPTBANK/Maya/SetupLIB/_Scripts/reset_attribut/resetAttr.py', 'exec'))
        from supa.lib.py_tools.projects.EMIRATES import resetAttr
        print("resetAttr - TO IMPLEMENT")

    def selectAll(self):
        charNS = self.getSelectNS()
        if cmds.objExists(charNS + ':all_anim_set'):
            cmds.select((charNS + ':all_anim_set'), r=True)
        elif cmds.objExists(charNS + ':all_anim_set_select'):
            children  = cmds.listRelatives(charNS + ':all_anim_set_select', ad=True, type='transform')
            allSelect = [obj for obj in children if not obj.endswith('_set_select')]

            cmds.select(cl=True)
            for select in allSelect:
                anim = select.replace('_select', '')
                if cmds.objExists(anim):
                    cmds.select(anim, tgl=True)

    def parentSwitch(self, parentMenu):
        sel = cmds.ls(sl=True)
        lastSelect = sel[-1]
        attr = self.getParentSwitchAttr(lastSelect)

        if attr:
            enumField = cmds.addAttr(lastSelect + '.' + attr, q=True, en=True)
            enumList  = enumField.split(':')
            subMenu   = cmds.menuItem(l=attr.title(), sm=True, p=parentMenu)
            for i in range(len(enumList)):
                com = lambda c=enumList[i], cv=i: self.changeParent(cv)
                switchChoice = cmds.menuItem(l=enumList[i], c=com)

                #cmds.menuItem(switchChoice, e=True,  c=com)

    def changeParent(self, choiceVal):
        sel = cmds.ls(sl=True)
        lastSelect = sel[-1]
        attr = self.getParentSwitchAttr(lastSelect)

        actualParent = cmds.getAttr(lastSelect + '.'+ attr)
        print(lastSelect)
        print('actualParent ' + str(actualParent))
        print('choiceVal ' + str(choiceVal))

        if actualParent == choiceVal :
            print("Same parent was chosen for " + lastSelect)
        else:
            for obj in sel:
                transT = cmds.xform(obj, q=True, ws=True, t=True)
                transR = cmds.xform(obj, q=True, ws=True, ro=True)

                try:
                    cmds.setAttr(obj + '.' + attr, choiceVal)
                    cmds.xform(obj, ws=True,  t=(transT[0], transT[1], transT[2]))
                    cmds.xform(obj, ws=True, ro=(transR[0], transR[1], transR[2]))

                    cmds.setKeyframe(obj)
                except:
                    pass

    def getParentSwitchAttr(self, obj):
        attr = ''
        if cmds.objExists(obj + '.parent'):
            attr = 'parent'
        elif cmds.objExists(obj + '.parentSwitch'):
            attr = 'parentSwitch'

        return attr