# coding: utf-8
__author__ = "David"
__refactor_date__ = 20180608
__refactor_author__ = "Juline"

import maya.cmds as mc
from series.llc.maya.setup.autorig.core import naming, namespace, custom, links, shape_scale
from series.llc.maya.setup.autorig.modules.characters import config
from series.llc.maya.setup.autorig.modules.characters.base import base_rig
from series.llc.maya.setup.autorig.library import setsLib, linksLib
from functools import partial
from series.llc.maya.setup.autorig.core import custom_shape_joint
from series.llc.maya.setup.autorig.core.elements import Elements, FilterGuideE, RenameRig, inspection

config.ConfigAxis


class RigHead(object):

    def CreateHead(self ,Elem ,InitElem, parentTPL):

        # Note( Elem contient DicFK et DicIK) ###################################
        lCtrl = []
        recupHeadFK =[]
        for i, KeyPart in enumerate(sorted(self.DicJt.items())):
            ''' names '''
            nameGlobal = naming.nameFormat(naming.prefixName["c"], self.name, self.side, KeyPart[0],
                                                 order=[0, 1, 2, 3], option=None)
            nameGlobalRoot = naming.nameFormat(naming.prefixName["root"], self.name, self.side,
                                                     KeyPart[0], order=[0, 1, 2, 3], option=None)
            nameHook = naming.nameFormat(naming.prefixName["hook"], self.name, self.side, KeyPart[0],
                                               order=[0, 1, 2, 3], option=None)

            nameSk = naming.nameFormat(naming.prefixName["sk"], self.name, self.side, KeyPart[0],
                                               order=[0, 1, 2, 3], option=None)
            # create ###
            parentRIG = links.getParentRIG(parentTPL)
            createHookHead = linksLib.crtHook(parentRIG)

            createFK = custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameGlobal}),
                                                  Match={"Pos": KeyPart[1][1], "Rot": KeyPart[1][1]}, fatherEl=None,
                                                  childEl=None, typeFunction="joint")
            lCtrl.append(createFK)


            mc.setAttr(createFK + ".rotateOrder", self.RotateOrder.values()[0], l=False, k=True)
            custom_shape_joint.FusionJointShape(KeyPart[1][1], createFK, 0.8, "El_Circle", self.valColorEnd,
                                              self.rotShapeFK)

            shape_scale.ShapeSize(createFK, 1, 1.2, 1, [0, 0, 0])

            custom_shape_joint.objCreate(partial(mc.group, **{'n': nameGlobalRoot, 'em': True}),
                                       Match={"Pos": createFK, "Rot": createFK}, fatherEl=createHookHead, childEl=createFK,
                                       typeFunction=None)

            createSK = custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameSk}),
                                                    Match={"Pos": createFK, "Rot": createFK}, fatherEl=createFK,
                                                    childEl=None, typeFunction="joint")



            """
            custom_shape_joint.objCreate(partial(mc.group, **{'n': nameHook, 'em': True}),
                                       Match={"Pos": nameGlobalRoot, "Rot": nameGlobalRoot}, fatherEl=None,
                                       childEl=nameGlobalRoot, typeFunction=None)
            """
            # create Attributs ###
            attribSeparator = mc.addAttr(createFK, ln="spaceSwitch", nn="Space Switch", at="enum", en=".:")
            mc.setAttr(createFK + ".spaceSwitch", e=True, k=True)
            #attribFollowShoulder = mc.addAttr(createFK, ln="followShoulders", nn="Follow Shoulders", at="double", min=0,max=10, dv=0)
            #mc.setAttr(createFK + ".followShoulders", e=True, k=True)
            #attribFollowCog = mc.addAttr(createFK, ln="followCog", nn="Follow Cog", at="double", min=0, max=10, dv=0)
            #mc.setAttr(createFK + ".followCog", e=True, k=True)
            #attribFollowWorld = mc.addAttr(createFK, ln="followRoot", nn="Follow Root", at="double", min=0, max=10,dv=0)
            #mc.setAttr(createFK + ".followRoot", e=True, k=True)
            attribParentScale = mc.addAttr(createFK, ln="parentScale", nn="Parent Scale", at="bool")
            mc.setAttr(createFK + ".parentScale", e=True, k=True)
            recupHeadFK.append(createFK)
            # parentage HookSpine with RIG ###
            mc.parent(createHookHead, "RIG")

            return lCtrl


class crtHeadRig(RigHead):
    def __init__(self, sidePart, nspaceRIG, *args):
        self.name = "%s" % (naming.hea);
        self.side = ""
        self.ElType = "El_Circle";
        self.valColor = "Yellow";
        self.valColorEnd = "Yellow";
        self.valColorMaster = "RedDark"
        self.rotShapeIK = [0, 45, 0];
        self.rotShapeFK = [90, 0, 0]
        self.RotateOrder = config.ConfigAxis.rotateOrderHead
        self.Prefix = naming.prefixName[0]
        ## definir un nombre de bones
        self.numbJts = 4
        self.valAttrAdjust = 10
        self.setNameType = naming.prefixName["skin"]
        self.setAttributName = setsLib.optionSet(self.name, self.side, self.setNameType, setAttribut=True)
        if sidePart in naming.chkSideLeft:
            self.side = naming.dicSide['L']
        if sidePart in naming.chkSideRight:
            self.side = naming.dicSide['R']

        self.nspaceTPL = 'TPL:' + nspaceRIG
        self.nspaceRIG = nspaceRIG



    def HeadRig(self, sidePart, *args):
        ## Inspecter si element existe
        InspectionHead = FilterGuideE.InspectE(self, crtHeadRig.__init__(self, sidePart, self.nspaceRIG), self.nspaceTPL)
        self.parent = links.getParentTPL(self.nspaceTPL + ':')[0]
        namespace.setNspace(self.nspaceRIG)
        ## Creation du World
        self.CreateHead = RigHead.CreateHead(self, InspectionHead, crtHeadRig.__init__(self, sidePart, self.nspaceRIG), self.parent)
        return self.CreateHead


    def connectNeckToHead(self, ctrlHead, shpSwitchs, driver, driven):
        hookNeck = linksLib.crtHook(driver)
        mc.parent(shpSwitchs, ctrlHead, s=True, add=True)
        root = mc.listRelatives(ctrlHead, p=True)
        mc.parent(root, hookNeck)
        mc.parent(hookNeck, "RIG")
        #mc.connectAttr(ctrlHead+'.t', driven+'.t', f=True)
        mc.pointConstraint(ctrlHead, driven, mo=True)
        mc.connectAttr(ctrlHead+'.ry', driven+'.ry', f=True)