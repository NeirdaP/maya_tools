# coding: utf-8
# Copyright (c) 2016 Ubisoft Motion Pictures

__author__ = "David"
__refactor_date__ = 20180608
__refactor_author__ = "Juline"

import maya.cmds as mc

from series.llc.maya.setup.autorig.core import naming, namespace
from series.llc.maya.setup.autorig.core import axis
from series.llc.maya.setup.autorig.modules import modulesFonctions
from series.llc.maya.setup.autorig.core.elements import FilterE
from series.llc.maya.setup.autorig.core.characters import loops_duplication, trx, scale_size, adj_guide
from series.llc.maya.setup.autorig.modules.characters.base.base_guide import BaseGuide
from series.llc.maya.setup.autorig.modules.characters.config import ConfigAxis


class SpineGuide(object):

    nameLombarM = "%s" % naming.spine
    sideSpine = ""
    ElType = "El_Square"
    valColor = "Orange"
    valColorEnd = "Smab"
    valColorMaster = "RedDark"
    valRotLom = [0, 0, 0]
    valScaleLom = [1, 1, 1]
    valRotMaster = [0, 0, 0]
    valScaleLomMast = [2, 2, 2]
    valOffSetLom = [0, 7, 0]
    valRandomLom = [0, 0, 0]
    valStartNumb = 0
    nspaceSpine = "%s" % naming.nsSpine
    parent = naming.nsTpl + ':' + naming.nsBase + ':' + "%s_FLY" % naming.prefixName[0]
    if mc.ls(sl=True):
        try:
            parent = mc.ls(sl=True)[0]
        except:
            parent = None


    def __initLom__(self, core_data, sidePart, ctrlFK, numbSk, *args):
        self.core_data = core_data
        self.sidePart = sidePart
        self.ctrlFK = ctrlFK + 2

        self.numbSk = (numbSk+1)*ctrlFK
        self.valMoveLom = [0, round(((5 - 1) / float(self.ctrlFK - 1)), 3), 0]


        if not SpineGuide.__name__ in self.core_data:
            self.core_data[SpineGuide.__name__] = {}

        if not sidePart in self.core_data[SpineGuide.__name__]:
            self.core_data[SpineGuide.__name__][self.sidePart] = {}

        if self.sidePart == "Left":
            self.sideSpine = "_%s" % (naming.sideName["Left"])

        elif self.sidePart == "Right":
            self.sideSpine = "_%s" % (naming.sideName["Right"])

        elif self.sidePart == "None":
            self.sideSpine = ""

    def generate(self, core_data, dataNodeAttrs, sidePart, ctrlFK=None, numbSk=None, *args):


        GrpBase = BaseGuide().generate(core_data)[BaseGuide.__name__]

        self.__initLom__(core_data, sidePart, ctrlFK, numbSk)

        if self.ctrlFK <= 1:
            return
        else:
            ## Inspecter si element existe
            InspectionLomb = FilterE.InspectE(self.nameLombarM, self.sideSpine)


            nspace = namespace.crtNspace(self.nspaceSpine + self.sideSpine, 1)

            ## Create Element and duplication
            self.CreateLomb = loops_duplication.ElementsType(self.nameLombarM, self.ctrlFK, self.ElType,
                                                            self.valColor, GrpBase[0], self.valScaleLom, self.valRotLom,
                                                            self.valColorEnd, self.valColorMaster, self.valRotMaster,
                                                            self.valScaleLomMast, GrpBase, self.sideSpine,
                                                            self.valStartNumb, nspace)


            mc.addAttr(self.CreateLomb[0][0][-1], ln=naming.tplEndSpine, at='bool', dv=1)
            TopLombPos = trx.trans(self.CreateLomb[4][0], self.ctrlFK, self.valMoveLom, self.valRotLom,
                                   self.valScaleLom, self.valOffSetLom, self.CreateLomb[5][0], self.CreateLomb[2][0],
                                   self.CreateLomb[3], self.valRandomLom, self.CreateLomb[1][0])
            ## Create EnvRig and curve
            uvPosition = [0.5, 0.5]
            lockRotTransAxis = [0, 0, "x"]
            numbValPosition = self.ctrlFK
            valRadius = 1
            valScaleJoints = ["Z", 0]
            valDirectionLoft = [0, 0, 1]


            CreateEnvRigLomb = adj_guide.createSystemGuideIk(self.CreateLomb[0][0], self.CreateLomb[1][0], GrpBase[2],
                                                             GrpBase[4], self.CreateLomb[4][0], numbValPosition, uvPosition,
                                                        lockRotTransAxis, valDirectionLoft, "", valRadius,
                                                        valScaleJoints, ConfigAxis.aimJointsSpine,
                                                        ConfigAxis.rotateOrderSpine)
            ## Config_Quad

            self.TransValLomb = None



            ## Contraints scale for duplication elements

            anchor = self.CreateLomb[5][0]
            scale_size.__initAdjustSize__(self.parent, anchor)
        moduleName = namespace.getModuleFromeNspace(nspace).lower()
        modulesFonctions.crtModuleDataNode(moduleName, dataNodeAttrs)
        self.core_data[SpineGuide.__name__][InspectionLomb or 0] = {}
        self.core_data[SpineGuide.__name__][InspectionLomb or 0]['ctrlFK'] = self.ctrlFK
        self.core_data[SpineGuide.__name__][InspectionLomb or 0]['CreateLomb'] = self.CreateLomb
        self.core_data[SpineGuide.__name__][InspectionLomb or 0]['TransValLomb'] = self.TransValLomb

        namespace.setNspace(':')
        return self.core_data
