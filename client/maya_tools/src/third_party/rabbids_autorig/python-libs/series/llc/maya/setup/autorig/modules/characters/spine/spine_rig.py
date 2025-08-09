# coding: utf-8
__author__ = "David"
__refactor_date__ = 20180608
__refactor_author__ = "Juline"

import maya.cmds as mc

from functools import partial

from series.llc.maya.setup.autorig.core import naming, namespace, custom, links, custom_shape_joint
from series.llc.maya.setup.autorig.modules.characters import config
from series.llc.maya.setup.autorig.modules.characters.base import base_rig
from series.llc.maya.setup.autorig.library import linksLib, setsLib, rigLib, checkerLib
from series.llc.maya.setup.autorig.core.elements import Elements, FilterGuideE, RenameRig, inspection


class RigSpine(object):
    def CreateSpine(self, Elem, InitElem, parentTPL):
        dicBuf = {};
        dicSk = {}
        lCtrl = []
        # Note( Elem contient DicFK et DicIK)
        for i, KeyPart in enumerate(sorted(self.DicJt.items())):
            ## creation shape pour Attribut
            nCtrlSwitchs = naming.nameFormat(naming.prefixName["c"], self.name + "Switch", self.side,
                                                 KeyPart[0], order=[0, 1, 2, 3], option=None)
            nRootSwitchs = naming.nameFormat(naming.prefixName["root"], self.name + "Switch",
                                                     self.side, KeyPart[0], order=[0, 1, 2, 3], option=None)

            ctrlSwitchs = mc.createNode("nurbsCurve", n=nCtrlSwitchs)
            lCtrl.append(ctrlSwitchs)
            father = mc.listRelatives(ctrlSwitchs, p=True)
            rootSwitchs = mc.rename(father, nRootSwitchs)

            ## ajouter un attribut au dernier element de la selection
            mc.addAttr(ctrlSwitchs, ln="stretch", at="double", min=0, max=10, dv=0);
            mc.setAttr(ctrlSwitchs + ".stretch", e=True, k=True)
            mc.addAttr(ctrlSwitchs, ln="squash", at="double", min=-10, max=10, dv=0);
            mc.setAttr(ctrlSwitchs + ".squash", e=True, k=True)
            mc.addAttr(ctrlSwitchs, ln="slide", at="double", min=0, max=10, dv=5);
            mc.setAttr(ctrlSwitchs + ".slide", e=True, k=True)
            ## Hidde Base Attributs Shape
            custom_shape_joint.HiddeAttributShape(rootSwitchs)
            ## recup position et rotateOrder des jts
            positions = [mc.xform(each, q=True, ws=True, translation=True) for each in KeyPart[1]]
            rotations = [mc.xform(each, q=True, ws=True, ro=True) for each in KeyPart[1]]

            if len(KeyPart[1]) <= 2:
                degres = 1
                numbJtsLen = len(KeyPart[1]) + 1
            elif len(KeyPart[1]) == 3:
                degres = 2
                numbJtsLen = len(KeyPart[1])
            else:
                degres = 3
                numbJtsLen = len(KeyPart[1]) - 1

            ## creer une curve rig
            nCurveSpline = naming.nameFormat(naming.prefixName["cv"], self.name, self.side, KeyPart[0],
                                    order=[0, 1, 2, 3], option=None)

            curveSpline = mc.curve(n=nCurveSpline, p=positions, d=degres)

            ## ajouter 2 points sur la curve
            #numbJtsLen = len(KeyPart[1]) - 1
            mc.rebuildCurve(curveSpline, ch=0, rpo=1, rt=0, end=1, kr=1, kcp=0, kep=1, kt=0, s=numbJtsLen, d=degres, tol=0.01)
            ## recuperer les points de la curves sauf les 2 premiers et les deux derniers
            selShape = mc.listRelatives(curveSpline, s=True)[0]

            recCv = mc.ls(selShape + '.cv[*]', fl=True)
            ## ajuster les points par rapport aux Ctrs
            for i, each in enumerate(recCv[2:-2]):
                mc.move(positions[1:-1][i][0], positions[1:-1][i][1], positions[1:-1][i][2], each)

            ## creer un curve info pour obtenir la longueur de la curve
            nArclen = naming.nameFormat("cInfo_01_" + naming.prefixName["cv"], self.name, self.side, KeyPart[0],
                                    order=[0, 1, 2, 3], option=None)
            arclen = mc.arclen(curveSpline, ch=True)
            newNameArclen = mc.rename(arclen, nArclen)
            ## recuperer la longueur de la curve
            curvLen = mc.getAttr(newNameArclen + ".arcLength")

            #####################################################################################################################################
            # variable pour calculer la difference entre le nombre total de la longueur des treads et la longueur de la curve
            tread = (curvLen / self.numbJts)
            ## creation transfom sur curve
            numb = self.numbJts + 1;
            count = 0
            recupTransf = [];
            recupPointOnCurveI = [];
            recupParameterAlongCurve = []
            for each in range(numb):
                createSystCurve = linksLib.ConnectCurve(curvLen, tread, numb, count, self.name, KeyPart[0],
                                                        curveSpline, self.side)
                count += 1
                recupTransf.append(createSystCurve[0]);
                recupPointOnCurveI.append(createSystCurve[1]);
                recupParameterAlongCurve.append(createSystCurve[2])

            ################################# create Distance Dimension ##############################################
            # creer un group No Touch
            nNoTouch = naming.nameFormat("NoTouch", self.name, self.side, KeyPart[0], order=[0, 1, 2, 3],
                                                  option=None)
            GrpNoTouch = custom_shape_joint.objCreate(partial(mc.group, **{'n': nNoTouch, 'em': True}),
                                                    Match=None, fatherEl=None, childEl=None,
                                                    typeFunction={"group": {"visibility": 0}})


            ## Distance Dimension
            if len(recupPointOnCurveI) < 2:
                mc.warning("Select Minimun Two Elements :)")
            else:
                # creation Distance Dimension
                recupDistanceDim = [mc.distanceDimension(sp=(0, 0, 0), ep=(0, 0, 0)) for i, eachE in
                                    enumerate(recupPointOnCurveI[:-1])]
                [mc.setAttr(eachE + ".visibility", 0) for i, eachE in enumerate(recupDistanceDim)]
                # connection
                delLoc = []
                for i, eachE in enumerate(recupPointOnCurveI[:-1]):
                    delLoc= mc.listConnections("%s.startPoint" % (recupDistanceDim[i]), s=True, d=False)
                    mc.connectAttr("%s.position" % (recupPointOnCurveI[i]), "%s.startPoint" % (recupDistanceDim[i]),
                                   force=True)
                    mc.connectAttr("%s.position" % (recupPointOnCurveI[i + 1]), "%s.endPoint" % (recupDistanceDim[i]),
                                   force=True)
                mc.delete(delLoc)


            ################################################  HOOK   ##################################################
            #parent = namespace.getNodeName(parentRIG)
            #createHookSpine = custom_shape_joint.GrpEmpty(parentTPL, "hook_%s_%s" % (self.name, KeyPart[0]))
            #createHookSpine = custom_shape_joint.GrpEmpty(parentRIG, 'hook_%s' (self.name))
            parentRIG = links.getParentRIG(parentTPL)
            createHookSpine = linksLib.crtHook(parentRIG)



            ################################################         COG         ##################################################
            # creer le Ctr cog de la colonne
            ''' names '''
            if self.name == "spine":
                nameCog = naming.nameFormat(naming.prefixName["c"], naming.cog, self.side, KeyPart[0],
                                                  order=[0, 1, 2, 3], option=None)
                nameCogRoot = naming.nameFormat(naming.prefixName["root"], naming.cog, self.side,
                                                      KeyPart[0], order=[0, 1, 2, 3], option=None)
            elif self.name == "neck":
                nameCog = naming.nameFormat(naming.prefixName["c"], self.name, self.side, KeyPart[0],
                                                  order=[0, 1, 2, 3], option=None)
                nameCogRoot = naming.nameFormat(naming.prefixName["root"], self.name, self.side,
                                                      KeyPart[0], order=[0, 1, 2, 3], option=None)

            GrpCog = custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameCogRoot}),
                                                  Match={"Pos": self.DicFK[KeyPart[0]][-1],"Rot": self.DicFK[KeyPart[0]][-1]},fatherEl=createHookSpine, childEl=None,
                                                  typeFunction={"joint": {"drawStyle": 2}})
            ctrCog = custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameCog}),
                                                  Match={"Pos": self.DicFK[KeyPart[0]][-1],"Rot": self.DicFK[KeyPart[0]][-1]}, fatherEl=GrpCog, childEl=None,
                                                  typeFunction={"joint": {"radius": 1, "drawStyle": 0, "overrideEnabled": 0, "overrideDisplayType": 0}})
            lCtrl.append(ctrCog)

            custom_shape_joint.FusionJointShape(self.DicFK[KeyPart[0]][-1], ctrCog, self.sizeCog, "El_Circle", self.valColorEnd, self.rotShapeFK)
            mc.setAttr(ctrCog + ".rotateOrder", self.RotateOrder.values()[0], l=False, k=True)



            #################################### create Ctrs IK ############################################################################
            ''' names '''
            if self.name == "spine":
                nameDownIk = naming.nameFormat(naming.prefixName["c"], "pelvisIK", self.side,
                                                     KeyPart[0], order=[0, 1, 2, 3], option=None)
                nameDownIkRoot = naming.nameFormat(naming.prefixName["root"], "pelvisIK", self.side,
                                                         KeyPart[0], order=[0, 1, 2, 3], option=None)
            elif self.name == "neck":
                nameDownIk = naming.nameFormat(naming.prefixName["c"], "baseNeckIK", self.side,
                                                     KeyPart[0], order=[0, 1, 2, 3], option=None)
                nameDownIkRoot = naming.nameFormat(naming.prefixName["root"], "baseNeckIK", self.side,
                                                         KeyPart[0], order=[0, 1, 2, 3], option=None)
            nameTopIk = naming.nameFormat(naming.prefixName["c"], self.name + "IK", self.side, KeyPart[0], order=[0, 1, 2, 3], option=None)
            nameTopIkRoot = naming.nameFormat(naming.prefixName["root"], self.name + "IK", self.side, KeyPart[0], order=[0, 1, 2, 3], option=None)

            # create ###
            downIK = custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameDownIk}),
                                                Match={"Pos": self.DicFK[KeyPart[0]][0],
                                                       "Rot": self.DicFK[KeyPart[0]][0]}, fatherEl=None, childEl=None,
                                                typeFunction="joint")
            lCtrl.append(downIK)

            custom_shape_joint.FusionJointShape(self.DicFK[KeyPart[0]][0], downIK, self.sizeIk, "El_Square",
                                              self.valColor, self.rotShapeIK)
            CreateGroupPelvisIK = custom_shape_joint.objCreate(partial(mc.group, **{'n': nameDownIkRoot, 'em': True}),
                                                             Match={"Pos": self.DicFK[KeyPart[0]][0],"Rot": self.DicFK[KeyPart[0]][0]},
                                                               fatherEl=None, childEl=downIK, typeFunction=None)
            topIK = custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameTopIk}),
                                               Match={"Pos": self.DicFK[KeyPart[0]][-2],
                                                      "Rot": self.DicFK[KeyPart[0]][-2]}, fatherEl=None, childEl=None,
                                               typeFunction="joint")
            lCtrl.append(topIK)
            custom_shape_joint.FusionJointShape(self.DicFK[KeyPart[0]][-2], topIK, self.sizeIk, "El_Square",
                                              self.valColor, self.rotShapeIK)
            CreateGroupSpineIK = custom_shape_joint.objCreate(partial(mc.group, **{'n': nameTopIkRoot, 'em': True}),
                                                            Match={"Pos": self.DicFK[KeyPart[0]][-2],
                                                                   "Rot": self.DicFK[KeyPart[0]][-2]}, fatherEl=None,
                                                            childEl=topIK, typeFunction=None)
            mc.setAttr(downIK + ".rotateOrder", self.RotateOrder.values()[0], l=False, k=True)
            mc.setAttr(topIK + ".rotateOrder", self.RotateOrder.values()[0], l=False, k=True)
            # Adjust shapeAttribut avec Ctrs IK ###
            mc.parent(ctrlSwitchs, downIK, s=True, add=True)
            mc.parent(ctrlSwitchs, topIK, s=True, add=True)
            # Get Rot world Ik for start and end spine ###
            getRotDownIk = mc.xform(downIK, q=True, ws=True, ro=True)
            getRotTopIk = mc.xform(topIK, q=True, ws=True, ro=True)



            #################################### Joint ############################################################################
            valDist = [mc.getAttr(eachDist + ".distance") for i, eachDist in enumerate(recupDistanceDim)]

            ## creer joints
            mc.select(cl=True);
            lsBufJts = []
            for i, eachTrans in enumerate(recupTransf):
                # names ###
                nameBufJt = naming.nameFormat(naming.prefixName["buf"], self.name + str(i + 1),
                                                    self.side, KeyPart[0], order=[0, 1, 2, 3], option=None)
                positions2 = mc.xform(eachTrans, q=True, ws=True, translation=True)
                rotations2 = mc.xform(eachTrans, q=True, ws=True, ro=True)
                getJoints = mc.joint(n=nameBufJt, p=positions2, o=(rotations2[0], rotations2[1], rotations2[2]))
                lsBufJts.append(getJoints)
            ## ajuster orientation des joints
            for each in lsBufJts[:-1]:
                mc.joint(each, e=True, oj="yxz", sao="xup")

            ## ajuster rotation last element
            mc.setAttr(lsBufJts[-1] + ".jointOrientX", 0)
            mc.setAttr(lsBufJts[-1] + ".jointOrientY", 0)
            mc.setAttr(lsBufJts[-1] + ".jointOrientZ", 0)
            dicBuf["bufJts"] = lsBufJts

            ## create o_jt Top for orientation with stretch or not ########################################################################################
            # names ###
            nameOJt = naming.nameFormat(naming.prefixName["o"], self.name, self.side, KeyPart[0],
                                              order=[0, 1, 2, 3], option=None)
            nameTampOJt = naming.nameFormat(naming.prefixName["cnsO"], self.name, self.side,
                                                  KeyPart[0], order=[0, 1, 2, 3], option=None)
            # create ###
            createOjt = custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameOJt}),
                                                   Match={"Pos": topIK, "Rot": topIK}, fatherEl=lsBufJts[-1],
                                                   childEl=None, typeFunction={"joint": {"drawStyle": 2}})

            createTampOjt = custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameTampOJt}),
                                                       Match={"Pos": topIK, "Rot": topIK},
                                                       fatherEl=lsBufJts[-1], childEl=None,
                                                       typeFunction={"joint": {"drawStyle": 2}})

            ## create sk_Skin
            mc.select(cl=True);

            lsSk = []
            for i, eachTrans in enumerate(recupTransf):
                nameSk = naming.nameFormat(naming.prefixName["sk"],self.name+str(i+1),self.side,KeyPart[0],order=[0,1,2,3],option=None)

                positions2 = mc.xform(eachTrans, q=True, ws=True, translation=True)
                rotations2 = mc.xform(eachTrans, q=True, ws=True, ro=True)
                getJointsSk = mc.joint(n=nameSk, p=positions2, o=(rotations2[0], rotations2[1], rotations2[2]))
                #print self.nspaceRIG+':'+self.setAttributName
                setsLib.createSet(getJointsSk, self.setNameType, KeyPart[0], self.nspaceRIG+':',self.setAttributName)
                lsSk.append(getJointsSk)
            dicSk["sk"] = lsSk

            ## ajuster orientation des joints
            for each in lsSk[:-1]:
                mc.joint(each, e=True, oj="yxz", sao="xup")

            ## ajuster rotation last element
            mc.setAttr(lsSk[-1] + ".jointOrientX", 0)
            mc.setAttr(lsSk[-1] + ".jointOrientY", 0)
            mc.setAttr(lsSk[-1] + ".jointOrientZ", 0)
            ## ajuster les limites du scale
            for each in lsSk:
                mc.transformLimits(each, sx=(0.1, 1), esx=(1, 0));
                mc.transformLimits(each, sy=(0.1, 1), esy=(1, 0));
                mc.transformLimits(each, sz=(0.1, 1), esz=(1, 0))
            ## supprimer les transfs
            for each in recupTransf:
                mc.delete(each)

            # parent sk and parent last sk in o_jt ###
            for i, eachJtSk in enumerate(lsSk):
                mc.parent(eachJtSk, lsBufJts[i])
            mc.parent(lsSk[-1], createOjt)
            mc.connectAttr(createHookSpine + '.scale', lsSk[-1] + '.scale')

            ## Creation qui recoit l IkHandle ##############################
            linksLib.switchConstraints(partial(mc.orientConstraint,topIK,createOjt,**{'w':0}),partial(mc.orientConstraint,createTampOjt,createOjt,**{'w':1}),attrib=ctrlSwitchs,attribType="stretch",nameObj=createOjt,name=naming.spine,side=self.side,inc=KeyPart[0])

            ''' names '''
            nameIkHandleSpine = naming.nameFormat("ikHandle", self.name + str(1), self.side, KeyPart[0],
                                                        order=[0, 1, 2, 3], option=None)
            nameIkHandleSpineRoot = naming.nameFormat("ikHandleRoot", self.name + str(1), self.side,
                                                            KeyPart[0], order=[0, 1, 2, 3], option=None)
            nameGrpJts = naming.nameFormat("rootJoint", self.name + str(1), self.side, KeyPart[0],
                                                 order=[0, 1, 2, 3], option=None)
            nameStart = naming.nameFormat("start", self.name + str(1), self.side, KeyPart[0],
                                                order=[0, 1, 2, 3], option=None)
            nameEnd = naming.nameFormat("end", self.name + str(1), self.side, KeyPart[0],
                                              order=[0, 1, 2, 3], option=None)
            nameGrpDuplJts = naming.nameFormat("bpm", self.name + naming.prefixName["cv"], self.side,
                                                     KeyPart[0], order=[0, 1, 2, 3], option=None)
            nameExpTwistIk = naming.nameFormat(naming.prefixName["exp"], "TwistIk" + self.name,
                                                     self.side, KeyPart[0], order=[0, 1, 2, 3], option=None)

            # create ###
            ikHandleSpine = custom_shape_joint.objCreate(partial(mc.ikHandle,
                                                                     **{'n': nameIkHandleSpine, 'sj': lsBufJts[0],
                                                                        'ee': lsBufJts[-1], 'sol': 'ikSplineSolver',
                                                                        'c': curveSpline, 'fj': False, 'ccv': False,
                                                                        'scv': True}), Match=None, fatherEl=None,
                                                       childEl=None, typeFunction=None)
            GrpIkHandleSpine = custom_shape_joint.objCreate(partial(mc.group, **{'n': nameIkHandleSpineRoot, 'em': True}),
                                                          Match={"Pos": ikHandleSpine, "Rot": ikHandleSpine},
                                                          fatherEl=None, childEl=ikHandleSpine, typeFunction=None)



            # parentage curve avec createHookSpine
            mc.parent(curveSpline, createHookSpine)
            mc.select(cl=True)
            GrpRecupgetJoints = custom_shape_joint.objCreate(partial(mc.joint, **{'n':nameGrpJts}), Match={"Pos":self.DicFK[KeyPart[0]][0],"Rot":self.DicFK[KeyPart[0]][0]}, fatherEl=ctrCog, childEl=lsBufJts[0],typeFunction=None)
            mc.setAttr(GrpRecupgetJoints + ".rotateOrder", 3, l=False, k=True)
            mc.setAttr(GrpRecupgetJoints + ".segmentScaleCompensate", 0)
            mc.setAttr(GrpRecupgetJoints + ".inheritsTransform", 0)
            mc.setAttr(GrpRecupgetJoints + ".jointOrientX", 0)
            mc.setAttr(GrpRecupgetJoints + ".jointOrientY",0)
            mc.setAttr(GrpRecupgetJoints + ".jointOrientZ", 0)

            ## Duplication Joints pour skinner la curve
            mc.select(cl=True)
            groupDupliJts = mc.group(n=nameGrpDuplJts, em=True)
            JtsRoot = custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameStart}),
                                                 Match={"Pos": self.DicFK[KeyPart[0]][0],
                                                        "Rot": self.DicFK[KeyPart[0]][0]}, fatherEl=groupDupliJts,
                                                 childEl=None, typeFunction="joint")
            mc.setAttr(JtsRoot + ".rotateOrder", 3, l=False, k=True)
            rotationsDownIK = mc.xform(self.DicFK[KeyPart[0]][0], q=True, ws=True, ro=True)
            JtsEnd = mc.joint(n=nameEnd, p=positions[-1], roo="xzy",
                              o=(rotationsDownIK[0], rotationsDownIK[1], rotationsDownIK[2]))
            mc.parent(JtsEnd, groupDupliJts)
            # adjust Rotation End and Start ###
            mc.xform(JtsRoot, ro=getRotDownIk, worldSpace=True)
            mc.xform(JtsEnd, ro=getRotTopIk, worldSpace=True)

            ########################################################################################################################

            ########### Skinner la curve ########################################################################################
            skinCurveJoints = mc.skinCluster((downIK, topIK), curveSpline, tsb=True, mi=2)
            ## recuperer la liste des cv d'une curve
            selShape = mc.listRelatives(curveSpline, s=True)[0]
            recCv = mc.ls(selShape + '.cv[*]', fl=True);
            lenCv = len(recCv[1:-1]) - 1
            ## return skin cluster
            ListHist = mc.listHistory(curveSpline, pdo=True)
            SkinCluster = mc.ls(ListHist, type="skinCluster")
            ## return joints skinClusters et reordonner la liste
            jtInfluence = mc.skinCluster(recCv, query=True, inf=True);  # reOrdjtInfluence = jtInfluence.sort()
            ## modifier valeurs de skin
            for i, each in enumerate(recCv[2:-2]):
                val = round(abs(-i / float(lenCv)), 4)
                valInfluencJt = mc.skinPercent(SkinCluster[0], each, transform=jtInfluence[0],
                                               query=True)  # return influence Jt 0
                applyNewInfluence = mc.skinPercent(SkinCluster[0], each, r=False,
                                                   transformValue=(jtInfluence[1], val))  # apply influence Jt 1
            ## ajustement specifique si 2 points sur le milieu de la curve  (sans les 2 premiers et 2 dernier points de la curve
            if len(recCv[2:-2]) == 2:
                mc.skinPercent(SkinCluster[0], recCv[2], r=False, transformValue=(jtInfluence[1], 0.25))
                mc.skinPercent(SkinCluster[0], recCv[-3], r=False, transformValue=(jtInfluence[1], 0.75))
            else:
                pass
            ## compenser la curve avec son skin
            mc.connectAttr(JtsRoot + ".worldInverseMatrix[0]", (skinCurveJoints[0] + ".bindPreMatrix[0]"))
            mc.connectAttr(JtsEnd + ".worldInverseMatrix[0]", (skinCurveJoints[0] + ".bindPreMatrix[1]"))
            ## compenser la curve avec son skin
            mc.connectAttr(curveSpline + ".worldMatrix[0]", (skinCurveJoints[0] + ".geomMatrix"))

            ################################################################################################################################

            ############################################################################################################################

            ## custom advanced twist control
            ## creation ctr FK
            lsFkControl = [];
            lsFkRoot = []
            if len(KeyPart[1]) > 2:
                for i, ElemFK in enumerate(self.DicFK[KeyPart[0]][1:-2]):
                    # names ###
                    nameFkRoot = naming.nameFormat(naming.prefixName["root"], self.name + str(i + 1),
                                                         self.side, KeyPart[0], order=[0, 1, 2, 3], option=None)
                    nameFk = naming.nameFormat(naming.prefixName["c"], self.name + str(i + 1),
                                                     self.side, KeyPart[0], order=[0, 1, 2, 3], option=None)
                    # create ###               
                    CreateRootFK = custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameFkRoot}),
                                                              Match={"Pos": ElemFK, "Rot": ElemFK}, fatherEl=None,
                                                              childEl=None, typeFunction="joint")
                    createFk = custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameFk}),
                                                          Match={"Pos": ElemFK, "Rot": ElemFK}, fatherEl=CreateRootFK,
                                                          childEl=None, typeFunction={"joint": {"drawStyle": 2}})
                    lCtrl.append(createFk)
                    custom_shape_joint.FusionJointShape(ElemFK, createFk, self.sizeFk, "El_Circle",
                                                      self.valColorEnd, self.rotShapeFK)
                    mc.setAttr(CreateRootFK + ".rotateOrder", self.RotateOrder.values()[0], l=False, k=True)
                    mc.setAttr(createFk + ".rotateOrder", self.RotateOrder.values()[0], l=False, k=True)
                    ## Ajouter shapeAttribut avec Ctrs FK ###
                    mc.parent(ctrlSwitchs, createFk, s=True, add=True)
                    lsFkControl.append(createFk);
                    lsFkRoot.append(CreateRootFK)
                # Parent fks between them ###
                for i, each in enumerate(lsFkRoot[1:]):
                    mc.parent(lsFkRoot[i + 1], lsFkControl[i])
                mc.setAttr(lsFkRoot[0] + ".segmentScaleCompensate", 0)
                # create add Fk in pelvis ###
                if self.name == "spine":
                    # names ###
                    nameAddFkRoot = naming.nameFormat(naming.prefixName["root"], self.name + "Dn",
                                                            self.side, KeyPart[0], order=[0, 1, 2, 3], option=None)
                    nameAddFk = naming.nameFormat(naming.prefixName["c"], self.name + "Dn", self.side,
                                                        KeyPart[0], order=[0, 1, 2, 3], option=None)

                    # create ###                
                    createAddRootFK = custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameAddFkRoot}),
                                                                 Match={"Pos": downIK, "Rot": downIK},
                                                                 fatherEl=None, childEl=None,
                                                                 typeFunction={"joint": {"drawStyle": 2}})

                    createAddFk = custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameAddFk}),
                                                             Match={"Pos": downIK, "Rot": downIK},
                                                             fatherEl=createAddRootFK, childEl=None,
                                                             typeFunction={"joint": {"drawStyle": 2}})
                    lCtrl.append(createAddFk)
                    custom_shape_joint.FusionJointShape(ElemFK, createAddFk, self.sizeFk, "El_Circle",
                                                      self.valColorEnd, self.rotShapeFK)
                    mc.setAttr(createAddRootFK + ".rotateOrder", self.RotateOrder.values()[0], l=False, k=True)
                    mc.setAttr(createAddFk + ".rotateOrder", self.RotateOrder.values()[0], l=False, k=True)
                    # Add shapeAttribut with Ctrs FK ###
                    mc.parent(ctrlSwitchs, createAddFk, s=True, add=True)
                    mc.parent(createAddRootFK, downIK)
                    # parentConstraint first sk to nameAddFk ###
                    mc.parentConstraint(createAddRootFK, lsSk[0])
                else:
                    pass
            else:
                pass
            ### visibility Rig Elements ###
            for each in lsSk:
                custom.VisibJts(2, each)
            for each in lsBufJts:
                custom.VisibJts(2, each)
            custom.VisibJts(2, GrpRecupgetJoints)
            for each in lsFkRoot:
                custom.VisibJts(2, each)
            custom.VisibElem(0, ikHandleSpine)
            custom.VisibElem(0, curveSpline)

            #######################################################################

            ############################# Stretch ################################################################################################
            rigLib.ExpressionStretch(self.name, KeyPart[0], ctrCog, newNameArclen, curvLen, lsSk,
                                             self.valAttrAdjust, self.numbJts, ctrlSwitchs, lsBufJts, recupDistanceDim,
                                             valDist, self.side)
            ####### create system to twist on spine ###
            valNumbRoot = 1 + (float(1) / float(self.numbJts))
            valNumbEnd = (float(1) * float(self.numbJts))
            rigLib.ExpressionTwist(lsBufJts, valNumbRoot, valNumbEnd, downIK, topIK, self.name, self.side,
                                           KeyPart[0])
            ####### create system to twist spine with FK ###
            val = "(0"
            for each in lsFkControl:
                val += "+%s.rotateY" % (each)
            exprTwist = "%s.twist" % (ikHandleSpine) + "=" + "%s)" % (val)
            mc.expression(s="%s.twist" % (ikHandleSpine) + "=" + "%s)" % (val), n=nameExpTwistIk)

            ##############################################################################################################

            ############################ Parentage et connection elements ###########################################

            mc.parentConstraint(ctrCog, GrpRecupgetJoints)
            mc.parentConstraint(topIK, GrpIkHandleSpine, w=1)
            # contraindre premier fk avec ctr Cog
            mc.parent(CreateGroupPelvisIK, ctrCog)
            # contraindre les ik avec les fk ###
            if len(KeyPart[1]) > 2:
                mc.parent(CreateGroupSpineIK, lsFkControl[-1])
                mc.parent(lsFkRoot[0], ctrCog)
            else:
                mc.parent(CreateGroupSpineIK, ctrCog)

            # parentage IKHandle avec ctr Cog
            mc.parent(GrpIkHandleSpine, ctrCog)
            # parentage group NoTouch avec createHookSpine
            mc.parent(GrpNoTouch, createHookSpine)
            # parentage tampCrvSkin avec GrpCog
            mc.parent(groupDupliJts, GrpNoTouch)
            # parentage DistanceDim avec group NoTouch
            [mc.parent(mc.pickWalk(each, d="up"), GrpNoTouch) for each in recupDistanceDim]
            # parentage GrpCog
            #mc.parent(GrpCog, createHookSpine)
            # parentage switch Attrib
            mc.parent(rootSwitchs, naming.switchs['root'])
            # parentage HookSpine with RIG
            mc.parent(createHookSpine, naming.RIG)

            ## Adjust Spine
            mc.setAttr(GrpRecupgetJoints + ".segmentScaleCompensate", 0)
            mc.setAttr(GrpRecupgetJoints + ".inheritsTransform", 0)
            mc.setAttr(lsBufJts[0] + ".jointOrientX", 0)
            mc.setAttr(lsBufJts[0] + ".jointOrientY", 0)
            mc.setAttr(lsBufJts[0] + ".jointOrientZ", 0)

            ####################################################################################################################
            ## tmp cube pour verif scale
            #checkerLib.cubeOnSk(lsSk)

        return dicBuf, dicSk, lCtrl



class crtSpineRig(RigSpine):


    def __init__(self, sidePart, nspaceRIG, numbSk, *args):
        self.name = "%s" % (naming.spine)
        self.side = ""
        self.ElType = "El_Square"
        self.valColor = "Yellow"
        self.valColorEnd = "Yellow"
        self.valColorMaster = "RedDark"
        self.rotShapeIK = [0, 45, 0]
        self.rotShapeFK = [0, 0, 0]
        self.RotateOrder = config.ConfigAxis.rotateOrderSpine
        self.Prefix = naming.prefixName[0]
        ## definir un nombre de bones
        self.numbJts = numbSk
        self.valAttrAdjust = 10
        self.setNameType = naming.prefixName["skin"]
        self.setAttributName = setsLib.optionSet(self.name, self.side, self.setNameType, setAttribut=True)
        self.sizeIk = 0.9
        self.sizeFk = 0.8
        self.sizeCog = 1.3
        self.nspaceTPL = 'TPL:'+nspaceRIG
        self.nspaceRIG = nspaceRIG

        if sidePart in naming.chkSideLeft:
            self.side = naming.dicSide['L']
        if sidePart in naming.chkSideRight:
            self.side = naming.dicSide['R']



    def spineRig(self, sidePart, *args):

        """VerifBaseExist = base_rig.CreateBaseRig(self.nspaceRIG)
        VerifBaseExist.BaseRig(self)
        ## Inspecter si element existe"""
        InspectionSpine = FilterGuideE.InspectE(self, crtSpineRig.__init__(self, sidePart, self.nspaceRIG, self.numbJts), self.nspaceTPL)

        self.parent = links.getParentTPL(self.nspaceTPL + ':')[0]
        namespace.setNspace(self.nspaceRIG)
        ## Creation du World
        self.CreateSpine = RigSpine.CreateSpine(self, InspectionSpine, crtSpineRig.__init__(self, sidePart, self.nspaceRIG, self.numbJts), self.parent)
        return self.CreateSpine