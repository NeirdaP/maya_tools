# coding: utf-8
# Copyright (c) 2016 Ubisoft Motion Pictures

__author__ = "David"
__refactor_date__ = 20180608
__refactor_author__ = "Juline"

import maya.cmds as mc

from series.llc.maya.setup.autorig.core import naming, namespace, links
from series.llc.maya.setup.autorig.core.elements import FilterE, RenameRig
from series.llc.maya.setup.autorig.core.characters import scale_size, trx, loops_duplication, adj_guide
from series.llc.maya.setup.autorig.modules import modulesFonctions
from series.llc.maya.setup.autorig.modules.characters.base.base_guide import BaseGuide
from series.llc.maya.setup.autorig.modules.characters.config import ConfigAxis
from series.llc.maya.setup.autorig.modules.characters.hand.hand_guide import HandGuide


class ThumbGuide(object):
    ## elements communs
    valRotThumb = [0, 0, 0]
    valScaleFinger = [0.15, 0.15, 0.15]
    valRotMaster = [0, 0, 0]
    valRandomFinger = [0, 0, 0]
    valScaleFingerMast = [0.5, 0.5, 0.5]
    valScaleThumbMast = [0.3, 0.3, 0.3]
    valPositionFinger = [0, 0, 0.2]
    valFinger = [0.2, 0.3]
    valStartNumb = 1
    nameThumb = "%s" % naming.thu
    nspaceThumb = "%s" % naming.nsThumb
    parent = naming.nsTpl + ':' + naming.nsBase + ':' + "%s_FLY" % naming.prefixName[0]
    if mc.ls(sl=True):
        parent = mc.ls(sl=True)[0]

    def __initThumb__(self, core_data, sidePart, numbFinger, numbFingerSubDiv, *args):
        self.core_data = core_data
        self.sidePart = sidePart
        self.numbFinger = numbFinger - 1
        self.numbFingerSubDiv = numbFingerSubDiv + 2

        if not ThumbGuide.__name__ in self.core_data:
            self.core_data[ThumbGuide.__name__] = {}
        if not sidePart in self.core_data[ThumbGuide.__name__]:
            self.core_data[ThumbGuide.__name__][self.sidePart] = {}

        if sidePart in naming.chkSideLeft:
            self.ElType = "El_Circle2"
            self.valColor = "RedMedium"
            self.valColorEnd = "RedDark"
            self.valColorMaster = "Red"
            self.sideThumb = "_%s" % (naming.sideName["Left"])
            self.OrientThumbJts = ConfigAxis.aimJointsThumbL
            self.RotateOrderThumb = ConfigAxis.rotateOrderThumbL
            self.valOffSetThumb = [-.3, 0, .3]
            ## Adjust Biped/Quad

            self.valMoveFinger = [0, -0.4, 0]
            self.DirectionFinger = 0


        elif sidePart in naming.chkSideRight:
            self.ElType = "El_Circle2"
            self.valColor = "BlueMedium"
            self.valColorEnd = "BlueDark"
            self.valColorMaster = "Blue"
            self.sideThumb = "_%s" % (naming.sideName["Right"])
            self.OrientThumbJts = ConfigAxis.aimJointsThumbR
            self.RotateOrderThumb = ConfigAxis.rotateOrderThumbR
            self.valOffSetThumb = [.3, 0, .3]
            ## Adjust Biped/Quad

            self.valMoveFinger = [0, -0.4, 0]
            self.DirectionFinger = 0

        print self.valOffSetThumb

    def generate(self, core_data, dataNodeAttrs, sidePart, numbFinger, numbFingerSubDiv, *args):
        GrpBase = BaseGuide().generate(core_data)[BaseGuide.__name__]
        self.__initThumb__(core_data, sidePart, numbFinger, numbFingerSubDiv)
        ## Inspecter si element existe
        self.InspectionThumbL = FilterE.InspectE(self.nameThumb, self.sideThumb)

        self.recupConsThumb = []

        """
        # get corresponding hand
        corresponding_hand_data = self.core_data[HandGuide.__name__][self.sidePart][self.InspectionThumbL or 0] if HandGuide.__name__ in self.core_data else None
        if corresponding_hand_data:
            valOffSetHand = corresponding_hand_data['valOffSetHand']
            numbHandSubDiv = corresponding_hand_data['numbHandSubDiv']
            valMoveHand = corresponding_hand_data['valMoveHand']

            #valOffSetHand = [0, 0, 0]
            #numbHandSubDiv = [0, 0, 0]
            #valMoveHand = [0, 0, 0]
        else:
            valOffSetHand = [0, 0, 0]
            numbHandSubDiv = [0, 0, 0]
            valMoveHand = [0, 0, 0]

            #valOffSetHand = (2.5, 6, 0)
            #numbHandSubDiv = 3
            #valMoveHand = [0, -0.5, 0]

        if self.type == 'Biped':
            #self.valOffSetThumb = [valOffSetHand[0] - 0.3, ((numbHandSubDiv * valMoveHand[2]) - valMoveHand[2]) + 4.9, 0.8]
            self.valOffSetThumb = [2.2, 0, 0]
        elif self.type == 'Quadruped':
            #self.valOffSetThumb = [valOffSetHand[0] - 1, 0, ((numbHandSubDiv * valMoveHand[2]) - valMoveHand[2]) + 2]
            self.valOffSetThumb = [0, 0, 0]
        """

        nspace = namespace.crtNspace(self.nspaceThumb + self.sideThumb, 1)

        ## create Thumb 
        self.CreateThumb = loops_duplication.ElementsType(self.nameThumb, self.numbFingerSubDiv, self.ElType,
                                                         self.valColor, GrpBase[0], self.valScaleFinger,
                                                         self.valRotThumb, self.valColorEnd, self.valColorMaster,
                                                         self.valRotMaster, self.valScaleThumbMast, GrpBase,
                                                         self.sideThumb, self.valStartNumb, nspace)
        self.TopThumbLPos = trx.trans(self.CreateThumb[4][0], self.numbFingerSubDiv, self.valMoveFinger,
                                      self.valRotThumb, self.valScaleFinger, self.valOffSetThumb, self.CreateThumb[5],
                                      self.CreateThumb[2], self.CreateThumb[3], self.valRandomFinger,
                                      self.CreateThumb[1])
        ## Create EnvRig and curve            
        uvPosition = [0.5, 0.5]
        lockRotTransAxis = [0, 0, "z"]
        numbValPosition = self.numbFingerSubDiv
        valRadius = 0.1
        valScaleJoints = ["Z", 0]
        valDirectionLoft = [0.15, 0, 0]
        self.CreateDThumb = adj_guide.createSystemGuideIk(self.CreateThumb[0][0], self.CreateThumb[1][0], GrpBase[2],
                                                     GrpBase[4], self.CreateThumb[4][0], numbValPosition, uvPosition,
                                                     lockRotTransAxis, valDirectionLoft, "", valRadius, valScaleJoints,
                                                     self.OrientThumbJts, self.RotateOrderThumb)


        ## create buffer to concat all fingers
        nameCons = RenameRig.NewNameRig(naming.prefixName[0] + '_' + self.nameThumb + self.sideThumb,
                                        naming.prefixName[0],
                                        naming.prefixName['inf'])
        self.createConsThumb = mc.createNode('transform', n=nameCons)
        mc.parent(self.createConsThumb, self.CreateThumb[6])
        mc.parent(self.CreateDThumb[0], self.createConsThumb)
        mc.parent(self.CreateThumb[5], self.createConsThumb)




        ## Contraints scale for duplication elements
        #anchor = self.CreateThumb[5][0]
        anchor = self.createConsThumb

        scale_size.__initAdjustSize__(self.parent, anchor)
        moduleName = namespace.getModuleFromeNspace(nspace).lower()
        modulesFonctions.crtModuleDataNode(moduleName, dataNodeAttrs)
        self.core_data[ThumbGuide.__name__][self.sidePart][self.InspectionThumbL or 0] = {}
        namespace.setNspace(':')
        return self.core_data

    def ThumbGuideConnection(self, sidePart, *args):
        links.ParentConst(self.CreateHand[0][0][-1], self.CreateThumb[5], n=(
        "%s_%s_" % (naming.prefixName[5], naming.oParent) + str(self.CreateHand[0][0][-1])), mo=True, weight=True)
