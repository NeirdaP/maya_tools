# SWITCH IK FK
# ONLY for arms and leg
from path import path

import maya.cmds as cmds
import maya.mel as mel

switchPath = path + '/animUI_window/projectScripts_lib/BDS/'
mel.eval('source "' + switchPath + 'BDS_switchIKFK.mel"')
mel.eval('source "' + switchPath + 'BDS_scripts.mel"')
exec(compile(open('L:/SCRIPTBANK/Maya/SetupLIB/_Scripts/setupUtilities/animSelection.py').read(), 'L:/SCRIPTBANK/Maya/SetupLIB/_Scripts/setupUtilities/animSelection.py', 'exec'))


class BDS_switchIKFK:
    def switch(self):
        armsSwitch = self.getMemberSwitch('arm')
        legsSwitch = self.getMemberSwitch('leg')
        allSwitch  = armsSwitch + legsSwitch

        for switch in allSwitch:
            anim   = switch.split(':')[1]
            member = anim.replace('_switch_anim', '')
            cmds.select(switch, r=True)
            mel.eval('BDS_switchIKFK("' + member + '");')
            print(('Switch ' + member))

    def getSide(self, anim):
        baseName = animSelection().getBaseName(anim)
        side     = animSelection().getSide(baseName)
        return side

    def getMemberSwitch(self, member): # str, list, str
        allAnims  = self.getArmLeg(member)
        allSwitch = []
        for anim in allAnims:
            nameSpace = animSelection().getNS(anim)
            side      = self.getSide(anim)
            mSwitch   = nameSpace + side + '_' + member + '_switch_anim'
            allSwitch.append(mSwitch)
        allSwitch = list(set(allSwitch))
        return allSwitch

    def getArmLeg(self, choice):  # str
        allAnims = allAnims = animSelection().getAnimSelected('all')

        allArm, allLeg = [], []
        for anim in allAnims:
            if 'hand' in anim or 'arm' in anim:
                allArm.append(anim)
            elif 'leg' in anim or 'foot' in anim or 'toes' in anim or 'ik_pv' in anim:
                allLeg.append(anim)

        if choice == 'arm':
            return allArm
        elif choice == 'leg':
            return allLeg
