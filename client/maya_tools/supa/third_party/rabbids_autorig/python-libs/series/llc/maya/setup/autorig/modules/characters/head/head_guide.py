# coding: utf-8
# Copyright (c) 2016 Ubisoft Motion Pictures

__author__ = "David"
__refactor_date__ = 20180608
__refactor_author__ = "Juline"

import maya.cmds as mc

from series.llc.maya.setup.autorig.core import naming, namespace, axis
from series.llc.maya.setup.autorig.modules import modulesFonctions
from series.llc.maya.setup.autorig.core.elements import FilterE
from series.llc.maya.setup.autorig.core.characters import loops_duplication, trx, scale_size, adj_guide
from series.llc.maya.setup.autorig.modules.characters.base.base_guide import BaseGuide
from series.llc.maya.setup.autorig.modules.characters.config import ConfigAxis
from series.llc.maya.setup.autorig.modules.characters.neck.neck_guide import NeckGuide


class HeadGuide(object):
    nameHeadM = "%s" % naming.hea
    ElType = "El_Circle"
    ElType2 = "El_Cross"
    valColor = "Caca"
    valColorEnd = "Smab"
    valColorMaster = "RedDark"
    valMoveHead = [0, 1.5, 0]
    valRotHead = [0, 0, 0]
    valRotHeadL = [0, 0, 0]
    valRotHeadR = [0, 0, 0]
    valScaleHead = [0.5, 0.5, 0.5]
    valRotMaster = [0, 0, 0]
    valRandomHead = [0, 0, 0]
    valScaleHeadMast = [0.8, 0.8, 0.8]
    numbLookAt = 1
    valMoveLookAt = [0, 3, 0]
    valScaleLookAt = [0.4, 0.4, 0.4]
    valRotLookAt = [-90, 0, -180]
    nameLookAtM = "%s" % naming.lok
    sideLookAtM = naming.sideName["Middle"]
    valStartNumb = 0
    nspaceHead = "%s" % naming.nsHead
    parent = naming.nsTpl + ':' + naming.nsBase + ':' + "%s_FLY" % naming.prefixName[0]
    valColorL = "Red"
    valColorR = "Blue"

    ElTypePv = "El_Circle2";
    ElTypePv2 = "El_Cross2";
    numbPoleVector = 1;
    optionLookAt = 1;
    sidePoleVector = ""
    valMovePoleVector = [0, 7, 0];
    valScalePoleVector = [0.2, 0.2, 0.2];
    valRotPoleVector = [0, 0, 0];
    valScalePoleVectorArmMast = [0.5, 0.5, 0.5]
    namePoleVector = "%s_%s" % (naming.polV, naming.hea)
    valOffSetPoleVector = [0, 14, 3.5];
    valRandomPoleVector = [0, 0, 0]
    valStartNumbPv = 1

    if mc.ls(sl=True):
        parent = mc.ls(sl=True)[0]
    
    def __initHead__(self, core_data, sidePart, numbHead, *args):
        self.core_data = core_data
        self.sidePart = sidePart

        self.numbHead = numbHead + 2

        if not HeadGuide.__name__ in self.core_data:
            self.core_data[HeadGuide.__name__] = {}

        if not sidePart in self.core_data[HeadGuide.__name__]:
            self.core_data[HeadGuide.__name__][self.sidePart] = {}

        if self.sidePart == "Left":
            self.sideHead = "_%s" % (naming.sideName["Left"])

        elif self.sidePart == "Right":
            self.sideHead = "_%s" % (naming.sideName["Right"])

        elif self.sidePart == "None":
            self.sideHead = ""

    def generate(self, core_data, dataNodeAttrs, sidePart, numbHead, *args):
        self.__initHead__(core_data, sidePart, numbHead)
        GrpBase = BaseGuide().generate(core_data)[BaseGuide.__name__]
        ## Inspecter si element existe
        InspectionHeadM = FilterE.InspectE(self.nameHeadM, self.sideHead)

        if 'NeckGuide' in self.core_data:
            numbNeck = self.core_data['NeckGuide'][InspectionHeadM or 0]['numbNeck']
        else:
            numbNeck = NeckGuide.numbNeck

        self.valOffSetHead = [0, NeckGuide.valOffSetNeck[1] + (NeckGuide.valMoveNeck[1] * numbNeck) - NeckGuide.valMoveNeck[1], 0]
        self.valOffSetLookAt = [0,
                                NeckGuide.valOffSetNeck[1] + (NeckGuide.valMoveNeck[1] * numbNeck) - NeckGuide.valMoveNeck[1] + (
                                self.numbHead / 2), 10]

        nspace = namespace.crtNspace(self.nspaceHead+self.sideHead, 1)

        ## Create Element
        self.CreateHead = loops_duplication.ElementsType(self.nameHeadM, self.numbHead, self.ElType, self.valColor,
                                                        GrpBase[0], self.valScaleHead, self.valRotHead,
                                                        self.valColorEnd, self.valColorMaster, self.valRotMaster,
                                                        self.valScaleHeadMast, GrpBase, self.sideHead,
                                                        self.valStartNumb, nspace)
        TopHeadPos = trx.trans(self.CreateHead[4][0], self.numbHead, self.valMoveHead, self.valRotHead,
                               self.valScaleHead, self.valOffSetHead, self.CreateHead[5], self.CreateHead[2],
                               self.CreateHead[3], self.valRandomHead, self.CreateHead[1])
        ## Create EnvRig and curve
        uvPosition = [0.5, 0.5]
        lockRotTransAxis = [0, 0, "x"]
        numbValPosition = self.numbHead
        valRadius = .2
        valScaleJoints = ["Z", 0]
        valDirectionLoft = [0, 0, 1]
        CreateEnvRigHead = adj_guide.createSystemGuideIk(self.CreateHead[0][0], self.CreateHead[1][0], GrpBase[2],
                                                    GrpBase[4], self.CreateHead[4][0], numbValPosition, uvPosition,
                                                    lockRotTransAxis, valDirectionLoft, "", valRadius, valScaleJoints,
                                                    ConfigAxis.aimJointsHead, ConfigAxis.rotateOrderHead)
        ## Contraints scale for duplication elements

        anchor = self.CreateHead[5][0]

        ## Inspecter si element existe
        #InspectionPoleVector = FilterE.InspectE(self, self.namePoleVector, self.sidePoleVector)
        ## Create Element PoleVector
        """
        self.CreateHeadPoleVector = loops_duplication.ElementsType(self.namePoleVector, self.numbPoleVector,
                                                                  self.ElTypePv, self.valColor, GrpBase[0],
                                                                  self.valScalePoleVector, self.valRotPoleVector,
                                                                  self.valColorEnd, self.valColorMaster,
                                                                  self.valRotMaster, self.valScalePoleVectorArmMast,
                                                                  GrpBase, self.sidePoleVector, self.valStartNumbPv, nspace)
        TopPoleVectorPos = trx.trans(self.CreateHeadPoleVector[4][0], self.numbPoleVector, self.valMovePoleVector,
                                     self.valRotPoleVector, self.valScalePoleVector, self.valOffSetPoleVector,
                                     self.CreateHeadPoleVector[5], self.CreateHeadPoleVector[2],
                                     self.CreateHeadPoleVector[3], self.valRandomPoleVector,
                                     self.CreateHeadPoleVector[1][0])
        ## Connect Surface
        mc.parent(self.CreateHeadPoleVector[5][0], CreateEnvRigHead[1][0])

        mc.setAttr("%s.tx" % (self.CreateHeadPoleVector[0][0][0]), lock=1);
        mc.setAttr("%s.tx" % (self.CreateHeadPoleVector[1][0]), lock=1)
        """
        scale_size.__initAdjustSize__(self.parent, anchor)
        ### Quad
        """
        if self.type == 'Biped':
            pass
        elif self.type == 'Quadruped':
            if 'NeckGuide' in self.core_data:
                self.TransValHead = mc.xform(self.core_data['NeckGuide'][InspectionHeadM or 0]['CreateNeck'][4][0][-1], query=True, t=True, worldSpace=True)
                print 'self.TransValHead', self.TransValHead
                axis.Pos((self.TransValHead[0]), (self.TransValHead[1]), (self.TransValHead[2]), self.CreateHead[5])

        """

        moduleName = namespace.getModuleFromeNspace(nspace).lower()
        modulesFonctions.crtModuleDataNode(moduleName, dataNodeAttrs)
        self.core_data[HeadGuide.__name__][InspectionHeadM or 0] = {}
        self.core_data[HeadGuide.__name__][InspectionHeadM or 0]['CreateHead'] = self.CreateHead
        namespace.setNspace(':')
        return self.core_data