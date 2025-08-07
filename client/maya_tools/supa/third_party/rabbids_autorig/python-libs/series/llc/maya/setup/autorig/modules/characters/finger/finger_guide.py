# coding: utf-8
# Copyright (c) 2016 Ubisoft Motion Pictures

__author__ = "David"
__refactor_date__ = 20180608
__refactor_author__ = "Juline"

import maya.cmds as mc

from series.llc.maya.setup.autorig.core import naming, namespace, links
from series.llc.maya.setup.autorig.core.elements import FilterE , RenameRig
from series.llc.maya.setup.autorig.core.characters import scale_size, trx, loops_duplication, adj_guide
from series.llc.maya.setup.autorig.modules import modulesFonctions
from series.llc.maya.setup.autorig.modules.characters.base.base_guide import BaseGuide
from series.llc.maya.setup.autorig.modules.characters.config import ConfigAxis
from series.llc.maya.setup.autorig.modules.characters.hand.hand_guide import HandGuide


class FingerGuide(object):
    ## elements communs
    valRotFinger = [0, 0, 0]
    valScaleFinger = [0.15, 0.15, 0.15]
    valRotMaster = [0, 0, 0]
    valRandomFinger = [0, 0, 0]
    valScaleFingerMast = [0.3, 0.3, 0.15]
    valPositionFinger = [0, 0, 0.2]
    valFinger = [0.2, 0.3]
    valStartNumb = 1
    nameFinger = "%s" % naming.fin
    nspaceFinger = "%s" % naming.nsFinger
    # parent = 'WORLD:tpl_FLY'
    parent = naming.nsTpl + ':' + naming.nsBase + ':' + "%s_FLY" % naming.prefixName[0]
    if mc.ls(sl=True):
        parent = mc.ls(sl=True)[0]

    def __initFinger__(self, core_data, sidePart, numbFinger, numbFingerSubDiv, *args):
        self.core_data = core_data
        self.sidePart = sidePart

        self.numbFinger = numbFinger
        self.numbFingerSubDiv = numbFingerSubDiv + 2

        if not FingerGuide.__name__ in self.core_data:
            self.core_data[FingerGuide.__name__] = {}
        if not sidePart in self.core_data[FingerGuide.__name__]:
            self.core_data[FingerGuide.__name__][self.sidePart] = {}

        if sidePart == "Left":
            self.ElType = "El_Circle"
            self.valColor = "RedMedium"
            self.valColorEnd = "RedDark"
            self.valColorMaster = "Red"
            self.sideFinger = "_%s" % (naming.sideName["Left"])
            self.OrientFingerJts = ConfigAxis.aimJointsFingerL
            self.RotateOrderFinger = ConfigAxis.rotateOrderFingerL
            ## Adjust Biped/Quad

            self.valMoveFinger = [0, -0.4, 0]
            self.DirectionFinger = 0
            self.lockRotTransAxis = [0, 1, "z"]


        elif sidePart == "Right":
            self.ElType = "El_Circle"
            self.valColor = "BlueMedium"
            self.valColorEnd = "BlueDark"
            self.valColorMaster = "Blue"
            self.sideFinger = "_%s" % (naming.sideName["Right"])
            self.OrientFingerJts = ConfigAxis.aimJointsFingerR
            self.RotateOrderFinger = ConfigAxis.rotateOrderFingerR
            ## Adjust Biped/Quad

            self.valMoveFinger = [0, -0.4, 0]
            self.DirectionFinger = 0
            self.lockRotTransAxis = [0, 1, "z"]


    def generate(self, core_data, dataNodeAttrs, sidePart, numbFinger, numbFingerSubDiv, *args):
        GrpBase = BaseGuide().generate(core_data)[BaseGuide.__name__]
        self.__initFinger__(core_data, sidePart, numbFinger, numbFingerSubDiv)

        countElement = 0
        valcount = 0
        stockBufMr = []
        self.recupConsFinger = []

        inc = 0
        self.InspectionFinger = FilterE.InspectE(self.nameFinger, self.sideFinger)
        for numbFElement in range(self.numbFinger):
            mc.select(self.parent)
            nspace = namespace.crtNspace(self.nspaceFinger + self.sideFinger, 1)
            if numbFElement == 0:
                self.nameFinger = "%s" % naming.poi
            elif numbFElement == 1:
                self.nameFinger = "%s" % naming.mid
            elif numbFElement == 2:
                self.nameFinger = "%s" % naming.rin
            elif numbFElement == 3:
                self.nameFinger = "%s" % naming.pinky
            else:
                self.nameFinger = "%s%s" % (naming.fin, countElement)
                countElement += 1
            ## Inspecter si element existe




            # get corresponding hand
            corresponding_hand_data = self.core_data[HandGuide.__name__][self.sidePart][self.InspectionFinger or 0] if HandGuide.__name__ in self.core_data else None
            if corresponding_hand_data:
                valOffSetHand = corresponding_hand_data['valOffSetHand']
                numbHandSubDiv = corresponding_hand_data['numbHandSubDiv']
                valMoveHand = corresponding_hand_data['valMoveHand']
            else:
                valOffSetHand = ( 0, 0, 0)
                numbHandSubDiv = 3
                valMoveHand = [0, -0.5, 0]



            self.valOffSetFinger = [0, 0, 0]


            ## create Elements L
            self.CreateFinger = loops_duplication.ElementsType(self.nameFinger, self.numbFingerSubDiv, self.ElType,
                                                              self.valColor, GrpBase[0], self.valScaleFinger,
                                                              self.valRotFinger, self.valColorEnd, self.valColorMaster,
                                                              self.valRotMaster, self.valScaleFingerMast, GrpBase,
                                                              self.sideFinger, self.valStartNumb, nspace)
            self.TopFingerLPos = trx.trans(self.CreateFinger[4][0], self.numbFingerSubDiv, self.valMoveFinger,
                                           self.valRotFinger, self.valScaleFinger, self.valOffSetFinger,
                                           self.CreateFinger[5], self.CreateFinger[2], self.CreateFinger[3],
                                           self.valRandomFinger, self.CreateFinger[1])
            ## Create EnvRig and curve            f
            uvPosition = [0.5, 0.5]
            numbValPosition = self.numbFingerSubDiv
            valRadius = 0.1
            valScaleJoints = ["Z", 0]
            valDirectionLoft = [0.15, 0, 0]
            CreateEnvRigFinger = adj_guide.createSystemGuideIk(self.CreateFinger[0][0], self.CreateFinger[1][0], GrpBase[2],
                                                          GrpBase[4], self.CreateFinger[4][0], numbValPosition,
                                                          uvPosition, self.lockRotTransAxis, valDirectionLoft, "",
                                                          valRadius, valScaleJoints, self.OrientFingerJts,
                                                          self.RotateOrderFinger)
            ## Adjust Duplicate fingers L

            self.CreateDFinger = adj_guide.DuplicateExtremite(self.CreateFinger[4][0], self.numbFinger,
                                                          self.DirectionFinger, countElement, valcount, numbFElement,
                                                          self.CreateFinger[1], self.CreateFinger[2], stockBufMr,
                                                          self.nameFinger, self.CreateFinger[5])
            valcount += 1
            stockBufMr.extend(self.CreateFinger[5])

            ## create buffer to concat all fingers
            nameCons = RenameRig.NewNameRig(naming.prefixName[0] + '_' + self.nameFinger + self.sideFinger,
                                            naming.prefixName[0],
                                            naming.prefixName['cns'])
            self.createConsFinger = mc.createNode('transform', n=nameCons)
            self.recupConsFinger.append(self.createConsFinger)
            mc.parent(self.recupConsFinger[inc], self.CreateFinger[6])
            mc.parent(self.CreateDFinger[inc], self.recupConsFinger[inc])
            inc += 1

            ## Contraints scale for duplication elements
            anchor = self.createConsFinger
            scale_size.__initAdjustSize__(self.parent, anchor)

            moduleName = namespace.getModuleFromeNspace(nspace).lower()
            modulesFonctions.crtModuleDataNode(moduleName, dataNodeAttrs)
        namespace.setNspace(':')
        self.core_data[FingerGuide.__name__][self.sidePart][self.InspectionFinger or 0] = {}

        return self.core_data

    def FingerGuideConnection(self, sidePart, *args):
        for elements in enumerate(self.CreateDFinger):
            links.ParentConst(self.CreateHand[0][0][-1], elements[1], n=(
            "%s_%s_" % (naming.prefixName[5], naming.oParent) + str(self.CreateHand[0][0][-1])), mo=True,
                              weight=True)
