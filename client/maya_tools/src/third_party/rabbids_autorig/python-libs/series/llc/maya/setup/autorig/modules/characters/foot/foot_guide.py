# coding: utf-8
# Copyright (c) 2016 Ubisoft Motion Pictures

__author__ = "David"
__refactor_date__ = 20180608
__refactor_author__ = "Juline"

import maya.cmds as mc

from series.llc.maya.setup.autorig.library import attributesLib as attrLib
from series.llc.maya.setup.autorig.modules import modulesFonctions
from series.llc.maya.setup.autorig.core import naming, namespace, axis, links
from series.llc.maya.setup.autorig.core.elements import FilterE, Elements, RenameRig
from series.llc.maya.setup.autorig.core.characters import loops_duplication, trx, scale_size, adj_guide
from series.llc.maya.setup.autorig.modules.characters.base.base_guide import BaseGuide
from series.llc.maya.setup.autorig.modules.characters.config import ConfigAxis
from series.llc.maya.setup.autorig.modules.characters.spine.spine_guide import SpineGuide
from series.llc.maya.setup.autorig.modules.characters.leg.leg_guide import LegGuide


class FootGuide(object):
    ## elements communs
    valRotFoot = [0, 0, 0]
    valScaleFoot = [0.5, 0.3, 0.5]
    valRotMaster = [0, 0, 0]
    valScaleFootMast = [1, 1, 1]
    valStartNumb = 1
    nameFoot = "%s" % naming.foo
    nspaceFoot = "%s" % naming.nsFoot
    nRollAttr = '{0}'.format(naming.tplRollHook)

    parent = naming.nsTpl + ':' + naming.nsBase + ':' + "%s_FLY" % naming.prefixName[0]
    if mc.ls(sl=True):
        parent = mc.ls(sl=True)[0]

    def __initFoot__(self, core_data, sidePart, numbFoot, *args):
        self.core_data = core_data
        self.sidePart = sidePart

        self.numbFoot = numbFoot


        if not FootGuide.__name__ in self.core_data:
            self.core_data[FootGuide.__name__] = {}
        if not sidePart in self.core_data[FootGuide.__name__]:
            self.core_data[FootGuide.__name__][self.sidePart] = {}


        self.numbFoot = numbFoot + 2  # Nb Elements of Parts
        self.ElType = "El_Square"
        self.ElType2 = "El_Group2"
        self.valColor = "RedMedium"
        self.valColorEnd = "RedDark"
        self.valColorMaster = "Red"
        self.sideFoot = ''
        self.valMoveFoot = [0, 0, round((float(3 - 1) / float(self.numbFoot - 1)), 3)]
        self.valRandomFoot = [0, 0, 0]
        self.OrientFootJts = ConfigAxis.aimJointsFootL
        self.RotateOrderFoot = ConfigAxis.rotateOrderFootL

        if sidePart == "Left":
            self.numbFoot = numbFoot + 2  # Nb Elements of Parts
            self.ElType = "El_Square"
            self.ElType2 = "El_Group2"
            self.valColor = "RedMedium"
            self.valColorEnd = "RedDark"
            self.valColorMaster = "Red"
            self.sideFoot = "_%s" % (naming.sideName["Left"])
            self.valMoveFoot = [0, 0, round((float(3 - 1) / float(self.numbFoot - 1)), 3)]
            self.valRandomFoot = [0, 0, 0]
            self.OrientFootJts = ConfigAxis.aimJointsFootL
            self.RotateOrderFoot = ConfigAxis.rotateOrderFootL
        elif sidePart == "Right":
            self.numbFoot = numbFoot + 2  # Nb Elements of Parts
            self.ElType = "El_Square"
            self.ElType2 = "El_Group2"
            self.valColor = "BlueMedium"
            self.valColorEnd = "BlueDark"
            self.valColorMaster = "Blue"
            self.sideFoot = "_%s" % (naming.sideName["Right"])
            self.valMoveFoot = [0, 0, round((float(3 - 1) / float(self.numbFoot - 1)), 3)]
            self.valRandomFoot = [0, 0, 0]
            self.OrientFootJts = ConfigAxis.aimJointsFootR
            self.RotateOrderFoot = ConfigAxis.rotateOrderFootR

    def generate(self, core_data, dataNodeAttrs, sidePart, numbFoot, *args):
        GrpBase = BaseGuide().generate(core_data)[BaseGuide.__name__]
        self.__initFoot__(core_data, sidePart, numbFoot)
        ## Inspecter si element existe
        self.InspectionFoot = FilterE.InspectE(self.nameFoot, self.sideFoot)

        nspace = namespace.crtNspace(self.nspaceFoot + self.sideFoot, 1)


        # old
        #offSetLeg = self.core_data[LegGuide.__name__][self.sidePart][self.InspectionFoot or 0]['valOffSetLeg'] if LegGuide.__name__ in self.core_data else [1.5]
        self.valOffSetFoot = [1.5 , 0, 0]

        ## create Elements
        self.CreateFoot = loops_duplication.ElementsType(self.nameFoot, self.numbFoot, self.ElType, self.valColor,
                                                         GrpBase[0], self.valScaleFoot, self.valRotFoot,
                                                         self.valColorEnd, self.valColorMaster, self.valRotMaster,
                                                         self.valScaleFootMast, GrpBase, self.sideFoot,
                                                         self.valStartNumb, nspace)
        self.TopFootLPos = trx.trans(self.CreateFoot[4][0], self.numbFoot, self.valMoveFoot, self.valRotFoot,
                                     self.valScaleFoot, self.valOffSetFoot, self.CreateFoot[5], self.CreateFoot[2],
                                     self.CreateFoot[3], self.valRandomFoot, self.CreateFoot[1][0])
        ## Create EnvRig and curve
        uvPosition = [0.5, 0.5]
        lockRotTransAxis = [1, 1, 'x']
        numbValPosition = self.numbFoot
        valRadius = 0.3
        valScaleJoints = ["Z", 0]
        valDirectionLoft = [0.3, 0, 0]
        self.CreateEnvRigFoot = adj_guide.createSystemGuideIk(self.CreateFoot[0][0], self.CreateFoot[1][0], GrpBase[2],
                                                         GrpBase[4], self.CreateFoot[4][0], numbValPosition, uvPosition,
                                                         lockRotTransAxis, valDirectionLoft, "", valRadius,
                                                         valScaleJoints,
                                                         self.OrientFootJts, self.RotateOrderFoot)
        ## Config_Quad

        ## Add Adj System bank foot
        #adj_guide.AdjFoot(self.CreateFoot[0][0][1], self.CreateFoot[1][0], self.nameFoot, "El_Sphere", self.valColor)
        adj_guide.AdjRoll(self.CreateFoot[0][0][1],self.CreateFoot[1][0],self.nameFoot,"El_Sphere",self.valColor,self.CreateFoot[0][0][-1],self.CreateFoot[0][0][0],self.CreateFoot,"bank","y","X","Y","Y",[0.6,0,0],[-0.6,0,0])

        #link foot to parent
        JtsFoot = mc.duplicate(self.CreateEnvRigFoot[1][0],
                               n=RenameRig.NewNameStringOnly(self.CreateEnvRigFoot[1][-1], self.nameFoot,
                                                             "0" + self.nameFoot, 0), po=True)
        mc.parent(JtsFoot, self.CreateEnvRigFoot[1][1])
        mc.setAttr("%s.drawStyle" % self.CreateEnvRigFoot[1][0], 2)
        links.PointConst(self.parent, JtsFoot, mo=False)


        ## Contraints scale for duplication elements
        anchor = self.CreateFoot[5][0]

        rollHook = self.CreateFoot[1][0]
        attrLib.guideRollLinkAttr(rollHook, self.nRollAttr)

        scale_size.__initAdjustSize__(self.parent, anchor)

        cnstLink = ''
        dicCnst = links.getCnstGraph(anchor)
        for key in dicCnst.keys():
            if dicCnst[key]['type'] == 'parentConstraint':
                cnstLink = key



        mc.addAttr(self.CreateFoot[1][0], ln='footSole', at='enum', en='followRoot:followWorld:', k=True)
        #mc.setAttr(self.CreateFoot[1][0]+'.footSole', k=True, ch=True)

        valY = mc.getAttr(anchor+'.translateY')
        cnd = mc.createNode('condition', n='cnd_footFollow')
        mc.setAttr(cnd+'.secondTerm', 0)
        mc.setAttr(cnd+'.operation', 0)
        mc.setAttr(cnd+'.colorIfFalseR', valY)
        mc.connectAttr(cnstLink+'.constraintTranslateY', cnd+'.colorIfTrueR', f=True)
        mc.connectAttr(self.CreateFoot[1][0]+'.footSole', cnd+'.firstTerm', f=True)
        mc.connectAttr(cnd + '.outColorR', anchor+'.translateY', f=True)



        mc.select(cl=True)

        moduleName = namespace.getModuleFromeNspace(nspace).lower()
        modulesFonctions.crtModuleDataNode(moduleName, dataNodeAttrs)
        self.core_data[FootGuide.__name__][self.sidePart][self.InspectionFoot or 0] = {}
        self.core_data[FootGuide.__name__][self.sidePart][self.InspectionFoot or 0]['CreateFoot'] = self.CreateFoot
        self.core_data[FootGuide.__name__][self.sidePart][self.InspectionFoot or 0]['TopFootLPos'] = self.TopFootLPos
        self.core_data[FootGuide.__name__][self.sidePart][self.InspectionFoot or 0]['valOffSetFoot'] = self.valOffSetFoot
        self.core_data[FootGuide.__name__][self.sidePart][self.InspectionFoot or 0]['valMoveFoot'] = self.valMoveFoot
        self.core_data[FootGuide.__name__][self.sidePart][self.InspectionFoot or 0]['numbFoot'] = self.numbFoot


        # -------------------------------------------- TEMP FOR TEST --------------------------------------------
        """if LegGuide.__name__ in self.core_data and (self.InspectionFoot or 0) in self.core_data[LegGuide.__name__][sidePart]:
            print 'Constrain foot to leg'
            self.FootGuidelinks(self.sidePart)"""
        # -------------------------------------------------------------------------------------------------------
        namespace.setNspace(':')
        return self.core_data

    def FootGuideConnection(self, sidePart, *args):
        ## constraint Position foot
        links.SelectObj(self.CreateFoot[5][0])
        Elements.ShapeType(self.ElType2, "%s_" % (naming.prefixName[9]) + self.CreateFoot[5][0])
        if LegGuide.__name__ in self.core_data and self.InspectionFoot or 0 in self.core_data[LegGuide.__name__][sidePart]:
            links.PointConst(self.core_data[LegGuide.__name__][sidePart][self.InspectionFoot or 0]['CreateLeg'][0][0][-1], "%s_" % (naming.prefixName[9]) + self.CreateFoot[5][0], mo=True, skip="y", weight=True)

        # create Joint Connect
        #JtsFoot = mc.duplicate(self.CreateEnvRigFoot[1][0],n=RenameRig.NewNameStringOnly(self.CreateEnvRigFoot[1][-1],self.nameFoot,"0"+self.nameFoot,0),po=True)
        #mc.parent(JtsFoot, self.CreateEnvRigFoot[1][1]); mc.select(cl=True)
        if LegGuide.__name__ in self.core_data and self.InspectionFoot or 0 in self.core_data[LegGuide.__name__][sidePart]:

            links.PointConst(self.core_data[LegGuide.__name__][sidePart][self.InspectionFoot or 0]['CreateLeg'][0][0][-1], JtsFoot, n =("%s_%s_" % (naming.prefixName[5], naming.oPoint) + str(self.core_data[LegGuide.__name__][sidePart][self.InspectionFoot or 0]['CreateLeg'][0][0][-1])), mo=False, weight=True)
