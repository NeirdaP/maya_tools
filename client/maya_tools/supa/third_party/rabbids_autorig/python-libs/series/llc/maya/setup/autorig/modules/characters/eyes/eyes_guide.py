# coding: utf-8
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


class EyesGuide(object):
    valRotEye = [0, 0, 0]
    valScaleFinger = [0.15, 0.15, 0.15]
    valRotMaster = [0, 0, 0]
    valRandomEye = [0, 0, 0]
    valScaleEyeMast = [0.5, 0.5, 0.5]
    valScaleEyeMast = [0.3, 0.3, 0.3]
    valPositionEye = [0, 0, 0.2]
    valEye = [0.2, 0.3]
    valStartNumb = 1
    valStartNumb = 1
    nameEye = '{0}'.format(naming.eye)
    nspaceEye = '{0}'.format(naming.nsEye)

    parent = naming.nsTpl + ':' + naming.nsBase + ':' + "%s_FLY" % naming.prefixName[0]
    if mc.ls(sl=True):
        parent = mc.ls(sl=True)[0]

    def __initEye__(self, core_data, sidePart, numbEye, *args):
        # CreateGuide.__initHead__(self)

        self.core_data = core_data
        self.sidePart = sidePart

        self.numbEye = numbEye

        ## elements communs

        #CreateGuide.__initHead__(self)
        self.ElTypePv = "El_Circle2"
        self.ElTypePv2 = "El_Cross2"
        self.valColor = "YellowMedium"
        self.valColorEnd = "YellowDark"
        self.valColorMaster = "Yellow"
        self.optionLookAt = 1
        self.sideEye = ''
        self.valMoveEye = [0, 0, 0]
        self.valScaleEye = [0.2, 0.2, 0.2]
        self.valRotEye = [0, 0, 0]
        self.valScaleEyeMast = [0.3, 0.3, 0.3]
        self.valOffSetEye = [0, 0, 0]
        self.valRandomEye = [0, 0, 0]

        if sidePart in naming.chkSideLeft:
            #CreateGuide.__initHead__(self)
            self.valColor = "RedMedium";
            self.valColorEnd = "RedDark";
            self.valColorMaster = "Red"
            self.sideEye = "_%s" % (naming.sideName["Left"])


        elif sidePart in naming.chkSideRight:
            #CreateGuide.__initHead__(self)
            self.valColor = "BlueMedium"
            self.valColorEnd = "BlueDark"
            self.valColorMaster = "Blue"
            self.sideEye = "_%s" % (naming.sideName["Right"])


    def generate(self, core_data, dataNodeAttrs, sidePart, numbEye, *args):
        #CreateGuide.__initHead__(self);
        #CreateGuide.__initEye__(self, sidePart);
        #GrpBase = CreateBase.GroupGuide(self);
        #CreateGuide.__initBase__(self)
        self.__initEye__(core_data, sidePart, numbEye)
        GrpBase = BaseGuide().generate(core_data)[BaseGuide.__name__]
        ## Inspecter si element existe
        self.InspectionEye = FilterE.InspectE(self.nameEye, self.sideEye)

        nspace = namespace.crtNspace(self.nspaceEye + self.sideEye, 1)

        ## Create Element PoleVector
        self.CreateEye = loops_duplication.ElementsType(self.nameEye, self.numbEye, self.ElTypePv, self.valColor,
                                                       GrpBase[0], self.valScaleEye, self.valRotEye, self.valColorEnd,
                                                       self.valColorMaster, self.valRotMaster, self.valScaleEyeMast,
                                                       GrpBase, self.sideEye, self.valStartNumb, nspace)
        EyePos = trx.trans(self.CreateEye[4][0], self.numbEye, self.valMoveEye, self.valRotEye, self.valScaleEye,
                           self.valOffSetEye, self.CreateEye[5], self.CreateEye[2], self.CreateEye[3], self.valRandomEye,
                           self.CreateEye[1][0])
        ## Connect Surface
        # mc.parent(self.CreateEye[5][0],CreateEnvRigHead[1][0])
        # mc.setAttr("%s.tx" %(self.CreateEye[0][0][0]),lock=1); mc.setAttr("%s.tx" %(self.CreateEye[1][0]),lock=1)
        ## Create eyes Syst
        adj_guide.AdjEyes(self.CreateEye[0][0][0], self.nameEye, "El_Sphere", self.valColor, self.CreateEye, sidePart)
        anchor = self.CreateEye[6]
        moduleName = namespace.getModuleFromeNspace(nspace).lower()
        modulesFonctions.crtModuleDataNode(moduleName, dataNodeAttrs)
        ## Contraints scale for duplication elements
        scale_size.__initAdjustSize__(self.parent, anchor)
        namespace.setNspace(':')
        return self.core_data

