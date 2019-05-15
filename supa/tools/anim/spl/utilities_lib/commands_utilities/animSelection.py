import maya.cmds as cmds

class animSelection:
    def getAnimSelected(self, choice):
        sel   = cmds.ls(sl=True)
        anims = [obj for obj in sel if obj.endswith('_anim')]
        animToMirror, otherAnim, centerAnim = [], [], []

        for a in anims:
            baseName = self.getBaseName(a)
            side     = self.getSide(baseName)
            mirAnim  = self.getMirrorAnim(a)[0]
            if (side == 'l' or side == 'r' or side == 'c') and mirAnim not in animToMirror:
                animToMirror.append(a)
            else:
                otherAnim.append(a)

        if   choice == 'mirror':
            return animToMirror
        elif choice == 'other':
            return otherAnim
        elif choice == 'all':
            return anims

    def getNS(self, obj): # str
        ns = ''
        parts = obj.split(':')
        if len(parts) > 1:
            ns = ':'.join(parts[:-1]) + ':'
        return ns

    def getBaseName(self, obj): # str
        baseName = obj.split(':')[-1]
        return baseName

    def getSide(self, baseName):
        side = baseName.split('_')[0]
        return side

    def getMirrorAnim(self, anim): # str, str
        nameSpace  = self.getNS(anim)
        baseName   = self.getBaseName(anim)
        side       = self.getSide(baseName)
        mirrorSide = ''
        if   side == 'l':
            mirrorSide = 'r'
        elif side == 'r':
            mirrorSide = 'l'
        elif side == 'c':
            mirrorSide = 'c'
        mirrorAnim = nameSpace + mirrorSide + baseName[1:]
        return [mirrorAnim, mirrorSide]

    def getMirrorAnimList(self, animList):
        mirrorList = []
        for anim in animList:
            mirrorAnim = (self.getMirrorAnim(anim))[0]
            if cmds.objExists(mirrorAnim):
                mirrorList.append(mirrorAnim)
        return mirrorList

