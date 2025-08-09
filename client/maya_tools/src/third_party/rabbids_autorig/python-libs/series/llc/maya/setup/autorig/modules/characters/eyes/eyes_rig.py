# coding: utf-8
__author__ = "David"
__refactor_date__ = 20180608
__refactor_author__ = "Juline"

import maya.cmds as mc
from series.llc.maya.setup.autorig.core import naming, namespace, custom, links, shape_scale, custom_shape_joint
from series.llc.maya.setup.autorig.modules.characters.base import base_rig
from series.llc.maya.setup.autorig.library import setsLib, linksLib, checkerLib
from functools import partial
from series.llc.maya.setup.autorig.core.elements import Elements, FilterGuideE, RenameRig, inspection


class RigEyes(object):
    def CreateEye(self, Elem, InitElem, parentTPL):
        listRootLookAt = [];
        listAim = [];
        listTplLookAt = [];
        listTplAim = [];
        listUpV = [];
        listHook = []
        dico = {}
        parentRIG = links.getParentRIG(parentTPL)
        createHook = linksLib.crtHook(parentRIG)
        for i, KeyPart in enumerate(sorted(self.DicFK.items())):
            ''' names '''
            nameCtr = naming.nameFormat(naming.prefixName["c"], naming.prefixName["lookAt"],
                                              self.side, KeyPart[0], order=[0, 1, 2, 3], option=None)
            nameRoot = naming.nameFormat(naming.prefixName["root"], naming.prefixName["lookAt"],
                                               self.side, KeyPart[0], order=[0, 1, 2, 3], option=None)
            nameRig = naming.nameFormat(naming.prefixName["aim"], naming.prefixName["lookAt"],
                                              self.side, KeyPart[0], order=[0, 1, 2, 3], option=None)
            nameRootRig = naming.nameFormat(naming.prefixName["root"], self.name, self.side,
                                                  KeyPart[0], order=[0, 1, 2, 3], option=None)
            nameUpV = naming.nameFormat(naming.prefixName["bufUpV"], self.name, self.side, KeyPart[0],
                                              order=[0, 1, 2, 3], option=None)
            nameHook = naming.nameFormat(naming.prefixName["hook"], self.name, self.side, KeyPart[0],
                                               order=[0, 1, 2, 3], option=None)
            # create ctr and Root ###

            ctrRootFk = custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameRoot}),
                                                 Match={"Pos": KeyPart[1][1], "Rot": KeyPart[1][1]},
                                                 fatherEl=None, childEl=None,
                                                 typeFunction={"joint": {"drawStyle": 2}})

            ctrFk = custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameCtr}),
                                                     Match={"Pos": ctrRootFk, "Rot": ctrRootFk},
                                                     fatherEl=ctrRootFk, childEl=None,
                                                     typeFunction={"joint": {"drawStyle": 2}})

            custom_shape_joint.FusionJointShape(KeyPart[1][1], ctrFk, .2, "El_Circle",
                                                self.valColor, self.rotShapeFK)

            aimRoot = custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameRootRig}),
                                                     Match={"Pos": KeyPart[1][0], "Rot": KeyPart[1][0]},
                                                     fatherEl=None, childEl=None,
                                                     typeFunction={"joint": {"drawStyle": 2}})

            aimCrt = custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameRig}),
                                                   Match={"Pos": aimRoot, "Rot": aimRoot},
                                                   fatherEl=aimRoot, childEl=None,
                                                   typeFunction={"joint": {"drawStyle": 2}})

            #custom_shape_joint.FusionJointShape(KeyPart[1][0], aimCrt, .2, "El_Circle",self.valColor, self.rotShapeFK)

            aim = ([aimRoot], [aimCrt])
            #ctrFk = custom_shape_joint.RootAndCtr(KeyPart[1][1], nameRoot, nameCtr, 1, "El_Circle", 0.2,self.valColor, self.rotShapeFK)
            #mc.deleteAttr(ctrFk[0][0] + ".lookAtMv");
            #mc.deleteAttr(ctrFk[1][0] + ".lookAtMv")
            # create rigconsAim and Root ###
            #aim = custom_shape_joint.RootAndCtr(KeyPart[1][0], nameRootRig, nameRig, 0, "El_Circle", 0.2, self.valColor, self.rotShapeFK)



            # create UpV ###
            createPoleV = custom_shape_joint.objCreate(partial(mc.spaceLocator, **{'n': nameUpV}),
                                                     Match={"Pos": KeyPart[1][0], "Rot": KeyPart[1][0]},
                                                     fatherEl=aim[0][0], childEl=None,
                                                     typeFunction={"spaceLocator": {"visibility": 0}})
            mc.move(0, 1, 0, createPoleV, ls=True)
            # create AimConstraint ###
            mc.aimConstraint(ctrFk, aim[1][0], aim=(0, 0, 1), u=(0, 1, 0), wut="object", wuo=createPoleV)
            # create Hook ###
            custom_shape_joint.objCreate(partial(mc.group, **{'n': nameHook, 'em': True}),
                                       Match={"Pos": aim[0][0], "Rot": aim[0][0]}, fatherEl="RIG", childEl=aim[0][0],
                                       typeFunction=None)
            # parentage ###
            mc.parent(ctrRootFk, createHook)
            # tmp pCone ###
            #checkerLib.coneOnSk([aim[1][0]])

            listRootLookAt.append(ctrRootFk)
            listAim.append(aim[1][0]);
            listTplLookAt.append(KeyPart[1][1]);
            listTplAim.append(KeyPart[1][0]);
            listUpV.append(createPoleV);
            listHook.append(createHook)
        dico["rootlookAt"] = listRootLookAt;
        dico["aim"] = listAim;
        dico["tpl_lookAt"] = listTplLookAt;
        dico["tpl_aim"] = listTplAim;
        dico["upV"] = listUpV;
        dico["hook"] = listHook;
        return dico


################################################################################################################

class RigLookAt(object):
    def CreateLookAt(self, Elem, parentTPL):

        # get Elem by Keys #####################################################################
        getAim = []
        getTplLookAt = []
        getRootLookAt = []
        getUpV = []
        getHook = []
        for i, KeyPart in enumerate(sorted(Elem)):
            getAim.extend(KeyPart["aim"])
            getTplLookAt.extend(KeyPart["tpl_lookAt"])
            getRootLookAt.extend(KeyPart["rootlookAt"])
            getUpV.extend(KeyPart["upV"])
            getHook.extend(KeyPart["hook"])
        ''' names '''
        nameFKCenter = naming.nameFormat(naming.prefixName["c"],
                                               naming.prefixName["lookAt"], self.side, None,
                                               order=[0, 1, 2, 3], option=None)
        nameRootFKCenter = naming.nameFormat(naming.prefixName["root"],
                                                   naming.prefixName["lookAt"], self.side, None,
                                                   order=[0, 1, 2, 3], option=None)
        nameFKEyes = naming.nameFormat(naming.prefixName["c"], naming.eyes, self.side, None,
                                             order=[0, 1, 2, 3], option=None)
        nameRootFKEyes = naming.nameFormat(naming.prefixName["root"], naming.eyes, self.side,
                                                 None, order=[0, 1, 2, 3], option=None)
        nameHook = naming.nameFormat(naming.prefixName["hook"], naming.eyes, self.side, None,
                                           order=[0, 1, 2, 3], option=None)
        # create Ctr Center ###


        rootFkCenter = custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameRootFKCenter}),
                                             Match={"Pos": getTplLookAt[0], "Rot": getTplLookAt[0]},
                                             fatherEl=None, childEl=None,
                                             typeFunction={"joint": {"drawStyle": 2}})



        ctrlFkCenter = custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameFKCenter}),
                                             Match={"Pos": rootFkCenter, "Rot": rootFkCenter},
                                             fatherEl=rootFkCenter, childEl=None,
                                             typeFunction={"joint": {"drawStyle": 2}})

        custom_shape_joint.FusionJointShape(getTplLookAt[0], ctrlFkCenter, .6, "El_Circle",self.valColor, self.rotShapeFK)

        ctrFkCenter = ([rootFkCenter], [ctrlFkCenter])
        #ctrFkCenter = custom_shape_joint.RootAndCtr(getTplLookAt[0], nameRootFKCenter, nameFKCenter, 1,"El_Circle", 0.6, "Yellow", self.rotShapeFK)
        #mc.deleteAttr(ctrFkCenter[1][0] + ".lookAtMv")
        # adjust position Fk center ###
        for each in getTplLookAt:
            pointCns = mc.pointConstraint(each, rootFkCenter, mo=False)
            orientCns = mc.orientConstraint(each, rootFkCenter, mo=False)
            mc.select(cl=True)
            # purge Constraint ###
        mc.delete(pointCns);
        mc.delete(orientCns)
        # create Attributs ###
        mc.addAttr(ctrFkCenter[1][0], ln="lookAt", nn="Look At", at="double", min=0, max=10,dv=0)
        mc.setAttr(ctrFkCenter[1][0] + ".lookAt", e=True, k=True)
        #mc.addAttr(ctrFkCenter[1][0], ln="spaceSwitch", nn="Space Switch", at="enum", en=".:")
        #mc.setAttr(ctrFkCenter[1][0] + ".spaceSwitch", e=True, k=True)
        #mc.addAttr(ctrFkCenter[1][0], ln="followRoot", nn="Follow Root", at="double", min=0,max=10, dv=0)
        #mc.setAttr(ctrFkCenter[1][0] + ".followRoot", e=True, k=True)
        #mc.addAttr(ctrFkCenter[1][0], ln="followWorld", nn="Follow World", at="double",min=0, max=10, dv=0)
        #mc.setAttr(ctrFkCenter[1][0] + ".followWorld", e=True, k=True)
        mc.addAttr(ctrFkCenter[1][0], ln="parentScale", nn="Parent Scale", at="bool")
        mc.setAttr(ctrFkCenter[1][0] + ".parentScale", e=True, k=True)
        ## Create connection Eyes Middle ###
        rootFkEyes = custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameRootFKEyes}),
                                                   Match={"Pos": getTplLookAt[0], "Rot":getTplLookAt[0]},
                                                   fatherEl=None, childEl=None,
                                                   typeFunction={"joint": {"drawStyle": 2}})
        ctrlFkEyes = custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameFKEyes}),
                                                  Match={"Pos": rootFkEyes, "Rot": rootFkEyes},
                                                  fatherEl=rootFkEyes, childEl=None,
                                                  typeFunction={"joint": {"drawStyle": 2}})

        custom_shape_joint.FusionJointShape(getTplLookAt[0], ctrlFkEyes, .6, "El_Pyramide",
                                            "Yellow", [0, 0, 0])
        ctrFkEyes = ([rootFkEyes], [ctrlFkEyes])

        #ctrFkEyes = custom_shape_joint.RootAndCtr(getTplLookAt[0], nameRootFKEyes, nameFKEyes, 1,"El_Pyramide", 0.6, "Yellow", [0, 0, 0])
        #mc.deleteAttr(ctrFkEyes[1][0] + ".lookAtMv")

        # adjust position Fk center ###
        for each in getAim:
            pointCns = mc.pointConstraint(each, ctrFkEyes[0][0], mo=False)
            orientCns = mc.orientConstraint(each, ctrFkEyes[0][0], mo=False)
            mc.select(cl=True)
            # purge Constraint ###
        mc.delete(pointCns)
        mc.delete(orientCns)
        aimCns = mc.aimConstraint(ctrFkCenter[1][0], ctrFkEyes[0][0], aim=(0, 0, 1), u=(0, -1, 0), wut="object")
        mc.delete(aimCns)
        ## Create Hook ###
        print ctrFkEyes
        createHook = custom_shape_joint.objCreate(partial(mc.group, **{'n': nameHook, 'em': True}),
                                                  Match={"Pos": ctrFkEyes[1][0], "Rot": ctrFkEyes[1][0]},
                                                  fatherEl=None, childEl=None, typeFunction=None)
        #parentRIG = links.getParentRIG(parentTPL)
        #createHook = linksLib.crtHook(parentRIG)
        # create target Aim ###
        getTarget = []
        for i, each in enumerate(getTplLookAt):
            if "_L_" in each:
                self.side = "L"
            elif "_R_" in each:
                self.side = "R"
            else:
                self.side = ""
            ''' names '''
            nametargetEye = naming.nameFormat(naming.prefixName["aim"],
                                                    naming.prefixName["eyeTarget"] + str(i), self.side,
                                                    None, order=[0, 1, 2, 3], option=None)
            # create ###
            createTargetEye = custom_shape_joint.objCreate(partial(mc.spaceLocator, **{'n': nametargetEye}),
                                                         Match={"Pos": each, "Rot": each},
                                                         fatherEl=ctrFkEyes[1][0], childEl=None,
                                                         typeFunction={"spaceLocator": {"visibility": 0}})
            getTarget.append(nametargetEye)
            # connection ###
            firstAimCons = mc.listConnections(mc.listRelatives(getAim[i], type="constraint")[0] + ".target", p=True)[-1]
            mc.aimConstraint(createTargetEye, getAim[i], aim=(0, 0, 1), u=(0, 1, 0), wut="object", wuo=getUpV[i])
            secondAimCons = mc.listConnections(mc.listRelatives(getAim[i], type="constraint")[0] + ".target", p=True)[-1]

            # create nodes for switch constraint aim ###
            ''' names '''
            nameExprMultDiv = naming.nameFormat(naming.prefixName["mltDiv"], self.name,
                                                      self.side, str(i + 1), order=[0, 1, 2, 3], option=None)
            nameExprMultDblLin = naming.nameFormat(naming.prefixName["dblLin"], self.name,
                                                         self.side, str(i + 1), order=[0, 1, 2, 3], option=None)
            nameExprAddDblLin = naming.nameFormat(naming.prefixName["addDblLin"], self.name,
                                                        self.side, str(i + 1), order=[0, 1, 2, 3], option=None)
            # create ###
            NodeMultDiv = mc.createNode("multiplyDivide", n=nameExprMultDiv)
            mc.setAttr(NodeMultDiv + ".operation", 2);
            mc.setAttr(NodeMultDiv + ".input2X", 10)
            NodeMultDblLinear = mc.createNode("multDoubleLinear", n=nameExprMultDblLin)
            mc.setAttr(NodeMultDblLinear + ".input2", -1)
            NodeAddDblLinear = mc.createNode("addDoubleLinear", n=nameExprAddDblLin)
            mc.setAttr(NodeAddDblLinear + ".input2", 1)
            # connect ###
            mc.connectAttr("%s.lookAt" % (ctrFkCenter[1][0]), "%s.input1X" % (NodeMultDiv), force=True)
            mc.connectAttr("%s.outputX" % (NodeMultDiv), "%s" % (firstAimCons), force=True)
            mc.connectAttr("%s" % (firstAimCons), "%s.input1" % (NodeMultDblLinear), force=True)
            mc.connectAttr("%s.output" % (NodeMultDblLinear), "%s.input1" % (NodeAddDblLinear), force=True)
            mc.connectAttr("%s.output" % (NodeAddDblLinear), "%s" % (secondAimCons), force=True)
            # parent ###
            mc.parent(getRootLookAt[i], ctrFkCenter[1][0])

        # parentage ###
        mc.parent(ctrFkEyes[0][0], createHook)
        mc.parent(ctrFkCenter[0][0], createHook)
        for each in getHook:
            mc.parent(each, createHook)
        # parent Hook ###
        mc.parent(createHook, "RIG")






class crtEyesRig(RigEyes, RigLookAt):
    def __init__(self, sidePart, nspaceRIG, *args):
        self.name = "%s" % (naming.eye)
        self.side = ""
        self.ElType = "El_Circle";
        self.valColor = "Yellow";
        self.valColorEnd = "Yellow";
        self.valColorMaster = "RedDark"
        self.rotShapeIK = [0, 45, 0];
        self.rotShapeFK = [90, 0, 0]
        self.RotateOrder = config.ConfigAxis.rotateOrderHead;
        self.Prefix = naming.prefixName[0]
        self.nameLookAt = "%s" % (naming.lok)

        if sidePart in naming.chkSideLeft:
            self.side = naming.dicSide['L']
            self.valColor = "Red"
        elif sidePart in naming.chkSideRight:
            self.side = naming.dicSide['R']
            self.valColor = "Blue"
        self.nspaceTPL = 'TPL:' + nspaceRIG
        self.nspaceRIG = nspaceRIG

    def EyesRig(self, sidePart, *args):
        ## Inspecter si element existe
        InspectionEye = FilterGuideE.InspectE(self, crtEyesRig.__init__(self, sidePart, self.nspaceRIG), self.nspaceTPL)
        ## Creation du World
        self.parent = links.getParentTPL(self.nspaceTPL + ':')[0]
        namespace.setNspace(self.nspaceRIG)
        self.CreateEye = RigEyes.CreateEye(self, InspectionEye, crtEyesRig.__init__(self, sidePart, self.nspaceRIG), self.parent)

        return self.CreateEye

    def LookAtRig(self, recup, sidePart, nspaceFather, *args):
        namespace.setNspace(nspaceFather)
        print sidePart
        self.side = sidePart
        self.lookAt = RigLookAt.CreateLookAt(self, recup, self.parent)
        return self.lookAt

