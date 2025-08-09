# coding: utf-8
__author__ = "David"
__refactor_date__ = 20180608
__refactor_author__ = "Juline"

import maya.cmds as mc
from series.llc.maya.setup.autorig.core import naming, namespace, custom, links, shape_scale, custom_shape_joint
from series.llc.maya.setup.autorig.modules.characters import config
from series.llc.maya.setup.autorig.modules.characters.base import base_rig
from series.llc.maya.setup.autorig.library import linksLib
from functools import partial
from series.llc.maya.setup.autorig.core.elements import Elements, FilterGuideE, RenameRig, inspection
from series.llc.maya.setup.autorig.library import setsLib
from series.llc.maya.setup.autorig.modules.characters.foot import foot_rig



class RigHand(object):
    def CreateHand(self, Elem, InitElem, parentTPL):
        #buildFoot = foot_rig.Rigfoot()
        buildHand = foot_rig.RigFoot.CreateFoot(self, Elem, InitElem, ['None'],  parentTPL)
        return buildHand

class crtHandRig(foot_rig.RigFoot, RigHand):
    def __init__(self, sidePart, nspaceRIG, *args):
        self.name = "%s" % (naming.han)
        self.extensionName = naming.fin
        self.side = ""
        self.RotateOrder = config.ConfigAxis.rotateOrderHandL
        self.OrientJts = config.ConfigAxis.aimJointsHandL
        self.ElType = "El_Square";
        self.valColor = "Yellow";
        self.valColorEnd = "Yellow";
        self.valColorMaster = "RedDark"
        if sidePart in naming.chkSideLeft:
            self.side = naming.dicSide["L"]
            self.valColor = "RedMedium";
            self.valColorEnd = "RedDark";
            self.valColorMaster = "Red"
        elif sidePart in naming.chkSideRight:
            self.side = naming.dicSide["R"]
            self.RotateOrder = config.ConfigAxis.rotateOrderHandR
            self.OrientJts = config.ConfigAxis.aimJointsHandR
            self.valColor = "BlueMedium";
            self.valColorEnd = "BlueDark";
            self.valColorMaster = "Blue"

        self.rotShapeIK = [0, 0, 0];
        self.rotShapeFK = [0, 0, 0];
        self.IkType = 'ikRPsolver';
        self.Prefix = naming.prefixName[0]
        ## definir un nombre de bones
        self.numbJts = 6;
        self.valAttrAdjust = 10
        self.setNameType = naming.prefixName["skin"]

        self.partTop = naming.sho
        self.partMiddle = naming.elb
        self.partDown = naming.han
        self.partDownUpper = "Hand"
        self.partMaster = naming.sho + "Base"
        self.partSlave = naming.fin
        self.partSlaveUpper = "Fingers"
        self.partDown2 = naming.handle;
        self.partDown2Upper = "Handle"
        self.followMaster = "Shoulders"
        self.followPelvis = "Pelvis"
        self.followHead = "Head"


        self.setAttributName = setsLib.optionSet(self.name, self.side, self.setNameType, setAttribut=True)
        self.nspaceTPL = 'TPL:' + nspaceRIG
        self.nspaceRIG = nspaceRIG


    def handRig(self, sidePart, *args):

        ## Inspecter si element existe
        #InspectionArm = FilterGuideE.InspectE(self, CreateRig.__initArm__(self, sidePart))
        InspectionHand = FilterGuideE.InspectE(self, crtHandRig.__init__(self, sidePart, self.nspaceRIG), self.nspaceTPL)
        self.parent = links.getParentTPL(self.nspaceTPL + ':')[0]
        namespace.setNspace(self.nspaceRIG)
        #self.CreateHand = RigFoot.CreateFoot(self, InspectionHand, CreateRig.__initHand__(self, sidePart), InspectionArm)
        self.CreateHand = RigHand.CreateHand(self, InspectionHand, crtHandRig.__init__(self, sidePart, self.nspaceRIG),self.parent)
        return self.CreateHand

    def HandRigConnection(self, sidePart, nspaceRigFather, lRigFoot, InspectionLeg, *args):
        recupCns = []
        ## recup if constraint
        for i, KeyFK in enumerate(sorted(self.DicJt.items())):
            ConsType = links.getConstraint(self, KeyFK[1][-1])
            recupCns.append(ConsType[0])
        ## constraint if obj exist
        for j, each in enumerate(lRigFoot[0]):
            if recupCns != []:
                if InspectionLeg[5][j] == "no_cns":
                    mc.parentConstraint(InspectionLeg[0][j], each)
                else:
                    custom_shape_joint.objMatch(source=InspectionLeg[0][j], target=InspectionLeg[5][j], father=None, child=None)
                    mc.parentConstraint(InspectionLeg[5][j], each)
                    mc.parent(InspectionLeg[6][0],lRigFoot[6][j][0][0])  ###############################################
                mc.scaleConstraint(InspectionLeg[1][j], each)
            else:
                mc.warning("No_Guide_Constraint !!!!!!!")

        ## parent ikHandle in FootRoll System
        self.valAttrAdjust = 10
        for k, each in enumerate(lRigFoot[2]):
            ''' names '''
            nameExpRoll = naming.nameFormat(naming.prefixName["exp"], naming.han + "Roll", self.side,
                                            k + 1, order=[0, 1, 2, 3], option=None)
            nameExpRoll2 = naming.nameFormat(naming.prefixName["exp"], naming.han + "Roll2", self.side,
                                             k + 1, order=[0, 1, 2, 3], option=None)
            nameExpStomp = naming.nameFormat(naming.prefixName["exp"], naming.han + "Stomp", self.side,
                                             k + 1, order=[0, 1, 2, 3], option=None)
            #nameExpIKBlend = naming.nameFormat(naming.prefixName["exp"], naming.han + "IKBlend", self.side, k + 1, order=[0, 1, 2, 3], option=None)

            if recupCns != []:
                val1 = ""
                val2 = "-"
                if self.side in naming.chkSideRight:
                    val1 = "-"
                    val2 = ""

                mc.parent(InspectionLeg[3][k], each[1])
                mc.parent(lRigFoot[10][k], InspectionLeg[1][k])
                mc.parent(lRigFoot[3][k][0], lRigFoot[10][k])
                mc.parent(lRigFoot[13][k], InspectionLeg[1][k])

                ## connection Attributs
                ExpressionToes = ("%s.rotateZ" % (each[-1]) + " = %s(%s/%s)*90" % (
                    val2, InspectionLeg[1][k] + ".%sRoll" %(self.partSlave),self.valAttrAdjust)+";\n")
                ExpressionToes2 = ("%s.rotateX" % (each[-1]) + " = (%s/%s)*90" % (
                    InspectionLeg[1][k] + ".%sPivot" % (self.partSlave), self.valAttrAdjust) + ";\n")
                ExpressionHell = ("%s.rotateX" % (each[0]) + " = (%s/%s)*90" % (
                    InspectionLeg[1][k] + ".%sRoll" % (self.partDown2), self.valAttrAdjust) + ";\n")
                ExpressionBallPivot = ("%s.rotateX" % (lRigFoot[3][k][-2]) + " = (%s/%s)*90" % (
                    InspectionLeg[1][k] + ".ballPivot", self.valAttrAdjust) + ";\n")

                expBankA1 = ("if( -float(%s.bank)" % (InspectionLeg[1][k]) + " >= 0)" + "\n" + "{ \n" + "%s.rotateY" % (
                    lRigFoot[4][k][0]) + " = " + "%s(float(%s.bank)/%s)*90" % (
                                 val1, InspectionLeg[1][k], self.valAttrAdjust) + ";\n} \n")
                expBankA2 = expBankA1 + "else \n{ \n" + "%s.rotateY" % (lRigFoot[4][k][0]) + " = " + "0" + "; \n} \n"
                expBankB1 = ("if( float(%s.bank)" % (InspectionLeg[1][k]) + " >= 0)" + "\n" + "{ \n" + "%s.rotateY" % (
                    lRigFoot[4][k][1]) + " = " + "%s(float(%s.bank)/%s)*90" % (
                                 val1, InspectionLeg[1][k], self.valAttrAdjust) + ";\n} \n")
                expBankB2 = expBankB1 + "else \n{ \n" + "%s.rotateY" % (lRigFoot[4][k][1]) + " = " + "0" + "; \n} \n"

                expFootRollA1 = (
                    "if( float(%s.%sRoll)" % (
                    InspectionLeg[1][k], self.partDown) + " <= 0)" + "\n" + "{ \n" + "%s.rotateZ" % (
                        lRigFoot[2][k][0]) + " = " + "%s(float(%s.%sRoll)/%s)*90" % (
                        val2, InspectionLeg[1][k], self.partDown, self.valAttrAdjust) + ";\n} \n")
                expFootRollA2 = expFootRollA1 + "else \n{ \n" + "%s.rotateZ" % (
                    lRigFoot[2][k][0]) + " = " + "0" + "; \n} \n"

                valConcat = ""
                for l, each in enumerate(lRigFoot[2][k][1:-1]):
                    expFootRollB1 = ("if( float(%s.%sRoll)" % (
                        InspectionLeg[1][k], self.partDown) + " >= 0)" + "\n" + "{ \n" + "%s.rotateZ" % (
                                         each) + " = " + "%s(float(%s.%sRoll)/%s)*90" % (
                                         val2, InspectionLeg[1][k], self.partDown, self.valAttrAdjust) + ";\n} \n")
                    expFootRollB2 = expFootRollB1 + "else \n{ \n" + "%s.rotateZ" % (each) + " = " + "0" + "; \n} \n"
                    valConcat += ("%s\n" % (expFootRollB2))
                mc.expression(s="\n%s\n%s\n%s\n%s\n%s\n%s\n%s\n%s" % (
                    ExpressionToes, ExpressionToes2, ExpressionHell, ExpressionBallPivot, expBankA2, expBankB2,
                    expFootRollA2,
                    valConcat), n=nameExpRoll)
                # parent shape switch
                for each2 in lRigFoot[6][k]:
                    for each3 in each2:
                        mc.parent(lRigFoot[4][k], each3, s=True, add=True)

                # expression to  bfHandRoll
                valConcatExp = ""

                for l, BufElem in enumerate(lRigFoot[7][k][1:]):
                    for each in BufElem:
                        val = "%s" % (mc.getAttr(lRigFoot[9][0][0] + ".rotateY"))
                        if val == "%s" % (-90.0) or val == "%s" % (0):
                            val2 = "-";
                            string1 = "Z"
                        else:
                            val2 = "";
                            string1 = "X"
                        expBfFootRollPart2 = "%s.rotateX" % (
                            lRigFoot[8][k][l + 1:][0][0]) + " = " + "-(float(%s.ballRoll)/%s)*90" % (
                            InspectionLeg[1][k], self.valAttrAdjust) + ";\n"
                        valConcatExp += ("%s\n" % (expBfFootRollPart2))

                mc.expression(s="\n%s" % (valConcatExp), n=nameExpRoll2)

                concat = ""
                # stomp system
                ExpressionStompPart1 = ("%s.scaleX" % (lRigFoot[11][k]) + " = 1-(float(%s/12.5))" % (
                    InspectionLeg[1][k] + ".stomp") + ";\n")
                ExpressionStompPart2 = ("%s.scaleY" % (lRigFoot[11][k]) + " = 1+(float(%s/25))" % (
                    InspectionLeg[1][k] + ".stomp") + ";\n")
                ExpressionStompPart3 = ("%s.scaleZ" % (lRigFoot[11][k]) + " = 1+(float(%s/25))" % (
                    InspectionLeg[1][k] + ".stomp") + ";\n")
                concat += "%s%s%s\n" % (ExpressionStompPart1, ExpressionStompPart2, ExpressionStompPart3)
                ExpressionStompPart1 = ("%s.scaleX" % (lRigFoot[10][k]) + " = 1-(float(%s/12.5))" % (
                    InspectionLeg[1][k] + ".stomp") + ";\n")
                ExpressionStompPart2 = ("%s.scaleY" % (lRigFoot[10][k]) + " = 1+(float(%s/25))" % (
                    InspectionLeg[1][k] + ".stomp") + ";\n")
                ExpressionStompPart3 = ("%s.scaleZ" % (lRigFoot[10][k]) + " = 1+(float(%s/25))" % (
                    InspectionLeg[1][k] + ".stomp") + ";\n")
                concat += "%s%s%s" % (ExpressionStompPart1, ExpressionStompPart2, ExpressionStompPart3)

                ExpressionStompTranslateIk = ("%s.translateX" % (lRigFoot[12][k]) + " = %sabs((float(%s*90)))" % (
                    val2, InspectionLeg[1][k] + ".stomp") + ";\n")
                concat += "%s" % (ExpressionStompTranslateIk)

                mc.expression(s="%s" % (concat), n=nameExpStomp)

            else:
                mc.warning("No_Guide_Constraint !!!!!!!")

            # connect IkBlend with Ctr IK
            mDLBlend = mc.listConnections(InspectionLeg[4][k] + '.ikBlend', d=True, s=False, plugs=False)[1]
            cndBlend = mc.createNode('condition', n='cnd_ikBlend')
            mc.setAttr(cndBlend+'.secondTerm', 1)
            mc.setAttr(cndBlend + '.operation', 0)
            mc.setAttr(cndBlend + '.colorIfTrueR', 1)
            mc.setAttr(cndBlend + '.colorIfFalseR', 0)
            mc.connectAttr(mDLBlend + '.output', cndBlend + '.firstTerm')
            mc.connectAttr(cndBlend + '.outColorR', lRigFoot[12][k] + '.ikBlend')
            mc.connectAttr(cndBlend + '.outColorR', lRigFoot[14][k] + '.ikBlend')
            for ik in lRigFoot[1][k]:
                mc.connectAttr(cndBlend + '.outColorR', ik + '.ikBlend')
            """
            valConcatExpr = ""
            for each in lRigFoot[1][k]:
                ExpressionIKBlend = ("%s.ikBlend" % (each) + " = " + "(%s/%s)" % (
                    InspectionLeg[4][k] + ".ikBlend", self.valAttrAdjust) + ";\n")
                ExpressionIKBlendStomp = ("%s.ikBlend" % (lRigFoot[12][k]) + " = " + "(%s/%s)" % (
                    InspectionLeg[4][k] + ".ikBlend", self.valAttrAdjust) + ";\n")
                ExpressionIKBlendPolV = ("%s.ikBlend" % (lRigFoot[14][k]) + " = " + "(%s/%s)" % (
                    InspectionLeg[4][k] + ".ikBlend", self.valAttrAdjust) + ";\n")
                valConcatExpr += ("%s\n%s%s\n" % (ExpressionIKBlend, ExpressionIKBlendStomp, ExpressionIKBlendPolV))
            mc.expression(s="\n%s\n%s" % (ExpressionIKBlend, valConcatExpr), n=nameExpIKBlend)
            """