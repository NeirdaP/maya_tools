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


class LegGuide(object):
    valRotLeg = [0, 0, 0]
    valScaleLeg = [1, 0.7, 1]
    valRotMaster = [0, 0, 0]
    valScaleLegMast = [1, 1, 1]
    numbPoleVector = 1
    valStartNumb = 1
    optionLookAt = 1
    valMovePoleVector = [0, SpineGuide.valOffSetLom[1], 0]
    valScalePoleVector = [0.4, 0.4, 0.4]
    valRotPoleVector = [0, 0, 0]
    valScalePoleVectorArmMast = [0.8, 0.8, 0.8]
    valScaleLookAt = [0.2, 0.3, 0.2]
    valRotLookAt = [0, 0, 0]
    valRandomLookAt = [0, 0, 2.1]
    valScaleLookAtLegMast = [0.5, 0.5, 0.5]
    nameLeg = "%s" % naming.leg
    nameLookAt = "%s_%s" % (naming.lok, naming.leg)
    namePoleVector = "%s_%s" % (naming.polV, naming.leg)
    nspaceLeg = "%s" % naming.nsLeg
    nRollAttr = '{0}'.format(naming.tplRollDock)

    parent = naming.nsTpl + ':' + naming.nsBase + ':' + "%s_FLY" % naming.prefixName[0]
    if mc.ls(sl=True):
        parent = mc.ls(sl=True)[0]

    def __initLeg__(self, core_data, sidePart, pVector, numbLeg, numbSk, *args):

        self.core_data = core_data
        self.sidePart = sidePart
        self.pVector = pVector
        self.numbLeg = numbLeg + 2
        self.numbSk = numbSk*numbLeg


        if not LegGuide.__name__ in self.core_data:
            self.core_data[LegGuide.__name__] = {}
        if not sidePart in self.core_data[LegGuide.__name__]:
            self.core_data[LegGuide.__name__][self.sidePart] = {}

        if self.sidePart == "None":
            self.ElType = "El_CircleArrow"
            self.ElType2 = "El_Cross"
            self.valColor = "RedMedium"
            self.valColorEnd = "RedDark"
            self.valColorMaster = "Red"
            self.sideLeg = ""
            self.valMoveLeg = [0, round(-((SpineGuide.valOffSetLom[1] - 1) / float(self.numbLeg - 1)), 3), 0]
            self.sideLookAt = ""
            self.numbLookAt = self.numbLeg
            self.valMoveLookAt = [0, round(-((SpineGuide.valOffSetLom[1] - 1) / float(self.numbLeg - 1)), 3), 0]
            self.sidePoleVector = ""
            self.OrientLegJts = ConfigAxis.aimJointsLegL
            self.RotateOrderLeg = ConfigAxis.rotateOrderLegL
            ## Config_Quad
            if self.pVector == 'Simple':
                self.valOffSetLeg = [1.5, (SpineGuide.valOffSetLom[1]), 0]
                self.valRandomLeg = [0, 0, 1]
                self.valOffSetLookAt = [1.5, (SpineGuide.valOffSetLom[1]), 0]
                self.valOffSetPoleVector = [1.5, 4, 3.5]
                self.valRandomPoleVector = [0, 0, 0]
            elif self.pVector == 'Multiple':
                self.valOffSetLeg = [1.5, (SpineGuide.valOffSetLom[1]), -4]
                self.valRandomLeg = [0, 0, 1]
                self.valOffSetLookAt = [1.5, (SpineGuide.valOffSetLom[1]), -4]
                self.valOffSetPoleVector = [1.5, 4, (SpineGuide.valOffSetLom[1]) - 8]
                self.valRandomPoleVector = [0, 0, -2.1]

        elif self.sidePart == "Left":
            self.ElType = "El_CircleArrow"
            self.ElType2 = "El_Cross"
            self.valColor = "RedMedium"
            self.valColorEnd = "RedDark"
            self.valColorMaster = "Red"
            self.sideLeg = "_%s" % (naming.sideName["Left"])
            self.valMoveLeg = [0, round(-((SpineGuide.valOffSetLom[1] - 1) / float(self.numbLeg - 1)), 3), 0]
            self.sideLookAt = "_%s" % (naming.sideName["Left"])
            self.numbLookAt = self.numbLeg
            self.valMoveLookAt = [0, round(-((SpineGuide.valOffSetLom[1] - 1) / float(self.numbLeg - 1)), 3), 0]
            self.sidePoleVector = "_%s" % (naming.sideName["Left"])
            self.OrientLegJts = ConfigAxis.aimJointsLegL
            self.RotateOrderLeg = ConfigAxis.rotateOrderLegL
            ## Config_Quad
            if self.pVector == 'Simple':
                self.valOffSetLeg = [1.5, (SpineGuide.valOffSetLom[1]), 0]
                self.valRandomLeg = [0, 0, 0]
                self.valOffSetLookAt = [1.5, (SpineGuide.valOffSetLom[1]), 0]
                self.valOffSetPoleVector = [1.5, 4, 3.5]
                self.valRandomPoleVector = [0, 0, 0]
            elif self.pVector == 'Multiple':
                self.valOffSetLeg = [1.5, (SpineGuide.valOffSetLom[1]), -4]
                self.valRandomLeg = [0, 0, 1]
                self.valOffSetLookAt = [1.5, (SpineGuide.valOffSetLom[1]), -4]
                self.valOffSetPoleVector = [1.5, 4, (SpineGuide.valOffSetLom[1]) - 8]
                self.valRandomPoleVector = [0, 0, -2.1]

        elif self.sidePart == "Right":
            self.ElType = "El_CircleArrow"
            self.ElType2 = "El_Cross"
            self.valColor = "BlueMedium"
            self.valColorEnd = "BlueDark"
            self.valColorMaster = "Blue"
            self.sideLeg = "_%s" % (naming.sideName["Right"])
            self.valMoveLeg = [0, round(-((SpineGuide.valOffSetLom[1] - 1) / float(self.numbLeg - 1)), 3), 0]
            self.sideLookAt = "_%s" % (naming.sideName["Right"])
            self.numbLookAt = self.numbLeg
            self.valMoveLookAt = [0, round(-((SpineGuide.valOffSetLom[1] - 1) / float(self.numbLeg - 1)), 3), 0]
            self.sidePoleVector = "_%s" % (naming.sideName["Right"])
            self.OrientLegJts = ConfigAxis.aimJointsLegR
            self.RotateOrderLeg = ConfigAxis.rotateOrderLegR
            ## Config_Quad
            if self.pVector == 'Simple':
                self.valOffSetLeg = [1.5, (SpineGuide.valOffSetLom[1]), 0]
                self.valRandomLeg = [0, 0, 0]
                self.valOffSetLookAt = [1.5, (SpineGuide.valOffSetLom[1]), 0]
                self.valOffSetPoleVector = [1.5, 4, 3.5]
                self.valRandomPoleVector = [0, 0, 0]
            elif self.pVector == 'Multiple':
                self.valOffSetLeg = [1.5, (SpineGuide.valOffSetLom[1]), -4]
                self.valRandomLeg = [0, 0, 1]
                self.valOffSetLookAt = [1.5, (SpineGuide.valOffSetLom[1]), -4]
                self.valOffSetPoleVector = [1.5, 4, (SpineGuide.valOffSetLom[1]) - 8]
                self.valRandomPoleVector = [0, 0, -2.1]

    def generate(self, core_data, dataNodeAttrs, sidePart, pVector, numbLeg, numbSk, *args):

        self.__initLeg__(core_data, sidePart, pVector, numbLeg, numbSk)
        GrpBase = BaseGuide().generate(core_data)[BaseGuide.__name__]
        ## Inspecter si element existe
        InspectionLeg = FilterE.InspectE(self.nameLeg, self.sideLeg)

        nspace = namespace.crtNspace(self.nspaceLeg + self.sideLeg, 1)

        ## create Elements
        self.CreateLeg = loops_duplication.ElementsType(self.nameLeg, self.numbLeg, self.ElType, self.valColor,
                                                        GrpBase[0], self.valScaleLeg, self.valRotLeg, self.valColorEnd,
                                                        self.valColorMaster, self.valRotMaster, self.valScaleLegMast,
                                                        GrpBase, self.sideLeg, self.valStartNumb, nspace)
        self.TopLegPos = trx.trans(self.CreateLeg[4][0], self.numbLeg, self.valMoveLeg, self.valRotLeg,
                                   self.valScaleLeg, self.valOffSetLeg, self.CreateLeg[5], self.CreateLeg[2],
                                   self.CreateLeg[3], self.valRandomLeg, self.CreateLeg[1][0])
        """if self.optionLookAt == 1:
            ## Inspecter si element existe
            InspectionLookAt = FilterE.InspectE(self.nameLookAt, self.sideLookAt)
            ## Create Element LookAt L
            self.CreateLegLookAt = loops_duplication.ElementsType(self.nameLookAt, self.numbLookAt, self.ElType2,
                                                                  self.valColor, GrpBase[0], self.valScaleLookAt,
                                                                  self.valRotLookAt, self.valColorEnd,
                                                                  self.valColorMaster,
                                                                  self.valRotMaster, self.valScaleLookAtLegMast,
                                                                  GrpBase,
                                                                  self.sideLookAt, self.valStartNumb, nspace)
            TopLookAtPos = trx.trans(self.CreateLegLookAt[4][0], self.numbLookAt, self.valMoveLookAt,
                                     self.valRotLookAt, self.valScaleLookAt, self.valOffSetLookAt,
                                     self.CreateLegLookAt[5],
                                     self.CreateLegLookAt[2], self.CreateLegLookAt[3], self.valRandomLookAt,
                                     self.CreateLegLookAt[1][0])
            ElemLookAt = self.CreateLegLookAt[0][0]
        else:
            ElemLookAt = ""
        """
        ## Create EnvRig and curve
        uvPosition = [0.25, 0.75]
        lockRotTransAxis = [1, 1, "x"]
        numbValPosition = self.numbLeg
        valRadius = 0.8
        valScaleJoints = ["Z", 0]
        valDirectionLoft = [0, 0, 1]
        CreateEnvRigLeg = adj_guide.createSystemGuideIk(self.CreateLeg[0][0], self.CreateLeg[1][0], GrpBase[2],
                                                        GrpBase[4],
                                                        self.CreateLeg[4][0], numbValPosition, uvPosition,
                                                        lockRotTransAxis,
                                                        valDirectionLoft, '', valRadius, valScaleJoints,
                                                        self.OrientLegJts, self.RotateOrderLeg)
        ## Inspecter si element existe
        InspectionPoleVector = FilterE.InspectE(self.namePoleVector, self.sidePoleVector)
        ## Create Element PoleVector
        self.CreateArmPoleVector = loops_duplication.ElementsType(self.namePoleVector, self.numbPoleVector,
                                                                  self.ElType2, self.valColor, GrpBase[0],
                                                                  self.valScalePoleVector, self.valRotPoleVector,
                                                                  self.valColorEnd, self.valColorMaster,
                                                                  self.valRotMaster,
                                                                  self.valScalePoleVectorArmMast, GrpBase,
                                                                  self.sidePoleVector, self.valStartNumb, nspace)

        TopPoleVectorPos = trx.trans(self.CreateArmPoleVector[4][0], self.numbPoleVector, self.valMovePoleVector,
                                     self.valRotPoleVector, self.valScalePoleVector, self.valOffSetPoleVector,
                                     self.CreateArmPoleVector[5], self.CreateArmPoleVector[2],
                                     self.CreateArmPoleVector[3],
                                     self.valRandomPoleVector, self.CreateArmPoleVector[1][0])

        nbsPath = mc.listConnections(CreateEnvRigLeg[0][0]+'.nurbsPath', s=True, d=False)

        sa = node_on_surface.ConnectSurface(nbsPath, self.CreateArmPoleVector[5][0], 1, 2)
        ## Connect Surface
        mc.parent(sa, self.CreateLeg[1][0])

        mc.setAttr("%s.tx" % (self.CreateArmPoleVector[0][0][0]), lock=1)
        mc.setAttr("%s.tx" % (self.CreateArmPoleVector[1][0]), lock=1)
        mc.setAttr("%s.ty" % (self.CreateArmPoleVector[0][0][0]), lock=1)
        mc.setAttr("%s.ty" % (self.CreateArmPoleVector[1][0]), lock=1)
        ## Contraints scale for duplication elements
        anchor = self.CreateLeg[5][0]
        rollDock = self.CreateLeg[0][0][-1]
        attrLib.guideRollLinkAttr(rollDock, self.nRollAttr)

        scale_size.__initAdjustSize__(self.parent, anchor)
        """if self.optionLookAt == 1:
            ## Contraints scale for duplication elements
            scale_size.__initAdjustSize__(GrpBase[2], nspace + ':' + self.CreateLegLookAt[6])
            ## Parentage
            for i, each in enumerate(self.CreateLeg[0][0]):
                print each
                connection.ParentConst(each, self.CreateLegLookAt[4][0][i], mo=True, weight=True)
            ## Purge PoleVector
            mc.setAttr(mc.listRelatives(self.CreateLegLookAt[1][0], type="shape")[0] + ".visibility", 0)
            mc.setAttr(mc.listRelatives(self.CreateLegLookAt[0][0][0], type="shape")[0] + ".visibility", 0)
            mc.setAttr(mc.listRelatives(self.CreateLegLookAt[0][0][-1], type="shape")[0] + ".visibility", 0)
        else:
            pass
        """
        # PREPARE POLEVECTOR TPL FOR KNEE QUAD
        if self.pVector == 'Multiple':

            root = mc.listRelatives(self.CreateArmPoleVector[5][0], p=True)[0]
            lHi = mc.listHistory(root)
            pOSI = mc.ls(lHi, type='pointOnSurfaceInfo')
            chNode = mc.createNode('choice', n='ch_pvKnee')
            dM = mc.createNode('decomposeMatrix', n='dM_pvKnee')
            cPOS = mc.createNode('closestPointOnSurface', n='nPOS_pvKnee')
            #nbs = mc.listConnections(pOSI+'.inputSurface', no=True)
            mc.connectAttr(chNode + '.output', dM + '.inputMatrix', f=True)
            mc.connectAttr(dM + '.outputTranslate', cPOS + '.inPosition', f=True)
            mc.connectAttr(cPOS+'.result.parameterU', root+'.U')
            mc.connectAttr(cPOS+'.result.parameterV', root + '.V')
            mc.connectAttr(pOSI[0]+'.inputSurface', cPOS+'.inputSurface' )


            lTpl = self.CreateLeg[0][0]
            lEnum = ''

            for i in range(1, len(lTpl) - 1):
                mc.connectAttr(lTpl[i] + '.worldMatrix', chNode + '.input[' + str(i - 1) + ']')
                node = namespace.getNodeName(lTpl[i])
                enum = node.split('_')[1]
                lEnum = lEnum + ':' + enum
            attr = mc.addAttr(self.CreateArmPoleVector[1][0], ln='endIkKnee', at='enum', en=lEnum, k=True)

            mc.connectAttr(self.CreateArmPoleVector[1][0]+'.endIkKnee', chNode + '.selector')
            ############################################################################################################

        moduleName = namespace.getModuleFromeNspace(nspace).lower()
        modulesFonctions.crtModuleDataNode(moduleName, dataNodeAttrs)
        self.core_data[LegGuide.__name__][self.sidePart][InspectionLeg or 0] = {}
        self.core_data[LegGuide.__name__][self.sidePart][InspectionLeg or 0]['CreateLeg'] = self.CreateLeg
        self.core_data[LegGuide.__name__][self.sidePart][InspectionLeg or 0]['valOffSetLeg'] = self.valOffSetLeg

        namespace.setNspace(':')
        return self.core_data
