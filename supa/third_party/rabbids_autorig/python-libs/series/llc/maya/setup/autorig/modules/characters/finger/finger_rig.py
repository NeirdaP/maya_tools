# coding: utf-8
__author__ = "David"
__refactor_date__ = 20180608
__refactor_author__ = "Juline"

import maya.cmds as mc
import math
from series.llc.maya.setup.autorig.core import naming, namespace, custom, links, shape_scale, custom_shape_joint
from series.llc.maya.setup.autorig.core.elements import Elements, FilterGuideE, RenameRig, inspection
from series.llc.maya.setup.autorig.modules.characters import config
from series.llc.maya.setup.autorig.modules.characters.base import base_rig
from series.llc.maya.setup.autorig.modules.characters.toe import toe_rig
from series.llc.maya.setup.autorig.library import linksLib, setsLib
from functools import partial


class RigFinger(object):
    def CreateFinger(self, Elem, InitElem, parentTPL):
        buildToe = toe_rig.RigToe()
        buildFinger= toe_rig.RigToe.CreateToe(self, Elem, InitElem, '')
        return buildFinger

class crtFingerRig(toe_rig.RigToe, RigFinger):

    def __init__(self, sidePart, nspaceRIG, numbTElement, *args):
        self.side = ""
        self.OrientJts = config.ConfigAxis.aimJointsFingerL
        self.RotateOrder = config.ConfigAxis.rotateOrderFingerL
        self.ElType = "El_Square"
        self.valColor = "Yellow"
        self.valColorEnd = "Yellow"
        self.valColorMaster = "RedDark"
        self.rotShape = [0, 0, -180]
        if sidePart in naming.chkSideLeft:
            self.side = naming.dicSide['L']
            self.valColor = "RedMedium";
            self.valColorEnd = "RedDark";
            self.valColorMaster = "Red"
        elif sidePart in naming.chkSideRight:
            self.side = naming.dicSide['R']
            self.OrientJts = config.ConfigAxis.aimJointsFingerR
            self.RotateOrder = config.ConfigAxis.rotateOrderFingerR
            self.valColor = "BlueMedium"
            self.valColorEnd = "BlueDark"
            self.valColorMaster = "Blue"
            self.rotShape = [0, 0, 0]
        self.rotShapeIK = [0, 0, 0]
        self.rotShapeFK = [0, 0, 0]
        self.IkType = 'ikRPsolver'
        self.Prefix = naming.prefixName[0]
        self.valAttrAdjust = 10
        ## definir un nombre de bones
        self.numbJts = 6;
        self.valAttrAdjust = 10
        self.setNameType = naming.prefixName["skin"]


        self.nameExtra = naming.fingerExtra
        self.nameGlobal = naming.fingerGlobal
        self.nameBaseGlobal = naming.fingerBaseGlobal

        self.nspaceRIG = nspaceRIG
        self.nspaceTPL = 'TPL:' + nspaceRIG


        self.name = "%s" % (naming.toeExtra)

        if numbTElement == 1:
            self.name = "%s" % (naming.poi)
        elif numbTElement == 2:
            self.name = "%s" % (naming.mid)
        elif numbTElement == 3:
            self.name = "%s" % (naming.rin)
        elif numbTElement == 4:
            self.name = "%s" % (naming.pinky)
        self.setAttributName = setsLib.optionSet(self.name, self.side, self.setNameType, setAttribut=True)



    def fingerRig(self, sidePart, countElement, *args):
        recupAttributNumb = 4  # temporaire, recuperer a l'avenir un attribut stockant la valeur
        """self.concatRoot = []
        self.concatBuf = []
        self.concatBufBase = []
        self.concatHookBase = []
        """
        ## Inspecter si element existe
        self.parent = links.getParentTPL(self.nspaceTPL + ':')[0]
        InspectionFinger = FilterGuideE.InspectE(self, crtFingerRig.__init__(self, sidePart, self.nspaceRIG, countElement), self.nspaceTPL)
        namespace.setNspace(self.nspaceRIG)
        ## Creation du World
        self.CreateFinger = RigFinger.CreateFinger(self, InspectionFinger, crtFingerRig.__init__(self, sidePart, self.nspaceRIG, countElement), '')
        return self.CreateFinger
        """self.concatRoot.append(self.CreateFinger[0]);
        self.concatBuf.append(self.CreateFinger[1]);
        self.concatBufBase.append(self.CreateFinger[2]);
        self.concatHookBase.append(self.CreateFinger[3])
        """

    def tota(self, side, concatToesRoot, concatToesBuf, concatToesBufBase, concatToesCons):
        ######### list Buf
        """
        max_elem = max([len(d) for d in custom_shape_joint])
        resBuf = {};
        resRoot = {};
        resBufBase = {};
        resHookBase = {}
        for elem in range(max_elem):
            elem += 1
            resBuf[str(elem)] = list()
            resRoot[str(elem)] = list()
            resBufBase[str(elem)] = list()
            resHookBase[str(elem)] = list()
            array_len = 0
            for d in self.concatBuf:
                if d.has_key(str(elem)):
                    array_len = len(d[str(elem)])
                    continue
            for i in range(array_len):
                tmp = list()
                for d in self.concatBuf:
                    if d.has_key(str(elem)):
                        tmp.append(d[str(elem)][i])
                resBuf[str(elem)].append(tmp)
                tmp2 = list()
                for e in self.concatRoot:
                    if e.has_key(str(elem)):
                        tmp2.append(e[str(elem)][i])
                resRoot[str(elem)].append(tmp2)
            tmp3 = list()
            for e in self.concatBufBase:
                if e.has_key(str(elem)):
                    tmp3.append(e[str(elem)])
            resBufBase[str(elem)].append(tmp3)
            tmp4 = list()
            for f in self.concatHookBase:
                if f.has_key(str(elem)):
                    tmp4.append(f[str(elem)])
            resHookBase[str(elem)].append(tmp4)

            ### create hook and root
        self.name = "%s" % (self.poi)
        InspectionFinger_ = FilterGuideE.InspectE(self, crtFingerRig.__initFinger__(self, side, self.name))
        self.recupHook = [];
        self.recupRoot = []
        recupGlobalAll = [];"""
        self.recupGlobalBaseAll = []

        for i, KeyPart in enumerate(sorted(self.DicCns.items())):
            ''' names '''
            nameRootGlobal = naming.nameFormat(self, naming.prefixName["root"], self.nameGlobal, self.side,
                                                     KeyPart[0], order=[0, 1, 2, 3], option=None)
            nameHookGlobal = naming.nameFormat(self, naming.prefixName["hook"], self.nameGlobal, self.side,
                                                     KeyPart[0], order=[0, 1, 2, 3], option=None)
            nameBaseGlobal = naming.nameFormat(self, naming.prefixName["bufBase"], self.nameBaseGlobal,
                                                     self.side, KeyPart[0], order=[0, 1, 2, 3], option=None)
            nameCtrGlobal = naming.nameFormat(self, naming.prefixName["c"], self.nameGlobal, self.side,
                                                    KeyPart[0], order=[0, 1, 2, 3], option=None)
            if self.side in naming.chkSideLeft :
                try:
                    Elem = KeyPart[1][0]
                except:
                    pass
            elif self.side in naming.chkSideRight :
                try:
                    Elem = KeyPart[1][1]
                except:
                    pass
            # create ###
            createRootGlobal = custom_shape_joint.objCreate(self, partial(mc.joint, **{'n': nameRootGlobal}),
                                                          Match={"Pos": Elem, "Rot": Elem}, fatherEl=None, childEl=None,
                                                          typeFunction={"Nojoint": {"drawStyle": 2}})
            createHookGlobal = custom_shape_joint.objCreate(self, partial(mc.group, **{'n': nameHookGlobal, 'em': True}),
                                                          Match={"Pos": nameRootGlobal, "Rot": nameRootGlobal},
                                                          fatherEl="RIG", childEl=nameRootGlobal, typeFunction=None)
            createBaseGlobal = custom_shape_joint.objCreate(self, partial(mc.joint, **{'n': nameBaseGlobal}),
                                                          Match={"Pos": nameRootGlobal, "Rot": nameRootGlobal},
                                                          fatherEl=createHookGlobal, childEl=None,
                                                          typeFunction={"Nojoint": {"drawStyle": 2}})
            createCtrGlobal = custom_shape_joint.objCreate(self, partial(mc.joint, **{'n': nameCtrGlobal}),
                                                         Match={"Pos": Elem, "Rot": Elem}, fatherEl=createRootGlobal,
                                                         childEl=None, typeFunction="joint")
            custom_shape_joint.FusionJointShape(self, Elem, createCtrGlobal, 0.15, "El_Pin", self.valColorEnd, self.rotShape)

            recupGlobalAll.append(createCtrGlobal);
            self.recupGlobalBaseAll.append(createBaseGlobal);
            self.recupHook.append(createHookGlobal);
            self.recupRoot.append(createRootGlobal)

        # parent Toes
        for w, valuesCns in enumerate(sorted(resHookBase.values())):
            for y, listCns in enumerate(valuesCns[0]):
                mc.parent(listCns, self.recupGlobalBaseAll[w])

        ############################### Gestion Expr ###################################################
        # stock by two oppos Buf elements in a liste
        for z, each in enumerate(sorted(resRoot.items())):
            sel = each[1][0]
            selDiv2 = int(math.ceil(float(len(sel)) / 2))
            dicoRoot = {};
            count = 0;
            count2 = 1
            for each2 in range(selDiv2):
                tab = [sel[count], sel[-count2]]
                for each3 in tab:
                    if tab[0] == tab[1]:
                        tab.remove(tab[1])
                    else:
                        pass
                dicoRoot[count2] = tab
                count += 1;
                count2 += 1

            ################### create spread #######################
            ''' names '''
            nameExpSpread = naming.nameFormat(self, naming.prefixName["exp"], self.nameExtra + "Spread",
                                                    self.side, z + 1, order=[0, 1, 2, 3], option=None)
            # dictionnaire sans derniere cle
            valConcatExp = ""
            for x, each in enumerate(sorted(dicoRoot.items()[:-1])):
                for y, each2 in enumerate(each[1]):
                    if self.side in naming.chkSideLeft:
                        if y == 0:
                            expSpread = "%s.rotateX" % (each2) + " = " + "-rad_to_deg(" + "abs(%s.scaleZ)-1)/%s" % (
                            recupGlobalAll[z], x + 1) + ";"
                            valConcatExp += ("%s\n" % (expSpread))
                        else:
                            expSpread = "%s.rotateX" % (each2) + " = " + "-rad_to_deg(" + "-abs(%s.scaleZ)+1)/%s" % (
                            recupGlobalAll[z], x + 1) + ";"
                            valConcatExp += ("%s\n" % (expSpread))

                    elif self.side in naming.chkSideRight:
                        if y == 0:
                            expSpread = "%s.rotateX" % (each2) + " = " + "-rad_to_deg(" + "abs(%s.scaleZ)-1)/%s" % (
                            recupGlobalAll[z], x + 1) + ";"
                            valConcatExp += ("%s\n" % (expSpread))
                        else:
                            expSpread = "%s.rotateX" % (each2) + " = " + "-rad_to_deg(" + "-abs(%s.scaleZ)+1)/%s" % (
                            recupGlobalAll[z], x + 1) + ";"
                            valConcatExp += ("%s\n" % (expSpread))

            valLen = len(dicoRoot.keys())
            if valLen % 2 == 0:
                for x, each in enumerate(sorted(dicoRoot.values()[-1])):
                    if x == 0:
                        expSpread = "%s.rotateX" % (each) + " = " + "-rad_to_deg(" + "abs(%s.scaleZ)-1)/%s" % (
                        recupGlobalAll[z], (valLen * 2)) + ";"
                        valConcatExp += ("%s\n" % (expSpread))
                    else:
                        expSpread = "%s.rotateX" % (each) + " = " + "-rad_to_deg(" + "-abs(%s.scaleZ)+1)/%s" % (
                        recupGlobalAll[z], (valLen * 2)) + ";"
                        valConcatExp += ("%s\n" % (expSpread))
            else:
                pass
            mc.expression(s="\n%s" % (valConcatExp), n=nameExpSpread)

        ######### list Root
        for k, each in enumerate(sorted(resBuf.values())):
            ''' names '''
            nameExpFollow = naming.nameFormat(self, naming.prefixName["exp"], self.nameExtra + "follow",
                                                    self.side, k + 1, order=[0, 1, 2, 3], option=None)

            if self.side in naming.chkSideLeft:
                valConcatExpL = "%s.scaleZ = %s.scaleX" % (self.recupGlobalBaseAll[k], recupGlobalAll[k]) + ";\n\n"
                # rotate fingers
                for y, each5 in enumerate(each):
                    for o, each4 in enumerate(each5):
                        expToeRot = "%s.rotateZ" % (sorted(resRoot.values())[k][y][o]) + " = -" + "%s.rotateZ" % (
                        recupGlobalAll[k]) + ";"
                        valConcatExpL += ("%s\n" % (expToeRot))

                # retract fingers
                lenEach = len(each[0])
                Concat = ("if( float(%s.scaleY)" % (recupGlobalAll[k]) + " > 1)" + "\n" + "{ \n")
                for y, each8 in enumerate(each[0]):
                    Concat += ("%s.translateZ" % (each8) + " = " + "float(%s.scaleY-1)*0.%s" % (
                    recupGlobalAll[k], lenEach - (y + 1)) + "; \n")

                Concat2 = "} \nelse \n{ \n"
                for y, each9 in enumerate(each[0]):
                    Concat2 += (
                    "%s.translateZ" % (each9) + " = " + "float(%s.scaleY-1)*0.%s" % (recupGlobalAll[k], y) + "; \n")
                Concat2 += "} \n"
                Concat += Concat2
                valConcatExpL += Concat

                for y, each2 in enumerate(each):
                    if each2 == each[0]:
                        for l, each3 in enumerate(each2):
                            # syst follow toes
                            val = l + 1
                            valInvert = len(each[0]) - l
                            if each3 == each2[0]:
                                expToe = ("if( float(%s.rotateY)" % (
                                recupGlobalAll[k]) + " < 0)" + "\n" + "{ \n" + "%s.translateX" % (
                                          each3) + " = " + "deg_to_rad(%s)/exp(%s)" % (
                                          recupGlobalAll[k] + ".rotateY", val) + "; \n" + "%s.rotateY" % (
                                          each3) + " = -" + "%s/%s" % (
                                          recupGlobalAll[k] + ".rotateY", val) + "; \n" + "} \n")
                                expToe2 = expToe + "else \n{ \n" + "%s.translateX" % (
                                each3) + " = " + "0" + "; \n" + "%s.rotateY" % (each3) + " = " + "0" + "; \n" + "} \n"
                                valConcatExpL += ("%s\n" % (expToe2))
                            elif each3 == each2[-1]:
                                expToe = ("if( float(%s.rotateY)" % (
                                recupGlobalAll[k]) + " < 0)" + "\n" + "{ \n" + "%s.translateX" % (
                                          each3) + " = " + "0" + "; \n} \n")
                                expToe2 = expToe + "else \n{ \n" + "%s.translateX" % (
                                each3) + " = " + "-deg_to_rad(%s)/exp(%s)" % (
                                recupGlobalAll[k] + ".rotateY", valInvert) + "; \n" + "%s.rotateY" % (
                                each3) + " = -" + "%s/%s" % (
                                recupGlobalAll[k] + ".rotateY", valInvert) + "; \n" + "} \n"
                                valConcatExpL += ("%s\n" % (expToe2))
                            else:
                                expToe = ("if( float(%s.rotateY)" % (
                                recupGlobalAll[k]) + " < 0)" + "\n" + "{ \n" + "%s.translateX" % (
                                          each3) + " = " + "deg_to_rad(%s)/exp(%s)" % (
                                          recupGlobalAll[k] + ".rotateY", val) + "; \n" + "%s.rotateY" % (
                                          each3) + " = -" + "%s/%s" % (
                                          recupGlobalAll[k] + ".rotateY", val) + "; \n" + "} \n")
                                expToe2 = expToe + "else \n{ \n" + "%s.translateX" % (
                                each3) + " = " + "-deg_to_rad(%s)/exp(%s)" % (
                                recupGlobalAll[k] + ".rotateY", valInvert) + "; \n" + "%s.rotateY" % (
                                each3) + " = -" + "%s/%s" % (
                                recupGlobalAll[k] + ".rotateY", valInvert) + "; \n" + "} \n"
                                valConcatExpL += ("%s\n" % (expToe2))
                mc.expression(s="\n%s" % (valConcatExpL), n=nameExpFollow)

            elif self.side in naming.chkSideRight:
                valConcatExpR = "%s.scaleZ = %s.scaleX" % (self.recupGlobalBaseAll[k], recupGlobalAll[k]) + ";\n"
                # rotate fingers
                for y, each5 in enumerate(each):
                    for o, each4 in enumerate(each5):
                        expToeRot = "%s.rotateZ" % (sorted(resRoot.values())[k][y][o]) + " = " + "%s.rotateZ" % (
                        recupGlobalAll[k]) + ";"
                        valConcatExpR += ("%s\n" % (expToeRot))

                # retract fingers
                lenEach = len(each[0])
                Concat = ("if( float(%s.scaleY)" % (recupGlobalAll[k]) + " > 1)" + "\n" + "{ \n")
                for y, each8 in enumerate(each[0]):
                    Concat += ("%s.translateZ" % (each8) + " = " + "-float(%s.scaleY-1)*0.%s" % (
                    recupGlobalAll[k], lenEach - (y + 1)) + "; \n")

                Concat2 = "} \nelse \n{ \n"
                for y, each9 in enumerate(each[0]):
                    Concat2 += (
                    "%s.translateZ" % (each9) + " = " + "-float(%s.scaleY-1)*0.%s" % (recupGlobalAll[k], y) + "; \n")
                Concat2 += "} \n"
                Concat += Concat2
                valConcatExpR += Concat

                for y, each2 in enumerate(each):
                    if each2 == each[0]:
                        for l, each3 in enumerate(each2):
                            # syst follow toes
                            val = l + 1
                            valInvert = len(each[0]) - l
                            if each3 == each2[0]:
                                expToe = ("if( float(%s.rotateY)" % (
                                recupGlobalAll[k]) + " > 0)" + "\n" + "{ \n" + "%s.translateX" % (
                                          each3) + " = " + "deg_to_rad(%s)/exp(%s)" % (
                                          recupGlobalAll[k] + ".rotateY", val) + "; \n" + "%s.rotateY" % (
                                          each3) + " = " + "%s/%s" % (
                                          recupGlobalAll[k] + ".rotateY", val) + "; \n" + "} \n")
                                expToe2 = expToe + "else \n{ \n" + "%s.translateX" % (
                                each3) + " = " + "0" + "; \n" + "%s.rotateY" % (each3) + " = " + "0" + "; \n" + "} \n"
                                valConcatExpR += ("%s\n" % (expToe2))
                            elif each3 == each2[-1]:
                                expToe = ("if( float(%s.rotateY)" % (
                                recupGlobalAll[k]) + " > 0)" + "\n" + "{ \n" + "%s.translateX" % (
                                          each3) + " = " + "0" + "; \n} \n")
                                expToe2 = expToe + "else \n{ \n" + "%s.translateX" % (
                                each3) + " = " + "-deg_to_rad(%s)/exp(%s)" % (
                                recupGlobalAll[k] + ".rotateY", valInvert) + "; \n" + "%s.rotateY" % (
                                each3) + " = " + "%s/%s" % (recupGlobalAll[k] + ".rotateY", valInvert) + "; \n" + "} \n"
                                valConcatExpR += ("%s\n" % (expToe2))
                            else:
                                expToe = ("if( float(%s.rotateY)" % (
                                recupGlobalAll[k]) + " > 0)" + "\n" + "{ \n" + "%s.translateX" % (
                                          each3) + " = " + "deg_to_rad(%s)/exp(%s)" % (
                                          recupGlobalAll[k] + ".rotateY", val) + "; \n" + "%s.rotateY" % (
                                          each3) + " = " + "%s/%s" % (
                                          recupGlobalAll[k] + ".rotateY", val) + "; \n" + "} \n")
                                expToe2 = expToe + "else \n{ \n" + "%s.translateX" % (
                                each3) + " = " + "-deg_to_rad(%s)/exp(%s)" % (
                                recupGlobalAll[k] + ".rotateY", valInvert) + "; \n" + "%s.rotateY" % (
                                each3) + " = " + "%s/%s" % (recupGlobalAll[k] + ".rotateY", valInvert) + "; \n" + "} \n"
                                valConcatExpR += ("%s\n" % (expToe2))

                mc.expression(s="\n%s" % (valConcatExpR), n=nameExpFollow)



    def toto(self, side,  concatToesRoot, concatToesBuf, concatToesBufBase, concatToesCons):
        ######### list Buf
        max_elem = max([len(d) for d in concatToesBuf])
        ### create hook and root
        self.name = "%s" % (naming.toe)
        self.recupHookToes = [];
        self.recupRootToes = []
        recupGlobalAll = []
        self.recupGlobalBaseAll = []

        Elem = concatToesCons[1]['1'][0]
        # names ######################################################################################
        nameRootGlobal = naming.nameFormat(naming.prefixName["root"], self.nameGlobal, self.side,None, order=[0, 1, 2, 3], option=None)
        nameHookGlobal = naming.nameFormat(naming.prefixName["hook"], self.nameGlobal, self.side,None, order=[0, 1, 2, 3], option=None)
        nameBaseGlobal = naming.nameFormat(naming.prefixName["bufBase"], self.nameBaseGlobal,self.side,None, order=[0, 1, 2, 3], option=None)
        nameCtrGlobal = naming.nameFormat(naming.prefixName["c"], self.nameGlobal, side,None, order=[0, 1, 2, 3], option=None)

        # create ###
        parentRIG = links.getParentRIG(self.parent)
        hookRoot = linksLib.crtHook(parentRIG)
        mc.parent(hookRoot, naming.RIG)


        createRootGlobal = custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameRootGlobal}),
                                                      Match={"Pos": Elem, "Rot": Elem}, fatherEl=None, childEl=None,
                                                      typeFunction={"Nojoint": {"drawStyle": 2}})

        createBaseGlobal = custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameBaseGlobal}),
                                                      Match={"Pos": createRootGlobal, "Rot": createRootGlobal},
                                                      fatherEl=hookRoot, childEl=None, typeFunction={"Nojoint": {"drawStyle": 2}})

        createCtrGlobal = custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameCtrGlobal}),
                                                     Match={"Pos": Elem, "Rot": Elem}, fatherEl=createRootGlobal,
                                                     childEl=None, typeFunction="joint")
        custom_shape_joint.FusionJointShape(Elem, createCtrGlobal, 0.15, "El_Pin", self.valColorEnd, self.rotShape)

        # parent Toes
        for toe in concatToesBufBase:
            mc.parent(toe[toe.keys()[0]], hookRoot)

        ############################### Gestion Expr ###################################################
        # stock by two oppos Buf elements in a liste
        toesRatio = int(math.ceil(float(len(concatToesRoot)) / 2))
        dicRoot = {}
        lPairs = []
        pairFirst = 0
        pairLast = 1
        lKeys = []
        lFingersPart = []
        nameExpSpread = naming.nameFormat(naming.prefixName["exp"], self.nameExtra + "Spread", side, None,order=[0, 1, 2, 3], option=None)
        valConcatExp = "%s.scaleX = %s.scaleY" % (createBaseGlobal, createCtrGlobal) + ";\n\n"

        for key in concatToesRoot:
            lKeys.append(key.keys()[0])
        for toe in range(toesRatio):
            lPairs.append([concatToesRoot[pairFirst][lKeys[pairFirst]][0], concatToesRoot[-pairLast][lKeys[-pairLast]][0]])
            pairFirst += 1
            pairLast += 1


        ################### create spread #######################
        for phal in range(len(concatToesRoot[0][concatToesRoot[0].keys()[0]])):
            lPhals = []
            for dic in range(len(concatToesRoot)):
                lPhals.append(concatToesRoot[dic][str(concatToesRoot[dic].keys()[0])][phal])
                lFingersPart.append(lPhals)


        #valConcatExp = ""
        inc = 1
        for pair in lPairs:
            if pair[0] != pair[1]:
                expSpread = "%s.rotateX" % (pair[0]) + " = " + "rad_to_deg(" + "abs(%s.scaleZ)-1)/%s" % (createCtrGlobal, inc ) + ";"
                valConcatExp += ("%s\n" % (expSpread))
                expSpread = "%s.rotateX" % (pair[1]) + " = " + "rad_to_deg(" + "-abs(%s.scaleZ)+1)/%s" % (createCtrGlobal, inc ) + ";"
                valConcatExp += ("%s\n" % (expSpread))
                inc += 1
        mc.expression(s="\n%s" % (valConcatExp), n=nameExpSpread)

        ######### list Root
        # names ######################################################################################
        nameExpFollow = naming.nameFormat(naming.prefixName["exp"], self.nameExtra + "follow", side, None, order=[0, 1, 2, 3], option=None)

        lFingersPart = []
        for phal in range(len(concatToesBuf[0][concatToesBuf[0].keys()[0]])):
            valConcatExp = ""
            lPhals = []
            for dic in range(len(concatToesBuf)):
                lPhals.append(concatToesBuf[dic][str(concatToesBuf[dic].keys()[0])][phal])
                lFingersPart.append(lPhals)
                # rotate toes
                mc.connectAttr(createCtrGlobal+'.rotateZ', concatToesBuf[dic][str(concatToesBuf[dic].keys()[0])][phal]+'.rotateZ', f=True)
        inequality = '>'
        if side in naming.chkSideRight:
            createCtrGlobal = '-' + createCtrGlobal
            inequality = '<'
        for toe in lFingersPart:
            if toe == lFingersPart[0]:
                for l, each3 in enumerate(toe):
                    # syst follow toes
                    val = l + 1
                    valInvert = len(lFingersPart[0]) - l
                    if each3 == toe[0]:
                        expToe = (
                            "if( float(%s.rotateY)" % (
                            createCtrGlobal) + inequality + " 0)" + "\n" + "{ \n" + "%s.translateX" % (
                                each3) + " = " + "deg_to_rad(%s)/exp(%s)"
                            % (createCtrGlobal + ".rotateY", val) + "; \n" + "%s.rotateY" % (
                            each3) + " = " + "%s/%s" % (
                                createCtrGlobal + ".rotateY", val) + "; \n" + "} \n")
                        expToe2 = expToe + "else \n{ \n" + "%s.translateX" % (
                        each3) + " = " + "0" + "; \n" + "%s.rotateY" % (
                            each3) + " = " + "0" + "; \n" + "} \n"
                        valConcatExp += ("%s\n" % (expToe2))
                    elif each3 == toe[-1]:
                        expToe = ("if( float(%s.rotateY)" % (
                            createCtrGlobal) + inequality + "0)" + "\n" + "{ \n" + "%s.translateX" % (
                                      each3) + " = " + "0" + "; \n} \n")
                        expToe2 = expToe + "else \n{ \n" + "%s.translateX" % (
                            each3) + " = " + "-deg_to_rad(%s)/exp(%s)" % (
                            createCtrGlobal + ".rotateY", valInvert) + "; \n" + "%s.rotateY" % (
                            each3) + " = " + "%s/%s" % (createCtrGlobal + ".rotateZ", valInvert) + "; \n" + "} \n"
                        valConcatExp += ("%s\n" % (expToe2))
                    else:
                        expToe = ("if( float(%s.rotateY)" % (
                            createCtrGlobal) + inequality + "0)" + "\n" + "{ \n" + "%s.translateX" % (
                                      each3) + " = " + "deg_to_rad(%s)/exp(%s)" % (
                                      createCtrGlobal + ".rotateY", val) + "; \n" + "%s.rotateY" % (
                                      each3) + " = " + "%s/%s" % (
                                      createCtrGlobal + ".rotateY", val) + "; \n" + "} \n")
                        expToe2 = expToe + "else \n{ \n" + "%s.translateX" % (
                            each3) + " = " + "-deg_to_rad(%s)/exp(%s)" % (
                            createCtrGlobal + ".rotateZ", valInvert) + "; \n" + "%s.rotateY" % (
                            each3) + " = " + "%s/%s" % (createCtrGlobal + ".rotateZ", valInvert) + "; \n" + "} \n"
                        valConcatExp += ("%s\n" % (expToe2))

        mc.expression(s="\n%s" % (valConcatExp), n=nameExpFollow)




    def FingerRigConnection(self, sidePart, *args):
        InspectionHand = FilterGuideE.InspectE(self, CreateRig.__initHand__(self, sidePart))
        recupCns = []
        ## recup if constraint
        for i, KeyFK in enumerate(sorted(self.DicJt.items())):
            ConsType = ConstraintObj.Constraint(self, KeyFK[1][-1])
            recupCns.append(ConsType[0])

        for j, each in enumerate(self.CreateHand[6]):
            if recupCns != []:
                mc.parent(self.recupRoot[j], w=True);
                mc.parent(self.recupGlobalBaseAll[j], w=True)
                mc.parent(self.recupHook[j], each[-1][0])
                # mc.parentConstraint(each[-1][0],self.recupHook[j])
                # mc.scaleConstraint(each[-1][0],self.recupHook[j])
                pos = mc.xform(each[-1][0], q=True, ws=True, translation=True)
                mc.xform(self.recupRoot[j], t=pos, worldSpace=True)
                mc.parent(self.recupRoot[j], self.recupHook[j]);
                mc.parent(self.recupGlobalBaseAll[j], self.recupHook[j])
            else:
                mc.warning("No_FingerGuide_Constraint !!!!!!!")