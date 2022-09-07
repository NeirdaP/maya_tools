import maya.cmds as cmds


class facialUI_setupCam:
    def __init__(self, *args):
        self.headMesh = args[0]
        self.center   = 'facialUI_center'

    def createTemp(self, sel):
        #sel = self.getRealSel()
        bbox = cmds.exactWorldBoundingBox(sel)

        posY = (bbox[1] + bbox[4]) / 2
        posZ = (bbox[2] + bbox[5]) / 2

        center  = cmds.polyPlane(n=self.center, ax=(0, 0, 1), sh=1, sw=1, ch=False)[0]
        center2 = cmds.polyPlane(n=self.center + '2', ax=(0, 1, 0), sh=1, sw=1, ch=False)[0]
        center3 = cmds.polyPlane(n=self.center + '3', ax=(1, 0, 0), sh=1, sw=1, ch=False)[0]
        cmds.parent('facialUI_center2Shape', 'facialUI_center3Shape', center, r=True, s=True)
        cmds.delete(center2, center3)

        cmds.xform(center, ws=True, t=(0, posY, posZ))

        sizeX = bbox[0] * 2
        sizeY = abs(bbox[1] - bbox[4])
        sizeZ = abs(bbox[2]) + abs(bbox[5])

        for shape in cmds.listRelatives(center, c=True, s=True):
            cmds.polyMoveVertex(shape + '.vtx[0:3]', s=(sizeX, sizeY, sizeZ))

        snappers = ['front', 'right', 'left', 'top', 'bottom']
        position = [(0, 0, bbox[3] * 4), (bbox[0] * 4, 0, 0), (bbox[3] * 4, 0, 0), (0, sizeY * 2, 0), (0, -sizeY * 2, 0)]
        unlock = ['translateZ', 'translateX', 'translateX', 'translateY', 'translateY']

        for i in range(len(snappers)):
            name = 'facialUI_' + snappers[i]
            cmds.polySphere(n=name, sh=4, sa=4, ch=False)
            cmds.parent(name, center)
            cmds.xform(name, t=position[i])

            attrs = cmds.listAttr(name, k=True, u=True)
            for at in [at for at in attrs if at != unlock[i]]:
                cmds.setAttr(name + '.' + at, k=False, l=True, cb=False)

        camSnap = cmds.group(n='facialUI_camera', em=True, p=self.center)
        cmds.setAttr(camSnap + '.t', 0, 0, 0)


        cmds.transformLimits(camSnap, etx=(1, 1), tx=(bbox[0]*8, -bbox[0]*8))
        cmds.transformLimits(camSnap, ety=(1, 1), ty=(-sizeY*4,   sizeY*4))
        cmds.transformLimits(camSnap, etz=(1, 1), tz=(-bbox[3]*8, bbox[3]*8))




    def validateSetup(self, parent1, parent2):
        snappers  = [self.center]
        chld      = cmds.listRelatives(self.center, c=True, type='transform')
        null      = cmds.group(n=self.center + '_null', em=True, p=self.center)
        sceneName = cmds.file(q=True, sn=True)
        parts     = sceneName.split('/')
        root      = parts[-1].split('_')[0]
        print(null)
        print(root)
        cmds.setAttr(null + '.t', 0, 0, 0)
        cmds.setAttr(null + '.r', 0, 0, 0)
        cmds.parent(null, root)
        cmds.parent(self.center, null)

        for c in chld:
            snappers.append(c)
            if not c == 'facialUI_camera':
                cmds.setAttr(c + '.t', l=True)

        for obj in snappers:
            shapes = cmds.listRelatives(obj, ad=True, s=True)
            cmds.delete(shapes)

        cmds.parentConstraint(parent1, null, mo=True, w=1)
        cmds.pointConstraint(parent2, self.center, mo=True, w=1)

        facialSet = 'facialUI_set'
        if not cmds.objExists(facialSet):
            cmds.sets(n=facialSet, em=True)
        cmds.sets(self.headMesh, add=facialSet)

        cmds.select(facialSet, r=True, ne=True)
        cmds.sets(self.headMesh, add=facialSet)

