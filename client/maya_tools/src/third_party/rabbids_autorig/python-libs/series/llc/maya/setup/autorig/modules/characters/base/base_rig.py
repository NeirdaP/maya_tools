# coding: utf-8
__author__ = "David"
__refactor_date__ = 20180608
__refactor_author__ = "Juline"

import maya.cmds as mc

from series.llc.maya.setup.autorig.core import naming, namespace, custom_shape_joint
from series.llc.maya.setup.autorig.core.elements import Elements, FilterGuideE, RenameRig
from series.llc.maya.setup.autorig.core.elements import inspection


class RigWorld(object):


    def CreateRig(self, Elem, ColorWorld, ColorWalk, ColorScale, nameBase, nspaceTPL, nspaceRIG ):
        for cle, valeur in Elem.items():
            mc.select(cl=True)
            nsWorld = ':'+naming.nsBase+':'
            lNodes = [nsWorld+naming.wor, nsWorld+"root_WALK", nsWorld+"root_FLY"]
            getCtrl = []
            for node in lNodes:
                if inspection.ObjExist(node) == True:
                    pass
                # mc.warning("Exist!!!!!!")
                else:
                    namespace.setNspace(':')
                    topNode = naming.topNode
                    if not mc.objExists(naming.topNode):
                        topNode = mc.createNode('transform', n=naming.topNode)
                    # create RIG
                    createRootWalk = naming.RIG
                    if not mc.objExists(naming.RIG):
                        createRootWalk = mc.createNode('transform', n=naming.RIG, p=topNode)
                    mc.select(cl=True)
                    # create Switch Global
                    rootSwitchs = mc.createNode('transform', n=naming.switchs['root'], p=topNode)

                    namespace.setNspace(self.nspaceRIG)
                    positionsWorld = mc.xform(valeur[0], q=True, ws=True, translation=True)
                    rotationsWorld = mc.xform(valeur[0], q=True, ws=True, ro=True)

                    # create World
                    ctrWorld = naming.nsBase+':'+nameBase
                    getCtrl.append(ctrWorld)
                    if not mc.objExists(nsWorld+naming.wor) :
                        ctrWorld = mc.createNode('transform', n=nameBase, parent=topNode)
                        custom_shape_joint.FusionJointShapeRot(valeur[0], ctrWorld, 7, "El_Circle", ColorWorld,
                                                           self.rotShapeFK)


                    # create Walk
                    createRootWalk = mc.group(n="root_WALK", em=True, p=ctrWorld)
                    ctrWalk = mc.joint(n="c_WALK", rad=1);
                    getCtrl.append(ctrWalk)
                    custom_shape_joint.FusionJointShapeRot(valeur[0], ctrWalk, 1, "El_Cross2", ColorWalk,
                                                           self.rotShapeFK)
                    # Create Fly
                    createRootFly = mc.group(n="root_FLY", em=True, p=ctrWalk);
                    self.ctrFly = mc.joint(n="c_FLY", rad=1);
                    getCtrl.append(self.ctrFly)
                    custom_shape_joint.FusionJointShapeRot(valeur[0], self.ctrFly, 1, "El_Fly", ColorWalk,self.rotShapeFK)
                    mc.move(0, 7 * (mc.getAttr(valeur[0] + ".scaleX")), 0, createRootFly, os=True)
                    mc.delete(mc.parentConstraint(valeur[1], createRootFly, mo=False))
                    # Create Scale
                    #createRootScale = mc.group(n="root_scale", em=True)
                    createRootScale = mc.createNode('transform', n="root_scale")
                    ctrScale = mc.joint(n="c_scale", p=positionsWorld, o=rotationsWorld, rad=1)
                    custom_shape_joint.FusionJointShapeRot(valeur[0], ctrScale, 1, "El_Sphere", ColorScale,
                                                           self.rotShapeFK)
                    # create Attributs Scale
                    createAttribSquash = mc.addAttr(ctrScale, ln="squash", nn="Squash", at="double", min=0, max=1, dv=1)
                    mc.setAttr(ctrScale + ".squash", e=True, k=True)
                    createAttribSeparator = mc.addAttr(ctrScale, ln="spaceSwitch", nn="Space Switch", at="enum", en=".:")
                    mc.setAttr(ctrScale + ".spaceSwitch", e=True, k=True)
                    createAttribFollowWorld = mc.addAttr(ctrScale, ln="followWorld", nn="Follow World", at="double", min=0,
                                                         max=10, dv=0)
                    mc.setAttr(ctrScale + ".followWorld", e=True, k=True)

                    # Create
                    createSscale = mc.group(n="s_scale", em=True, p=ctrScale);
                    createRevScale = mc.group(n="rev_scale", em=True, p=createSscale);
                    createLocFly = mc.group(n="loc_FLY", em=True, p=createRevScale)
                    ### create Node Connection scale
                    pairBlendScale = mc.createNode("pairBlend", n="pairBlend_scale")


                    mc.parent(createRootScale, self.ctrFly)
                    pos = mc.getAttr(createRootScale + '.t')
                    rot = mc.getAttr(createRootScale + '.r')
                    mc.setAttr(pairBlendScale + '.inTranslate1', *pos[0])
                    mc.setAttr(pairBlendScale + '.inRotate1', *rot[0])

                    parentConScale = mc.parentConstraint(ctrWorld, createRootScale, mo=True)[0]

                    mc.connectAttr((parentConScale + ".constraintTranslateX"), (pairBlendScale + ".inTranslateX2"), f=True)
                    mc.connectAttr((parentConScale + ".constraintTranslateY"), (pairBlendScale + ".inTranslateY2"), f=True)
                    mc.connectAttr((parentConScale + ".constraintTranslateZ"), (pairBlendScale + ".inTranslateZ2"), f=True)
                    mc.connectAttr((parentConScale + ".constraintRotateX"), (pairBlendScale + ".inRotateX2"), f=True)
                    mc.connectAttr((parentConScale + ".constraintRotateY"), (pairBlendScale + ".inRotateY2"), f=True)
                    mc.connectAttr((parentConScale + ".constraintRotateZ"), (pairBlendScale + ".inRotateZ2"), f=True)

                    mc.connectAttr((pairBlendScale + ".outTranslateX"), (createRootScale + ".translateX"), f=True)
                    mc.connectAttr((pairBlendScale + ".outTranslateY"), (createRootScale + ".translateY"), f=True)
                    mc.connectAttr((pairBlendScale + ".outTranslateZ"), (createRootScale + ".translateZ"), f=True)
                    mc.connectAttr((pairBlendScale + ".outRotateX"), (createRootScale + ".rotateX"), f=True)
                    mc.connectAttr((pairBlendScale + ".outRotateY"), (createRootScale + ".rotateY"), f=True)
                    mc.connectAttr((pairBlendScale + ".outRotateZ"), (createRootScale + ".rotateZ"), f=True)

                    MultDoubleScale = mc.createNode("multDoubleLinear", n="mltDb_scale")
                    mc.connectAttr((ctrScale + ".followWorld"), (MultDoubleScale + ".input1"));
                    mc.connectAttr((MultDoubleScale + ".output"), (pairBlendScale + ".weight"))

                    MultMatrix = mc.createNode("multMatrix", n="mltMtx_scale")
                    DecompMatrix = mc.createNode("decomposeMatrix", n="decompMtx_scale")
                    mc.connectAttr((createRootScale + ".inverseMatrix"), (MultMatrix + ".matrixIn[0]"));
                    mc.connectAttr((MultMatrix + ".matrixSum"), (DecompMatrix + ".inputMatrix"))
                    mc.connectAttr((DecompMatrix + ".outputRotate"), (createRevScale + ".rotate"));
                    mc.connectAttr((DecompMatrix + ".outputScale"), (createRevScale + ".scale"));
                    mc.connectAttr((DecompMatrix + ".outputShear"), (createRevScale + ".shear"));
                    mc.connectAttr((DecompMatrix + ".outputTranslate"), (createRevScale + ".translate"))
                    mc.connectAttr((ctrScale + ".inverseMatrix"), (MultMatrix + ".matrixIn[1]"))
                    mc.select(cl=True)
                    #mc.parent(createRootScale, self.ctrFly)
                    ## Expression for Scale
                    expressionScale = "//world scale expression;\n" + "$sq = %s" % (
                        ctrScale + ".squash;\n") + "$sx = %s" % (ctrScale + ".scaleX;\n") + "$sy = %s" % (
                        ctrScale + ".scaleY;\n") + "$sz = %s" % (ctrScale + ".scaleZ;\n") + "%s=$sx;\n" % (
                        createSscale + ".scaleX") + "%s=$sy;\n" % (createSscale + ".scaleY") + "%s=$sz;\n" % (
                        createSscale + ".scaleZ")
                    expressionScale2 = "%s\n" % (
                        expressionScale) + "if ($sq>0);\n" + "{\n" + "$sqx = 1/sqrt(abs($sx));\n" + "$sqy = 1/sqrt(abs($sy));\n" + "$sqz = 1/sqrt(abs($sz));\n"
                    expressionScale3 = "%s" % (expressionScale2) + "%s=$sq*($sx*$sqy*$sqz)+(1-$sq)*$sx;\n" % (
                        createSscale + ".scaleX") + "%s=$sq*($sy*$sqx*$sqz)+(1-$sq)*$sy;\n" % (
                        createSscale + ".scaleY") + "%s=$sq*($sz*$sqx*$sqy)+(1-$sq)*$sz;\n" % (
                    createSscale + ".scaleZ") + "}"
                    mc.expression(s="%s" % (expressionScale3), n=("expr_ScaleWorld"))
        return getCtrl




class CreateBaseRig(FilterGuideE, RigWorld):
    naming.prefixName
    naming.sideName
    RigWorld.CreateRig

    def __init__(self, nsapceRIG, *args):
        self.name = "%s" % (naming.wor)
        self.side = ""
        self.ElType = "El_Square"
        self.valColorWorld = "Yellow"
        self.valColorWalk = "Smab"
        self.valColorScale = "RedDark"
        self.rotShapeFK = [0, 0, 0]
        self.Prefix = naming.prefixName[0]
        self.nspaceTPL = 'TPL:'+nsapceRIG
        self.nspaceRIG = nsapceRIG


    def baseRig(self, *args):
        ## Inspecter si element existe
        inspectionWORLD = FilterGuideE.InspectE(self, CreateBaseRig.__init__(self, self.nspaceRIG), self.nspaceTPL)
        #self.nspaceTPL = namespace.getNspaceFromObj(inspectionWORLD[0][1][0])
        #self.nspaceRIG = self.nspaceTPL.replace(self.nspaceTPL.split(':')[0]+':', '')
        namespace.setNspace(self.nspaceRIG)
        ## Creation du World
        self.CreateWorld = RigWorld.CreateRig(self, inspectionWORLD[0], self.valColorWorld, self.valColorWalk,
                                              self.valColorScale, self.name, self.nspaceTPL, self.nspaceRIG)
        return self.CreateWorld



