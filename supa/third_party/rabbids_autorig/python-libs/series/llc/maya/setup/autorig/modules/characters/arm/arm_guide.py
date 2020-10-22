# coding: utf-8
# Copyright (c) 2016 Ubisoft Motion Pictures

__author__ = "David"
__refactor_date__ = 20180608
__refactor_author__ = "Juline"

import maya.cmds as mc

from series.llc.maya.setup.autorig.library import attributesLib as attrLib
from series.llc.maya.setup.autorig.modules import modulesFonctions
from series.llc.maya.setup.autorig.core import naming, namespace, links
from series.llc.maya.setup.autorig.core.elements import FilterE
from series.llc.maya.setup.autorig.core.characters import loops_duplication, trx, scale_size, adj_guide, node_on_surface
from series.llc.maya.setup.autorig.modules.characters.base.base_guide import BaseGuide
from series.llc.maya.setup.autorig.modules.characters.config import ConfigAxis
from series.llc.maya.setup.autorig.modules.characters.spine.spine_guide import SpineGuide
#from series.llc.maya.setup.autorig.modules.characters.clavicle.clavicle_guide import ShoulderGuide


class ArmGuide(object):
    ## elements communs
    valStartNumb = 1
    optionLookAt = 0
    valRotArm = [0, 0, 0]
    valScaleArm = [0.7, 0.7, 0.7]
    valRotMaster = [0, 0, 0]
    valScaleArmMast = [1, 1, 1]
    valScaleLookAt = [0.3, 0.3, 0.3]
    valRotLookAt = [0, 0, 0]
    valScaleLookAtArmMast = [0.5, 0.5, 0.5]
    valMovePoleVector = [0, SpineGuide.valOffSetLom[1], 0]
    valScalePoleVector = [0.4, 0.4, 0.4]
    valRotPoleVector = [0, 0, 0]
    valScalePoleVectorArmMast = [0.8, 0.8, 0.8]
    numbPoleVector = 1
    nspaceArm = "%s" % naming.nsArm
    nameArm = "%s" % naming.elb
    nameLookAt = "%s_%s" % (naming.lok, naming.elb)
    namePoleVector = "%s_%s" % (naming.polV, naming.elb)
    nRollAttr = '{0}'.format(naming.tplRollDock)

    parent = naming.nsTpl + ':' + naming.nsBase + ':' + "%s_FLY" % naming.prefixName[0]
    if mc.ls(sl=True) :
        parent = mc.ls(sl=True)[0]




    def __initArm__(self, core_data, sidePart, type, numbArm, numbSk, autoClav, *args):
        self.core_data = core_data
        self.sidePart = sidePart
        self.numbArm = numbArm + 2
        self.numbSk = numbSk*numbArm
        self.autoClav = autoClav

        if not ArmGuide.__name__ in self.core_data:
            self.core_data[ArmGuide.__name__] = {}
        if not sidePart in self.core_data[ArmGuide.__name__]:
            self.core_data[ArmGuide.__name__][self.sidePart] = {}

        if self.sidePart == "Left":
            self.ElType = "El_Circle"
            self.ElType2 = "El_Cross"
            self.valColor = "RedMedium"
            self.valColorEnd = "RedDark"
            self.valColorMaster = "Red"
            self.sideArm = "_%s" % (naming.sideName["Left"])
            self.valMoveArm = [0, round(-((SpineGuide.valOffSetLom[1] - 1) / float(self.numbArm - 1)), 3), 0]
            self.sideLookAt = "_%s" % (naming.sideName["Left"])
            self.numbLookAt = self.numbArm
            self.valMoveLookAt = [0, round(-((SpineGuide.valOffSetLom[1] - 1) / float(self.numbArm - 1)), 3), 0]
            self.sidePoleVector = "_%s" % (naming.sideName["Left"])
            self.OrientArmJts = ConfigAxis.aimJointsArmL
            self.RotateOrderArm = ConfigAxis.rotateOrderArmL
            if type == "Biped":
                self.valOffSetArm = [2.5, (SpineGuide.valOffSetLom[1]) + 5, 0]
                self.valRandomArm = [0, 0, 0]
                self.valOffSetLookAt = [2.5, (SpineGuide.valOffSetLom[1]) + 5, -2.1]
                self.valRandomLookAt = [0, 0, 0]
                self.valOffSetPoleVector = [2.5, 9, -4]
                self.valRandomPoleVector = [0, 0, 0]
            elif type == "Quadruped":
                self.valOffSetArm = [2.5, 7, (SpineGuide.valOffSetLom[1]) - 5]
                self.valRandomArm = [0, 0, -1]
                self.valOffSetLookAt = [2.5, 7, (SpineGuide.valOffSetLom[1]) - 5]
                self.valRandomLookAt = [0, 0, -2.1]
                self.valOffSetPoleVector = [2.5, 4, (SpineGuide.valOffSetLom[1]) - 8]
                self.valRandomPoleVector = [0, 0, -2.1]

        elif self.sidePart == "Right":
            self.ElType = "El_Circle"
            self.ElType2 = "El_Cross"
            self.valColor = "BlueMedium"
            self.valColorEnd = "BlueDark"
            self.valColorMaster = "Blue"
            self.sideArm = "_%s" % (naming.sideName["Right"])
            self.valMoveArm = [0, round(-((SpineGuide.valOffSetLom[1] - 1) / float(self.numbArm - 1)), 3), 0]
            self.sideLookAt = "_%s" % (naming.sideName["Right"])
            self.numbLookAt = self.numbArm
            self.valMoveLookAt = [0, round(-((SpineGuide.valOffSetLom[1] - 1) / float(self.numbArm - 1)), 3), 0]
            self.sidePoleVector = "_%s" % (naming.sideName["Right"])
            self.OrientArmJts = ConfigAxis.aimJointsArmR
            self.RotateOrderArm = ConfigAxis.rotateOrderArmR
            if type == "Biped":
                self.valOffSetArm = [2.5, (SpineGuide.valOffSetLom[1]) + 5, 0]
                self.valRandomArm = [0, 0, 0]
                self.valOffSetLookAt = [2.5, (SpineGuide.valOffSetLom[1]) + 5, 0]
                self.valRandomLookAt = [0, 0, -2.1]
                self.valOffSetPoleVector = [2.5, 9, -4]
                self.valRandomPoleVector = [0, 0, 0]
            elif type == "Quadruped":
                self.valOffSetArm = [2.5, 7, (SpineGuide.valOffSetLom[1]) - 5]
                self.valRandomArm = [0, 0, -1]
                self.valOffSetLookAt = [2.5, 7, (SpineGuide.valOffSetLom[1]) - 5]
                self.valRandomLookAt = [0, 0, -2.1]
                self.valOffSetPoleVector = [2.5, 4, (SpineGuide.valOffSetLom[1]) - 8]
                self.valRandomPoleVector = [0, 0, -2.1]

        elif self.sidePart == "None":
            self.ElType = "El_Circle"
            self.ElType2 = "El_Cross"
            self.valColor = "BlueMedium"
            self.valColorEnd = "BlueDark"
            self.valColorMaster = "Blue"
            self.sideArm = ""
            self.valMoveArm = [0, round(-((SpineGuide.valOffSetLom[1] - 1) / float(self.numbArm - 1)), 3), 0]
            self.sideLookAt = ""
            self.numbLookAt = self.numbArm
            self.valMoveLookAt = [0, round(-((SpineGuide.valOffSetLom[1] - 1) / float(self.numbArm - 1)), 3), 0]
            self.sidePoleVector = ""
            self.OrientArmJts = ConfigAxis.aimJointsArmR
            self.RotateOrderArm = ConfigAxis.rotateOrderArmR
            if type == "Biped":
                self.valOffSetArm = [2.5, (SpineGuide.valOffSetLom[1]) + 5, 0]
                self.valRandomArm = [0, 0, 0]
                self.valOffSetLookAt = [2.5, (SpineGuide.valOffSetLom[1]) + 5, 0]
                self.valRandomLookAt = [0, 0, -2.1]
                self.valOffSetPoleVector = [2.5, 9, -4]
                self.valRandomPoleVector = [0, 0, 0]
            elif type == "Quadruped":
                self.valOffSetArm = [2.5, 7, (SpineGuide.valOffSetLom[1]) - 5]
                self.valRandomArm = [0, 0, -1]
                self.valOffSetLookAt = [2.5, 7, (SpineGuide.valOffSetLom[1]) - 5]
                self.valRandomLookAt = [0, 0, -2.1]
                self.valOffSetPoleVector = [2.5, 4, (SpineGuide.valOffSetLom[1]) - 8]
                self.valRandomPoleVector = [0, 0, -2.1]



    def generate(self, core_data, dataNodeAttrs, sidePart, type, numbArm, numbSk, autoClav, *args):
        self.__initArm__(core_data, sidePart, type, numbArm, numbSk, autoClav)
        GrpBase = BaseGuide().generate(core_data)[BaseGuide.__name__]
        ## Inspecter si element existe
        InspectionArm = FilterE.InspectE(self.nameArm, self.sideArm)



        nspace=namespace.crtNspace(self.nspaceArm+self.sideArm, 1)

        ## create Elements L
        self.CreateArm = loops_duplication.ElementsType(self.nameArm, self.numbArm, self.ElType, self.valColor, GrpBase[0], self.valScaleArm, self.valRotArm, self.valColorEnd, self.valColorMaster, self.valRotMaster, self.valScaleArmMast, GrpBase, self.sideArm, self.valStartNumb, nspace)
        self.TopArmLPos = trx.trans(self.CreateArm[4][0], self.numbArm, self.valMoveArm, self.valRotArm, self.valScaleArm, self.valOffSetArm, self.CreateArm[5], self.CreateArm[2], self.CreateArm[3], self.valRandomArm, self.CreateArm[1][0])
        if self.optionLookAt == 1:
            ## Inspecter si element existe
            InspectionLookAt = FilterE.InspectE(self.nameLookAt, self.sideLookAt)
            ## Create Element LookAt L
            self.CreateArmLookAt = loops_duplication.ElementsType(self.nameLookAt, self.numbLookAt, self.ElType2, self.valColor, GrpBase[0], self.valScaleLookAt, self.valRotLookAt, self.valColorEnd, self.valColorMaster, self.valRotMaster, self.valScaleLookAtArmMast, GrpBase, self.sideLookAt, self.valStartNumb)
            TopLookAtPos = trx.trans(self.CreateArmLookAt[4][0], self.numbLookAt, self.valMoveLookAt, self.valRotLookAt, self.valScaleLookAt, self.valOffSetLookAt, self.CreateArmLookAt[5], self.CreateArmLookAt[2], self.CreateArmLookAt[3], self.valRandomLookAt, self.CreateArmLookAt[1][0])
            ElemLookAt = self.CreateArmLookAt[0][0]
        else:
            ElemLookAt = ""
        ## Create EnvRig and curve
        uvPosition = [0.5, 0.5]
        lockRotTransAxis = [1, 1, "x"]
        numbValPosition = self.numbArm
        valRadius = 0.7
        valScaleJoints = ["Z", 0]
        valDirectionLoft = [0, 0, 1]
        CreateEnvRigArm2 = adj_guide.createSystemGuideIk(self.CreateArm[0][0], self.CreateArm[1][0], GrpBase[2], GrpBase[4], self.CreateArm[4][0], numbValPosition, uvPosition, lockRotTransAxis, valDirectionLoft, ElemLookAt, valRadius, valScaleJoints, self.OrientArmJts, self.RotateOrderArm)
        ## Inspecter si element existe
        InspectionPoleVector = FilterE.InspectE(self.namePoleVector, self.sidePoleVector)
        ## Create Element PoleVector L
        self.CreateArmPoleVector = loops_duplication.ElementsType(self.namePoleVector, self.numbPoleVector, self.ElType2,
                                                                  self.valColor, GrpBase[0], self.valScalePoleVector, self.valRotPoleVector,
                                                                  self.valColorEnd, self.valColorMaster, self.valRotMaster,
                                                                  self.valScalePoleVectorArmMast, GrpBase, self.sidePoleVector,
                                                                  self.valStartNumb, nspace)
        TopPoleVectorPos = trx.trans(self.CreateArmPoleVector[4][0], self.numbPoleVector, self.valMovePoleVector, self.valRotPoleVector, self.valScalePoleVector, self.valOffSetPoleVector, self.CreateArmPoleVector[5], self.CreateArmPoleVector[2], self.CreateArmPoleVector[3], self.valRandomPoleVector, self.CreateArmPoleVector[1][0])
        ## Connect Surface
        nbsPath = mc.listConnections(CreateEnvRigArm2[0][0] + '.nurbsPath', s=True, d=False)
        sa = node_on_surface.ConnectSurface(nbsPath, self.CreateArmPoleVector[5][0], 1, 2)

        mc.parent(sa, self.CreateArm[1][0])
        mc.setAttr("%s.tx" % (self.CreateArmPoleVector[0][0][0]), lock=1)
        mc.setAttr("%s.tx" % (self.CreateArmPoleVector[1][0]), lock=1)
        mc.setAttr("%s.ty" % (self.CreateArmPoleVector[0][0][0]), lock=1)
        mc.setAttr("%s.ty" % (self.CreateArmPoleVector[1][0]), lock=1)
        ## Contraints scale for duplication elements
        anchor = self.CreateArm[5][0]
        rollDock = self.CreateArm[0][0][-1]
        attrLib.guideRollLinkAttr(rollDock, self.nRollAttr)
        scale_size.__initAdjustSize__(self.parent, anchor)
        if self.optionLookAt == 1:
            ## Contraints scale for duplication elements

            scale_size.__initAdjustSize__(GrpBase[2], nspace+':'+self.CreateArmLookAt[6])
            ## Parentage
            for i, each in enumerate(self.CreateArm[0][0]):
                links.ParentConst(each, self.CreateArmLookAt[4][0][i], n=("%s_%s_" % (naming.prefixName[5], naming.oParent) + str(each)), mo=True, weight=True)
            ## Purge PoleVector
            mc.setAttr( mc.listRelatives(self.CreateArmLookAt[1][0], type= "shape")[0] + ".visibility",0)
            mc.setAttr( mc.listRelatives(self.CreateArmLookAt[0][0][0], type= "shape")[0] + ".visibility",0)
            mc.setAttr( mc.listRelatives(self.CreateArmLookAt[0][0][-1], type= "shape")[0] + ".visibility",0)
        else:
            pass
        moduleName = namespace.getModuleFromeNspace(nspace).lower()
        self.core_data[ArmGuide.__name__][self.sidePart][InspectionArm or 0] = {}
        self.core_data[ArmGuide.__name__][self.sidePart][InspectionArm or 0]['CreateArm'] = self.CreateArm
        self.core_data[ArmGuide.__name__][self.sidePart][InspectionArm or 0]['valOffSetArm'] = self.valOffSetArm
        modulesFonctions.crtModuleDataNode(moduleName, dataNodeAttrs)
        #modulesFonctions.crtModuleDataNode(naming.nsArm, sidePart=self.sidePart, ctrlFK=self.ctrlFK, type=self.type,numbSk=self.numbSk)
        namespace.setNspace(':')

        return self.core_data

    def ArmGuideConnection(self, sidePart, *args):
        # TODO: make it work
        links.PointConst(self.CreateArm[0][0][0], self.CreateShould[4][0][1], n=("%s_%s_" % (naming.prefixName[5], naming.oParent) + str(self.CreateArm[0][0][0])), mo=True, weight=True)
        links.PointConst(self.CreateArm[0][0][0], self.CreateScapula[4][0][1], n=("%s_%s_" % (naming.prefixName[5], naming.oParent) + str(self.CreateArm[0][0][0])), mo=True, weight=True)
