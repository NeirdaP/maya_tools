# coding: utf-8
# Copyright (c) 2016 Ubisoft Motion Pictures

__author__ = "David"
__refactor_date__ = 20180608
__refactor_author__ = "Juline"

import maya.cmds as mc
from series.llc.maya.setup.autorig.modules import modulesFonctions
from series.llc.maya.setup.autorig.core import naming, namespace, axis
from series.llc.maya.setup.autorig.core.elements import FilterE
from series.llc.maya.setup.autorig.core.characters import loops_duplication, trx, scale_size, adj_guide
from series.llc.maya.setup.autorig.modules.characters.base.base_guide import BaseGuide
from series.llc.maya.setup.autorig.modules.characters.config import ConfigAxis
from series.llc.maya.setup.autorig.modules.characters.spine.spine_guide import SpineGuide


class TailGuide(object):

    nameTailM = "%s" % naming.tai
    sideTailM = ""
    ElType = "El_Circle2"
    valColor = "Orange"
    valColorEnd = "Yellow"
    valColorMaster = "RedDark"
    valMoveTail = [0, 0, -2]
    valRotTail = [0, 0, 0]
    valRotTail2 = [0, 0, 0]
    valScaleTail = [0.5, 0.5, 0.5]
    valRotMaster = [0, 0, 0]
    valRandomTail = [0, 0, 0]
    valOffSetTail = [0, 7, -2]
    valScaleTailMast = [1.3, 1.3, 1.3]
    valStartNumb = 0
    type = None
    nspaceTail = "%s" % naming.nsTail
    parent = naming.nsTpl + ':' + naming.nsBase + ':' + "%s_FLY" % naming.prefixName[0]
    if mc.ls(sl=True):
        parent = mc.ls(sl=True)[0]

    def __initTail__(self, core_data, sidePart, numbTail, numbSk, *args):
        self.core_data = core_data
        self.sidePart = sidePart
        self.numbTail = numbTail + 1  # Nb Elements of Parts
        self.numbSk = numbSk*numbTail
        if not TailGuide.__name__ in self.core_data:
            self.core_data[TailGuide.__name__] = {}

        if not sidePart in self.core_data[TailGuide.__name__]:
            self.core_data[TailGuide.__name__][self.sidePart] = {}

        if self.sidePart == "Left":
            self.sideTail = "_%s" % (naming.sideName["Left"])

        elif self.sidePart == "Right":
            self.sideTail = "_%s" % (naming.sideName["Right"])

        elif self.sidePart == "None":
            self.sideTail = ""


    def generate(self, core_data, dataNodeAttrs, sidePart, numbTail, numbSk, *args):
        self.type = type

        GrpBase = BaseGuide().generate(core_data)[BaseGuide.__name__]
        self.__initTail__(core_data, sidePart, numbTail, numbSk)

        if self.numbTail == 1:
            pass
        else:
            ## Inspecter si element existe
            InspectionTailM = FilterE.InspectE(self.nameTailM, self.sideTail)
            self.core_data[TailGuide.__name__][InspectionTailM or 0] = {}
            self.core_data[TailGuide.__name__][InspectionTailM or 0]['numbTail'] = numbTail

            nspace = namespace.crtNspace(self.nspaceTail + self.sideTail, 1)

            ## Create Element
            self.CreateTail = loops_duplication.ElementsType(self.nameTailM, self.numbTail, self.ElType, self.valColor,
                                                       GrpBase[0], self.valScaleTail, self.valRotTail, self.valColorEnd,
                                                       self.valColorMaster, self.valRotMaster, self.valScaleTailMast,
                                                       GrpBase, self.sideTail, self.valStartNumb, nspace)
            TopTailPos = trx.trans(self.CreateTail[4][0], self.numbTail, self.valMoveTail, self.valRotTail,
                                   self.valScaleTail, self.valOffSetTail, self.CreateTail[5], self.CreateTail[2], self.CreateTail[3],
                                   self.valRandomTail, self.CreateTail[1])
            ## Create EnvRig and curve
            uvPosition = [0.5, 0.5]
            lockRotTransAxis = [0, 0, "x"]
            numbValPosition = self.numbTail
            valRadius = 0.6
            valScaleJoints = ["Z", 0]
            valDirectionLoft = [0.3, 0, 0]
            CreateEnvRigTail = adj_guide.createSystemGuideIk(self.CreateTail[0][0], self.CreateTail[1][0], GrpBase[2], GrpBase[4],
                                                        self.CreateTail[4][0], numbValPosition, uvPosition, lockRotTransAxis,
                                                        valDirectionLoft, "", valRadius, valScaleJoints,
                                                        ConfigAxis.aimJointsTail, ConfigAxis.rotateOrderTail)
            ## Config_Quad
            if self.type == 'Biped':
                pass
            elif self.type == 'Quadruped':
                try:
                    self.TransValLomb = mc.xform(self.core_data['SpineGuide'][InspectionTailM or 0]['CreateLomb'][4][0][-1], query=True, t=True)
                    axis.Posr(0, 0, -(self.TransValLomb[1] / 2) - 1, self.CreateTail[5])
                except:
                    pass
            ## Contraints scale for duplication elements
            anchor = self.CreateTail[5][0]
            moduleName = namespace.getModuleFromeNspace(nspace).lower()
            modulesFonctions.crtModuleDataNode(moduleName, dataNodeAttrs)
            scale_size.__initAdjustSize__(self.parent, anchor)
            namespace.setNspace(':')

        return self.core_data
