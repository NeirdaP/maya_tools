# coding: utf-8
__author__ = "David"
__refactor_date__ = 20180608
__refactor_author__ = "Juline"

import maya.cmds as mc
from series.llc.maya.setup.autorig.core import naming, namespace, custom, links, shape_scale
from series.llc.maya.setup.autorig.modules.characters import config
from series.llc.maya.setup.autorig.modules.characters.base import base_rig
from series.llc.maya.setup.autorig.library import setsLib
from functools import partial
from series.llc.maya.setup.autorig.core.elements import Elements, FilterGuideE, RenameRig, inspection
from series.llc.maya.setup.autorig.modules.characters.spine import spine_rig

class RigNeck():
    def CreateNeck(self, Elem, InitElem, parentTPL):
        buildSpine = spine_rig.RigSpine.CreateSpine(self, Elem, InitElem, parentTPL)
        return buildSpine


class crtNeckRig(spine_rig.RigSpine, RigNeck):
    
    def __init__(self, sidePart, nspaceRIG,  numbSk, *args):

        self.name = "%s" % (naming.nec)
        self.side = ""
        if sidePart in naming.chkSideLeft:
            self.side = naming.dicSide['L']
        elif sidePart in naming.chkSideRight:
            self.side = naming.dicSide['R']

        self.ElType = "El_Square";
        self.valColor = "Yellow";
        self.valColorEnd = "Yellow";
        self.valColorMaster = "RedDark"
        self.rotShapeIK = [0, 0, 0];
        self.rotShapeFK = [0, 0, 0]
        self.RotateOrder = config.ConfigAxis.rotateOrderNeck;
        self.Prefix = naming.prefixName[0]
        ## definir un nombre de bones
        self.numbJts = numbSk
        self.valAttrAdjust = 10
        self.setNameType = naming.prefixName["skin"]
        self.setAttributName = setsLib.optionSet(self.name, self.side, self.setNameType, setAttribut=True)
        self.sizeIk = 0.4
        self.sizeFk = 0.4
        self.sizeCog = 0.6

        self.nspaceTPL = 'TPL:' + nspaceRIG
        self.nspaceRIG = nspaceRIG
    
    
    def NeckRig(self, sidePart, *args):
        ## Inspecter si element existe
        InspectionNeck = FilterGuideE.InspectE(self, crtNeckRig.__init__(self, sidePart, self.nspaceRIG, self.numbJts), self.nspaceTPL)
        self.parent = links.getParentTPL(self.nspaceTPL + ':')[0]
        namespace.setNspace(self.nspaceRIG)
        ## Creation du World
        self.CreateNeck = RigNeck.CreateNeck(self, InspectionNeck, crtNeckRig.__init__(self, sidePart, self.nspaceRIG, self.numbJts), self.parent)
        return self.CreateNeck