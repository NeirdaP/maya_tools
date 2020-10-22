# coding: utf-8

__author__ = "David"
__refactor_date__ = 20180608
__refactor_author__ = "Juline"

import maya.cmds as mc
from series.llc.maya.setup.autorig.core import naming, namespace, custom, links, shape_scale, custom_shape_joint
from series.llc.maya.setup.autorig.core.characters import arcCtrl
from series.llc.maya.setup.autorig.modules.characters import config
from series.llc.maya.setup.autorig.modules.characters.base import base_rig
from series.llc.maya.setup.autorig.library import linksLib
from functools import partial
from series.llc.maya.setup.autorig.modules.characters.leg import leg_rig
from series.llc.maya.setup.autorig.core.elements import Elements, FilterGuideE, RenameRig, inspection


class RigArm(object):
    def CreateArm(self, Elem, InitElem, parentTPL):
        buildLeg = leg_rig.RigLeg()
        buildArm = leg_rig.RigLeg.CreateLeg(self, Elem, InitElem, parentTPL)
        return buildArm


###### Arm #############################################################################################

class crtArmRig(leg_rig.RigLeg, RigArm):

    
    def __init__(self, sidePart, nspaceRIG, *args):
        self.name = "%s" % (naming.elb)
        self.side = ''
        self.OrientJts = config.ConfigAxis.aimJointsArmL
        self.RotateOrder = config.ConfigAxis.rotateOrderArmL
        self.ElType = "El_Square"
        self.valColor = "Yellow"
        self.valColorEnd = "Yellow"
        self.valColorMaster = "RedDark"
        if sidePart in naming.chkSideLeft:
            self.side = naming.dicSide['L']
            self.valColor = "RedMedium"
            self.valColorEnd = "RedDark"
            self.valColorMaster = "Red"
        elif sidePart in naming.chkSideRight:
            self.side = naming.dicSide['R']
            self.OrientJts = config.ConfigAxis.aimJointsArmR
            self.RotateOrder = config.ConfigAxis.rotateOrderArmR
            self.valColor = "BlueMedium"
            self.valColorEnd = "BlueDark"
            self.valColorMaster = "Blue"

        self.rotShapeIK = [0, 0, 0];
        self.rotShapeFK = [0, 0, 0];
        self.IkType = 'ikRPsolver';
        self.Prefix = naming.prefixName[0]
        self.rotShapePoleVec = [90, 0, 0];
        self.valAttrAdjust = 10
    
        self.nameArm = "%s" % (naming.arm)
        self.partTop = naming.sho
        self.partMiddle = naming.elb
        self.partDown = naming.han
        self.partDownUpper = "Hand"
        self.partMaster = naming.sho + "Base"
        self.partSlave = naming.fin
        self.partSlaveUpper = "Fingers"
        self.partDown2 = naming.handle;
        self.partDown2Upper = "Handle"
        self.followMaster = "Shoulders"
        self.followPelvis = "Pelvis"
        self.followHead = "Head"
        self.valAttrAdjust = 10
        ## definir un nombre de bones
        self.numbJts = 6

        self.setNameType = naming.prefixName["skin"]
        #self.setAttributName = Set.optionSet(self, self.name, self.side, self.setNameType, setAttribut=True)

        self.nspaceTPL = 'TPL:' + nspaceRIG
        self.nspaceRIG = nspaceRIG
    


    def crtAutoClav(self, dicArm, DicSysShould, nspaceRIG):
        namespace.setNspace(nspaceRIG)
        InspectionOtherElem = FilterGuideE.InspectE(self, crtArmRig.__init__(self, self.side, self.nspaceRIG), self.nspaceTPL)
        tplList = [KeyPart for i, KeyPart in enumerate(sorted(InspectionOtherElem[1].items()))]
        getdicSysShould = [DicSysShould]
        recupName = self.name
        ## Create IK Handle ##########################################################################
        getIkHandle = []
        ''' names '''
        nameIkAo = naming.nameFormat(naming.prefixName["ik"], naming.prefixName["ao"],
                                           self.side, KeyPart[0], order=[0, 1, 2, 3], option=None)
        # create ###
        CreateIk = custom_shape_joint.objCreate(partial(mc.ikHandle, **{'n': nameIkAo, 'sj': DicSysShould["J"],
                                                                            'ee': DicSysShould["CnsRoot"],
                                                                            'sol': "ikSCsolver"}), Match=None,
                                              fatherEl=DicSysShould["Ctr"], childEl=None,
                                              typeFunction={"ikHandle": {"snapEnable": 0, "visibility": 0}})
        ## Create IK Handle part2 ###################################################################
        ''' names '''
        nameIkAo = naming.nameFormat(naming.prefixName["ik"],
                                     naming.prefixName["ao"] + naming.switch, self.side, KeyPart[0],
                                           order=[0, 1, 2, 3], option=None)
        # create ###
        CreateIk2 = custom_shape_joint.objCreate(partial(mc.ikHandle, **{'n': nameIkAo, 'sj': DicSysShould["Ao"],
                                                                             'ee': DicSysShould["Eff"],
                                                                             'sol': "ikSCsolver"}), Match=None,
                                               fatherEl=DicSysShould["Root"], childEl=None,
                                               typeFunction={"ikHandle": {"snapEnable": 0, "visibility": 0}})
        getIkHandle.append(CreateIk2)


        for i, KeyPart in enumerate(sorted(tplList)):
            dicSysShouldArm = {}
            ## create chain arm to elbow system ###
            mc.select(cl=True);
            r = 0;
            count = ""
            lsFkControl = []
            getPointWeight = []
            for j, ElemFK in enumerate(KeyPart[1]):
                if ElemFK == KeyPart[1][0]:
                    self.name = self.partTop;
                    suppNumb = 1
                elif ElemFK == KeyPart[1][1] or ElemFK == KeyPart[1][:-1]:
                    self.name = self.partMiddle;
                    suppNumb = 1
                else:
                    self.name = self.partDown;
                    suppNumb = 0;
                    count = str(j - 1)

                ''' names '''
                nameChain = naming.nameFormat(naming.prefixName["ao"], self.name + count, self.side,
                                              None, order=[0, 1, 2, 3], option=None)
                # create ###
                createChain = custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameChain}),
                                                           Match={"Pos": ElemFK, "Rot": ElemFK}, fatherEl=None,
                                                           childEl=None, typeFunction={
                        "joint": {"drawStyle": 2, "overrideEnabled": 0, "overrideDisplayType": 0}})
                mc.setAttr(createChain + ".rotateOrder", self.RotateOrder.values()[0], l=False, k=True)
                lsFkControl.append(nameChain)
                dicSysShouldArm["Chain"] = lsFkControl

                # create orig_aoswitch #################################################################################
                if ElemFK == KeyPart[1][1]:
                    ''' names '''
                    nameOrig = naming.nameFormat(naming.prefixName["orig"],
                                                 naming.prefixName["ao"] + naming.switch, self.side,
                                                 None, order=[0, 1, 2, 3], option=None)
                    # create ###
                    createOrig = custom_shape_joint.objCreate(partial(mc.group, **{'n': nameOrig, 'em': True}),
                                                              Match={"Pos": ElemFK, "Rot": ElemFK}, fatherEl=None,
                                                              childEl=None, typeFunction=None)

                    ## pointConstraint ###
                    getPointWeight = []
                    pointCnsgrpTampDistDim = mc.pointConstraint(createOrig, getIkHandle[i], w=0)
                    firstAimCons = \
                        mc.listConnections(mc.listRelatives(getIkHandle[i], type="constraint")[0] + ".target", p=True)[
                            -1]

                    getPointWeight.append(firstAimCons)

                    pointCnscreateTpDistDim = mc.pointConstraint(createChain, getIkHandle[i], w=1, mo=True)
                    secondAimCons = \
                        mc.listConnections(mc.listRelatives(getIkHandle[i], type="constraint")[0] + ".target", p=True)[
                            -1]
                    
                    getPointWeight.append(secondAimCons)
                    mc.parent(nspaceRIG+':'+nameOrig, getdicSysShould[i]["Root"])
                else:
                    pass

            # parent #################################################################################
            for l, each in enumerate(dicSysShouldArm["Chain"][1:]):
                mc.parent(nspaceRIG+':'+each, nspaceRIG+':'+dicSysShouldArm["Chain"][l])
            mc.parent(nspaceRIG+':'+dicSysShouldArm["Chain"][0], getdicSysShould[i]["Root"])
            
            ''' name object to inspect if exist '''
            veriCtrIk = naming.nameFormat(naming.prefixName["c"], self.partDown + "IK", self.side,
                                          None, order=[0, 1, 2, 3], option=None)
            veriCnsIk = naming.nameFormat(naming.prefixName["cns"], self.partTop + "IK", self.side,
                                          None, order=[0, 1, 2, 3], option=None)
            veriPolVc = naming.nameFormat(naming.prefixName["c"], naming.polV + self.partMiddle,
                                          self.side, None, order=[0, 1, 2, 3], option=None)
            veriJtsShould = naming.nameFormat(naming.prefixName["jts"], self.partTop, self.side,
                                              None, order=[0, 1, 2, 3], option=None)
            veriJtsShouldIK = naming.nameFormat(naming.prefixName["jts"], self.partTop + "IK",
                                                self.side, None, order=[0, 1, 2, 3], option=None)
            verirootJtsShould = naming.nameFormat(naming.prefixName["rootJts"], self.partTop,
                                                  self.side, None, order=[0, 1, 2, 3], option=None)
            
            nameDistDimPlV = naming.nameFormat(naming.prefixName["distDim"], self.partTop, self.side,
                                               None, order=[0, 1, 2, 3], option=None)
            nameTampPoleV = naming.nameFormat(naming.prefixName["bf"], self.partTop, self.side,
                                              None, order=[0, 1, 2, 3], option=None)
            nameRootPlV = naming.nameFormat(naming.prefixName["rootUpV"], self.partTop, self.side,
                                            None, order=[0, 1, 2, 3], option=None)
            namePlV = naming.nameFormat(naming.prefixName["upv"], self.partTop, self.side, None,
                                        order=[0, 1, 2, 3], option=None)
            nameJt = naming.nameFormat(naming.prefixName["jt"], self.partTop, self.side, None,
                                       order=[0, 1, 2, 3], option=None)
            nameJtIk = naming.nameFormat(naming.prefixName["jt"], self.partTop + "IK", self.side,
                                         None, order=[0, 1, 2, 3], option=None)
            nameIk = naming.nameFormat(naming.prefixName["ik"], self.partTop, self.side, None,
                                       order=[0, 1, 2, 3], option=None)
            nameIk2 = naming.nameFormat(naming.prefixName["ik"],
                                        self.partTop + naming.prefixName["jts"], self.side, None,
                                        order=[0, 1, 2, 3], option=None)
            shapeAttrib = naming.nameFormat(naming.prefixName["c"], self.nameArm + "Switch",
                                            self.side, None, order=[0, 1, 2, 3], option=None)

            nameExpTwistFoll = naming.nameFormat(naming.prefixName["exp"], "TwistFoll" + recupName,
                                                 self.side, None, order=[0, 1, 2, 3], option=None)
            nameExpIk = naming.nameFormat(naming.prefixName["exp"], "IK" + recupName, self.side,
                                          None, order=[0, 1, 2, 3], option=None)
            
            # Create Syst to drive PoleV Ik Handle ###
            rootSystPlV = custom_shape_joint.objCreate(partial(mc.group, **{'n': nameDistDimPlV, 'em': True}),
                                                       Match={"Pos": nspaceRIG+':'+veriJtsShould, "Rot": nspaceRIG+':'+veriJtsShould},
                                                       fatherEl=getdicSysShould[i]["Hook"], childEl=None,
                                                       typeFunction=None)

            # root tampPoleVector ###
            rootTampPoleV = custom_shape_joint.objCreate(partial(mc.spaceLocator, **{'n': nameTampPoleV}),
                                                         Match={"Pos": nspaceRIG+':'+veriJtsShould, "Rot": nspaceRIG+':'+veriJtsShould},
                                                         fatherEl=nspaceRIG+':'+nameDistDimPlV, childEl=None,
                                                         typeFunction={"spaceLocator": {"visibility": 0}})
            mc.pointConstraint(nspaceRIG+':'+veriCtrIk, rootTampPoleV);
            mc.pointConstraint(nspaceRIG+':'+nameDistDimPlV, rootTampPoleV)
            # creer SystemConnect poleVector ###
            
            rootUpV = custom_shape_joint.objCreate(partial(mc.spaceLocator, **{'n': nameRootPlV}),
                                                   Match={"Pos": nspaceRIG+':'+nameTampPoleV, "Rot": nspaceRIG+':'+nameTampPoleV},
                                                   fatherEl=rootTampPoleV, childEl=None,
                                                   typeFunction={"spaceLocator": {"visibility": 0}})
            # tampPoleVector ###
            TampPoleV = custom_shape_joint.objCreate(partial(mc.spaceLocator, **{'n': namePlV}),
                                                     Match={"Pos": nspaceRIG+':'+veriPolVc, "Rot": nspaceRIG+':'+veriPolVc}, fatherEl=nspaceRIG+':'+nameRootPlV,
                                                     childEl=None, typeFunction={"spaceLocator": {"visibility": 0}})
            # create chain joints to poleVector system ###
            createNameJt = custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameJt}),
                                                        Match={"Pos": nspaceRIG+':'+veriJtsShould, "Rot": nspaceRIG+':'+veriJtsShould},
                                                        fatherEl=nspaceRIG+':'+nameDistDimPlV, childEl=None, typeFunction={
                    "joint": {"drawStyle": 2, "overrideEnabled": 0, "overrideDisplayType": 0}})
            createNameJtIK = custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameJtIk}),
                                                          Match={"Pos":nspaceRIG+':'+ veriJtsShould, "Rot": nspaceRIG+':'+veriJtsShould},
                                                          fatherEl=createNameJt, childEl=None, typeFunction={
                    "joint": {"drawStyle": 2, "overrideEnabled": 0, "overrideDisplayType": 0}})
            # create ik ###
            CreateIkJts = custom_shape_joint.objCreate(partial(mc.ikHandle,
                                                                     **{'n': nameIk2, 'sj': nspaceRIG+':'+nameJt, 'ee': nspaceRIG+':'+nameJtIk,
                                                                        'sol': self.IkType}), Match=None,
                                                       fatherEl=nspaceRIG+':'+nameDistDimPlV, childEl=None,
                                                       typeFunction={"ikHandle": {"snapEnable": 0, "visibility": 0}})


            mc.setAttr(CreateIkJts + ".poleVectorX", 0)
            mc.setAttr(CreateIkJts + ".poleVectorY", 0)
            mc.setAttr(CreateIkJts + ".poleVectorZ", 0)
            # constraint ###
            mc.parent(nspaceRIG+':'+nameTampPoleV, nspaceRIG+':'+nameJtIk)
            mc.select(cl=True)
            mc.pointConstraint(nspaceRIG+':'+veriCnsIk, CreateIkJts)

            ## connection with expression ###
            self.valAttrAdjust = 10
            if recupName == naming.cla:
                if self.side == "L" or self.side == "":
                    ExpressionSyst = (
                        "%s.rotateY" % (nspaceRIG+':'+nameRootPlV) + " = -%s*$valAttr" % (nspaceRIG+':'+veriCtrIk + ".rotateX") + ";\n")
                else:
                    ExpressionSyst = (
                        "%s.rotateY" % (nspaceRIG+':'+nameRootPlV) + " = %s*$valAttr" % (nspaceRIG+':'+veriCtrIk + ".rotateX") + ";\n")
            else:
                ExpressionSyst = ("%s.rotateY" % (nspaceRIG+':'+nameRootPlV) + " = %s*$valAttr" % (nspaceRIG+':'+veriCtrIk + ".rotateY") + ";\n")
            mc.expression(s="$valAttr = " + nspaceRIG+':'+veriCtrIk + ".follow%s" % (self.partDownUpper) + "/%s;\n%s" % (
                self.valAttrAdjust, ExpressionSyst), n=nameExpTwistFoll)

            ## Create IK Handle ###
            CreateIk = custom_shape_joint.objCreate(partial(mc.ikHandle,
                                                                  **{'n': nameIk, 'sj': nspaceRIG+':'+dicSysShouldArm["Chain"][0],
                                                                     'ee': nspaceRIG+':'+dicSysShouldArm["Chain"][-1],
                                                                     'sol': self.IkType}), Match=None,
                                                    fatherEl=getdicSysShould[i]["Root"], childEl=None,
                                                    typeFunction={"ikHandle": {"snapEnable": 0, "visibility": 0}})

            pv = dicArm[6][-1]
            rootPv = mc.listRelatives(pv, p=True)
            lNodesToReparent = mc.ls(nspaceRIG+':*.'+naming.autoClavReparent, o=True)
            mc.parent(rootPv, getdicSysShould[i]["Root"])

            mc.parent(lNodesToReparent, getdicSysShould[i]["Root"])
            crtPv = mc.poleVectorConstraint(pv, CreateIk)


            if mc.objExists(veriPolVc) == True:
                mc.poleVectorConstraint(nspaceRIG+':'+namePlV, CreateIk)
            else:
                pass

            ## inspect if Ik Exist ###
            if mc.objExists(nspaceRIG+':'+veriCtrIk) == True:
                mc.pointConstraint(nspaceRIG+':'+veriCtrIk, CreateIk)
                # connect IK blend with IKHandle and connect IK twist with IKHandle ###
                ExpressionTwist = (
                    "%s.twist" % (CreateIk) + " = (%s/%s)*90" % (nspaceRIG+':'+veriCtrIk + ".twist", self.valAttrAdjust) + ";\n")
                ExpressionIKBlend = (
                    "%s.ikBlend" % (CreateIk) + " = " + "(%s/%s)" % (
                    nspaceRIG + ':' +shapeAttrib + ".ikBlend", self.valAttrAdjust) + ";\n")
                attrib = "(%s/%s)" % (nspaceRIG+':'+shapeAttrib + ".autoOrient", self.valAttrAdjust)
                exp = "%s=1-%s;\n%s=%s;\n" % (getPointWeight[0], attrib, getPointWeight[1], attrib)
                mc.expression(s=ExpressionTwist + ExpressionIKBlend + exp, n=nameExpIk)
            else:
                print "no exist"


            # pointConstaint Arm ###
            mc.pointConstraint(getdicSysShould[i]["CnsRoot"], nspaceRIG+':'+verirootJtsShould)




    def armRig(self, sidePart, *args):
        ## Inspecter si element existe
        InspectionArm = FilterGuideE.InspectE(self, crtArmRig.__init__(self, sidePart, self.nspaceRIG), self.nspaceTPL)
        self.parent = links.getParentTPL(self.nspaceTPL + ':')[0]
        namespace.setNspace(self.nspaceRIG)
        self.CreateArm = RigArm.CreateArm(self, InspectionArm, crtArmRig.__init__(self, sidePart, self.nspaceRIG), self.parent)
        """
        print InspectionArm
        autoClav = 1
        if autoClav == 1:
            dicClav = {}
            crtArmRig.crtAutoClav(self, InspectionArm, dicClav, self.nspaceRIG)
        """
        return self.CreateArm


    """ def crtAutoClav(self, InspectionOtherElem, dicClav):
        legBuild = leg_rig.crtLegRig('', '')
        legBuild.crtAutoClav(InspectionOtherElem,  dicClav)
    """



