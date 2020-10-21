# coding: utf-8
# Copyright (c) 2016 Ubisoft Motion Pictures

__refactor_date__ = 20180608
__refactor_author__ = "Juline"

import maya.cmds as mc

from series.llc.maya.setup.autorig.core import naming, namespace, axis, links, custom_shape_joint
from series.llc.maya.setup.autorig.modules import modulesFonctions
from series.llc.maya.setup.autorig.core.elements import FilterE, RenameRig
from series.llc.maya.setup.autorig.core.characters import loops_duplication, trx, scale_size, adj_guide
from series.llc.maya.setup.autorig.modules.characters.base.base_guide import BaseGuide
from series.llc.maya.setup.autorig.modules.characters.config import ConfigAxis
from series.llc.maya.setup.autorig.modules.characters.spine.spine_guide import SpineGuide
from series.llc.maya.setup.autorig.modules.characters.foot.foot_guide import FootGuide



class ToeGuide(object):
    ## elements communs
    valRotToe = [0, 0, 0]
    valScaleToe = [0.1, 0.2, 0.1]
    valRotMaster = [0, 0, 0]
    valScaleToeMast = [0.15, 0.3, 0.15]
    valStartNumb = 1
    valMoveToe = [0, 0, 0.2]
    valRandomToe = [0, 0, 0]
    nameToe = "%s" % naming.toeThum
    nameToeBase = "%s" % naming.toe
    nspaceToe = "%s" % naming.nsToe
    parent = naming.nsTpl + ':' + naming.nsBase + ':' + "%s_FLY" % naming.prefixName[0]
    if mc.ls(sl=True):
        parent = mc.ls(sl=True)[0]


    def __initToe__(self, core_data, sidePart, numbToe, numbToesSubDiv, *args):
        self.core_data = core_data
        self.sidePart = sidePart
        self.numbToe = numbToe
        self.numbToesSubDiv = numbToesSubDiv + 2

        if not ToeGuide.__name__ in self.core_data:
            self.core_data[ToeGuide.__name__] = {}
        if not sidePart in self.core_data[ToeGuide.__name__]:
            self.core_data[ToeGuide.__name__][self.sidePart] = {}

        if sidePart in naming.chkSideLeft:
            self.ElType = "El_Circle2"
            self.valColor = "RedMedium"
            self.valColorEnd = "RedDark"
            self.valColorMaster = "Red"
            self.sideToe = "_%s" % (naming.sideName["Left"])
            self.DirectionToe = 1
            self.OrientToeJts = ConfigAxis.aimJointsToeL
            self.RotateOrderToe = ConfigAxis.rotateOrderToeL
        elif sidePart in naming.chkSideRight:
            self.ElType = "El_Circle2"
            self.valColor = "BlueMedium"
            self.valColorEnd = "BlueDark"
            self.valColorMaster = "Blue"
            self.sideToe = "_%s" % (naming.sideName["Right"])
            self.DirectionToe = 2
            self.OrientToeJts = ConfigAxis.aimJointsToeR
            self.RotateOrderToe = ConfigAxis.rotateOrderToeR


    def generate(self, core_data, dataNodeAttrs, sidePart, numbToe, numbToesSubDiv, *args):
        GrpBase = BaseGuide().generate(core_data)[BaseGuide.__name__]
        self.__initToe__(core_data, sidePart, numbToe, numbToesSubDiv)
        if self.numbToe == 0:
            pass
        else:
            countElement = 0
            valcount = 0
            stockBufMr = []
            self.recupConsToe = []
            recupBfW = []
            inc = 0


            self.InspectionToe = FilterE.InspectE(self.nameToe, self.sideToe)

            for numbFElement in range(self.numbToe):

                mc.select(self.parent)
                nspace = namespace.crtNspace(self.nspaceToe + self.sideToe, 1)

                if numbFElement == 0:
                    self.nameToe = "%s" % (naming.toeThum)
                elif numbFElement == 1:
                    self.nameToe = "%s" % (naming.toePoin)
                elif numbFElement == 2:
                    self.nameToe = "%s" % (naming.toeMidd)
                elif numbFElement == 3:
                    self.nameToe = "%s" % (naming.toeRin)
                elif numbFElement == 4:
                    self.nameToe = "%s" % (naming.toePink)
                else:
                    self.nameToe = "%s" % (naming.toeExtra)
                    ## Inspecter si element existe




                # get corresponding foot
                corresponding_foot_data = self.core_data[FootGuide.__name__][self.sidePart][self.InspectionToe or 0] if FootGuide.__name__ in self.core_data else None
                print 'corresponding_foot_data', corresponding_foot_data
                if corresponding_foot_data:
                    #self.valOffSetToe = [corresponding_foot_data['valOffSetFoot'][0], 0, (corresponding_foot_data['numbFoot'] * corresponding_foot_data['valMoveFoot'][2]) - corresponding_foot_data['valMoveFoot'][2] - 0.4]
                    self.valOffSetToe = [0, 0, 0]

                else:
                    #self.valOffSetToe = [1.5,0,(3*1.0)-1.0-0.4]
                    self.valOffSetToe = [0, 0, 0]
                print self.valOffSetToe



                ## create Elements 
                self.CreateToe = loops_duplication.ElementsType(self.nameToe, self.numbToesSubDiv, self.ElType,
                                                               self.valColor, GrpBase[0], self.valScaleToe,
                                                               self.valRotToe, self.valColorEnd, self.valColorMaster,
                                                               self.valRotMaster, self.valScaleToeMast, GrpBase,
                                                               self.sideToe, self.valStartNumb, nspace)
                TopToeLPos = trx.trans(self.CreateToe[4][0], self.numbToesSubDiv, self.valMoveToe, self.valRotToe,
                                       self.valScaleToe, self.valOffSetToe, self.CreateToe[5], self.CreateToe[2],
                                       self.CreateToe[3], self.valRandomToe, self.CreateToe[1])



                ## Create EnvRig and curve
                uvPosition = [0.5, 0.5]
                lockRotTransAxis = [0, 1, "x"]
                numbValPosition = self.numbToesSubDiv
                valRadius = 0.1
                valScaleJoints = ["Z", 0]
                valDirectionLoft = [0.1, 0, 0]
                CreateEnvRigToe = adj_guide.createSystemGuideIk(self.CreateToe[0][0], self.CreateToe[1][0], GrpBase[2],
                                                           GrpBase[4], self.CreateToe[4][0], numbValPosition,
                                                           uvPosition, lockRotTransAxis, valDirectionLoft, "",
                                                           valRadius, valScaleJoints, self.OrientToeJts,
                                                           self.RotateOrderToe)
                ## Adjust Duplicate toe
                self.CreateDToe = adj_guide.DuplicateExtremite(self.CreateToe[4][0], self.numbToe, self.DirectionToe,
                                                          countElement, valcount, numbFElement, self.CreateToe[1],
                                                          self.CreateToe[2], stockBufMr, self.nameToeBase,
                                                          self.CreateToe[5])
                valcount += 1
                stockBufMr.extend(self.CreateToe[5])
                """## create buffer to concat all Toe
                nameCons2 = RenameRig.NewNameRig(self.CreateFoot[0][0][0], naming.prefixName[0],
                                                 naming.prefixName[47])
                nameCons = RenameRig.NewNameStringOnly(nameCons2, self.nameFoot, self.nameToe, 0)
                self.createConsToe = custom_shape_joint.GrpEmpty(self.CreateFoot[0][0][-1], nameCons)
                self.recupConsToe.append(self.createConsToe);
                recupBfW.append(self.CreateToe)"""

                ## create buffer to concat all Toe
                nameCons = RenameRig.NewNameRig(naming.prefixName[0] +'_' + self.nameToe+self.sideToe, naming.prefixName[0],
                                                naming.prefixName['cns'])
                self.createConsToe = mc.createNode('transform', n=nameCons)
                self.recupConsToe.append(self.createConsToe)
                mc.parent(self.recupConsToe[inc], self.CreateToe[6])
                mc.parent(self.CreateDToe[inc], self.recupConsToe[inc])
                inc += 1

                ## Contraints scale for duplication elements

                anchor = self.createConsToe
                scale_size.__initAdjustSize__(self.parent, anchor)
                moduleName = namespace.getModuleFromeNspace(nspace).lower()
                modulesFonctions.crtModuleDataNode(moduleName, dataNodeAttrs)

        namespace.setNspace(':')
        return self.core_data

    def ToeGuideConnection(self, sidePart, *args):
        for elements in enumerate(self.CreateDToe):
            links.ParentConst(self.CreateFoot[0][0][-1], elements[1], n=("%s_%s_" % (naming.prefixName[5], naming.oParent) + str(self.CreateFoot[0][0][-1])), mo=True, weight=True)
