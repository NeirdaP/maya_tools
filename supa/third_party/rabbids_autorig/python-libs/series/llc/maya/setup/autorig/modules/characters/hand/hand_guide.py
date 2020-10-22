# coding: utf-8
# Copyright (c) 2016 Ubisoft Motion Pictures

__author__ = "David"
__refactor_date__ = 20180608
__refactor_author__ = "Juline"

import maya.cmds as mc

from series.llc.maya.setup.autorig.library import attributesLib as attrLib
from series.llc.maya.setup.autorig.modules import modulesFonctions
from series.llc.maya.setup.autorig.core import naming, namespace, links
from series.llc.maya.setup.autorig.core.elements import FilterE, Elements, RenameRig
from series.llc.maya.setup.autorig.core.characters import scale_size, trx, loops_duplication, adj_guide
from series.llc.maya.setup.autorig.modules.characters.base.base_guide import BaseGuide
from series.llc.maya.setup.autorig.modules.characters.config import ConfigAxis



class HandGuide(object):
    ## elements communs
    valRotHand = [0, 0, 0]
    valScaleHand = [0.35, 0.1, 0.35]
    valRotMaster = [0, 0, 0]
    valRandomHand = [0, 0, 0]
    valScaleHandMast = [0.5, 0.5, 0.5]
    DirectionHand = 0
    valStartNumb = 1
    nameHand = "%s" % naming.han
    nspaceHand = "%s" % naming.nsHand
    nRollAttr = '{0}'.format(naming.tplRollHook)

    parent = naming.nsTpl + ':' + naming.nsBase + ':' + "%s_FLY" % naming.prefixName[0]
    if mc.ls(sl=True):
        parent = mc.ls(sl=True)[0]
    
    def __initHand__(self, core_data, sidePart, numbHandSubDiv, *args):
        self.core_data = core_data
        self.sidePart = sidePart
        self.numbHandSubDiv = numbHandSubDiv + 2

        if not HandGuide.__name__ in self.core_data:
            self.core_data[HandGuide.__name__] = {}
        if not sidePart in self.core_data[HandGuide.__name__]:
            self.core_data[HandGuide.__name__][self.sidePart] = {}

        if self.sidePart == "Left":
            self.ElType = "El_Square"
            self.ElType2 = "El_Group2"
            self.valColor = "RedMedium"
            self.valColorEnd = "RedDark"
            self.valColorMaster = "Red"
            self.sideHand = "_%s" % (naming.sideName["Left"])
            self.OrientHandJts = ConfigAxis.aimJointsHandL
            self.RotateOrderHand = ConfigAxis.rotateOrderHandL
            ## Config_Quad

            self.valMoveHand = [0, round(-(float(2 - 1) / float(self.numbHandSubDiv - 1)), 3), 0]
            self.valOffSetHand = (2.5, 6, 0)
            self.valPositionHand = [0, 0, 0.1]
            self.valHand = [1.5, 0.3]


        elif self.sidePart == "Right":
            self.ElType = "El_Square"
            self.ElType2 = "El_Group2"
            self.valColor = "BlueMedium"
            self.valColorEnd = "BlueDark"
            self.valColorMaster = "Blue"
            self.sideHand = "_%s" % (naming.sideName["Right"])
            self.OrientHandJts = ConfigAxis.aimJointsHandR
            self.RotateOrderHand = ConfigAxis.rotateOrderHandR
            ## Config_Quad

            self.valMoveHand = [0, round(-(float(2 - 1) / float(self.numbHandSubDiv - 1)), 3), 0]
            self.valOffSetHand = (2.5, 6, 0)
            self.valPositionHand = [0, 0, 0.1]
            self.valHand = [1.5, 0.3]


    def generate(self, core_data, dataNodeAttrs, sidePart, numbHandSubDiv, *args):
        GrpBase = BaseGuide().generate(core_data)[BaseGuide.__name__]
        self.__initHand__(core_data, sidePart, numbHandSubDiv)
        ## Inspecter si element existe
        self.InspectionHand = FilterE.InspectE(self.nameHand, self.sideHand)

        nspace = namespace.crtNspace(self.nspaceHand + self.sideHand, 1)

        ## create Elements L
        self.CreateHand = loops_duplication.ElementsType(self.nameHand, self.numbHandSubDiv, self.ElType,
                                                        self.valColor, GrpBase[0], self.valScaleHand, self.valRotHand,
                                                        self.valColorEnd, self.valColorMaster, self.valRotMaster,
                                                        self.valScaleHandMast, GrpBase, self.sideHand,
                                                        self.valStartNumb, nspace)
        self.TopHandLPos = trx.trans(self.CreateHand[4][0], self.numbHandSubDiv, self.valMoveHand,
                                     self.valRotHand, self.valScaleHand, self.valOffSetHand, self.CreateHand[5],
                                     self.CreateHand[2], self.CreateHand[3], self.valRandomHand, self.CreateHand[1])
        ## Create EnvRig and curve
        uvPosition = [0.5, 0.5]
        lockRotTransAxis = [1, 1, "z"]
        numbValPosition = self.numbHandSubDiv
        valRadius = 0.3
        valScaleJoints = ["Z", 0]
        valDirectionLoft = [0.3, 0, 0]
        self.CreateEnvRigHand = adj_guide.createSystemGuideIk(self.CreateHand[0][0], self.CreateHand[1][0], GrpBase[2],
                                                         GrpBase[4], self.CreateHand[4][0], numbValPosition, uvPosition,
                                                         lockRotTransAxis, valDirectionLoft, "", valRadius,
                                                         valScaleJoints, self.OrientHandJts, self.RotateOrderHand)
        ## Add Adj System bank foot
        adj_guide.AdjRoll(self.CreateHand[0][0][1], self.CreateHand[1][0], self.nameHand, "El_Sphere",
                         self.valColor, self.CreateHand[0][0][-1], self.CreateHand[0][0][0], self.CreateHand, "main",
                         "x", "X", "Z", "X", [0, 0, -0.6], [0, 0, 0.6])

        ## Contraints scale for duplication elements
        anchor = self.CreateHand[5][0]
        rollHook = self.CreateHand[1][0]
        attrLib.guideRollLinkAttr(rollHook, self.nRollAttr)

        scale_size.__initAdjustSize__(self.parent, anchor)

        # create Joint Connect
        JtsHand = mc.duplicate(self.CreateEnvRigHand[1][0],
                                    n=RenameRig.NewNameStringOnly(self.CreateEnvRigHand[1][0], self.nameHand,
                                                                  "Cns" + self.nameHand, 0), po=True)
        mc.parent(JtsHand, self.CreateEnvRigHand[1][1])
        links.PointConst(self.parent, JtsHand, mo=False)
        mc.select(cl=True)

        moduleName = namespace.getModuleFromeNspace(nspace).lower()
        modulesFonctions.crtModuleDataNode(moduleName, dataNodeAttrs)

        self.core_data[HandGuide.__name__][self.sidePart][self.InspectionHand or 0] = {}
        self.core_data[HandGuide.__name__][self.sidePart][self.InspectionHand or 0]['valOffSetHand'] = self.valOffSetHand
        self.core_data[HandGuide.__name__][self.sidePart][self.InspectionHand or 0]['numbHandSubDiv'] = self.numbHandSubDiv
        self.core_data[HandGuide.__name__][self.sidePart][self.InspectionHand or 0]['valMoveHand'] = self.valMoveHand
        namespace.setNspace(':')
        return self.core_data

    def HandGuideConnection(self, sidePart, *args):
        ## Config_Quad            
        if self.type == 'Biped':
            ## ParentConstraint
            links.ParentConst(self.CreateArm[0][0][-1], self.CreateHand[5],
                              n=("%s_%s_" % (naming.prefixName[5], naming.oParent) + str(self.CreateArm[0][0][-1])),
                              mo=False, weight=True)
        elif self.type == 'Quadruped':
            ## constraint Position Hand
            links.SelectObj(self.CreateHand[5][0])
            Elements.ShapeType(self.ElType2, "%s_" % (naming.prefixName[9]) + self.CreateHand[5][0])
            links.PointConst(self.CreateArm[0][0][-1], "%s_" % (naming.prefixName[9]) + self.CreateHand[5][0], mo=True, skip="y", weight=True)
            # create Joint Connect
            #JtsHand = mc.duplicate(self.CreateEnvRigHand[1][0], n=RenameRig.NewNameStringOnly(self.CreateEnvRigHand[1][0], self.nameHand, "Cns" + self.nameHand, 0), po=True)
            #mc.parent(JtsHand, self.CreateEnvRigHand[1][1])
            mc.select(cl=True)
            links.PointConst(self.CreateArm[0][0][-1], JtsHand, n=("%s_%s_" % (naming.prefixName[5], naming.oParent) + str(self.CreateArm[0][0][-1])), mo=False, weight=True)
