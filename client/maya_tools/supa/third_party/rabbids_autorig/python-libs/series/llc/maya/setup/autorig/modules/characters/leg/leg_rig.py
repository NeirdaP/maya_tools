# coding: utf-8
__author__ = "David"
__refactor_date__ = 20180608
__refactor_author__ = "Juline"

import maya.cmds as mc
from series.llc.maya.setup.autorig.core import naming, namespace, custom, links, shape_scale, custom_shape_joint
from series.llc.maya.setup.autorig.core.characters import arcCtrl
from series.llc.maya.setup.autorig.modules.characters import config
from series.llc.maya.setup.autorig.modules.characters.base import base_rig
from series.llc.maya.setup.autorig.library import linksLib, rigLib
from functools import partial
from series.llc.maya.setup.autorig.core.elements import Elements, FilterGuideE, RenameRig, inspection

reload(arcCtrl)

class RigLeg(object):
    def CreateLeg(self, Elem, InitElem, parentTPL):
        # setAttr -lock true -keyable false -channelBox false "root_legSwitch_L|c_legSwitch_L.autoHideIKFK";
        # list poleVec
        recupPoleVec = []
        for i, poleV in enumerate(sorted(self.DicPoleVector.items())):
            recupPoleVec.append(poleV[1][0])
        # list firstFK
        recupConsLeg = []
        recupFirstFk = [];
        recupFk = []
        for i, KeyFK in enumerate(sorted(self.DicFK.items())):
            recupFirstFk.append(KeyFK[1][0])
            recupFk.append(KeyFK[1])

        recupName = self.name;
        recupIK = [];
        recupIkHandleLeg = [];
        recupRootTpDistDim = [];
        recupShapAttr = []
        lstTampCns = [];
        lsRootAimUpV = []
        lstTampCns = []
        # Note( Elem contient DicFK et DicIK)
        for i, KeyPart in enumerate(sorted(self.DicJt.items())):
            if self.name == "elbow":
                nameSwitch = naming.nameFormat(naming.prefixName["c"], self.nameArm + "Switch",
                                                     self.side, KeyPart[0], order=[0, 1, 2, 3], option=None)
                nameSwitchRoot = naming.nameFormat(naming.prefixName["root"], self.nameArm + "Switch",
                                                         self.side, KeyPart[0], order=[0, 1, 2, 3], option=None)
            else:
                nameSwitch = naming.nameFormat(naming.prefixName["c"], self.name + "Switch",
                                                     self.side, KeyPart[0], order=[0, 1, 2, 3], option=None)
                nameSwitchRoot = naming.nameFormat(naming.prefixName["root"], self.name + "Switch",
                                                         self.side, KeyPart[0], order=[0, 1, 2, 3], option=None)

            ## creation shape pour Attribut
            shapeAttrib = mc.createNode("nurbsCurve", n=nameSwitch)
            transformShape = mc.listRelatives(shapeAttrib, p=True)
            renameAttrib = mc.rename(transformShape,nameSwitchRoot)
            ## ajouter un attribut au dernier element de la selection
            mc.addAttr(shapeAttrib, ln="ikBlend", nn="Ik Blend", at="double", min=0, max=10, dv=10);
            mc.setAttr(shapeAttrib + ".ikBlend", e=True, k=True)
            mc.addAttr(shapeAttrib, ln="twistFix", nn="Twist Fix", at="double", dv=0);
            mc.setAttr(shapeAttrib + ".twistFix", e=True, k=True)
            mc.addAttr(shapeAttrib, ln="smooth", nn="Smooth", at="double", min=0, max=10, dv=0);
            mc.setAttr(shapeAttrib + ".smooth", e=True, k=True)
            mc.addAttr(shapeAttrib, ln="arc", nn="Arc", at="double", min=0, max=10, dv=0);
            mc.setAttr(shapeAttrib + ".arc", e=True, k=True)
            mc.addAttr(shapeAttrib, ln="autoHideIKFK", nn="Auto Hide IKFK", at="bool", dv=0);
            mc.setAttr(shapeAttrib + ".autoHideIKFK", e=True, k=True)
            mc.addAttr(shapeAttrib, ln="orientIK", at="float", min=0, max=10, dv=0)
            mc.setAttr(shapeAttrib + ".orientIK", e=True, k=True)
            if recupName == naming.elb:
                mc.addAttr(shapeAttrib, ln="autoOrient", nn="Auto Orient", at="double", min=0, max=10, dv=0);
                mc.setAttr(shapeAttrib + ".autoOrient", e=True, k=True)
            else:
                pass
            ## Hidde Base Attributs Shape
            # custom_shape_joint.HiddeAttributShape(self,shapeAttrib)
            recupShapAttr.append(shapeAttrib)
            ## System FK
            r = 0
            count = ""
            lsFkControl = []
            recupgetRootFK = []
            for j, ElemFK in enumerate(KeyPart[1]):
                if ElemFK == KeyPart[1][0]:
                    self.name = self.partTop
                    suppNumb = 1
                elif ElemFK == KeyPart[1][1]:
                    self.name = self.partMiddle
                    suppNumb = 1
                elif ElemFK == KeyPart[1][-1]:
                    self.name = self.partDown
                    suppNumb = 1
                else:
                    self.name =self.partMiddle
                    suppNumb = 0
                    count = str(j - 1)

                ''' names '''
                nameFk = naming.nameFormat(naming.prefixName["c"], self.name + count, self.side,
                                                 KeyPart[0], order=[0, 1, 2, 3], option=None)
                nameFkRoot = naming.nameFormat(naming.prefixName["rootJts"], self.name + count,
                                                     self.side, KeyPart[0], order=[0, 1, 2, 3], option=None)

                # creation ctr FK ###
                getFkControl = custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameFk}),
                                                          Match={"Pos": ElemFK, "Rot": ElemFK}, fatherEl=None,
                                                          childEl=None, typeFunction={
                        "joint": {"radius": 0.2, "drawStyle": 0, "overrideEnabled": 0, "overrideDisplayType": 0}})
                custom_shape_joint.FusionJointShape(ElemFK, getFkControl, 0.8, "El_Circle", self.valColorEnd,
                                                  self.rotShapeFK)
                mc.setAttr(getFkControl + ".drawStyle", 0)  # tmp

                # pret mais en attente #mc.setAttr(getFkControl + ".overrideColor",mc.getAttr(recupFk[0][i]+ ".overrideColor"))
                # adjust jointOrient
                mc.setAttr(getFkControl + ".rotateOrder", self.RotateOrder.values()[0], l=False, k=True)
                # creation root FK
                createRootFK = custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameFkRoot}),
                                                         Match={"Pos": ElemFK, "Rot": ElemFK}, fatherEl=None,
                                                         childEl=None, typeFunction={
                        "joint": {"drawStyle": 2, "overrideEnabled": 0, "overrideDisplayType": 0}})
                mc.setAttr(createRootFK + ".rotateOrder", self.RotateOrder.values()[0], l=False, k=True)

                ## Ajouter shapeAttribut avec Ctrs IK
                mc.parent(shapeAttrib, getFkControl, s=True, add=True)
                lsFkControl.append(getFkControl);
                recupgetRootFK.append(createRootFK)
            print recupgetRootFK
            # parent
            for k, each in enumerate(recupgetRootFK[1:]):
                mc.parent(recupgetRootFK[k + 1], lsFkControl[k])
            for l, each in enumerate(lsFkControl):
                mc.parent(each, recupgetRootFK[l])
            # rename last Fk
            NameLastJt = naming.nameFormat(naming.prefixName["c"], self.name + count, self.side,
                                                     KeyPart[0], order=[0, 1, 2, 3], option=None)

            lsLastJnt = mc.rename(lsFkControl[-1], NameLastJt)
            infDn = mc.createNode('joint', n= NameLastJt.replace(naming.prefixName["c"], naming.prefixName["buf"]))
            cnstPos = mc.parentConstraint(lsLastJnt, infDn, mo=False)
            mc.delete(cnstPos)
            mc.parent(infDn, mc.listRelatives(lsLastJnt, p=True)[0])
            mc.parent(lsLastJnt, infDn)

            endDn = custom_shape_joint.objCreate(
                partial(mc.joint, **{'n': NameLastJt.replace(naming.prefixName["c"], 'End')}),
                Match={"Pos": lsLastJnt, "Rot": lsLastJnt},
                fatherEl=lsLastJnt, childEl=None, typeFunction=None)

            #offNbsDn = custom_shape_joint.objCreate(partial(mc.joint, **{'n': NameLastJt.replace(naming.prefixName["c"], 'off')}),Match={"Pos": lsLastJnt, "Rot": lsLastJnt},fatherEl=lsLastJnt, childEl=None, typeFunction=None)

            skNbsDn = custom_shape_joint.objCreate(
                partial(mc.joint, **{'n': NameLastJt.replace(naming.prefixName["c"], 'jnt')}),
                Match={"Pos": lsLastJnt, "Rot": lsLastJnt},
                fatherEl=lsLastJnt, childEl=None, typeFunction=None)


            #invROrder = rigLib.getInvRotOrder(mc.listRelatives(infDn, p=True)[0])
            #mc.setAttr(infDn+'.rotateOrder', invROrder)
            #invRot = mc.createNode('multiplyDivide', n='mltd_invRot'+self.name)

             #for vec in ['X', 'Y', 'Z'] :
                #mc.setAttr(invRot+'.input2'+vec, -1)
                #mc.connectAttr(mc.listRelatives(infDn, p=True)[0]+'.rotate'+vec, invRot+'.input1'+vec)
                #mc.connectAttr(invRot + '.output' + vec, infDn+ '.rotate' + vec)



            mc.setAttr(endDn+'.translateY', .25)
            if self.side in naming.chkSideRight:
                mc.setAttr(endDn + '.translateY', -.25)

            ikWrist = mc.ikHandle(n='ik_'+self.name+'Ort', sj=infDn, ee=endDn, sol='ikSCsolver')
            revWristIK = mc.createNode('transform', n='rev'+NameLastJt[len(NameLastJt.split('_')[0]) :])
            infWrist = mc.createNode('transform', n='inf'+NameLastJt[len(NameLastJt.split('_')[0]) :])
            revWrist = mc.listRelatives(infDn, p=True)[0]
            mc.parent(infWrist, revWristIK)
            mc.parent(revWristIK, revWrist)

            #dM = mc.createNode('decomposeMatrix', n='dM'+NameLastJt[len(NameLastJt.split('_')[0]) :])
            #mltMAt = mc.createNode('multMatrix', n='mltM'+NameLastJt[len(NameLastJt.split('_')[0]) :])
            #mc.connectAttr(revWristIK+'.parentInverseMatrix', mltMAt+'.matrixIn[1]')
            #mc.connectAttr(mltMAt+'.matrixSum', dM+'.inputMatrix')


            #mc.orientConstraint(mc.listRelatives(infDn, p=True)[0], skNbsDn, mo=False, )







            # create cns to member ###
            """pour slide

            nameRootCnsPart = naming.nameFormat(naming.prefixName["root"] + naming.prefixName["cns"] +
                                                      naming.prefixName["jts"], self.name + count,
                                                      self.side, KeyPart[0], order=[0, 1, 2, 3],
                                                      option=None)
            nameCnsPart = naming.nameFormat(naming.prefixName["cns"] + naming.prefixName["jts"],
                                                  self.name + count, self.side, KeyPart[0],
                                                  order=[0, 1, 2, 3], option=None)



            # create ###
            CreateRootCnsPart = custom_shape_joint.objCreate(partial(mc.group, **{'n': nameRootCnsPart, 'em': True}),
                                                           Match={"Pos": lsLastJnt, "Rot": lsLastJnt},
                                                           fatherEl=lsLastJnt, childEl=None, typeFunction={
                    "group": {"rotateX": 0, "rotateY": 0, "rotateZ": 0}})
            CreateCnsPart = custom_shape_joint.objCreate(partial(mc.group, **{'n': nameCnsPart, 'em': True}),
                                                       Match={"Pos": lsLastJnt, "Rot": lsLastJnt},
                                                       fatherEl=CreateRootCnsPart, childEl=None, typeFunction={
                    "group": {"rotateX": 0, "rotateY": 0, "rotateZ": 0}})

            """
            # add Attributs to Ctr
            for b, each in enumerate(lsFkControl[:-1]):
                mc.addAttr(each, ln="followRoot", nn="Follow Root", at="double", min=0, max=10, dv=0)
                mc.setAttr(each + ".followRoot", e=True, k=True)
                mc.addAttr(each, ln="stretch", nn="Stretch", at="double")
                mc.setAttr(each + ".stretch", e=True, cb=True)
                mc.addAttr(each, ln="squash", nn="Squash", at="double")
                mc.setAttr(each + ".squash", e=True, cb=True)
                mc.addAttr(each, ln="parentScale", nn="Parent Scale", at="bool", dv=0)
                mc.setAttr(each + ".parentScale", e=True, k=True)

            # recup pour connection leg/foot
            recupConsLeg.append(lsLastJnt)
            ########## create Buf FK ###########################################################################################################
            ''' names '''
            nameRootBuf = naming.nameFormat(naming.prefixName["o"],self.partTop,self.side,KeyPart[0],order=[0,1,2,3],option=None)
            nameRootFk = naming.nameFormat(naming.prefixName["root"],self.partTop,self.side,KeyPart[0],order=[0,1,2,3],option=None)
            nameConsPelvis = naming.nameFormat(naming.prefixName["cons"],self.partTop,self.side,KeyPart[0],order=[0,1,2,3],option=None)
            nameHook = naming.nameFormat(naming.prefixName["hook"],recupName,self.side,KeyPart[0],order=[0,1,2,3],option=None)
            nameHookPelvis = naming.nameFormat(naming.prefixName["hook"],self.partMaster,self.side,KeyPart[0],order=[0,1,2,3],option=None)
            # create ###
            RootBuf = custom_shape_joint.objCreate(partial(mc.joint, **{'n':nameRootBuf}), Match={"Pos":lsFkControl[0],"Rot":lsFkControl[0]}, fatherEl=None, childEl=None,typeFunction={"joint":{"drawStyle":2}})

            mc.setAttr(RootBuf + ".jointOrientX", mc.getAttr(lsFkControl[0]+ ".jointOrientX"))
            mc.setAttr(RootBuf + ".jointOrientY", mc.getAttr(lsFkControl[0]+ ".jointOrientY"))
            mc.setAttr(RootBuf + ".jointOrientZ", mc.getAttr(lsFkControl[0]+ ".jointOrientZ"))
            mc.parent(recupgetRootFK[0],RootBuf)
            mc.setAttr(RootBuf + ".rotateOrder",self.RotateOrder.values()[0],l=False,k=True)

            # inspecter si spine existe , create Root FK et create Cons Pelvis
            #recupNameSpine = "%s_%s0" % (naming.prefixName[0], self.spine)
            recupNameSpine = self.parent
            if mc.objExists(recupNameSpine) == True:
                rotations = recupNameSpine
                positions2 = recupNameSpine
            else:
                rotations = recupFirstFk[0]
                positions2 = lsFkControl[0]

            RootFK = custom_shape_joint.objCreate(partial(mc.joint, **{'n':nameRootFk}), Match={"Pos":lsFkControl[0],"Rot":rotations}, fatherEl=None, childEl=RootBuf,typeFunction={"NoMakeIdent":{"drawStyle":2}})
            # creer consPelvis ###
            consPelvis = custom_shape_joint.objCreate(partial(mc.joint, **{'n':nameConsPelvis}), Match={"Pos":positions2,"Rot":rotations}, fatherEl=None, childEl=RootFK,typeFunction={"NoMakeIdent":{"drawStyle":2}})
            # creer hook Leg ###
            #createHookpelvis = custom_shape_joint.objCreate(partial(mc.group, **{'n':nameHookPelvis, 'em':True}), Match={"Pos":consPelvis,"Rot":consPelvis}, fatherEl=None, childEl=consPelvis,typeFunction=None)

            # creer hook for connect pelvis
            parentRIG = links.getParentRIG(parentTPL)
            hookRoot = linksLib.crtHook(':WORLD:loc_FLY')


            # creer hook Leg
            createHookpelvis = hookRoot
            if not parentRIG == ':WORLD:loc_FLY':
                createHookpelvis = linksLib.crtHook(parentRIG)
                mc.parent(createHookpelvis, naming.RIG)
            mc.parent(consPelvis, createHookpelvis)


            ## create IK
            ## verif si exist
            if mc.objExists('{}_{}_{}_{}'.format(naming.prefixName["c"], self.partDown + "IK", self.side, KeyPart[0])) == True:
                pass
            else:
                ''' names '''
                nameIk = naming.nameFormat(naming.prefixName["c"], self.partDown + "IK", self.side, KeyPart[0], order=[0, 1, 2, 3], option=None)
                nameIkRoot = naming.nameFormat(naming.prefixName["root"], self.partDown + "IK", self.side, KeyPart[0], order=[0, 1, 2, 3], option=None)
                nameIkBufRetract = naming.nameFormat(naming.prefixName["buf"], self.partDown + "IK", self.side, KeyPart[0], order=[0, 1, 2, 3], option=None)
                nameIkRootRetract = naming.nameFormat(naming.prefixName["root"], self.partDown + "IK", self.side, KeyPart[0], order=[0, 1, 2, 3], option=None)
                nameDistDim = naming.nameFormat(naming.prefixName["distDim"], self.partTop + "IK", self.side, KeyPart[0], order=[0, 1, 2, 3], option=None)
                nameDistDimRoot = naming.nameFormat(naming.prefixName["cns"], self.partTop + "IK", self.side, KeyPart[0], order=[0, 1, 2, 3], option=None)
                nameOrientIk = 'o'+nameIk[len(nameIk.split('_')[0]):]





                # create ###
                # create buf Ik for retract system ###
                '''
                CreateBufRetractIK = custom_shape_joint.objCreate(partial(mc.group, **{'n': nameIkBufRetract, 'em': True}),
                                                                  Match={"Pos": self.DicFK[KeyPart[0]][-2], "Rot": self.DicFK[KeyPart[0]][-2]},
                                                                  fatherEl=None, childEl=None, typeFunction=None)
                CreateRootRetractIK = custom_shape_joint.objCreate(partial(mc.group, **{'n': nameIkRootRetract, 'em': True}),
                                                                 Match={"Pos": self.DicFK[KeyPart[0]][-2], "Rot": self.DicFK[KeyPart[0]][-2]},
                                                                 fatherEl=CreateBufRetractIK, childEl=None, typeFunction=None)
                '''

                CreateGroupPelvisIK = custom_shape_joint.objCreate(partial(mc.group, **{'n': nameIkRoot, 'em': True}),
                                                                   Match={"Pos": self.DicFK[KeyPart[0]][-2],
                                                                          "Rot": None}, fatherEl=None,
                                                                   childEl=None, typeFunction=None)

                ortIk = custom_shape_joint.objCreate(partial(mc.group, **{'n': nameOrientIk,'em': True}),
                                                     Match={"Pos": self.DicFK[KeyPart[0]][-2],
                                                            "Rot": self.DicFK[KeyPart[0]][-2]},
                                                     fatherEl=CreateGroupPelvisIK, childEl=None, typeFunction=None)

                downIK = custom_shape_joint.objCreate(partial(mc.joint, **{'n': nameIk}),  Match={"Pos": self.DicFK[KeyPart[0]][-2],
                                                                  "Rot": self.DicFK[KeyPart[0]][-2]}, fatherEl=ortIk, childEl=None, typeFunction="joint")

                mc.addAttr(downIK, ln=naming.dicMirrorType['trans'], at='bool', dv=1)
                custom_shape_joint.FusionJointShape(self.DicFK[KeyPart[0]][0], downIK, 0.9, "El_Square",
                                                  self.valColorMaster, self.rotShapeIK)

                #cnsIk = mc.parentConstraint(downIK, offNbsDn, mo=False)
                #mc.delete(cnsIk)
                #mc.connectAttr(downIK + '.rotateX', skNbsDn + '.rotateX')


                if recupName == naming.elb:
                    if self.side == "L" or self.side == "":
                        mc.setAttr(downIK + ".rotateZ", -90)
                        getRot = mc.xform(downIK, q=True, ws=True, ro=True)
                        mc.xform(ortIk, ro=getRot, worldSpace=True)
                        mc.setAttr(downIK + ".rotateZ", 0)
                    else:
                        mc.setAttr(downIK + ".rotateZ", 90)
                        getRot = mc.xform(downIK, q=True, ws=True, ro=True)
                        mc.xform(ortIk, ro=getRot, worldSpace=True)
                        mc.setAttr(downIK + ".rotateZ", 0)
                else:
                    recCv = mc.ls(downIK + '.cv[*]', fl=True)
                    mc.select(recCv)
                    mc.move(0, -1 * (mc.getAttr("%s_WORLD" % (':' + naming.nsTpl + ':' + naming.nsBase + ':' + naming.prefixName[0]) + ".scaleY")), 0, recCv, r=True, ls=True, wd=True)


                mDLOrtIk = mc.createNode('multDoubleLinear', n='mDL'+nameOrientIk[len(nameOrientIk.split('_')[0]):])
                pBld = mc.createNode('pairBlend', n='pBld'+nameOrientIk[len(nameOrientIk.split('_')[0]):])
                for attr in ('X', 'Y', 'Z'):
                    valOrt = mc.getAttr(ortIk+'.rotate'+attr)
                    mc.setAttr(pBld+'.inRotate'+attr+'1', valOrt)
                mc.setAttr(pBld+'.rotateMode', 0)
                mc.setAttr(pBld+'.rotInterpolation', 1)
                mc.connectAttr(pBld+'.outRotate', ortIk+'.r')
                mc.connectAttr(shapeAttrib + ".orientIK", mDLOrtIk+'.input1')
                mc.setAttr(mDLOrtIk+'.input2', 0.1)
                mc.connectAttr(mDLOrtIk+'.output', pBld+'.weight')
                #mc.parent('zizlol', 'taMereEnSlip')



                # ajustement de la shape sur le sol
                ####probleme namespace  et world (parent)
                shape_scale.ShapeSize(downIK,
                                     1 * (mc.getAttr("%s_WORLD" % (':'+naming.nsTpl+':'+naming.nsBase+':'+naming.prefixName[0]) + ".scaleX")),
                                     1 * (mc.getAttr("%s_WORLD" % (':'+naming.nsTpl+':'+naming.nsBase+':'+naming.prefixName[0]) + ".scaleY")),
                                     1 * (mc.getAttr("%s_WORLD" % (':'+naming.nsTpl+':'+naming.nsBase+':'+naming.prefixName[0]) + ".scaleZ")),
                                     self.rotShapeIK)

                mc.select(cl=True)
                mc.setAttr(downIK + ".rotateOrder", k=True)

                # Add Attributs ###
                mc.addAttr(downIK, ln="twist", nn="Twist", at="double", dv=0);
                mc.setAttr(downIK + ".twist", e=True, k=True)
                mc.addAttr(downIK, ln="soft", nn="Soft", at="double", min=0, max=10, dv=0);
                mc.setAttr(downIK + ".soft", e=True, k=True)
                mc.addAttr(downIK, ln="stretch", nn="Stretch", at="double", min=0, max=10, dv=0);
                mc.setAttr(downIK + ".stretch", e=True, k=True)
                mc.addAttr(downIK, ln="squash", nn="Squash", at="double", min=0, max=10, dv=0);
                mc.setAttr(downIK + ".squash", e=True, k=True)
                mc.addAttr(downIK, ln="squashRate", nn="Squash Rate", at="double", min=-10, max=10, dv=0);
                mc.setAttr(downIK + ".squashRate", e=True, cb=True)
                mc.addAttr(downIK, ln="softDistance", nn="Soft Distance", at="double", min=0, max=1, dv=0.1);
                mc.setAttr(downIK + ".softDistance", e=True, cb=True)
                mc.addAttr(downIK, ln="stomp", nn="Stomp", at="double", min=-10, max=10, dv=0);
                mc.setAttr(downIK + ".stomp", e=True, k=True)
                mc.addAttr(downIK, ln="%sRoll" % (self.partDown), nn="%s Roll" % (self.partDownUpper), at="double",min=-10, max=10, dv=0);
                mc.setAttr(downIK + ".%sRoll" % (self.partDown), e=True, k=True)
                mc.addAttr(downIK, ln="ballRoll", nn="Ball Roll", at="double", min=-10, max=10, dv=0);
                mc.setAttr(downIK + ".ballRoll", e=True, k=True)
                mc.addAttr(downIK, ln="%sRoll" % (self.partSlave), nn="%s Roll" % (self.partSlaveUpper), at="double",min=-10, max=10, dv=0);
                mc.setAttr(downIK + ".%sRoll" % (self.partSlave), e=True, k=True)
                mc.addAttr(downIK, ln="%sRoll" % (self.partDown2), nn="%s Roll" % (self.partDown2Upper), at="double", min=-10, max=10, dv=0);
                mc.setAttr(downIK + ".%sRoll" % (self.partDown2), e=True, k=True)
                mc.addAttr(downIK, ln="ballPivot", nn="Ball Pivot", at="double", min=-10, max=10, dv=0);
                mc.setAttr(downIK + ".ballPivot", e=True, k=True)
                mc.addAttr(downIK, ln="%sPivot" % (self.partSlave), nn="%s Pivot" % (self.partSlaveUpper), at="double",min=-10, max=10, dv=0);
                mc.setAttr(downIK + ".%sPivot" % (self.partSlave), e=True, k=True)
                mc.addAttr(downIK, ln="bank", nn="Bank", at="double", min=-10, max=10, dv=0);
                mc.setAttr(downIK + ".bank", e=True, k=True)
                mc.addAttr(downIK, ln="poleVector", nn="Pole Vector", at="enum", en=".:");
                mc.setAttr(downIK + ".poleVector", e=True, cb=True)
                mc.addAttr(downIK, ln="follow%s" % (self.partDownUpper), nn="Follow %s" % (self.partDownUpper),at="double", min=0, max=10, dv=0);
                mc.setAttr(downIK + ".follow%s" % (self.partDownUpper), e=True, k=True)
                """
                mc.addAttr(downIK, ln="spaceSwitch", nn="Space Switch", at="enum", en=".:");
                mc.setAttr(downIK + ".spaceSwitch", e=True, cb=True)
                mc.addAttr(downIK, ln="follow%s" % (self.followMaster), nn="Follow %s" % (self.followMaster),at="double", min=0, max=10, dv=0);
                mc.setAttr(downIK + ".follow%s" % (self.followMaster), e=True, k=True)
                mc.addAttr(downIK, ln="follow%s" % (self.followPelvis), nn="Follow %s" % (self.followPelvis),at="double", min=0, max=10, dv=0);
                mc.setAttr(downIK + ".follow%s" % (self.followPelvis), e=True, k=True)
                if recupName == naming.elb:
                    mc.addAttr(downIK, ln="follow%s" % (self.followHead), nn="Follow %s" % (self.followHead),at="double", min=0, max=10, dv=0);
                    mc.setAttr(downIK + ".follow%s" % (self.followHead), e=True, k=True)
                else:
                    pass
                """
                # rotateOrder ###
                if recupName == naming.elb:
                    mc.setAttr(downIK + ".rotateOrder", 2)
                else:
                    mc.setAttr(downIK + ".rotateOrder", 0)
                # creer un loc pour connecter le Distance Dim
                createTpDistDim = custom_shape_joint.objCreate(partial(mc.spaceLocator, **{'n': nameDistDim}),
                                                             Match={"Pos": self.DicFK[KeyPart[0]][-2],
                                                                    "Rot": self.DicFK[KeyPart[0]][-2]},
                                                             fatherEl=RootBuf, childEl=None,
                                                             typeFunction={"spaceLocator": {"visibility": 0}})
                mc.addAttr(createTpDistDim, ln=naming.autoClavReparent, at='bool', dv=True)
                createRootTpDistDim = custom_shape_joint.objCreate(partial(mc.group,
                                                                               **{'n': nameDistDimRoot, 'em': True}),
                                                                 Match={"Pos": self.DicFK[KeyPart[0]][-2],
                                                                        "Rot": self.DicFK[KeyPart[0]][-2]},
                                                                 fatherEl=downIK, childEl=None, typeFunction=None)
                #mc.orientConstraint(createRootTpDistDim, skNbsDn, mo=True)
                mc.pointConstraint(createRootTpDistDim, createTpDistDim)
                ## Ajouter shapeAttribut avec Ctrs IK ###
                mc.parent(shapeAttrib, downIK, s=True, add=True)
                recupRootTpDistDim.append(createRootTpDistDim)
                recupIK.append(downIK)
            #mc.orientConstraint(downIK, mc.listRelatives(infDn, p=True)[0], mo = True)
            #mc.orientConstraint(downIK, mc.listRelatives(lsLastJnt, p=True)[0], mo=True)

            ########### create IKHandle #####################
            # creer pole vector
            ''' names '''
            namePoleVec = naming.nameFormat(naming.prefixName["c"], naming.polV + recupName, self.side,
                                                  KeyPart[0], order=[0, 1, 2, 3], option=None)
            namePoleVecRoot = naming.nameFormat(naming.prefixName["root"], naming.polV + recupName,
                                                      self.side, KeyPart[0], order=[0, 1, 2, 3], option=None)
            nameTampDistDim = naming.nameFormat(naming.prefixName["distDim"], recupName, self.side,
                                                      KeyPart[0], order=[0, 1, 2, 3], option=None)
            namejoint1 = naming.nameFormat(naming.prefixName["jts"], self.partTop, self.side,
                                                 KeyPart[0], order=[0, 1, 2, 3], option=None)
            namejoint2 = naming.nameFormat(naming.prefixName["jts"], self.partTop + "IK", self.side,
                                                 KeyPart[0], order=[0, 1, 2, 3], option=None)
            nameIkHandle = naming.nameFormat(naming.prefixName["ik"],
                                                   recupName + naming.prefixName["jts"], self.side, KeyPart[0],
                                                   order=[0, 1, 2, 3], option=None)
            nameTampPoleVecRoot = naming.nameFormat(naming.prefixName["root"],
                                                          naming.tampPolV  + recupName, self.side, KeyPart[0],
                                                          order=[0, 1, 2, 3], option=None)
            nameUpVRoot = naming.nameFormat(naming.prefixName["root"], naming.upV + recupName,
                                                  self.side, KeyPart[0], order=[0, 1, 2, 3], option=None)
            nameTampPoleVec = naming.nameFormat(naming.prefixName["upv"], naming.polV + recupName,
                                                      self.side, KeyPart[0], order=[0, 1, 2, 3], option=None)
            nameIkIkHandle2 = naming.nameFormat(naming.prefixName["ik"], recupName, self.side,
                                                      KeyPart[0], order=[0, 1, 2, 3], option=None)

            nameExpTwistFollow = naming.nameFormat(naming.prefixName["exp"],
                                                         "TwistFollow" + self.partDownUpper, self.side, KeyPart[0],
                                                         order=[0, 1, 2, 3], option=None)
            nameExpIkBlend = naming.nameFormat(naming.prefixName["exp"], "IKBlend" + recupName,
                                                     self.side, KeyPart[0], order=[0, 1, 2, 3], option=None)
            nameExpStretch = naming.nameFormat(naming.prefixName["exp"], "Stretch" + recupName,
                                                     self.side, KeyPart[0], order=[0, 1, 2, 3], option=None)

            # create pole vector ###
            createPoleVec = custom_shape_joint.objCreate(partial(mc.joint, **{'n': namePoleVec}),
                                                       Match={"Pos": recupPoleVec[i], "Rot": recupPoleVec[i]},
                                                       fatherEl=None, childEl=None, typeFunction={
                    "joint": {"drawStyle": 2, "overrideEnabled": 0, "overrideDisplayType": 0}})
            custom_shape_joint.FusionJointShape(recupPoleVec[i], createPoleVec, 0.3, "El_Cross", self.valColorEnd,
                                              self.rotShapePoleVec)
            CreateGroupPoleVec = custom_shape_joint.objCreate(partial(mc.group, **{'n': namePoleVecRoot, 'em': True}),
                                                            Match={"Pos": createPoleVec, "Rot": createPoleVec},
                                                            fatherEl=recupgetRootFK[0], childEl=createPoleVec,
                                                            typeFunction=None)
            # creer un group tamp pour connecter la distance dim et le syst de poleVector ###
            grpTampDistDim = custom_shape_joint.objCreate(partial(mc.group, **{'n': nameTampDistDim, 'em': True}),
                                                        Match={"Pos": RootBuf, "Rot": RootBuf}, fatherEl=RootBuf,
                                                        childEl=None, typeFunction={"group": {"visibility": 0}})
            mc.addAttr(grpTampDistDim, ln=naming.autoClavReparent, at='bool', dv=True)


            if namespace.getModuleFromeNspace(mc.namespaceInfo(cur=True)) == naming.nsLeg:
                mc.pointConstraint(lsFkControl[0], grpTampDistDim)
            # create chain joints to poleVector system ###
            chainJtsBase = custom_shape_joint.objCreate(partial(mc.joint, **{'n': namejoint1}),
                                                      Match={"Pos": RootBuf, "Rot": RootBuf}, fatherEl=grpTampDistDim,
                                                      childEl=None, typeFunction=None)
            chainJts = custom_shape_joint.objCreate(partial(mc.joint, **{'n': namejoint2}),
                                                  Match={"Pos": createTpDistDim, "Rot": createTpDistDim},
                                                  fatherEl=chainJtsBase, childEl=None, typeFunction=None)
            CreateIkJts = custom_shape_joint.objCreate(partial(mc.ikHandle,
                                                                   **{'n': nameIkHandle, 'sj': chainJtsBase,
                                                                      'ee': chainJts, 'sol': self.IkType}), Match=None,
                                                     fatherEl=createTpDistDim, childEl=None, typeFunction={
                    "ikHandle": {"snapEnable": 0, "poleVectorX": 0, "poleVectorY": 0, "poleVectorZ": 0}})
            # root tampPoleVector ###
            rootTampPoleV = custom_shape_joint.objCreate(partial(mc.spaceLocator, **{'n': nameTampPoleVecRoot}),
                                                       Match={"Pos": downIK, "Rot": chainJtsBase}, fatherEl=chainJts,
                                                       childEl=None, typeFunction={"spaceLocator": {"visibility": 0}})
            mc.pointConstraint(downIK, rootTampPoleV);
            mc.pointConstraint(grpTampDistDim, rootTampPoleV)
            # creer SystemConnect poleVector ###      
            rootUpV = custom_shape_joint.objCreate(partial(mc.spaceLocator, **{'n': nameUpVRoot}),
                                                 Match={"Pos": rootTampPoleV, "Rot": rootTampPoleV},
                                                 fatherEl=rootTampPoleV, childEl=None,
                                                 typeFunction={"spaceLocator": {"visibility": 0}})
            # tampPoleVector ###
            TampPoleV = custom_shape_joint.objCreate(partial(mc.spaceLocator, **{'n': nameTampPoleVec}),
                                                   Match={"Pos": recupPoleVec[i], "Rot": recupPoleVec[i]},
                                                   fatherEl=None, childEl=None, typeFunction=None)
            # connection rootPoleVector with tampPoleVector ###
            mc.parentConstraint(TampPoleV, CreateGroupPoleVec)



            # creer IK
            recupIntIkHandle = []
            recuppointConsWeight = []
            #print recupgetRootFK
            #print recupgetRootFK[-1]
            if (self.IkType != 'ikSplineSolver'):
                CreateIk = [custom_shape_joint.objCreate(partial(mc.ikHandle,
                                                                     **{'n': nameIkIkHandle2, 'sj': lsFkControl[0],
                                                                        'ee': recupgetRootFK[-1], 'sol': self.IkType}),
                                                       Match=None, fatherEl=RootBuf, childEl=None,
                                                       typeFunction={"ikHandle": {"snapEnable": 0, "visibility": 0}})]
                # create Constraint
                pointCnsgrpTampDistDim = mc.pointConstraint(grpTampDistDim, CreateIk[0], w=0)
                pointCnscreateTpDistDim = mc.pointConstraint(createTpDistDim, CreateIk[0], w=1)
                cnst = links.getCnstGraph(pointCnscreateTpDistDim[0])
                mc.poleVectorConstraint(createPoleVec, CreateIk[0])
                recupIntIkHandle.append(CreateIk[0])


            recupIkHandleLeg.append(recupIntIkHandle)
            #mc.connectAttr(downIK + '.worldMatrix[0]', mltMAt + '.matrixIn[0]')
            cnstToDel = mc.parentConstraint(createRootTpDistDim, revWristIK, mo=True)
            #mc.delete(cnstToDel)
            """
            dicAttr={}
            dicAttr['translate'] = ['X', 'Y', 'Z']
            dicAttr['rotate'] = ['X', 'Y', 'Z']
            dicAttr['scale'] = ['X', 'Y', 'Z']
            #dicAttr['shear'] = ['X', 'Y', 'Z']
            for key in dicAttr.keys():
                for i in dicAttr[key]:
                    mc.connectAttr(dM+'.output'+key[0].capitalize()+key[1:]+i, revWristIK+'.'+key+i)
            """
            mc.parent(ikWrist[0], infWrist)
            #mc.connectAttr(downIK+'.r', infWrist+'.r')

            ## connection avec expression
            self.valAttrAdjust = 10
            """
            ExpressionSyst = ("%s.%s_%s%sW0" % (
            constOrient1[0], naming.prefixName[31], naming.hip, self.side) + " = 1-$valAttr" + ";\n")
            ExpressionSyst2 = ExpressionSyst + ("%s.%s_footIK%sW1" % (
            constOrient1[0], naming.prefixName[2], self.side) + " = $valAttr" + ";\n")
            """

            ##derive for the ARM##
            if recupName == naming.elb:
                if self.side == "L" or self.side == "":
                    ExpressionSyst = ("%s.rotateY" % (rootUpV) + " = -%s*$valAttr" % (downIK + ".rotateX") + ";\n")
                else:
                    ExpressionSyst = ("%s.rotateY" % (rootUpV) + " = %s*$valAttr" % (downIK + ".rotateX") + ";\n")


            ExpressionSyst = ("%s.rotateY" % (rootUpV) + " = %s*$valAttr" % (downIK + ".rotateY") + ";\n")
            """
            ExpressionTwist = (
            "%s.twist" % (CreateIk[0]) + " = (%s/%s)*90" % (downIK + ".twist", self.valAttrAdjust) + ";\n")
            """

            mc.expression(s="$valAttr = " + downIK +".follow%s"%(self.partDownUpper)+ "/%s;\n%s" % (
            self.valAttrAdjust, ExpressionSyst), n=nameExpTwistFollow)

            # connect IK blend with Ctr IK
            #ExpressionIKBlend = (
            #"%s.ikBlend" % (CreateIk[0]) + " = " + "(%s/%s)" % (shapeAttrib + ".ikBlend", self.valAttrAdjust) + ";\n")
            #mc.expression(s=ExpressionIKBlend, n=("expr_IKBlend%s" % (self.side)))

            nBaseNode = namespace.getNodeName(CreateIk[0])
            nMDL = 'mDL' + nBaseNode[len(nBaseNode.split('_')[0]) :]
            mDL = mc.createNode('multDoubleLinear', n=nMDL)
            mc.setAttr(mDL+'.input2', .1)
            mc.connectAttr(shapeAttrib + '.ikBlend', mDL+'.input1')
            mc.connectAttr(mDL + '.output', CreateIk[0]+'.ikBlend')
            cndBlend = mc.createNode('condition', n='cnd_ikBlend')
            mc.setAttr(cndBlend + '.secondTerm', 1)
            mc.setAttr(cndBlend + '.operation', 0)
            mc.setAttr(cndBlend + '.colorIfTrueR', 1)
            mc.setAttr(cndBlend + '.colorIfFalseR', 0)
            mc.connectAttr(mDL + '.output', cndBlend + '.firstTerm')
            mc.connectAttr(cndBlend + '.outColorR', ikWrist[0] + '.ikBlend')


            # connect syst Squash Rate
            NodeMultDoubleLinear = mc.shadingNode("multDoubleLinear",
                                                  n="mltDblLin_%s%s" % (recupName, self.side),
                                                  asUtility=True)
            mc.setAttr("%s.input2" % (NodeMultDoubleLinear), -0.15)
            mc.connectAttr("%s.squashRate" % (downIK), "%s.input1" % (NodeMultDoubleLinear), force=True)
            NodeaddDoubleLinear = mc.shadingNode("addDoubleLinear",
                                                 n="addDbleLin_%s%s" % (recupName, self.side),
                                                 asUtility=True)
            mc.setAttr("%s.input2" % (NodeaddDoubleLinear), -0.5)
            mc.connectAttr("%s.output" % (NodeMultDoubleLinear), "%s.input1" % (NodeaddDoubleLinear), force=True)

            ############################# Stretch ################################################################################################
            # recup direction Jts par rapport au 2eme jt de la chaine

            for i, ElemFK in enumerate(KeyPart[1][1:2]):
                directionAim = mc.aimConstraint(ElemFK, q=True, aim=True)
                recup_Direct = []
                for each2 in directionAim:
                    if directionAim[0] == 0:
                        pass
                    else:
                        valName = "X"
                    if directionAim[1] == 0:
                        pass
                    else:
                        valName = "Y"
                    if directionAim[2] == 0:
                        pass
                    else:
                        valName = "Z"
                    recup_Direct.append(valName)

            concatVal = 0
            for i, each in enumerate(recupgetRootFK[1:]):
                concatVal += float(mc.getAttr(each + ".translate%s" % (recup_Direct[0])))

            ########### creer distance dimension ###############
            # creer un group No Touch
            NameNoTouch = naming.nameFormat("NoTouch", recupName, self.side, KeyPart[0], order=[0, 1, 2, 3],
                                                  option=None)
            GrpNoTouch = custom_shape_joint.objCreate(partial(mc.group, **{'n': NameNoTouch, 'em': True}),
                                                    Match=None, fatherEl=None, childEl=None, typeFunction=None)

            ## Distance Dimension
            if 2 < 2:
                mc.warning("Select Minimun Two Elements :)")
            else:
                concat = (RootBuf, downIK)

                recupPositions = []
                for i, each in enumerate(concat):
                    positions = mc.xform(each, q=True, ws=True, translation=True);
                    recupPositions.append(positions)

                # creation Distance Dimension
                distDim = mc.distanceDimension(sp=(recupPositions[0][0], recupPositions[0][1], recupPositions[0][2]),
                                               ep=(recupPositions[-1][0], recupPositions[-1][1], recupPositions[-1][2]))
                mc.setAttr(distDim + ".visibility", 1)
                recupLocators = mc.listConnections(distDim)
                NodeDecompMatrix = mc.shadingNode("decomposeMatrix",
                                                  n="decMatDistDim_%s%s" % (recupName, self.side),
                                                  asUtility=True)
                NodeDecompMatrix2 = mc.shadingNode("decomposeMatrix",
                                                   n="decMatDistDim2_%s%s" % (recupName, self.side),
                                                   asUtility=True)
                mc.connectAttr("%s.worldMatrix[0]" % (grpTampDistDim), "%s.inputMatrix" % (NodeDecompMatrix),
                               force=True);
                mc.connectAttr("%s.outputTranslate" % (NodeDecompMatrix), "%s.endPoint" % (distDim), force=True)
                mc.connectAttr("%s.worldMatrix[0]" % (createTpDistDim), "%s.inputMatrix" % (NodeDecompMatrix2),
                               force=True);
                mc.connectAttr("%s.outputTranslate" % (NodeDecompMatrix2), "%s.startPoint" % (distDim), force=True)

            # option SplineSyst ####################################################################################################################################
            """
            if optionSplineSyst == "on":
                ############################ create System Spine Arm #####################################
                # add attribut
                mc.addAttr(shapeAttrib, ln="attr_%s" % (recupName), nn="Attr_%s" % (recupName), at="enum", en=".:");
                mc.setAttr(shapeAttrib + ".attr_%s" % (recupName), e=True, cb=True)
                mc.addAttr(shapeAttrib, ln="slidde_%s" % (recupName), nn="Slidde_%s" % (recupName), at="double", min=0,
                           max=10, dv=0);
                mc.setAttr(shapeAttrib + ".slidde_%s" % (recupName), e=True, k=True)
                # mc.addAttr(shapeAttrib,ln="stretchFull",nn="StretchFull", at="double", min=0, max=10, dv=0); mc.setAttr(shapeAttrib +".stretchFull", e=True, k=True)
                mc.addAttr(shapeAttrib, ln="retract_%s" % (recupName), nn="Retract_%s" % (recupName), at="double",
                           min=0, max=10, dv=0);
                mc.setAttr(shapeAttrib + ".retract_%s" % (recupName), e=True, k=True)
                nameSlidde = "slidde_%s" % (recupName)
                # adjust List ###
                lsFkControl[-1] = NameLastJt
                # create SplineSyst ###
                createSplineSystem = SplineSystemArmLeg.createSplineSyst(self, lsFkControl, numbFk=len(lsFkControl),
                                                                         numbFactorSk=6, name=recupName, side=self.side,
                                                                         sizeSk=0.2, inc=KeyPart[0], axis='Z',
                                                                         offset=0.2, partTop=self.partTop,
                                                                         nameC_Ik=nameIk, shapeToC=shapeAttrib,
                                                                         setName=self.setNameType,
                                                                         setAttrib=self.setAttributName,
                                                                         retractSlidde=nameSlidde, size=0.5, subdLoft=2,
                                                                         smoothLoft=2, axisVal=[0, 0, 0.2])
                # tamponCns Foot/Hand ###
                ## names
                nameTampCns = Nomenclature.nameFormat(self, Nomenclature.prefixName["cons"], recupName + "End",
                                                      self.side, KeyPart[0], order=[0, 1, 2, 3], option=None)
                lstTampCns.append(nameTampCns)
                # create ###
                matchElem = createSplineSystem["transf"][-1]
                createTampCns = CustomShapeJoint.objCreate(self, partial(mc.spaceLocator, **{'n': nameTampCns}),
                                                           Match={"Pos": matchElem, "Rot": matchElem},
                                                           fatherEl=matchElem, childEl=None,
                                                           typeFunction={"spaceLocator": {"visibility": 0}})
                lsRootAimUpV.append(createSplineSystem["rootAimUpV"][0])
                # expression Part ###
                self.valAttrAdjust += 0.1
                valStretchFull = "*(1-(%s/%s))" % (shapeAttrib + ".retract_%s" % (recupName), self.valAttrAdjust)
            else:
                nameTampCns = "no_cns"
                lstTampCns.append(nameTampCns)
                valStretchFull = "*1"
            """
            nameTampCns = "no_cns"
            lstTampCns.append(nameTampCns)


            ### STRETCH - SOFTIK - SQUASH ####################################
            decompMatrix = mc.shadingNode("decomposeMatrix", n="decompMtx_%s_%s" % (recupName, KeyPart[0]),
                                          asUtility=True)
            mc.connectAttr((recupgetRootFK[0] + ".worldMatrix[0]"), (decompMatrix + ".inputMatrix"))
            valStretch = ""
            varStringStretch = "// STRETCH"
            varStretch = "float $cstretch = %s*%s/%s;" % (downIK + ".stretch", shapeAttrib+'.ikBlend', self.valAttrAdjust*10)
            varSoft = "float $csoft = %s/%s;" % (downIK + ".soft", self.valAttrAdjust)
            varSquash = "float $csquash = %s/%s;" % (downIK + ".squash", self.valAttrAdjust)
            varDistance = "float $d = float(%s.distance);" % (distDim)
            concatScale = ""
            concatChain = "float $dchain = (0"
            varF = "float $f = 1;"
            varW = "float $w = 1;"
            varCondition1 = "if ($d>$dchain) $w=$dchain/$d;"
            varSoftF = "float $fsoft = 1;"
            varSoftW = "float $wsoft = 1;"
            expSoft = "if($csoft>0) {\n float $dsoft=%s;\n float $ds=$dsoft*$dchain;\n float $da=$dchain-$ds;\n float $deff=$d;\n if($d>=$da) $deff=$ds*(1-exp(-1*($d-$da)/$ds))+$da;\n " % (
            downIK + ".softDistance")
            expSoft2 = expSoft + "$wsoft=$deff/$d;\n $w=(1-$csoft)*$w+$csoft*$wsoft;\n $fsoft=1/$w;\n $w=$cstretch+(1-$cstretch)*$w;\n"
            expSoft3 = expSoft2 + " %s.%s=1-$w;\n %s.%s=$w;\n}" % (cnst.keys()[0], namespace.getNodeName(cnst[pointCnscreateTpDistDim[0]]['driverAttr'][grpTampDistDim]),
                cnst.keys()[0],namespace.getNodeName(cnst[pointCnscreateTpDistDim[0]]['driverAttr'][createTpDistDim])) + " else {\n %s.%s=0;\n %s.%s=1;\n}\n" % (
                cnst.keys()[0], namespace.getNodeName(cnst[pointCnscreateTpDistDim[0]]['driverAttr'][grpTampDistDim]),
                cnst.keys()[0], namespace.getNodeName(cnst[pointCnscreateTpDistDim[0]]['driverAttr'][createTpDistDim]))
            expStretch = "if($cstretch>0) {\n if($d>$dchain) $f=(1-$cstretch + $cstretch*$d/$dchain);\n $fsoft=(1-$cstretch)+$fsoft*$cstretch;\n $f=$f*(1-$csoft)+$fsoft*($csoft);\n} "
            expSquash = "float $sAim=1;\nfloat $sUp=1;"

            getSquash = ""
            for z, each in enumerate(recupgetRootFK[1:]):
                varScale = "float $cscale%s = %s;\n" % (z + 1, lsFkControl[z] + (".scale%s" % (recup_Direct[0])))
                concatScale += varScale
                varScale2 = "%s" % (lsFkControl[z] + (".scale%s" % (recup_Direct[0])))
                varLength = "%s" % (float(mc.getAttr(each + ".translate%s" % (recup_Direct[0]))))
                if self.side in naming.chkSideRight:
                    varLength = "%s" % (abs(float(mc.getAttr(each + ".translate%s" % (recup_Direct[0])))))
                concatChain += " + %s" % (varLength) + "*$cscale%s" % (z + 1)

                squatch = "\n$sAim=$f*$cscale%s;\n$sUp=1;\n" % (z + 1)
                squash2 = squatch + "if($csquash>0) $sUp=1-$csquash+$csquash*pow($sAim,%s.output);\n" % (
                NodeaddDoubleLinear)

                ValT = float(mc.getAttr(each + ".translate%s" % (recup_Direct[0])))
                part = "%s.translate%s =" % (each, recup_Direct[0]) + str(ValT) + "*$f ;\n"
                getSquash += squash2 + part + "%s.stretch=$sAim;\n%s.squash=$sUp;\n" % (
                lsFkControl[z], lsFkControl[z])

            concatChain += ")*%s.outputScaleY" % (decompMatrix)
            concatExprPart1 = "%s\n%s\n%s\n%s\n%s%s\n%s;\n%s\n%s\n%s\n%s\n%s\n" % (
            varStringStretch, varStretch, varSoft, varSquash, concatScale, varDistance, concatChain, varF, varW,
            varCondition1, varSoftF, varSoftW)
            concatExprPart2 = concatExprPart1 + "%s\n%s\n%s\n%s\n" % (expSoft3, expStretch, expSquash, getSquash)
            mc.expression(s=concatExprPart2, n=("expr_StretchElem%s" % (self.side)))

            ## parentage
            mc.select(cl=True)
            mc.parent(GrpNoTouch, hookRoot)
            mc.parent(mc.pickWalk(distDim, d="up"), GrpNoTouch)
            mc.parent(CreateGroupPelvisIK, hookRoot)

            mc.parent(TampPoleV, rootUpV)
            # parentage HookSpine with RIG
            mc.parent(hookRoot, naming.RIG)
            # parentage switch Attrib
            mc.parent(renameAttrib, naming.switchs['root'])

            # create NodeMultDoubleLinear to drive scale of sk
            recupMultDbleLinScale1 = []
            recupMultDbleLinScale2 = []
            for u, each in enumerate(lsFkControl[:-1]):
                name = RenameRig.NewNameRig(each, naming.prefixName[2], "")
                MultDbleLinScale1 = mc.shadingNode("multDoubleLinear", n="mltDblLinScaleAxe1%s" % (name),
                                                   asUtility=True)
                mc.setAttr("%s.input1" % (MultDbleLinScale1), 1)
                mc.connectAttr("%s.squash" % (each), "%s.input2" % (MultDbleLinScale1), force=True)
                MultDbleLinScale2 = mc.shadingNode("multDoubleLinear", n="mltDblLinScaleAxe2%s" % (name),
                                                   asUtility=True)
                mc.setAttr("%s.input1" % (MultDbleLinScale2), 1)
                mc.connectAttr("%s.squash" % (each), "%s.input2" % (MultDbleLinScale2), force=True)
                recupMultDbleLinScale1.append(MultDbleLinScale1)
                recupMultDbleLinScale2.append(MultDbleLinScale2)
            """
            for t, each in enumerate(lsFkControl[:-1]):
                # tmp box
                newNameBox = "%s_%s" % ("boxLeg", each)
                mc.select(cl=True)
                positions = mc.xform(each, q=True, ws=True, translation=True)
                rotations = mc.xform(each, q=True, ws=True, ro=True)
                createBox = mc.polyCube(n=newNameBox, d=0.5, h=0.5, w=0.5)
                creatCubeShape = mc.pickWalk(createBox[0], direction="down")
                mc.setAttr(creatCubeShape[0] + ".overrideEnabled", 1);
                mc.setAttr(creatCubeShape[0] + ".overrideDisplayType", 2)
                mc.move(positions[0], positions[1], positions[2], createBox)
                mc.parent(createBox[0], each)
                mc.rotate(0, 0, 0, createBox[0])
                mc.select(cl=True)
                # connect with scale (report to sk )
                mc.connectAttr("%s.output" % (recupMultDbleLinScale1[t]), "%s.scaleX" % (createBox[0]), force=True)
                mc.connectAttr("%s.output" % (recupMultDbleLinScale2[t]), "%s.scaleZ" % (createBox[0]), force=True)
            """
        #mc.connectAttr(downIK+'.ikBlend', ikWrist[0]+'.ikBlend')
        mc.connectAttr(downIK + ".twist", CreateIk[0] + '.twist', f=True)
        nspace = mc.namespaceInfo(cur=True)
        moduleType = namespace.getModuleFromeNspace(nspace)
        nRootArc = naming.nArc[moduleType.lower()]
        #print 'ICI', recupIkHandleLeg[0][0]
        rigArc = arcCtrl.crtRibbon(recupIkHandleLeg[0][0], 3, self.side, nRootArc)
        lSaArc = []
        for sa in rigArc['sqsh']:
            mc.connectAttr(lsFkControl[1]+'.squash', sa+'.scaleY')
            mc.connectAttr(lsFkControl[1]+ '.squash', sa+ '.scaleZ')
        mc.parent(rigArc['grpSa'], hookRoot)

        linksLib.crtMatchIKFK(downIK, lsFkControl, shapeAttrib)
        lCtrl = [downIK, shapeAttrib]
        for ctrl in  lsFkControl:
            lCtrl.append(ctrl)
        for ctrl in rigArc['lCtrl']:
            lCtrl.append(ctrl)
        lCtrl.append(createPoleVec)

        doAutoClav = 0
        if mc.attributeQuery(naming.tplAutoClavDock, n=parentTPL, ex=True) and mc.getAttr(parentTPL + '.' + naming.tplAutoClavDock) == True:
            dataNode = mc.ls(self.nspaceTPL + ':*.'+naming.isDataNode, o=True)[0]
            doAutoClav = mc.getAttr(dataNode+'.'+naming.autoClav)
        return recupConsLeg, recupIK, recupIkHandleLeg, recupRootTpDistDim, recupShapAttr, lstTampCns, lCtrl, doAutoClav


###### LEG #############################################################################################
class crtLegRig(RigLeg):


    def __init__(self, sidePart, nspaceRIG, *args):
        self.side = ''
        self.OrientLegJts = config.ConfigAxis.aimJointsLegL
        self.RotateOrder = config.ConfigAxis.rotateOrderLegL
        self.ElType = "El_Square"
        self.valColor = "Yellow"
        self.valColorEnd = "Yellow"
        self.valColorMaster = "RedDark"

        if sidePart in naming.chkSideLeft:
            self.side = naming.dicSide['L']
            self.valColor = "RedMedium"
            self.valColorEnd = "RedDark"
            self.valColorMaster = "Red"

        elif sidePart in naming.chkSideRight:
            self.side = naming.dicSide['R']
            self.OrientLegJts = config.ConfigAxis.aimJointsLegR
            self.RotateOrder = config.ConfigAxis.rotateOrderLegR
            self.valColor = "BlueMedium"
            self.valColorEnd = "BlueDark"
            self.valColorMaster = "Blue"

        self.name = "%s" % (naming.leg)
        self.rotShapeIK = [0, 0, 0]
        self.rotShapeFK = [0, 0, 0]
        self.IkType = 'ikRPsolver'
        self.Prefix = naming.prefixName[0]
        self.rotShapePoleVec = [90, 0, 0]
        self.valAttrAdjust = 10
        ## definir un nombre de bones
        self.numbJts = 6

        ##for derive to arm module##
        self.partTop = naming.hip
        self.partMiddle = naming.kne
        self.partDown = naming.foo
        self.partDownUpper = "Foot"
        self.partMaster = naming.pelv
        self.partSlave = naming.toes
        self.partSlaveUpper = "Toes"
        self.partDown2 = naming.heel
        self.partDown2Upper = "Heel"
        self.followMaster = "World"
        self.followPelvis = "Pelvis"


        self.nspaceTPL = 'TPL:' + nspaceRIG
        self.nspaceRIG = nspaceRIG


    def legRig(self, sidePart, *args):

        #VerifBaseExist = CreateBaseRig.BaseRig(self)
        ## Inspecter si element existe
        InspectionLeg = FilterGuideE.InspectE(self, crtLegRig.__init__(self, sidePart, self.nspaceRIG), self.nspaceTPL)
        self.parent = links.getParentTPL(self.nspaceTPL + ':')[0]
        namespace.setNspace(self.nspaceRIG)
        ## Creation du World
        self.CreateLeg = RigLeg.CreateLeg(self, InspectionLeg, crtLegRig.__init__(self, sidePart, self.nspaceRIG), self.parent)
        return self.CreateLeg

