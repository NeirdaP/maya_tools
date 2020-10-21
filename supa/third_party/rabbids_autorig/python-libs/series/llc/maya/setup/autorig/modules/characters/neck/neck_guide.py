# coding: utf-8
# Copyright (c) 2016 Ubisoft Motion Pictures

__author__ = "David"
__refactor_date__ = 20180608
__refactor_author__ = "Juline"

import maya.cmds as mc

from series.llc.maya.setup.autorig.core import naming, namespace, axis
from series.llc.maya.setup.autorig.core.elements import FilterE
from series.llc.maya.setup.autorig.modules import modulesFonctions
from series.llc.maya.setup.autorig.core.characters import loops_duplication, trx, scale_size, adj_guide
from series.llc.maya.setup.autorig.modules.characters.base.base_guide import BaseGuide
from series.llc.maya.setup.autorig.modules.characters.config import ConfigAxis
from series.llc.maya.setup.autorig.modules.characters.spine.spine_guide import SpineGuide

class NeckGuide(object):
    nameNeckM = "%s" % naming.nec
    valOffSetNeck = [0, SpineGuide.valOffSetLom[1] + 5, 0]
    ElType = "El_Circle"
    valColor = "Orange"
    valColorEnd = "Yellow"
    valColorMaster = "RedDark"
    #valMoveNeck = [0, 0.5, 0]
    numbNeck = 1 + 2
    valMoveNeck = [0, round((float(2 - 1) / float(numbNeck - 1)), 3), 0]
    valRotNeck = [0, 0, 0]
    valRotNeckL = [0, 0, 0]
    valRotNeckR = [0, 0, 0]
    valScaleNeck = [0.5, 0.5, 0.5]
    valRotMaster = [0, 0, 0]
    valRandomNeck = [0, 0, 0]
    valScaleNeckMast = [0.8, 0.8, 0.8]
    valStartNumb = 0
    nspaceNeck = "%s" % naming.nsNeck
    parent = naming.nsTpl + ':' + naming.nsBase + ':' + "%s_FLY" % naming.prefixName[0]
    if mc.ls(sl=True):
        parent = mc.ls(sl=True)[0]

    def __initNeck__(self, core_data, sidePart, numbNeck, numbSk, *args):
        self.core_data = core_data
        self.sidePart = sidePart
        self.numbSk = numbSk
        if not NeckGuide.__name__ in self.core_data:
            self.core_data[NeckGuide.__name__] = {}
        if not sidePart in self.core_data[NeckGuide.__name__]:
            self.core_data[NeckGuide.__name__][self.sidePart] = {}


        self.numbNeck = numbNeck + 2

        if self.sidePart == "Left":
            self.sideNeck = "_%s" % (naming.sideName["Left"])

        elif self.sidePart == "Right":
            self.sideNeck = "_%s" % (naming.sideName["Right"])

        elif self.sidePart == "None":
            self.sideNeck = ""


    def generate(self, core_data, dataNodeAttrs, sidePart, numbNeck, numbSk, *args):
        self.__initNeck__(core_data, sidePart, numbNeck, numbSk)
        GrpBase = BaseGuide().generate(core_data)[BaseGuide.__name__]
        if self.numbNeck == 0:
            pass
        else:
            ## Inspecter si element existe
            InspectionNeckM = FilterE.InspectE(self.nameNeckM, self.sideNeck)

            self.core_data[NeckGuide.__name__][InspectionNeckM or 0] = {}

            nspace = namespace.crtNspace(self.nspaceNeck + self.sideNeck, 1)

            ## Create Element
            self.CreateNeck = loops_duplication.ElementsType(self.nameNeckM, self.numbNeck, self.ElType,
                                                            self.valColor, GrpBase[0], self.valScaleNeck,
                                                            self.valRotNeck, self.valColorEnd, self.valColorMaster,
                                                            self.valRotMaster, self.valScaleNeckMast, GrpBase,
                                                            self.sideNeck, self.valStartNumb, nspace)
            TopNeckPos = trx.trans(self.CreateNeck[4][0], self.numbNeck, self.valMoveNeck, self.valRotNeck,
                                   self.valScaleNeck, self.valOffSetNeck, self.CreateNeck[5], self.CreateNeck[2],
                                   self.CreateNeck[3], self.valRandomNeck, self.CreateNeck[1])
            ## Create EnvRig and curve
            uvPosition = [0.5, 0.5]
            lockRotTransAxis = [0, 0, "x"]
            numbValPosition = self.numbNeck
            valRadius = 0.2
            valScaleJoints = ["Z", 0]
            valDirectionLoft = [0, 0, 1]
            CreateEnvRigNeck = adj_guide.createSystemGuideIk(self.CreateNeck[0][0], self.CreateNeck[1][0], GrpBase[2],
                                                        GrpBase[4], self.CreateNeck[4][0], numbValPosition, uvPosition,
                                                        lockRotTransAxis, valDirectionLoft, "", valRadius,
                                                        valScaleJoints, ConfigAxis.aimJointsNeck,
                                                        ConfigAxis.rotateOrderNeck)
            ### Quad

            ## Contraints scale for duplication elements
            anchor = self.CreateNeck[5][0]
            scale_size.__initAdjustSize__(self.parent, anchor)

            self.core_data[NeckGuide.__name__][InspectionNeckM or 0]['numbNeck'] = self.numbNeck
            self.core_data[NeckGuide.__name__][InspectionNeckM or 0]['CreateNeck'] = self.CreateNeck
            moduleName = namespace.getModuleFromeNspace(nspace).lower()
            modulesFonctions.crtModuleDataNode(moduleName, dataNodeAttrs)
            #modulesFonctions.crtModuleDataNode(naming.nsNeck, sidePart=self.sidePart, ctrlFK=self.numbNeck,type=self.type, numbSk=self.numbSk)
            namespace.setNspace(':')
            return self.core_data
