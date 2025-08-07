# coding: utf-8
__author__ = "David"
__refactor_date__ = 20180608
__refactor_author__ = "Juline"

import maya.cmds as mc
from series.llc.maya.setup.autorig.core import naming, namespace, custom, links, shape_scale, custom_shape_joint
from series.llc.maya.setup.autorig.core.elements import FilterGuideE
from series.llc.maya.setup.autorig.modules.characters import config
from series.llc.maya.setup.autorig.library import linksLib, setsLib
from functools import partial


class RigClavicle(object):
    def CreateClavicle(self, Elem, InitElem, parentTPL):
      

        ## create clavicle ###
        getIkHandle = []
        getdicSysShould = []
        ElemFK = self.DicJt[self.DicJt.keys()[0]][0]
        ElemFKEnd = self.DicJt[self.DicJt.keys()[0]][1]

        ## create chain arm to elbow system ###
        mc.select(cl=True)
        dicSysShould = {}

        self.name = naming.cla
        suppNumb = 1
        ''' names '''
        nameRootScl = naming.nameFormat(naming.prefixName["scl"],
                                              naming.prefixName["clav"], self.side, None,
                                              order=[0, 1, 2, 3], option=None)
        nameRoot = naming.nameFormat(naming.prefixName["root"],
                                           naming.prefixName["clav"], self.side, None,
                                           order=[0, 1, 2, 3], option=None)
        newNameJ = naming.nameFormat(naming.prefixName["j"],
                                           naming.prefixName["clav"], self.side, None,
                                           order=[0, 1, 2, 3], option=None)
        nameSk = naming.nameFormat(naming.prefixName["sk"],
                                         naming.prefixName["clav"], self.side, None,
                                         order=[0, 1, 2, 3], option=None)
        nameAo = naming.nameFormat(naming.prefixName["ao"],
                                         naming.prefixName["clav"], self.side, None,
                                         order=[0, 1, 2, 3], option=None)
        nameCtr = naming.nameFormat(naming.prefixName["c"],
                                          naming.prefixName["clav"], self.side, None,
                                          order=[0, 1, 2, 3], option=None)

        shapeAttrib = naming.nameFormat(naming.prefixName["c"], self.nameArm + "Switch",
                                              self.side, None, order=[0, 1, 2, 3], option=None)

        # creation Hook ###
        parentRIG = links.getParentRIG(parentTPL)
        createHook = linksLib.crtHook(parentRIG)
        mc.parent(createHook, naming.RIG)
        # creation Root Scale ###
        createRootScale = custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameRootScl}),
                                                     Match={"Pos": self.DicJt[self.DicJt.keys()[0]][-1],
                                                            "Rot": self.DicJt[self.DicJt.keys()[0]][-1]},
                                                     fatherEl=createHook, childEl=None, typeFunction={
                "joint": {"drawStyle": 2, "overrideEnabled": 0, "overrideDisplayType": 0}})

        # creation Root ###
        createRoot = custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameRoot}),
                                                Match={"Pos": ElemFK, "Rot": ElemFK},
                                                fatherEl=createRootScale, childEl=None, typeFunction={
                "joint": {"drawStyle": 2, "overrideEnabled": 0, "overrideDisplayType": 0}})
        # creation J ###
        createJ = custom_shape_joint.objCreate(partial(mc.joint, **{'n': newNameJ}),
                                             Match={"Pos": ElemFK, "Rot": ElemFK}, fatherEl=createRoot,
                                             childEl=None, typeFunction={
                "joint": {"drawStyle": 2, "overrideEnabled": 0, "overrideDisplayType": 0}})
        # creation Sk ###
        createSk = custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameSk}),
                                              Match={"Pos": ElemFK, "Rot": ElemFK}, fatherEl=createJ,
                                              childEl=None, typeFunction={
                "joint": {"radius": 0.5, "drawStyle": 0, "overrideEnabled": 0, "overrideDisplayType": 0}})
        # creation Ao ###
        createAo = custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameAo}),
                                              Match={"Pos": ElemFK, "Rot": ElemFK}, fatherEl=createRoot,
                                              childEl=None, typeFunction={
                "joint": {"drawStyle": 2, "overrideEnabled": 0, "overrideDisplayType": 0}})
        # creation Ctr ###
        createCtr = custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameCtr}),
                                               Match={"Pos": ElemFK, "Rot": ElemFK}, fatherEl=createRoot,
                                               childEl=None, typeFunction={
                "joint": {"drawStyle": 2, "overrideEnabled": 0, "overrideDisplayType": 0}})
        custom_shape_joint.FusionJointShape(ElemFK, createCtr, 0.5, "El_Circle", self.valColorEnd,
                                          self.rotShapeFK)
        mc.setAttr(createCtr + ".rotateOrder", 0, l=False, k=True)

        ## Add shapeAttribut avec Ctr IK ###
        #mc.parent(shapeAttrib, createCtr, s=True, add=True)

        dicSysShould["Root"] = createRoot;
        dicSysShould["J"] = createJ;
        dicSysShould["Sk"] = createSk;
        dicSysShould["Ao"] = createAo;
        dicSysShould["Ctr"] = [createCtr]
        dicSysShould["Hook"] = createHook

        ''' names '''
        nameEnd = naming.nameFormat(naming.prefixName["end"],
                                          naming.prefixName["clav"], self.side, None,
                                          order=[0, 1, 2, 3], option=None)
        nameEff = naming.nameFormat(naming.prefixName["eff"],
                                          naming.prefixName["clav"], self.side, None,
                                          order=[0, 1, 2, 3], option=None)
        nameCnsRoot = naming.nameFormat(naming.prefixName["rootCons"],
                                              naming.prefixName["clav"], self.side, None,
                                              order=[0, 1, 2, 3], option=None)
        # creation End ###
        createEnd = custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameEnd}),
                                               Match={"Pos": ElemFKEnd, "Rot": ElemFKEnd}, fatherEl=createSk,
                                               childEl=None, typeFunction={
                "joint": {"drawStyle": 2, "overrideEnabled": 0, "overrideDisplayType": 0}})
        ## ajuster rotation last element ###
        mc.setAttr(createEnd + ".jointOrientX", 0), mc.setAttr(createEnd + ".jointOrientY", 0), mc.setAttr(
            createEnd + ".jointOrientZ", 0)
        # creation Eff ###
        createEff = custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameEff}),
                                               Match={"Pos": ElemFKEnd, "Rot": ElemFKEnd}, fatherEl=createAo,
                                               childEl=None, typeFunction={
                "joint": {"drawStyle": 2, "overrideEnabled": 0, "overrideDisplayType": 0}})
        ## ajuster rotation last element ###
        mc.setAttr(createEff + ".jointOrientX", 0), mc.setAttr(createEff + ".jointOrientY", 0), mc.setAttr(
            createEff + ".jointOrientZ", 0)
        # creation consRoot ###
        createCnsRoot = custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameCnsRoot}),
                                                   Match={"Pos": ElemFKEnd, "Rot": ElemFKEnd}, fatherEl=createJ,
                                                   childEl=None, typeFunction={
                "joint": {"drawStyle": 2, "overrideEnabled": 0, "overrideDisplayType": 0}})
        mc.addAttr(createCnsRoot, ln=naming.clavHook, at='bool', dv=1)
        ## ajuster rotation last element ###
        mc.setAttr(createCnsRoot + ".jointOrientX", 0), mc.setAttr(createCnsRoot + ".jointOrientY",
                                                                   0), mc.setAttr(createCnsRoot + ".jointOrientZ", 0)




        dicSysShould["End"] = createEnd;
        dicSysShould["Eff"] = createEff;
        dicSysShould["CnsRoot"] = createCnsRoot

        ## Create IK Handle ##########################################################################
        ''' names '''
        nameIkAo = naming.nameFormat(naming.prefixName["ik"], naming.prefixName["ao"],
                                     self.side, None, order=[0, 1, 2, 3], option=None)
        # create ###
        CreateIk = custom_shape_joint.objCreate(partial(mc.ikHandle,**{'n': nameIkAo, 'sj': dicSysShould["J"],'ee': dicSysShould["CnsRoot"],
                                                                       'sol': "ikSCsolver"}), Match=None,fatherEl=dicSysShould["Ctr"],childEl=None,
                                                                        typeFunction={"ikHandle": {"snapEnable": 0, "visibility": 0}})

        ## Create IK Handle part2 ###################################################################
        ''' names '''
        nameIkAo = naming.nameFormat(naming.prefixName["ik"],
                                     naming.prefixName["ao"] + naming.switch, self.side, None,
                                     order=[0, 1, 2, 3], option=None)
        # create ###
        CreateIk2 = custom_shape_joint.objCreate(partial(mc.ikHandle,
                                                         **{'n': nameIkAo, 'sj': dicSysShould["Ao"],
                                                            'ee': dicSysShould["Eff"],
                                                            'sol': "ikSCsolver"}),
                                                 Match=None, fatherEl=dicSysShould["Root"], childEl=None,
                                                 typeFunction={
                                                     "ikHandle": {"snapEnable": 0, "visibility": 0}})

        getIkHandle.append(CreateIk2)
        # parent Ctr ###
        mc.parent(dicSysShould["Ctr"], dicSysShould["Ao"])
        mc.pointConstraint(dicSysShould["Ctr"], dicSysShould["J"])

        return dicSysShould

    ## create clavicle Arm ###################################################################

        
      
            
            
            
class crtClavicleRig(RigClavicle):
    def __init__(self, sidePart, nspaceRIG, *args):
        self.name = "%s" % (naming.cla)
        self.side = ''
        self.OrientJts = config.ConfigAxis.aimJointsShouldL
        self.RotateOrder = config.ConfigAxis.rotateOrderShouldL
        self.ElType = "El_Square";
        self.valColor = "Yellow";
        self.valColorEnd = "Yellow";
        self.valColorMaster = "RedDark"
        if sidePart in naming.chkSideLeft:
            self.side = naming.dicSide['L']
            self.valColor = "RedMedium";
            self.valColorEnd = "RedDark";
            self.valColorMaster = "Red"
        elif sidePart in naming.chkSideRight:
            self.side = naming.dicSide['R']
            self.OrientJts = config.ConfigAxis.aimJointsShouldR
            self.RotateOrder = config.ConfigAxis.rotateOrderShouldR
            self.valColor = "BlueMedium";
            self.valColorEnd = "BlueDark";
            self.valColorMaster = "Blue"



        self.rotShapeIK = [0, 0, 0];
        self.rotShapeFK = [0, 0, 0];
        self.IkType = 'ikRPsolver';
        self.Prefix = naming.prefixName[0]
        self.rotShapePoleVec = [90, 0, 0];
        self.valAttrAdjust = 10

        self.partTop = naming.sho
        self.partMiddle = naming.elb
        self.partDown = naming.han;
        self.partDownUpper = "Hand"
        self.valAttrAdjust = 10
        self.setNameType = naming.prefixName["skin"]
        self.setAttributName = setsLib.optionSet(self.name, self.side, self.setNameType, setAttribut=True)
        self.nameArm = naming.arm

        self.nspaceTPL = 'TPL:' + nspaceRIG
        self.nspaceRIG = nspaceRIG

    def ClavicleRig(self, sidePart, *args):
        ## Inspecter si element existe
        #InspectionArm = FilterGuideE.InspectE(self, CreateRig.__initArm__(self, sidePart, self.nspaceRIG), self.nspaceTPL)
        InspectionShould = FilterGuideE.InspectE(self, crtClavicleRig.__init__(self, sidePart, self.nspaceRIG), self.nspaceTPL)
        self.parent = links.getParentTPL(self.nspaceTPL + ':')[0]
        namespace.setNspace(self.nspaceRIG)
        ## Creation du World
        self.CreateShould = RigClavicle.CreateClavicle(self, InspectionShould, crtClavicleRig.__init__(self, sidePart, self.nspaceRIG),self.parent)
        return self.CreateShould
        
        



