# coding: utf-8
__author__ = "David"
__refactor_date__ = 20180608
__refactor_author__ = "Juline"

import maya.cmds as mc
import math
from series.llc.maya.setup.autorig.core import naming, namespace, custom, links, shape_scale, custom_shape_joint
from series.llc.maya.setup.autorig.core.elements import Elements, FilterGuideE, RenameRig, inspection
from series.llc.maya.setup.autorig.library import linksLib, setsLib
from series.llc.maya.setup.autorig.modules.characters import config
from series.llc.maya.setup.autorig.modules.characters.base import base_rig
from series.llc.maya.setup.autorig.modules.characters.toe import toe_rig
from functools import partial


class RigThumb(object):
    def CreateThumb(self, Elem, InitElem, parentTPL):
        buildToe = toe_rig.RigToe()
        buildThumb= toe_rig.RigToe.CreateToe(self, Elem, InitElem, parentTPL)
        nHook = buildThumb[3]
        parentRIG = links.getParentRIG(self.parent)
        hookRoot = linksLib.crtHook(parentRIG)
        mc.parent(hookRoot, naming.RIG)
        mc.parent(buildThumb[2]['1'], hookRoot)
        mc.delete(buildThumb[3]['1'])
        buildThumb[3][1]=hookRoot

        return buildThumb



class crtThumbRig(toe_rig.RigToe, RigThumb):
    def __init__(self, sidePart, nspaceRIG, countElement, *args):
        self.side = ""
        self.OrientJts = config.ConfigAxis.aimJointsThumbL
        self.RotateOrder = config.ConfigAxis.rotateOrderThumbL
        self.ElType = "El_Square";
        self.valColor = "Yellow";
        self.valColorEnd = "Yellow";
        self.valColorMaster = "RedDark"
        self.rotShape = [0, 0, -180]
        if sidePart in naming.chkSideLeft:
            self.side = naming.dicSide['L']
            self.valColor = "RedMedium";
            self.valColorEnd = "RedDark";
            self.valColorMaster = "Red"
            self.rotShape = [0, 0, -180]
        elif sidePart in naming.chkSideRight:
            self.side = naming.dicSide['R']
            self.OrientJts = config.ConfigAxis.aimJointsThumbR
            self.RotateOrder = config.ConfigAxis.rotateOrderThumbR
            self.valColor = "BlueMedium";
            self.valColorEnd = "BlueDark";
            self.valColorMaster = "Blue"
            self.rotShape = [0, 0, 0]

        self.name = "%s" % (naming.thu)
        self.rotShapeIK = [0, 0, 0];
        self.rotShapeFK = [0, 0, 0];
        self.IkType = 'ikRPsolver';
        self.Prefix = naming.prefixName[0]
        self.valAttrAdjust = 10
        ## definir un nombre de bones
        self.numbJts = 6;
        self.valAttrAdjust = 10
        self.setNameType = naming.prefixName["skin"]
        self.setAttributName = setsLib.optionSet(self.name, self.side, self.setNameType, setAttribut=True)
        self.nameExtra = naming.fingerExtra
        self.nameGlobal = naming.fingerGlobal
        self.nameBaseGlobal = naming.fingerBaseGlobal

        self.nspaceRIG = nspaceRIG
        self.nspaceTPL = 'TPL:' + nspaceRIG


    def ThumbRig(self, sidePart, countElement, *args):

        self.parent = links.getParentTPL(self.nspaceTPL + ':')[0]
        #self.nameSpline = "%s" % (self.thu + "Extra")
        ## Inspecter si element existe

        InspectionThumb = FilterGuideE.InspectE(self, crtThumbRig.__init__(self, sidePart, self.nspaceRIG, countElement), self.nspaceTPL)
        namespace.setNspace(self.nspaceRIG)
        ## Creation du World
        self.CreateThumb = RigThumb.CreateThumb(self, InspectionThumb, crtThumbRig.__init__(self, sidePart, self.nspaceRIG, 1), self.parent)
        return self.CreateThumb

    def ThumbRigConnection(self, sidePart, *args):
        InspectionHand = FilterGuideE.InspectE(self, crtThumbRig.__initHand__(self, sidePart))
        recupCns = []
        ## recup if constraint
        for i, KeyFK in enumerate(sorted(self.DicJt.items())):
            ConsType = ConstraintObj.Constraint(self, KeyFK[1][-1])
            recupCns.append(ConsType[0])

        for j, each in enumerate(self.CreateHand[6]):
            if recupCns != []:
                mc.parent(self.CreateThumb[2].values()[j], w=True)
                mc.parentConstraint(each[0][0], self.CreateThumb[3].values()[j])
                mc.scaleConstraint(each[0][0], self.CreateThumb[3].values()[j])
                mc.parent(self.CreateThumb[2].values()[j], self.CreateThumb[-1].values()[j])

            else:
                mc.warning("No_ThumbGuide_Constraint !!!!!!!")