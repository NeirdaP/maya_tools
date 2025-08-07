# coding: utf-8
# Copyright (c) 2016 Ubisoft Motion Pictures

__author__ = "David"
__refactor_date__ = 20180608
__refactor_author__ = "Juline"

import maya.cmds as mc

from series.llc.maya.setup.autorig.core import naming, namespace, links
from series.llc.maya.setup.autorig.core.elements import FilterE
from series.llc.maya.setup.autorig.core.characters import scale_size, trx, loops_duplication, adj_guide
from series.llc.maya.setup.autorig.library import attributesLib as attrLib
from series.llc.maya.setup.autorig.modules import modulesFonctions
from series.llc.maya.setup.autorig.modules.characters.base.base_guide import BaseGuide
from series.llc.maya.setup.autorig.modules.characters.config import ConfigAxis
from series.llc.maya.setup.autorig.modules.characters.spine.spine_guide import SpineGuide


class ClavicleGuide(object):
    ## elements communs
    numbShould = 2
    numbScapula = 2
    valStartNumb = 1
    valScaleShould = [0.2, 0.2, 0.2]
    valRotShould = [0, 0, 0]
    valRandomShould = [0, 0, 0]
    valRotMaster = [0, 0, 0]
    valScaleShouldMast = [0.5, 0.5, 0.5]
    valScaleScapula = [0.15, 0.15, 0.15]
    valRotScapula = [0, 0, 0]
    valRandomScapula = [0, 0, 0]
    valScaleScapulaMast = [0.3, 0.3, 0.3]
    nameShould = "%s" % naming.cla
    nameScapula = "%s" % naming.sca
    valOffSetLom = SpineGuide.valOffSetLom
    nspaceShould = "%s" % naming.nsClavicle
    parent = naming.nsTpl + ':' + naming.nsBase + ':' + "%s_FLY" % naming.prefixName[0]
    if mc.ls(sl=True):
        parent = mc.ls(sl=True)[0]

    def __initShoulder__(self, core_data, sidePart, type, *args):
        self.core_data = core_data
        self.sidePart = sidePart
        self.type = type

        if not ClavicleGuide.__name__ in self.core_data:
            self.core_data[ClavicleGuide.__name__] = {}
        if not sidePart in self.core_data[ClavicleGuide.__name__]:
            self.core_data[ClavicleGuide.__name__][self.sidePart] = {}

        if self.sidePart == "Left":
            self.ElType = "El_Circle"
            self.ElType2 = "El_Cross"
            self.valColor = "RedMedium"
            self.valColorEnd = "RedDark"
            self.valColorMaster = "Red"
            self.sideShould = "_%s" % (naming.sideName["Left"])
            self.sideScapula = "_%s" % (naming.sideName["Left"])
            self.OrientShouldJts = ConfigAxis.aimJointsShouldL
            self.RotateOrderShould = ConfigAxis.rotateOrderShouldL
            self.OrientClavJts = ConfigAxis.aimJointsScapulaL
            self.RotateOrderClav = ConfigAxis.rotateOrderScapulaL
            if self.type == 'Biped':
                self.valMoveShould = [1, 1, 0]
                self.valMoveScapular = [1, 1.5, 0.5]
                self.valOffSetShould = [1, (self.valOffSetLom[1]) + 4, 0]
                self.valOffSetScapula = [1, (self.valOffSetLom[1]) + 3.5, -1]
            elif self.type == 'Quadruped':
                self.valMoveShould = [1, -1, 0]
                self.valMoveScapular = [1, 1, 0.5]
                self.valOffSetShould = [1, 8, (self.valOffSetLom[1] - 5)]
                self.valOffSetScapula = [1, 6, (self.valOffSetLom[1]) - 6]

        elif self.sidePart == "Right":
            self.ElType = "El_Circle"
            self.ElType2 = "El_Cross"
            self.valColor = "BlueMedium"
            self.valColorEnd = "BlueDark"
            self.valColorMaster = "Blue"
            self.sideShould = "_%s" % (naming.sideName["Right"])
            self.sideScapula = "_%s" % (naming.sideName["Right"])
            self.OrientShouldJts = ConfigAxis.aimJointsShouldR
            self.RotateOrderShould = ConfigAxis.rotateOrderShouldR
            self.OrientClavJts = ConfigAxis.aimJointsScapulaR
            self.RotateOrderClav = ConfigAxis.rotateOrderScapulaR
            if self.type == 'Biped':
                self.valMoveShould = [-1, 1, 0]
                self.valMoveScapular = [-1, 1.5, 0.5]
                self.valOffSetShould = [1, (self.valOffSetLom[1]) + 4, 0]
                self.valOffSetScapula = [1, (self.valOffSetLom[1]) + 3.5, -1]
            elif self.type == 'Quadruped':
                self.valMoveShould = [-1, -1, 0]
                self.valMoveScapular = [-1, 1, 0.5]
                self.valOffSetShould = [1, 8, (self.valOffSetLom[1] - 5)]
                self.valOffSetScapula = [1, 6, (self.valOffSetLom[1]) - 6]

    def generate(self, core_data, dataNodeAttrs, sidePart, type, *args):
        # CreateGuide.__initLom__(self)
        self.__initShoulder__(core_data, sidePart, type)
        GrpBase = BaseGuide().generate(core_data)[BaseGuide.__name__]
        ## Inspecter si element existe
        InspectionShould = FilterE.InspectE(self.nameShould, self.sideShould)


        nspace = namespace.crtNspace(self.nspaceShould + self.sideShould,1)


        ## create Clavicule L
        self.CreateShould = loops_duplication.ElementsType(self.nameShould, self.numbShould, self.ElType2, self.valColor, GrpBase[0], self.valScaleShould, self.valRotShould, self.valColorEnd, self.valColorMaster, self.valRotMaster, self.valScaleShouldMast, GrpBase, self.sideShould, self.valStartNumb, nspace)
        self.TopShouldLPos = trx.trans(self.CreateShould[4][0], self.numbShould, self.valMoveShould, self.valRotShould, self.valScaleShould, self.valOffSetShould, self.CreateShould[5], self.CreateShould[2], self.CreateShould[3], self.valRandomShould, self.CreateShould[1])
        ## Create EnvRig and curve
        uvPosition = [0.5, 0.5]
        lockRotTransAxis = [1, 1, "x"]
        numbValPosition = self.numbShould
        valRadius = 0.2
        valScaleJoints = ["Z", 0]
        valDirectionLoft = [0, 0, 1]
        CreateEnvRigShould = adj_guide.createSystemGuideIk(self.CreateShould[0][0], self.CreateShould[1][0], GrpBase[2], GrpBase[4], self.CreateShould[4][0], numbValPosition, uvPosition, lockRotTransAxis, valDirectionLoft, "", valRadius, valScaleJoints, self.OrientShouldJts, self.RotateOrderShould)
        ## Inspecter si element existe
        InspectionScapula = FilterE.InspectE(self.nameScapula, self.sideScapula)
        ## create Scapula L
        """self.CreateScapula = loops_duplication.ElementsType(self.nameScapula, self.numbScapula, self.ElType2, self.valColor, GrpBase[0], self.valScaleScapula, self.valRotScapula, self.valColorEnd, self.valColorMaster, self.valRotMaster, self.valScaleScapulaMast, GrpBase, self.sideScapula, self.valStartNumb, nspace)
        self.TopScapulaPos = trx.trans(self.CreateScapula[4][0], self.numbScapula, self.valMoveScapular, self.valRotScapula, self.valScaleScapula, self.valOffSetScapula, self.CreateScapula[5], self.CreateScapula[2], self.CreateScapula[3], self.valRandomScapula, self.CreateScapula[1])
        ## Create EnvRig and curve
        uvPosition = [0.5, 0.5]
        lockRotTransAxis = [1, 1, "x"]
        numbValPosition = self.numbScapula
        valRadius = 0.2
        valScaleJoints = ["Z", 0]
        valDirectionLoft = [0, 0, 1]
        CreateEnvRigScapula = adj_guide.createSystemGuideIk(self.CreateScapula[0][0], self.CreateScapula[1][0], GrpBase[2], GrpBase[4], self.CreateScapula[4][0], numbValPosition, uvPosition, lockRotTransAxis, valDirectionLoft, "", valRadius, valScaleJoints, self.OrientClavJts, self.RotateOrderClav)
        ## Contraints scale for duplication elements"""
        anchor = self.CreateShould[5][0]
        rollDock = self.CreateShould[0][0][-1]
        attrLib.guideRollLinkAttr(rollDock, naming.tplAutoClavDock)
        scale_size.__initAdjustSize__(self.parent, anchor)

        ## ConstParent
        #connection.ParentConst(self.CreateShould[1][0], self.CreateScapula[5][0], mo=False, weight=True)
        moduleName = namespace.getModuleFromeNspace(nspace).lower()
        modulesFonctions.crtModuleDataNode(moduleName, dataNodeAttrs)
        self.core_data[ClavicleGuide.__name__][self.sidePart][InspectionShould or 0] = {}
        self.core_data[ClavicleGuide.__name__][self.sidePart][InspectionShould or 0]['CreateShould'] = self.CreateShould
        #self.core_data[ShoulderGuide.__name__][self.sidePart][InspectionShould or 0]['CreateScapula'] = self.CreateScapula
        namespace.setNspace(':')
        return self.core_data
