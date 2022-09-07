# SWITCH IK FK
# ONLY for arms and leg
import maya.cmds as cmds
import maya.mel as mel

from . import animSelection as animSelection

class switchIKFK:
    def __init__(self):
        self.animSelection = animSelection.animSelection()

    def switch(self):
        armsSwitch = self.getMemberSwitch('arm')
        legsSwitch = self.getMemberSwitch('leg')
        allSwitch  = armsSwitch + legsSwitch

        for switch in allSwitch:
            member = switch.replace('_switch_anim', '')
            self.doSwitch(member, switch)

    def getSide(self, anim):
        baseName = self.animSelection.getBaseName(anim)
        side = self.animSelection.getSide(baseName)
        return side

    def getMemberSwitch(self, member): # str, list, str
        allAnims = self.getArmLeg(member)
        allSwitch = []
        for anim in allAnims:
            nameSpace = self.animSelection.getNS(anim)
            name_anim = anim.split(':')[-1]
            side      = self.getSide(anim)
            parts     = name_anim.split('_')
            spec      = parts[1]
            if 'foot' in spec:
                spec = spec.replace('foot', 'leg')
            elif 'hand' in spec:
                spec = spec.replace('hand', 'arm')

            nameSwitch = spec
            mSwitch   = '{0}{1}_{2}_switch_anim'.format(nameSpace, side, nameSwitch)
            allSwitch.append(mSwitch)

        allSwitch = list(set(allSwitch))
        return allSwitch

    def getArmLeg(self, choice):  # str
        allAnims = self.animSelection.getAnimSelected('all')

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

    def doSwitch(self, member, switch):
        cmds.setKeyframe(switch)

        cmds.select(switch, r=True)
        mel.eval('amSrc(amPath() + "anim/amSwitchKinematics.mel");')
        mel.eval('amSwitchKinematics();')