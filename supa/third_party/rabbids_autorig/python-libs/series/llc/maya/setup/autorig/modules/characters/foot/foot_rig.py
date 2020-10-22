# coding: utf-8
__author__ = "David"
__refactor_date__ = 20180608
__refactor_author__ = "Juline"

import maya.cmds as mc
from series.llc.maya.setup.autorig.core import naming, namespace, custom, links, shape_scale, custom_shape_joint
from series.llc.maya.setup.autorig.modules.characters import config
from series.llc.maya.setup.autorig.modules.characters.base import base_rig
from series.llc.maya.setup.autorig.library import linksLib, setsLib
from functools import partial
from series.llc.maya.setup.autorig.core.elements import Elements, FilterGuideE, RenameRig, inspection
from series.llc.maya.setup.autorig.modules.characters.leg import leg_rig


class RigFoot(object):
    def CreateFoot(self, Elem, InitElem, InspectionOtherElem, parentTPL):
        doRoll = 0
        recupName = self.name;
        recupIkHandle = [];
        recupIkTampHandle = []
        # FOOT ROLL #############################################################################################################################
        # get Adj Bank ###
        if recupName == naming.foo:
            recupBank = [KeyFootBank[1] for i, KeyFootBank in enumerate(sorted(self.DicFootBank.items()))]
        elif recupName == naming.han:
            recupBank = [KeyHandMain[1] for i, KeyHandMain in enumerate(sorted(self.DicHandMain.items()))]
        mc.select(cl=True)
        # create les banks ###
        recupJtsBankE = [];
        recupGrpRootBankE = [];
        recupJtsBankDG = []

        for a, each in enumerate(recupBank):
            recupBankE = [];
            recupRootBankE = []
            for b, each2 in enumerate(each[:2]):
                ''' names '''
                newName = naming.nameFormat(naming.prefixName["footRoll"],
                                                  recupName + "Bank" + str(b + 1), self.side, a + 1, order=[0, 1, 2, 3],
                                                  option=None)
                nameGroup = naming.nameFormat(naming.prefixName["rootFtRoll"],
                                                    recupName + "Bank" + str(b + 1), self.side, a + 1,
                                                    order=[0, 1, 2, 3], option=None)
                # create ###
                createBank = [custom_shape_joint.objCreate(partial(mc.spaceLocator, **{'n': newName}),
                                                         Match={"Pos": each2, "Rot": each2}, fatherEl=None,
                                                         childEl=None, typeFunction=None)]
                createRootBank = custom_shape_joint.objCreate(partial(mc.group, **{'n': nameGroup, 'em': True}),
                                                            Match={"Pos": each2, "Rot": each2}, fatherEl=None,
                                                            childEl=createBank, typeFunction={"group": {"visibility": 0}})
                recupBankE.extend(createBank)
                recupRootBankE.append(createRootBank)
            mc.parent(recupRootBankE[1], recupBankE[0])
            recupJtsBankE.append(createBank)
            recupGrpRootBankE.append(recupRootBankE)
            recupJtsBankDG.append(recupBankE)
        # create jts for footRoll ####################################################################################################################
        mc.select(cl=True)
        recupJtsFootRoll = [];
        recupGrpRootFootRoll = []
        for i, KeyAj in enumerate(sorted(self.DicFK.items())):
            recupFootRoll = [];
            recupRootFootRoll = []
            for j, each3 in enumerate(KeyAj[1][:-1]):
                if each3 == KeyAj[1][0]:
                    posAj = recupBank[i][-2]
                elif each3 == KeyAj[1][-2]:
                    posAj = recupBank[i][-1]
                else:
                    posAj = each3
                ''' names '''
                newName = naming.nameFormat(naming.prefixName["footRoll"], recupName + str(j + 1), self.side, i + 1, order=[0, 1, 2, 3], option=None)
                nameGroup = naming.nameFormat(naming.prefixName["rootFtRoll"], recupName + str(j + 1), self.side, i + 1, order=[0, 1, 2, 3], option=None)
                # create ###
                createFootRoll = [custom_shape_joint.objCreate(partial(mc.spaceLocator, **{'n': newName}), Match={"Pos": posAj, "Rot": posAj}, fatherEl=None, childEl=None, typeFunction=None)]
                createRootFootRoll = custom_shape_joint.objCreate(partial(mc.group, **{'n': nameGroup, 'em': True}),Match={"Pos": posAj, "Rot": posAj}, fatherEl=None,childEl=createFootRoll,typeFunction={"group": {"visibility": 0}})
                recupFootRoll.extend(createFootRoll)
                recupRootFootRoll.append(createRootFootRoll)
            mc.parent(recupRootFootRoll[-1], recupFootRoll[0])

            recupJtsFootRoll.append(recupFootRoll)
            recupGrpRootFootRoll.append(recupRootFootRoll)

            for j, each in enumerate(recupRootFootRoll[1:-1]):
                mc.parent(each, recupFootRoll[j + 2])

        for k, each in enumerate(recupJtsFootRoll):
            mc.parent(recupGrpRootBankE[k][0], each[-1])

        for l, each in enumerate(recupJtsBankE):
            mc.parent(recupGrpRootFootRoll[l][-2], each)

        ###########################################################################################################################################
        ## ajouter elements pour ballRoll ###
        recupBallRoll = []
        for q, each in enumerate(recupGrpRootFootRoll):
            ''' names '''
            nameAddBallRoll = naming.nameFormat(naming.prefixName["ballRoll"], recupName + str(2),self.side, q + 1, order=[0, 1, 2, 3], option=None)
            # create ###
            createBallRoll = custom_shape_joint.objCreate(partial(mc.spaceLocator, **{'n': nameAddBallRoll}),Match={"Pos": each[-2], "Rot": each[-2]}, fatherEl=each[-2],childEl=None, typeFunction=None)
            recupBallRoll.append(createBallRoll)
        # recup les joints ###
        recupConsFoot = []
        recupFkRoot = []
        recupBfRoot = []
        recupgetFk = []
        recupgetFk2 = []
        consJts = []
        recupSk = []
        recupIkSys = []
        recupTampIkSys = []
        recupScaleSys = []
        recupBufScaleSys = []
        recupScaleFtRoll = []
        recupChainStomp = []
        recupIkStomp = []
        recupTampIkStomp = []
        # creer hook #################################################################################

        parentRIG = links.getParentRIG(parentTPL)
        createHook = linksLib.crtHook(parentRIG)
        mc.parent(createHook, naming.RIG)

        for i, KeyPart in enumerate(sorted(self.DicJt.items())):
            # filtrer ElemFK ### 
            recupJts = []
            for j, ElemFK in enumerate(KeyPart[1]):
                if ElemFK == KeyPart[1][1]:
                    pass
                else:
                    recupJts.append(ElemFK)

            # creer Jts pour IK  ######################################################################################################################   
            recupGetJts = []
            count = ""
            for w, ElemJts in enumerate(recupJts):
                if ElemJts == recupJts[0]:
                    partName = self.name
                elif ElemJts == recupJts[1]:
                    partName = self.extensionName
                else:
                    partName = self.extensionName
                    count = str(w - 1)
                ''' names '''
                nameJtsIk = naming.nameFormat(naming.prefixName["cons"], partName + count, self.side,KeyPart[0], order=[0, 1, 2, 3], option=None)
                nameInspect = naming.nameFormat(naming.prefixName["jtsCons"], recupName, self.side, KeyPart[0], order=[0, 1, 2, 3], option=None)
                # create ###

                getJts = custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameJtsIk}),Match={"Pos": ElemJts, "Rot": ElemJts}, fatherEl=None, childEl=None,typeFunction={"joint": {"drawStyle": 2}})
                mc.setAttr(getJts + ".rotateOrder", self.RotateOrder.values()[0], l=False, k=True)
                recupGetJts.append(getJts)
            consJts.append(recupGetJts)
            for x, ElemGetJts in enumerate(recupGetJts[:-1]):
                mc.parent(recupGetJts[x + 1], recupGetJts[x])

            # Create buffer constraint between leg and foot ###
            pivFatherLink = recupGetJts[0]
            if mc.attributeQuery(naming.tplRollDock, n=parentTPL, ex=True) and mc.getAttr(parentTPL+'.'+naming.tplRollDock) == True:
                doRoll = 1
                dicCnst = links.getCnstGraph(parentTPL)
                for key in dicCnst.keys():
                    if dicCnst[key]['type'] == 'pointConstraint':
                        node = namespace.getNodeName(dicCnst[key]['driven'][0])
                        if naming.prefixName[28] == node.split('_')[0]:
                            pivFatherLink = dicCnst[key]['driven'][0]

            getTamponControl = [custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameInspect}), Match={"Pos": pivFatherLink, "Rot": pivFatherLink},fatherEl=None, childEl=None, typeFunction={"joint": {"drawStyle": 2}})]
            # recup pour connection leg/foot ###
            recupConsFoot.extend(getTamponControl)

            # Create Grp Scale ###########################################################################################################################
            ''' names '''
            nameBufScale = naming.nameFormat(naming.prefixName["bf"] + naming.prefixName["scl"], recupName, self.side, KeyPart[0], order=[0, 1, 2, 3], option=None)
            nameScale = naming.nameFormat(naming.prefixName["scl"], recupName, self.side, KeyPart[0],order=[0, 1, 2, 3], option=None)
            nameChainStomp = naming.nameFormat(naming.prefixName["chain"], recupName + naming.stomp,self.side, KeyPart[0], order=[0, 1, 2, 3], option=None)
            nameChainStompend = naming.nameFormat(naming.prefixName["chain"],recupName + naming.stomp + "End", self.side, KeyPart[0],order=[0, 1, 2, 3], option=None)
            nameIkStomp = naming.nameFormat(naming.prefixName["ik"], recupName + naming.stomp,self.side, KeyPart[0], order=[0, 1, 2, 3], option=None)
            nameTampIkStomp = naming.nameFormat(naming.prefixName["bfC"], recupName + naming.stomp,self.side, KeyPart[0], order=[0, 1, 2, 3], option=None)
            # create ###
            createScaleGp = custom_shape_joint.objCreate(partial(mc.group, **{'n': nameBufScale, 'em': True}),Match={"Pos": recupConsFoot[i],"Rot": recupGrpRootFootRoll[i][1]},fatherEl=recupConsFoot[i], childEl=None, typeFunction=None)
            createScale = custom_shape_joint.objCreate(partial(mc.group, **{'n': nameScale, 'em': True}),Match={"Pos": recupConsFoot[i], "Rot": recupGrpRootFootRoll[i][1]},fatherEl=createScaleGp, childEl=recupGetJts[0], typeFunction=None)
            recupBufScaleSys.append(createScaleGp)
            recupScaleSys.append(createScale)
            # Create chain to stomp ###
            createChainStomp = custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameChainStomp}),Match={"Pos": createScale, "Rot": createScale},fatherEl=recupConsFoot[i], childEl=None,typeFunction={"joint": {"drawStyle": 2}})
            createChainStompend = custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameChainStompend}),Match={"Pos": createScale, "Rot": createScale},fatherEl=createChainStomp, childEl=None,typeFunction={"joint": {"drawStyle": 2}})
            # ajuster rotation last element ###
            mc.setAttr(createChainStompend + ".jointOrientX", 0)
            mc.setAttr(createChainStompend + ".jointOrientY", 0)
            mc.setAttr(createChainStompend + ".jointOrientZ", 0)
            if recupName == naming.foo:
                mc.move(0, -0.5, 0, createChainStompend, ls=True)
            else:
                if self.side in naming.chkSideRight:
                    mc.move(0.5, 0, 0, createChainStompend, ls=True)
                else:
                    mc.move(-0.5, 0, 0, createChainStompend, ls=True)

            recupChainStomp.append(createChainStomp)

            # Create IkHandle ###
            CreateIkStomp = custom_shape_joint.objCreate(partial(mc.ikHandle,
                                                                     **{'n': nameIkStomp, 'sj': createChainStomp,
                                                                        'ee': createChainStompend,
                                                                        'sol': "ikSCsolver"}), Match=None,
                                                       fatherEl=None, childEl=None,
                                                       typeFunction={"ikHandle": {"snapEnable": 0}})
            # Create Tampon IkHandle ###
            mc.parent(recupConsFoot[i], createHook)
            createTampIkStomp = custom_shape_joint.objCreate(partial(mc.group, **{'n': nameTampIkStomp, 'em': True}),
                                                           Match={"Pos": CreateIkStomp, "Rot": recupBankE[0]},
                                                           fatherEl=recupConsFoot[i], childEl=CreateIkStomp,
                                                           typeFunction={"group": {"visibility": 0}})

            recupIkStomp.append(CreateIkStomp)
            recupTampIkStomp.append(createTampIkStomp)

            ###########################################################################################################################################            
            ## Create Sys to Up Vector
            getChainUpV = []
            for w, ElemJts in enumerate(recupJts[:2]):
                ''' names '''
                nameChainUpV = naming.nameFormat(naming.prefixName["chain"], recupName + str(w),
                                                       self.side, KeyPart[0], order=[0, 1, 2, 3], option=None)
                # create ###
                CreateChainUpV = custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameChainUpV}),
                                                            Match={"Pos": ElemJts, "Rot": ElemJts}, fatherEl=None,
                                                            childEl=None, typeFunction={"joint": {"drawStyle": 2}})
                mc.setAttr(CreateChainUpV + ".rotateOrder", self.RotateOrder.values()[0], l=False, k=True)
                getChainUpV.append(CreateChainUpV)
            mc.parent(getChainUpV[1], getChainUpV[0])
            mc.parent(getChainUpV[0], createScale)

            ###########################################################################################################################################            
            # Create IkHandle
            ''' names '''
            nameIk = naming.nameFormat(naming.prefixName["ik"],
                                             recupName + naming.prefixName["chain"], self.side, KeyPart[0],
                                             order=[0, 1, 2, 3], option=None)
            nameTampIk = naming.nameFormat(naming.prefixName["bfC"],
                                                 recupName + naming.prefixName["chain"], self.side, KeyPart[0],
                                                 order=[0, 1, 2, 3], option=None)
            nameBuf = naming.nameFormat(naming.prefixName["bufUpV"], recupName, self.side, KeyPart[0],
                                              order=[0, 1, 2, 3], option=None)
            nameGroup = naming.nameFormat(naming.prefixName["rootUpV"], recupName, self.side,
                                                KeyPart[0], order=[0, 1, 2, 3], option=None)
            nameUpV = naming.nameFormat(naming.prefixName["upv"], recupName, self.side, KeyPart[0],
                                              order=[0, 1, 2, 3], option=None)
            # create ###
            CreateIk = custom_shape_joint.objCreate(partial(mc.ikHandle, **{'n': nameIk, 'sj': getChainUpV[0],
                                                                                'ee': getChainUpV[1],
                                                                                'sol': "ikSCsolver"}), Match=None,
                                                  fatherEl=createScale, childEl=None,
                                                  typeFunction={"ikHandle": {"visibility": 0}})
            recupIkSys.append(CreateIk)
            # Create Tampon IkHandle ###
            createTampIk = custom_shape_joint.objCreate(partial(mc.group, **{'n': nameTampIk, 'em': True}),
                                                      Match={"Pos": CreateIk, "Rot": CreateIk},
                                                      fatherEl=recupJtsFootRoll[i][1], childEl=None,
                                                      typeFunction={"group": {"visibility": 0}})
            recupTampIkSys.append(createTampIk)
            ## creer des upVectors ###
            createBufUpV = custom_shape_joint.objCreate(partial(mc.spaceLocator, **{'n': nameBuf}),
                                                      Match={"Pos": getTamponControl[0],
                                                             "Rot": recupGrpRootFootRoll[i][1]},
                                                      fatherEl=getChainUpV[0], childEl=None,
                                                      typeFunction={"spaceLocator": {"visibility": 0}})
            createRootUpV = custom_shape_joint.objCreate(partial(mc.spaceLocator, **{'n': nameGroup}),
                                                       Match={"Pos": getTamponControl[0],
                                                              "Rot": recupGrpRootFootRoll[i][1]}, fatherEl=createBufUpV,
                                                       childEl=None, typeFunction=None)
            createUpV = custom_shape_joint.objCreate(partial(mc.spaceLocator, **{'n': nameUpV}),
                                                   Match={"Pos": getTamponControl[0],
                                                          "Rot": recupGrpRootFootRoll[i][1]}, fatherEl=createRootUpV,
                                                   childEl=None, typeFunction=None)

            if recupName == naming.foo:
                mc.move(1, 0, 0, createUpV, ls=True)
            else:
                mc.move(1, 0, 0, createUpV, ls=True)

            ## connect IKHandle
            recupIntIkHandle = []
            for z, ElemJts in enumerate(recupGetJts[:-1]):
                ''' names '''
                nameIk = naming.nameFormat(naming.prefixName["ik"], recupName + str(z), self.side,
                                                 KeyPart[0], order=[0, 1, 2, 3], option=None)
                # create ###                            
                if (self.IkType != 'ikSplineSolver'):
                    if ElemJts == recupGetJts[0]:
                        CreateIk = [custom_shape_joint.objCreate(partial(mc.ikHandle,
                                                                             **{'n': nameIk, 'sj': recupGetJts[z],
                                                                                'ee': recupGetJts[z + 1],
                                                                                'sol': self.IkType}), Match=None,
                                                               fatherEl=None, childEl=None, typeFunction={
                                "ikHandle": {"snapEnable": 0, "visibility": 0}})]
                        Rotation = mc.xform(recupGetJts[z], q=True, ws=True, ro=True)
                        mc.xform(CreateIk[0], ro=(Rotation[0], Rotation[1], Rotation[2]), ws=True)



                        if recupName == naming.foo:
                            mc.poleVectorConstraint(createUpV, CreateIk[0])
                            mc.setAttr(CreateIk[0] + ".twist", 90)
                        else:
                            mc.poleVectorConstraint(createUpV, CreateIk[0])

                        recupIntIkHandle.append(CreateIk[0])
                    else:
                        CreateIk = [custom_shape_joint.objCreate(partial(mc.ikHandle,
                                                                             **{'n': nameIk, 'sj': recupGetJts[z],
                                                                                'ee': recupGetJts[z + 1],
                                                                                'sol': "ikSCsolver"}), Match=None,
                                                               fatherEl=None, childEl=None, typeFunction={
                                "ikHandle": {"snapEnable": 0, "visibility": 0}})]
                        recupIntIkHandle.append(CreateIk[0])

                    mc.parent(CreateIk[0], createScale)
                else:
                    pass
            recupIkHandle.append(recupIntIkHandle)

            ## Create tampon for IkHandle in foot Roll ###############################################################################################
            recupIntTampIkHandle = []
            for ik, each in enumerate(recupIntIkHandle):
                ''' names '''
                nameTampIk = naming.nameFormat(naming.prefixName["bfC"], recupName + str(ik),
                                                     self.side, KeyPart[0], order=[0, 1, 2, 3], option=None)
                # create ###
                createTampIk = custom_shape_joint.objCreate(partial(mc.group, **{'n': nameTampIk, 'em': True}),
                                                          Match={"Pos": each, "Rot": each}, fatherEl=None, childEl=None,
                                                          typeFunction=None)
                recupIntTampIkHandle.append(createTampIk)
            recupIkTampHandle.append(recupIntTampIkHandle)

            # creer les FKs ##########################################################################################################################
            count = ""
            ## element Cons ###         
            lsFkControl = [];
            recupgetRootFK = [];
            recupgetBufFK = [];
            recupgetSk = []
            for y, ElemFK in enumerate(recupJts[:-1]):
                if ElemFK == recupJts[0]:
                    partName = self.name
                elif ElemFK == recupJts[1]:
                    partName = self.extensionName
                else:
                    partName = self.extensionName
                    count = str(y - 1)

                ''' names '''
                nameCtr = naming.nameFormat(naming.prefixName["c"], partName + count, self.side,
                                                  KeyPart[0], order=[0, 1, 2, 3], option=None)
                nameRoot = naming.nameFormat(naming.prefixName["root"], partName + count, self.side,
                                                   KeyPart[0], order=[0, 1, 2, 3], option=None)
                nameBuf = naming.nameFormat(naming.prefixName["buf"], partName + count, self.side,
                                                  KeyPart[0], order=[0, 1, 2, 3], option=None)
                nameSk = naming.nameFormat(naming.prefixName["sk"], partName + count, self.side,
                                                 KeyPart[0], order=[0, 1, 2, 3], option=None)
                nameBox = naming.nameFormat("box", partName + count, self.side, KeyPart[0],
                                                  order=[0, 1, 2, 3], option=None)
                # create ###
                getFkControl = [custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameCtr}),
                                                           Match={"Pos": ElemFK, "Rot": ElemFK}, fatherEl=None,
                                                           childEl=None, typeFunction={
                        "joint": {"drawStyle": 2, "overrideEnabled": 0, "overrideDisplayType": 0}})]
                custom_shape_joint.FusionJointShape(ElemFK, getFkControl[0], 0.5, "El_Circle", self.valColorEnd,
                                                  self.rotShapeFK)
                mc.setAttr(getFkControl[0] + ".rotateOrder", self.RotateOrder.values()[0], l=False, k=True)
                # creation root FK ###
                createRootFK = [custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameRoot}),
                                                           Match={"Pos": ElemFK, "Rot": ElemFK}, fatherEl=None,
                                                           childEl=None, typeFunction={"joint": {"drawStyle": 2}})]
                mc.setAttr(createRootFK[0] + ".rotateOrder", self.RotateOrder.values()[0], l=False, k=True)
                # creation buf FK ### 
                createBufFK = [custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameBuf}),
                                                          Match={"Pos": ElemFK, "Rot": ElemFK}, fatherEl=None,
                                                          childEl=None, typeFunction={"joint": {"drawStyle": 2}})]
                mc.setAttr(createBufFK[0] + ".rotateOrder", self.RotateOrder.values()[0], l=False, k=True)
                mc.setAttr(createBufFK[0] + ".segmentScaleCompensate", 0)
                # creation Sk for skinning ###
                createSk = [custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameSk}),
                                                       Match={"Pos": ElemFK, "Rot": ElemFK}, fatherEl=None,
                                                       childEl=None, typeFunction={"joint": {"radius": 0.5}})]
                # add to setSkin ###
                setsLib.createSet(createSk, self.setNameType, KeyPart[0], self.setAttributName)
                mc.setAttr(createSk[0] + ".segmentScaleCompensate", 0)


                mc.select(cl=True)
                lsFkControl.append(getFkControl);
                recupgetRootFK.append(createRootFK);
                recupgetBufFK.append(createBufFK);
                recupgetSk.append(createSk)

            recupgetFk.append(lsFkControl)
            recupBfRoot.append(recupgetBufFK)
            recupFkRoot.append(recupgetRootFK)
            recupSk.append(recupgetSk)

            # parent root in Buffer ###
            for q, each in enumerate(recupgetBufFK):
                mc.parent(recupgetRootFK[q], recupgetBufFK[q])
            # parent control in root ###                
            for o, each in enumerate(recupgetRootFK):
                mc.parent(lsFkControl[o], recupgetRootFK[o])
            # parent Sk in control ###    
            for r, each in enumerate(lsFkControl):
                mc.parent(recupgetSk[r], lsFkControl[r])

            # parent Buffer+1 in control ###                  
            for r, each in enumerate(recupgetBufFK[1:]):
                mc.parent(recupgetBufFK[r + 1], lsFkControl[r])
            # parent first Buffer in ###
            mc.parent(recupgetBufFK[0], createScale)

            # orientConstraint ###
            for cs, each in enumerate(recupGetJts[:-1]):
                mc.connectAttr(each + ".rotateX", recupgetBufFK[cs][0] + ".rotateX")
                mc.connectAttr(each + ".rotateY", recupgetBufFK[cs][0] + ".rotateY")
                mc.connectAttr(each + ".rotateZ", recupgetBufFK[cs][0] + ".rotateZ")




            ''' names
            nameHook = naming.nameFormat(naming.prefixName["hook"], recupName, self.side, KeyPart[0],
                                               order=[0, 1, 2, 3], option=None)
            # create ###
            createHook = custom_shape_joint.objCreate(partial(mc.group, **{'n': nameHook, 'em': True}),
                                                    Match={"Pos": recupConsFoot[i], "Rot": recupConsFoot[i]},
                                                    fatherEl="RIG", childEl=recupConsFoot[i], typeFunction=None)
            '''

            # Create Grp Scale footRoll ##################################################################
            ''' names '''
            nameScaleFtRoll = naming.nameFormat(naming.prefixName["sclFootRoll"], recupName + count,
                                                      self.side, KeyPart[0], order=[0, 1, 2, 3], option=None)
            # create ###         
            createScalFtRoll = custom_shape_joint.objCreate(partial(mc.group, **{'n': nameScaleFtRoll, 'em': True}),
                                                          Match={"Pos": recupGrpRootFootRoll[i][0],
                                                                 "Rot": recupGrpRootFootRoll[i][0]},
                                                          fatherEl=createHook, childEl=None, typeFunction=None)
            recupScaleFtRoll.append(createScalFtRoll)
            # parent system with chainStomp ###
            mc.parent(recupBufScaleSys[i], recupChainStomp[i])


        ## parent Tampon IKHandle #######################################################################
        for m, each in enumerate(recupJtsFootRoll[0:]):
            for n, each2 in enumerate(each[1:-1]):
                mc.parent(recupIkTampHandle[m][n], each2)
            mc.parent(recupIkTampHandle[m][-1], recupBallRoll[m])

        ## connect Tampon IkHandle and IkHandle ##########################################################
        for j, each in enumerate(recupIkHandle):
            for jk, each2 in enumerate(each):
                ''' names '''
                nameExprDecompMat = naming.nameFormat(naming.prefixName["matrixDecomp2"],
                                                            recupName + str(jk), self.side, str(j + 1),
                                                            order=[0, 1, 2, 3], option=None)
                nameExprMultMat = naming.nameFormat(naming.prefixName["matrixMult2"],
                                                          recupName + str(jk), self.side, str(j + 1),
                                                          order=[0, 1, 2, 3], option=None)
                # create ###                                
                decompMatrix = mc.createNode("decomposeMatrix", n=nameExprDecompMat)
                multMatrix = mc.createNode("multMatrix", n=nameExprMultMat)
                mc.connectAttr("%s.worldMatrix[0]" % (recupIkTampHandle[j][jk]), "%s.matrixIn[0]" % (multMatrix),
                               force=True)
                mc.connectAttr("%s.matrixSum" % (multMatrix), "%s.inputMatrix " % (decompMatrix), force=True)
                mc.connectAttr("%s.parentInverseMatrix[0]" % (recupIkHandle[j][jk]), "%s.matrixIn[1] " % (multMatrix),
                               force=True)
                mc.connectAttr("%s.outputRotate" % (decompMatrix), "%s.rotate" % (recupIkHandle[j][jk]), force=True)
                mc.connectAttr("%s.outputTranslate" % (decompMatrix), "%s.translate" % (recupIkHandle[j][jk]),
                               force=True)

        ## connect Tampon IkHandle and IkHandle 2 #########################################################
        for j, each in enumerate(recupIkSys):
            ''' names '''
            nameExprDecompMat = naming.nameFormat(naming.prefixName["matrixDecomp2"],
                                                        recupName + naming.prefixName["chain"], self.side,
                                                        str(j + 1), order=[0, 1, 2, 3], option=None)
            nameExprMultMat = naming.nameFormat(naming.prefixName["matrixMult2"],
                                                      recupName + naming.prefixName["chain"], self.side,
                                                      str(j + 1), order=[0, 1, 2, 3], option=None)
            # create ###
            decompMatrix = mc.createNode("decomposeMatrix", n=nameExprDecompMat)
            multMatrix = mc.createNode("multMatrix", n=nameExprMultMat)
            mc.connectAttr("%s.worldMatrix[0]" % (recupTampIkSys[j]), "%s.matrixIn[0]" % (multMatrix), force=True)
            mc.connectAttr("%s.matrixSum" % (multMatrix), "%s.inputMatrix " % (decompMatrix), force=True)
            mc.connectAttr("%s.parentInverseMatrix[0]" % (recupIkSys[j]), "%s.matrixIn[1] " % (multMatrix), force=True)
            mc.connectAttr("%s.outputRotate" % (decompMatrix), "%s.rotate" % (recupIkSys[j]), force=True)
            mc.connectAttr("%s.outputTranslate" % (decompMatrix), "%s.translate" % (recupIkSys[j]), force=True)

        lRigFoot = recupConsFoot, recupIkHandle, recupJtsFootRoll, recupGrpRootFootRoll, recupJtsBankDG, recupBallRoll, recupgetFk, recupBfRoot, recupFkRoot, consJts, recupScaleFtRoll, recupScaleSys, recupIkStomp, recupTampIkStomp, recupIkSys


        if doRoll == 1:
            nspaceRigFather = namespace.getNspaceFather(self.nspaceRIG)
        else :
            mc.parent(recupGrpRootFootRoll[0][0], createHook)

        return recupConsFoot, recupIkHandle, recupJtsFootRoll, recupGrpRootFootRoll, recupJtsBankDG, recupBallRoll, recupgetFk, recupBfRoot, recupFkRoot, consJts, recupScaleFtRoll, recupScaleSys, recupIkStomp, recupTampIkStomp, recupIkSys, doRoll




        ###### FOOT #############################################################################################


class crtFootRig(RigFoot):

    def __init__(self, sidePart, nspaceRIG, *args):

        self.side = ''
        self.name = naming.foo
        self.extensionName = naming.toes
        self.side = ""
        self.ElType = "El_Square";
        self.valColor = "Yellow";
        self.valColorEnd = "Yellow";
        self.valColorMaster = "RedDark"
        self.RotateOrder = config.ConfigAxis.rotateOrderFootL
        if sidePart in naming.chkSideLeft:
            self.side = naming.dicSide['L']
            self.valColor = "RedMedium";
            self.valColorEnd = "RedDark";
            self.valColorMaster = "Red"
        elif sidePart in naming.chkSideRight:
            self.side = naming.dicSide['R']
            self.RotateOrder = config.ConfigAxis.rotateOrderFootR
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
        self.setAttributName = setsLib.optionSet(self.name, self.side, self.setNameType, setAttribut=True)
        self.nspaceTPL = 'TPL:' + nspaceRIG
        self.nspaceRIG = nspaceRIG

    def footRig(self, sidePart, *args):
        #VerifBaseExist = CreateBaseRig.BaseRig(self)
        ## Inspecter si element existe
        self.parent = links.getParentTPL(self.nspaceTPL + ':')[0]

        InspectionFoot = FilterGuideE.InspectE(self, crtFootRig.__init__(self, sidePart, self.nspaceRIG), self.nspaceTPL)

        namespace.setNspace(self.nspaceRIG)
        ## Creation du World
        self.CreateFoot = RigFoot.CreateFoot(self, InspectionFoot, crtFootRig.__init__(self, sidePart, self.nspaceRIG), ['None'], self.parent)
        return self.CreateFoot

    def FootRigConnection(self, sidePart, nspaceRigFather, lRigFoot, InspectionLeg , *args):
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
                    custom_shape_joint.objMatch(source=InspectionLeg[0][j], target=InspectionLeg[5][j],father=None, child=None)
                    mc.parentConstraint(InspectionLeg[5][j], each)
                mc.scaleConstraint(InspectionLeg[1][j], each)
            else:
                mc.warning("No_Guide_Constraint !!!!!!!")

        ## parent ikHandle in FootRoll System
        self.valAttrAdjust = 10
        for k, each in enumerate(lRigFoot[2]):

            # names ######################################################################################
            nameExpRoll = naming.nameFormat(naming.prefixName["exp"], naming.foo + "Roll",
                                                  self.side, k + 1, order=[0, 1, 2, 3], option=None)
            nameExpRoll2 = naming.nameFormat(naming.prefixName["exp"], naming.foo + "Roll2",
                                                   self.side, k + 1, order=[0, 1, 2, 3], option=None)
            nameExpStomp = naming.nameFormat(naming.prefixName["exp"], naming.foo + "Stomp",
                                                   self.side, k + 1, order=[0, 1, 2, 3], option=None)
            #nameExpIKBlend = naming.nameFormat(naming.prefixName["exp"], naming.foo + "IKBlend",self.side, k + 1, order=[0, 1, 2, 3], option=None)

            if recupCns != []:
                mc.parent(InspectionLeg[3][k], each[1])
                mc.parent(lRigFoot[10][k], InspectionLeg[1][k])
                mc.parent(lRigFoot[3][k][0], lRigFoot[10][k])
                mc.parent(lRigFoot[13][k], InspectionLeg[1][k])
                mc.delete(mc.orientConstraint(lRigFoot[3][k][0], lRigFoot[13][k], mo=False))

                ## connection Attributs                
                ExpressionToes = ("%s.rotateX" % (each[-1]) + " = (%s/%s)*90" % (
                InspectionLeg[1][k] + ".toesRoll", self.valAttrAdjust) + ";\n")
                ExpressionToes2 = ("%s.rotateY" % (each[-1]) + " = (%s/%s)*90" % (
                InspectionLeg[1][k] + ".toesPivot", self.valAttrAdjust) + ";\n")
                ExpressionHell = ("%s.rotateY" % (each[0]) + " = (%s/%s)*90" % (
                InspectionLeg[1][k] + ".heelRoll", self.valAttrAdjust) + ";\n")
                ExpressionBallPivot = ("%s.rotateY" % (lRigFoot[3][k][-2]) + " = (%s/%s)*90" % (
                InspectionLeg[1][k] + ".ballPivot", self.valAttrAdjust) + ";\n")
                expBankA1 = (
                "if( -float(%s.bank)" % (InspectionLeg[1][k]) + " >= 0)" + "\n" + "{ \n" + "%s.rotateZ" % (
                lRigFoot[4][k][0]) + " = " + "-(float(%s.bank)/%s)*90" % (
                InspectionLeg[1][k], self.valAttrAdjust) + ";\n} \n")
                expBankA2 = expBankA1 + "else \n{ \n" + "%s.rotateZ" % (
                lRigFoot[4][k][0]) + " = " + "0" + "; \n} \n"
                expBankB1 = ("if( float(%s.bank)" % (InspectionLeg[1][k]) + " >= 0)" + "\n" + "{ \n" + "%s.rotateZ" % (
                lRigFoot[4][k][1]) + " = " + "-(float(%s.bank)/%s)*90" % (
                             InspectionLeg[1][k], self.valAttrAdjust) + ";\n} \n")
                expBankB2 = expBankB1 + "else \n{ \n" + "%s.rotateZ" % (
                lRigFoot[4][k][1]) + " = " + "0" + "; \n} \n"
                expFootRollA1 = (
                "if( float(%s.footRoll)" % (InspectionLeg[1][k]) + " <= 0)" + "\n" + "{ \n" + "%s.rotateX" % (
                lRigFoot[2][k][0]) + " = " + "(float(%s.footRoll)/%s)*90" % (
                InspectionLeg[1][k], self.valAttrAdjust) + ";\n} \n")
                expFootRollA2 = expFootRollA1 + "else \n{ \n" + "%s.rotateX" % (
                lRigFoot[2][k][0]) + " = " + "0" + "; \n} \n"

                valConcat = ""
                for l, each in enumerate(lRigFoot[2][k][1:-1]):
                    expFootRollB1 = (
                    "if( float(%s.footRoll)" % (InspectionLeg[1][k]) + " >= 0)" + "\n" + "{ \n" + "%s.rotateX" % (
                    each) + " = " + "(float(%s.footRoll)/%s)*90" % (
                    InspectionLeg[1][k], self.valAttrAdjust) + ";\n} \n")
                    expFootRollB2 = expFootRollB1 + "else \n{ \n" + "%s.rotateX" % (each) + " = " + "0" + "; \n} \n"
                    valConcat += ("%s\n" % (expFootRollB2))

                mc.expression(s="\n%s\n%s\n%s\n%s\n%s\n%s\n%s\n%s" % (
                ExpressionToes, ExpressionToes2, ExpressionHell, ExpressionBallPivot, expBankA2, expBankB2,
                expFootRollA2, valConcat), n=nameExpRoll)



                # parent shape switch
                for each2 in lRigFoot[6][k]:
                    for each3 in each2:
                        mc.parent(InspectionLeg[4][k], each3, s=True, add=True)

                # expression to  bfFootRoll
                valConcatExp = ""
                for l, BufElem in enumerate(lRigFoot[7][k][1:]):
                    for each in BufElem:
                        expBfFootRollPart2 = "%s.rotateZ" % (
                        lRigFoot[8][k][l + 1:][0][0]) + " = " + "(float(%s.ballRoll)/%s)*90" % (
                        InspectionLeg[1][k], self.valAttrAdjust) + ";\n"
                        valConcatExp += ("%s\n" % (expBfFootRollPart2))
                mc.expression(s="\n%s" % (valConcatExp), n=nameExpRoll2)

                concat = ""
                # stomp system
                ExpressionStompPart1 = ("%s.scaleX" % (lRigFoot[11][k]) + " = 1+(float(%s/25))" % (
                InspectionLeg[1][k] + ".stomp") + ";\n")
                ExpressionStompPart2 = ("%s.scaleY" % (lRigFoot[11][k]) + " = 1-(float(%s/12.5))" % (
                InspectionLeg[1][k] + ".stomp") + ";\n")
                ExpressionStompPart3 = ("%s.scaleZ" % (lRigFoot[11][k]) + " = 1+(float(%s/25))" % (
                InspectionLeg[1][k] + ".stomp") + ";\n")
                concat += "%s%s%s\n" % (ExpressionStompPart1, ExpressionStompPart2, ExpressionStompPart3)
                ExpressionStompPart1 = ("%s.scaleX" % (lRigFoot[10][k]) + " = 1+(float(%s/25))" % (
                InspectionLeg[1][k] + ".stomp") + ";\n")
                ExpressionStompPart2 = ("%s.scaleY" % (lRigFoot[10][k]) + " = 1-(float(%s/12.5))" % (
                InspectionLeg[1][k] + ".stomp") + ";\n")
                ExpressionStompPart3 = ("%s.scaleZ" % (lRigFoot[10][k]) + " = 1+(float(%s/25))" % (
                InspectionLeg[1][k] + ".stomp") + ";\n")
                concat += "%s%s%s" % (ExpressionStompPart1, ExpressionStompPart2, ExpressionStompPart3)

                ExpressionStompTranslateIk = ("%s.translateY" % (lRigFoot[12][k]) + " = -abs((float(%s*90)))" % (
                InspectionLeg[1][k] + ".stomp") + ";\n")
                concat += "%s" % (ExpressionStompTranslateIk)
                mc.expression(s="%s" % (concat), n=nameExpStomp)

            else:
                mc.warning("No_Guide_Constraint !!!!!!!")

            # connect IkBlend with Ctr IK
            mDLBlend = mc.listConnections(InspectionLeg[4][k] + '.ikBlend', d=True, s=False, plugs=False)[1]
            cndBlend = mc.createNode('condition', n='cnd_ikBlend')
            mc.setAttr(cndBlend + '.secondTerm', 1)
            mc.setAttr(cndBlend + '.operation', 0)
            mc.setAttr(cndBlend + '.colorIfTrueR', 1)
            mc.setAttr(cndBlend + '.colorIfFalseR', 0)
            mc.connectAttr(cndBlend + '.outColorR', lRigFoot[12][k] + '.ikBlend')
            mc.connectAttr(cndBlend + '.outColorR', lRigFoot[14][k] + '.ikBlend')
            mc.connectAttr(mDLBlend + '.output', cndBlend + '.firstTerm')
            for ik in lRigFoot[1][k]:
                mc.connectAttr(cndBlend + '.outColorR', ik + '.ikBlend')
            #valConcatExpr = ""
            #for each in lRigFoot[1][k]:
                #ExpressionIKBlend = ("%s.ikBlend" % (each) + " = " + "(%s/%s)" % (InspectionLeg[4][k] + ".ikBlend", self.valAttrAdjust) + ";\n")
                #ExpressionIKBlendStomp = ("%s.ikBlend" % (lRigFoot[12][k]) + " = " + "(%s/%s)" % (InspectionLeg[4][k] + ".ikBlend", self.valAttrAdjust) + ";\n")
                #ExpressionIKBlendPolV = ("%s.ikBlend" % (lRigFoot[14][k]) + " = " + "(%s/%s)" % (InspectionLeg[4][k] + ".ikBlend", self.valAttrAdjust) + ";\n")

                #valConcatExpr += ("%s\n%s%s\n" % (ExpressionIKBlend, ExpressionIKBlendStomp, ExpressionIKBlendPolV))
            #mc.expression(s="\n%s\n%s" % (ExpressionIKBlend, valConcatExpr), n=nameExpIKBlend)


