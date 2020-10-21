# coding: utf-8
__author__ = "David"
__refactor_date__ = 20180608
__refactor_author__ = "Juline"

import maya.cmds as mc
import math
from series.llc.maya.setup.autorig.core import naming, namespace, custom, links, shape_scale, custom_shape_joint
from series.llc.maya.setup.autorig.modules.characters import config
from series.llc.maya.setup.autorig.modules.characters.base import base_rig
from series.llc.maya.setup.autorig.library import linksLib, setsLib
from functools import partial
from series.llc.maya.setup.autorig.core.elements import Elements, FilterGuideE, RenameRig, inspection
from series.llc.maya.setup.autorig.modules.characters.leg import leg_rig


class RigToe(object):

    def CreateToe(self ,Elem ,InitElem ,InspectionOtherElem):
        ### create FK syst #############################################################################
        dictRoot ={};
        dictBuf = {};
        dicBufBase = {};
        dictHook = {}
        lstTampCns = []
        for i, KeyPart in enumerate(sorted(self.DicJt.items())):
            namespace.setNspace(self.nspaceRIG)
            """
            optionSplineSyst = "on"
            if optionSplineSyst in "on":
                ## create shape for Attribut ###
                if self.nameExtra == "fingerExtra":
                    nameSwitch = naming.nameFormat(naming.prefixName["c"], self.arm + "Switch",
                                                         self.side, KeyPart[0], order=[0, 1, 2, 3], option=None)
                else:
                    nameSwitch = naming.nameFormat(naming.prefixName["c"], self.leg + "Switch",
                                                         self.side, KeyPart[0], order=[0, 1, 2, 3], option=None)
                mc.addAttr(nameSwitch, ln="attr_%s" % (self.name), nn="Attr_%s" % (self.name), at="enum", en=".:");
                mc.setAttr(nameSwitch + ".attr_%s" % (self.name), e=True, cb=True)
                mc.addAttr(nameSwitch, ln="slidde_%s" % (self.name), nn="Slidde_%s" % (self.name), at="double", min=0,
                           max=10, dv=0);
                mc.setAttr(nameSwitch + ".slidde_%s" % (self.name), e=True, k=True)
                mc.addAttr(nameSwitch, ln="retract_%s" % (self.name), nn="Retract_%s" % (self.name), at="double", min=0,
                           max=10, dv=0);
                mc.setAttr(nameSwitch + ".retract_%s" % (self.name), e=True, k=True)
                if self.name in "thumb":
                    mc.addAttr(nameSwitch, ln="close_%s" % (self.name), nn="Close_%s" % (self.name), at="double", min=0,
                               max=10, dv=0);
                    mc.setAttr(nameSwitch + ".close_%s" % (self.name), e=True, k=True)
                    nameClose = "close_%s" % (self.name)

                nameSlidde = "slidde_%s" % (self.name)
                nameRetract = "retract_%s" % (self.name)
                # filtrer ElemFK ###
            """
            recupJts = []
            for j, ElemFK in enumerate(KeyPart[1]):
                recupJts.append(ElemFK)

            # creation bufBase FK #######################################################################
            ''' names '''
            nameBufBase = naming.nameFormat(naming.prefixName["bufBase"], self.name + "1", self.side, KeyPart[0], order=[0, 1, 2, 3], option=None)
            # create ###
            createBufBaseFK = custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameBufBase}),
                                                         Match={"Pos": recupJts[0], "Rot": recupJts[0]}, fatherEl=None,
                                                         childEl=None, typeFunction={"joint": {"drawStyle": 2}})
            mc.setAttr(createBufBaseFK + ".rotateOrder", self.RotateOrder.values()[0], l=False, k=True)
            dicBufBase[KeyPart[0]] = createBufBaseFK

                ## create FKs #######################################################################
            mc.select(cl=True)
            count = ""
            lsFkControl = [];
            recupgetSk = []
            recupgetRootFK = [];
            recupgetBufFK = [];

            for y, ElemJts in enumerate(recupJts):

                count = str(y + 1)
                ''' names '''
                nameBuf = naming.nameFormat(naming.prefixName["buf"], self.name + count, self.side,
                                                  KeyPart[0], order=[0, 1, 2, 3], option=None)
                nameRoot = naming.nameFormat(naming.prefixName["root"], self.name + count, self.side,
                                                   KeyPart[0], order=[0, 1, 2, 3], option=None)
                nameCtr = naming.nameFormat(naming.prefixName["c"], self.name + count, self.side,
                                                  KeyPart[0], order=[0, 1, 2, 3], option=None)
                nameSk = naming.nameFormat(naming.prefixName["sk"], self.name + count, self.side,
                                                 KeyPart[0], order=[0, 1, 2, 3], option=None)
                # creation buf FK ###
                createBufFK = [custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameBuf}),
                                                          Match={"Pos": ElemJts, "Rot": ElemJts}, fatherEl=None,
                                                          childEl=None, typeFunction={"joint": {"drawStyle": 2}})]
                mc.setAttr(createBufFK[0] + ".rotateOrder", self.RotateOrder.values()[0], l=False, k=True)
                # creation root FK ###
                createRootFK = [custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameRoot}),
                                                           Match={"Pos": ElemJts, "Rot": ElemJts}, fatherEl=None,
                                                           childEl=None, typeFunction={"joint": {"drawStyle": 2}})]
                mc.setAttr(createRootFK[0] + ".rotateOrder", self.RotateOrder.values()[0], l=False, k=True)
                # creation ctr FK ###
                getFkControl = [custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameCtr}),
                                                           Match={"Pos": ElemJts, "Rot": ElemJts}, fatherEl=None,
                                                           childEl=None, typeFunction={
                        "joint": {"drawStyle": 2, "overrideEnabled": 0, "overrideDisplayType": 0}})]
                custom_shape_joint.FusionJointShape(ElemJts, getFkControl[0], 0.1, "El_Circle", self.valColorEnd,
                                                  self.rotShapeFK)
                mc.setAttr(getFkControl[0] + ".rotateOrder", self.RotateOrder.values()[0], l=False, k=True)
                # creation Sk for skinning ###
                createSk = [custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameSk}),
                                                       Match={"Pos": ElemJts, "Rot": ElemJts}, fatherEl=None,
                                                       childEl=None, typeFunction={"joint": {"radius": 0.05}})]
                """
                # Add shapeAttribut with Ctrs ###
                mc.parent(nameSwitch, nameCtr, s=True, add=True)

                optionSplineSyst = "on"
                if optionSplineSyst == "on":
                    pass
                else:
                    # tmp cube ###
                    mc.select(cl=True)
                    pos = mc.xform(ElemJts, q=True, ws=True, translation=True);
                    rot = mc.xform(ElemJts, q=True, ws=True, ro=True)
                    createcube = mc.polyCube();
                    mc.scale(0.1, 0.1, 0.1, createcube, r=True)
                    mc.xform(createcube, t=pos, worldSpace=True);
                    mc.xform(createcube, ro=rot, worldSpace=True);
                    mc.parent(createcube[0], createSk[0]);
                    mc.select(cl=True)
                """


                recupgetRootFK.extend(createRootFK)
                recupgetBufFK.extend(createBufFK)
               

                lsFkControl.extend(getFkControl);
                #recupgetRootFK.append(createRootFK);
                #recupgetBufFK.append(createBufFK);
                recupgetSk.append(createSk)

            dictRoot[KeyPart[0]] = recupgetRootFK;


            dictBuf[KeyPart[0]] = recupgetBufFK;


            # parent Buffer in BufferBase ###
            mc.parent(recupgetBufFK[0], createBufBaseFK)
            # parent root in Buffer ###
            for q, each in enumerate(recupgetBufFK):
                mc.parent(recupgetRootFK[q], recupgetBufFK[q])
            # parent control in root ###
            for o, each in enumerate(recupgetRootFK):
                mc.parent(lsFkControl[o], recupgetRootFK[o])
            # parent Buffer+1 in control ###
            for r, each in enumerate(recupgetBufFK[1:]):
                mc.parent(recupgetBufFK[r + 1], lsFkControl[r])
            # parent Sk in control ###
            for r, each in enumerate(lsFkControl):
                mc.parent(recupgetSk[r], lsFkControl[r])

            # option SplineSyst ####################################################################################################################################
            """
            optionSplineSyst = "on"
            if optionSplineSyst == "on":
                ############################ create System Spine Arm #####################################
                # create SplineSyst ###
                createSplineSystem = SplineSystemArmLeg.createSplineSyst(lsFkControl, numbFk=len(lsFkControl),
                                                                         numbFactorSk=3, name=self.name, side=self.side,
                                                                         inc=KeyPart[0], axis='Z', offset=0.2,
                                                                         partTop=self.nameSpline + self.name,
                                                                         nameC_Ik=None, shapeToC=nameSwitch,
                                                                         setName=self.setNameType,
                                                                         setAttrib=self.setAttributName,
                                                                         retractSlidde=nameSlidde, size=0.05,
                                                                         sizeSk=0.05, subdLoft=2, smoothLoft=2,
                                                                         axisVal=[0, 0.2, 0])
                # tamponCns Foot/Hand ###
                ##names
                nameTampCns = naming.nameFormat(naming.prefixName["cons"], self.name + "End",
                                                      self.side, KeyPart[0], order=[0, 1, 2, 3], option=None)
                nameTampCnsFirst = naming.nameFormat(naming.prefixName["cons"], self.name + "First",
                                                           self.side, KeyPart[0], order=[0, 1, 2, 3], option=None)
                lstTampCns.append(nameTampCns)
                # create ###
                # tamp cns for last Elem
                matchElem = createSplineSystem["transf"][-1]
                createTampCns = custom_shape_joint.objCreate(partial(mc.spaceLocator, **{'n': nameTampCns}),
                                                           Match={"Pos": lsFkControl[-1], "Rot": lsFkControl[-1]},
                                                           fatherEl=matchElem, childEl=None,
                                                           typeFunction={"spaceLocator": {"visibility": 0}})
                mel.eval("source channelBoxCommand; CBdeleteConnection \"%s.rx\"" % createSplineSystem["sk"][-1])
                mc.parent(createSplineSystem["sk"][-1], nameTampCns)
                mc.setAttr(createSplineSystem["sk"][-1] + ".jointOrientX", 0), mc.setAttr(
                    createSplineSystem["sk"][-1] + ".jointOrientY", 0), mc.setAttr(
                    createSplineSystem["sk"][-1] + ".jointOrientZ", 0)
                # constraints switch with strecth ###
                NodeSyst.switchConstraints(partial(mc.orientConstraint, nameTampCns, createSplineSystem["sk"][-1],
                                                         **{'w': 0}),
                                           partial(mc.orientConstraint, lsFkControl[-1], createSplineSystem["sk"][-1],
                                                   **{'w': 1}),
                                           attrib=nameSwitch, attribType=nameSlidde,
                                           nameObj=createSplineSystem["sk"][-1], name=self.name + "Slidde",
                                           side=self.side, inc=KeyPart[0])
                # tamp cns for first Elem
                createTampCnsFirtst = custom_shape_joint.objCreate(self,
                                                                 partial(mc.spaceLocator, **{'n': nameTampCnsFirst}),
                                                                 Match={"Pos": createSplineSystem["sk"][0],
                                                                        "Rot": createSplineSystem["sk"][0]},
                                                                 fatherEl=recupgetBufFK[0], childEl=None,
                                                                 typeFunction={"spaceLocator": {"visibility": 0}})
                mel.eval("source channelBoxCommand; CBdeleteConnection \"%s.rx\"" % createSplineSystem["sk"][0])
                mc.parent(createSplineSystem["sk"][0], nameTampCnsFirst)
                mc.setAttr(createSplineSystem["sk"][0] + ".jointOrientX", 0), mc.setAttr(
                    createSplineSystem["sk"][0] + ".jointOrientY", 0), mc.setAttr(
                    createSplineSystem["sk"][0] + ".jointOrientZ", 0)

                ###########################################################################################################################################
                ### RETRACT SYSTEM #########################################################################
                lsDiff = []
                for k, each in enumerate(recupgetRootFK):
                    TransVal1 = mc.xform(recupgetRootFK[0], query=True, t=True, ws=True)
                    TransVal2 = mc.xform(each, query=True, t=True, ws=True)
                    diff = mat.sqrt(pow(TransVal1[0] - TransVal2[0], 2) + pow(TransVal1[1] - TransVal2[1], 2) + pow(
                        TransVal1[2] - TransVal2[2], 2))
                    lsDiff.append(diff)
                # Exp Retract ###
                ### names
                nameExp = naming.nameFormat(naming.prefixName["exp"] + "MvRetract", self.name,
                                                  self.side, KeyPart[0], order=[0, 1, 2, 3], option=None)
                expRetract = ""
                for k, each in enumerate(recupgetRootFK):
                    if self.side in "L":
                        if k == 0:
                            if self.name == "thumb":
                                exprRetractLoft = "%s.translateY = " % (each[0]) + "(%s-((%s/%s)*%s))" % (
                                0, nameSwitch + ".%s" % (nameRetract), 10.07, str(lsDiff[k + 1] / 17)) + ";\n"
                                exprRetractLoft += "%s.translateY = " % (recupgetBufFK[k][0]) + "-%s.%s/%s" % (
                                nameSwitch, nameClose, 50) + ";\n"
                                expRetract += exprRetractLoft
                            else:
                                exprRetractLoft = "%s.translateY = " % (each[0]) + "(%s-((%s/%s)*%s))" % (
                                0, nameSwitch + ".%s" % (nameRetract), 10.07, str(lsDiff[k + 1] / 5.5)) + ";\n"
                                expRetract += exprRetractLoft
                        else:
                            exprRetractLoft = "%s.translateY = " % (each[0]) + "(%s-((%s/%s)*%s))" % (
                            0, nameSwitch + ".%s" % (nameRetract), 10.07, str(lsDiff[k] - lsDiff[k - 1])) + ";\n"
                            expRetract += exprRetractLoft
                    if self.side in "R":
                        if k == 0:
                            if self.name == "thumb":
                                exprRetractLoft = "%s.translateY = " % (each[0]) + "-(%s-((%s/%s)*%s))" % (
                                0, nameSwitch + ".%s" % (nameRetract), 10.07, str(lsDiff[k + 1] / 17)) + ";\n"
                                exprRetractLoft += "%s.translateY = " % (recupgetBufFK[k][0]) + "%s.%s/%s" % (
                                nameSwitch, nameClose, 50) + ";\n"
                                expRetract += exprRetractLoft
                            else:
                                exprRetractLoft = "%s.translateY = " % (each[0]) + "-(%s-((%s/%s)*%s))" % (
                                0, nameSwitch + ".%s" % (nameRetract), 10.07, str(lsDiff[k + 1] / 5.5)) + ";\n"
                                expRetract += exprRetractLoft
                        else:
                            exprRetractLoft = "%s.translateY = " % (each[0]) + "-(%s-((%s/%s)*%s))" % (
                            0, nameSwitch + ".%s" % (nameRetract), 10.07, str(lsDiff[k] - lsDiff[k - 1])) + ";\n"
                            expRetract += exprRetractLoft
                mc.expression(s=expRetract, n=nameExp)
            else:
                nameTampCns = "no_cns"
                lstTampCns.append(nameTampCns)
                for each in recupgetSk:
                    # add to setSkin ###
                    Set.createSet(each, self.setNameType, KeyPart[0], self.setAttributName)
            """
            nameTampCns = "no_cns"
            lstTampCns.append(nameTampCns)
            ## Create Hook ######################################################################################
            ''' names '''
            nameHookGlobal = naming.nameFormat(naming.prefixName["hook"], self.name + "1", self.side,
                                                     KeyPart[0], order=[0, 1, 2, 3], option=None)
            # create ###
            createHookGlobal = custom_shape_joint.objCreate(partial(mc.group, **{'n': nameHookGlobal, 'em': True}),
                                                          Match={"Pos": createBufBaseFK, "Rot": createBufBaseFK},
                                                          fatherEl="RIG", childEl=createBufBaseFK, typeFunction=None)

            dictHook[KeyPart[0]] = createHookGlobal



        return dictRoot, dictBuf, dicBufBase, dictHook, self.DicCns, lsFkControl




###### LEG #############################################################################################
class crtToeRig(RigToe):

    def __init__(self, sidePart, nspaceRIG, numbTElement, *args):
        self.side = ''
        self.OrientJts = config.ConfigAxis.aimJointsToeL
        self.RotateOrder = config.ConfigAxis.rotateOrderToeL
        self.ElType = "El_Square";
        self.valColor = "Yellow";
        self.valColorEnd = "Yellow";
        self.valColorMaster = "RedDark"
        if sidePart in naming.chkSideLeft:
            self.side = naming.dicSide['L']
            self.valColor = "RedMedium";
            self.valColorEnd = "RedDark";
            self.valColorMaster = "Red"
        elif sidePart in naming.chkSideRight:
            self.side = naming.dicSide['R']
            self.OrientJts = config.ConfigAxis.aimJointsToeR
            self.RotateOrder = config.ConfigAxis.rotateOrderToeR
            self.valColor = "BlueMedium";
            self.valColorEnd = "BlueDark";
            self.valColorMaster = "Blue"

        self.name = "%s" % (naming.toeExtra)
        self.rotShapeIK = [0, 0, 0];
        self.rotShapeFK = [0, 0, 0];
        self.IkType = 'ikRPsolver';
        self.Prefix = naming.prefixName[0]
        self.rotShape = [90, 0, -90];
        self.valAttrAdjust = 10
        ## definir un nombre de bones
        self.numbJts = 6;
        self.valAttrAdjust = 10
        self.setNameType = naming.prefixName["skin"]
        self.setAttributName = setsLib.optionSet(self.name, self.side, self.setNameType, setAttribut=True)
    
        self.nameExtra = naming.toeExtra
        self.nameGlobal = naming.toesGlobal
        self.nameBaseGlobal = naming.toesBaseGlobal

        self.nspaceRIG = nspaceRIG
        self.nspaceTPL = 'TPL:' + nspaceRIG

        if numbTElement == 1:
            self.name = "%s" % (naming.toeThum)
        elif numbTElement == 2:
            self.name = "%s" % (naming.toePoin)
        elif numbTElement == 3:
            self.name = "%s" % (naming.toeMidd)
        elif numbTElement == 4:
            self.name = "%s" % (naming.toeRin)
        elif numbTElement == 5:
            self.name = "%s" % (naming.toePink)




    def toeRig(self, sidePart, countElement, *args):

        nbrToes = 6  # temporaire, recuperer a l'avenir un attribut stockant la valeur

        self.parent = links.getParentTPL(self.nspaceTPL + ':')[0]
        ## Inspecter si element existe
        InspectionToe = FilterGuideE.InspectE(self, crtToeRig.__init__(self, sidePart, self.nspaceRIG, countElement), self.nspaceTPL)
        ## Creation du World
        self.CreateToe = RigToe.CreateToe(self, InspectionToe, crtToeRig.__init__(self, sidePart, self.nspaceRIG, countElement), "")
        return self.CreateToe


    def toto(self, side,  concatToesRoot, concatToesBuf, concatToesBufBase, concatToesCons):
        ######### list Buf
        max_elem = max([len(d) for d in concatToesBuf])
        ### create hook and root
        self.name = "%s" % (naming.toe)
        self.recupHookToes = [];
        self.recupRootToes = []
        recupGlobalAll = []
        self.recupGlobalBaseAll = []
        #Elem = concatToesCons[1]['1'][0]
        Elem = concatToesCons[concatToesCons.keys()[0]][str(concatToesCons[concatToesCons.keys()[0]].keys()[0])][0]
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
                expSpread = "%s.rotateZ" % (pair[0]) + " = " + "rad_to_deg(" + "abs(%s.scaleX)-1)/%s" % (createCtrGlobal, inc ) + ";"
                valConcatExp += ("%s\n" % (expSpread))
                expSpread = "%s.rotateZ" % (pair[1]) + " = " + "rad_to_deg(" + "-abs(%s.scaleX)+1)/%s" % (createCtrGlobal, inc ) + ";"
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
                mc.connectAttr(createCtrGlobal+'.rotateX', concatToesBuf[dic][str(concatToesBuf[dic].keys()[0])][phal]+'.rotateX', f=True)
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
                            "if( float(%s.rotateZ)" % (
                            createCtrGlobal) + inequality + " 0)" + "\n" + "{ \n" + "%s.translateZ" % (
                                each3) + " = " + "deg_to_rad(%s)/exp(%s)"
                            % (createCtrGlobal + ".rotateZ", val) + "; \n" + "%s.rotateY" % (
                            each3) + " = " + "%s/%s" % (
                                createCtrGlobal + ".rotateZ", val) + "; \n" + "} \n")
                        expToe2 = expToe + "else \n{ \n" + "%s.translateZ" % (
                        each3) + " = " + "0" + "; \n" + "%s.rotateY" % (
                            each3) + " = " + "0" + "; \n" + "} \n"
                        valConcatExp += ("%s\n" % (expToe2))
                    elif each3 == toe[-1]:
                        expToe = ("if( float(%s.rotateZ)" % (
                            createCtrGlobal) + inequality + "0)" + "\n" + "{ \n" + "%s.translateZ" % (
                                      each3) + " = " + "0" + "; \n} \n")
                        expToe2 = expToe + "else \n{ \n" + "%s.translateZ" % (
                            each3) + " = " + "-deg_to_rad(%s)/exp(%s)" % (
                            createCtrGlobal + ".rotateZ", valInvert) + "; \n" + "%s.rotateY" % (
                            each3) + " = " + "%s/%s" % (createCtrGlobal + ".rotateZ", valInvert) + "; \n" + "} \n"
                        valConcatExp += ("%s\n" % (expToe2))
                    else:
                        expToe = ("if( float(%s.rotateZ)" % (
                            createCtrGlobal) + inequality + "0)" + "\n" + "{ \n" + "%s.translateZ" % (
                                      each3) + " = " + "deg_to_rad(%s)/exp(%s)" % (
                                      createCtrGlobal + ".rotateZ", val) + "; \n" + "%s.rotateY" % (
                                      each3) + " = " + "%s/%s" % (
                                      createCtrGlobal + ".rotateZ", val) + "; \n" + "} \n")
                        expToe2 = expToe + "else \n{ \n" + "%s.translateZ" % (
                            each3) + " = " + "-deg_to_rad(%s)/exp(%s)" % (
                            createCtrGlobal + ".rotateZ", valInvert) + "; \n" + "%s.rotateY" % (
                            each3) + " = " + "%s/%s" % (createCtrGlobal + ".rotateZ", valInvert) + "; \n" + "} \n"
                        valConcatExp += ("%s\n" % (expToe2))

        mc.expression(s="\n%s" % (valConcatExp), n=nameExpFollow)


    def ToesRigConnection(self, sidePart, *args):
        InspectionFoot = FilterGuideE.InspectE(self, CreateRig.__initFoot__(self, sidePart))
        recupCns = []
        ## recup if constraint
        for i, KeyFK in enumerate(sorted(self.DicJt.items())):
            ConsType = ConstraintObj.Constraint(self, KeyFK[1][-1])
            recupCns.append(ConsType[0])
    
        for j, each in enumerate(self.CreateFoot[6]):
            if recupCns != []:
                mc.parent(createRootGlobal[j], w=True);
                mc.parent(createBaseGlobal[j], w=True)
                mc.parent(createHookGlobal[j], each[-1][0])
                # mc.parentConstraint(each[-1][0],createHookGlobal[j])
                # mc.scaleConstraint(each[-1][0],createHookGlobal[j])
                pos = mc.xform(each[-1][0], q=True, ws=True, translation=True)
                mc.xform(createRootGlobal[j], t=pos, worldSpace=True)
                mc.parent(createRootGlobal[j], createHookGlobal[j]);
                mc.parent(createBaseGlobal[j], createHookGlobal[j])
    
            else:
                mc.warning("No_FootGuide_Constraint !!!!!!!")
