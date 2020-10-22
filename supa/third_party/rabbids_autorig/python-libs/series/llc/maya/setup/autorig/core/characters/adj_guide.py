# coding: utf-8
# Copyright (c) 2016 Ubisoft Motion Pictures

__author__ = "David"
__refactor_date__ = 20180608
__refactor_author__ = "Juline"

import maya.cmds as mc

from series.llc.maya.setup.autorig.core import naming, namespace, axis, custom_shape_joint, links
from series.llc.maya.setup.autorig.core.elements import RenameRig
from series.llc.maya.setup.autorig.core.characters import node_on_surface


def DuplicateExtremite(Elements, NumbE, Direction, countElement, valcount, numbElement, adjMr, gpElement, stockBufMr,
                       nameBaseElement, bufMr, *args):
    if Direction == 0:
        axis.Posr(0, 0, -(round((((1 * (valcount + 1))) / float(NumbE)), 4)) + 0.6, bufMr)
    elif Direction == 1:
        axis.Posr((round((((1 * (valcount + 1))) / float(NumbE)), 4)) - 0.6, 0, 0, bufMr)
    elif Direction == 2:
        axis.Posr(-(round((((1 * (valcount + 1))) / float(NumbE)), 4)) + 0.6, 0, 0, bufMr)
    valcount += 1
    return stockBufMr


def AdjFoot(LastElem, MastElem, NameElem, ShapeType, Color, *args):
    #print LastElem
    #print MastElem
    #print NameElem
    #print ShapeType
    #print Color
    NameAdjFootLeft = RenameRig.NewNameStringOnly(LastElem, NameElem, "bankG", 0)
    NameRootFootLeft = RenameRig.NewNameStringOnly(LastElem, NameElem, "RootbankG", 0)
    NameAdjFootRight = RenameRig.NewNameStringOnly(LastElem, NameElem, "bankD", 0)
    NameRootFootRight = RenameRig.NewNameStringOnly(LastElem, NameElem, "RootbankD", 0)
    #print NameAdjFootLeft
    #print NameRootFootLeft
    #print NameAdjFootRight
    #print NameRootFootRight
    positions = mc.xform(LastElem, q=True, ws=True, translation=True)
    rotations = mc.xform(LastElem, q=True, ws=True, ro=True)
    mc.select(cl=True)
    adjBank = mc.joint(n=NameAdjFootLeft, p=positions, o=rotations, rad=1)
    custom_shape_joint.FusionJointShape(LastElem, adjBank, 0.2, ShapeType, Color, [0, 0, 0])
    CreateGroup = custom_shape_joint.GrpP(adjBank, NameRootFootLeft)
    mc.parent(CreateGroup, LastElem)
    mc.move(0.6, 0, 0, CreateGroup, r=True)
    mc.select(cl=True)
    adjBank = mc.joint(n=NameAdjFootRight, p=positions, o=rotations, rad=1)
    custom_shape_joint.FusionJointShape(LastElem, adjBank, 0.2, ShapeType, Color, [0, 0, 0])
    CreateGroup = custom_shape_joint.GrpP(adjBank, NameRootFootRight)
    mc.parent(CreateGroup, LastElem)
    mc.move(-0.6, 0, 0, CreateGroup, r=True)
    positions = mc.xform(MastElem, q=True, ws=True, translation=True)
    rotations = mc.xform(MastElem, q=True, ws=True, ro=True)

#####################################################################################################################################################
def AdjRoll(LastElem, MastElem, NameElem, ShapeType, Color, ElemFront, ElemBack, Elem, name, connect, lock1, lock2, lock3, valD, valG, *args):
    NameAdjSideLeft = RenameRig.NewNameStringOnly(LastElem, NameElem, "%sG" % name, 0)
    NameAdjSideRight = RenameRig.NewNameStringOnly(LastElem, NameElem, "%sD" % name, 0)
    NameRootSideLeft = RenameRig.NewNameRig(NameAdjSideLeft, naming.prefixName[0],
                                            naming.prefixName[31])
    NameRootSideRight = RenameRig.NewNameRig(NameAdjSideRight, naming.prefixName[0],
                                             naming.prefixName[31])

    NameMasterSide2 = RenameRig.NewNameStringOnly(LastElem, NameElem, "Master%s" % name, 0)
    NameMasterSide = RenameRig.NewNameRig(NameMasterSide2, naming.prefixName[0],
                                          naming.prefixName[31])

    positions = mc.xform(LastElem, q=True, ws=True, translation=True);
    rotations = mc.xform(LastElem, q=True, ws=True, ro=True)
    mc.select(cl=True)
    # create Master Bank Side
    MasterGroup = custom_shape_joint.GrpEmpty(LastElem, NameMasterSide)
    mc.select(cl=True)
    # create Bank Side
    adjBank = mc.joint(n=NameAdjSideLeft, p=positions, o=rotations, rad=1)
    custom_shape_joint.FusionJointShape(LastElem, adjBank, 0.2, ShapeType, Color, [0, 0, 0])
    CreateGroup = custom_shape_joint.GrpP(adjBank, NameRootSideLeft)
    mc.parent(CreateGroup, MasterGroup)
    mc.move(valD[0], valD[1], valD[2], CreateGroup, r=True)
    mc.setAttr("%s.translate%s" % (adjBank, lock3), lock=True)
    mc.select(cl=True)
    adjBank = mc.joint(n=NameAdjSideRight, p=positions, o=rotations, rad=1)
    custom_shape_joint.FusionJointShape(LastElem, adjBank, 0.2, ShapeType, Color, [0, 0, 0])
    CreateGroup = custom_shape_joint.GrpP(adjBank, NameRootSideRight)
    mc.parent(CreateGroup, MasterGroup);
    mc.move(valG[0], valG[1], valG[2], CreateGroup, r=True)
    mc.setAttr("%s.translate%s" % (adjBank, lock3), lock=True)
    mc.select(cl=True)
    mc.parent(MasterGroup, MastElem, )
    links.PointConst(LastElem, MasterGroup, skip=connect, weight=True)

    ## Create Bank Front and Back
    # create Master Bank Front
    NameAdjFront = RenameRig.NewNameStringOnly(ElemFront, NameElem, "%szfront" % name, 0)
    NameMasterFront2 = RenameRig.NewNameStringOnly(ElemFront, NameElem, "MasterFront%s" % name, 0)
    NameMasterFront = RenameRig.NewNameRig(NameMasterFront2, naming.prefixName[0],
                                           naming.prefixName[31])

    positions = mc.xform(ElemFront, q=True, ws=True, translation=True);
    rotations = mc.xform(ElemFront, q=True, ws=True, ro=True)
    mc.select(cl=True)
    MasterGroup = custom_shape_joint.GrpEmpty(ElemFront, NameMasterFront)
    mc.select(cl=True)
    adjBankFront = mc.joint(n=NameAdjFront, p=positions, o=rotations, rad=1)
    custom_shape_joint.FusionJointShape(ElemFront, adjBankFront, 0.2, ShapeType, Color, [0, 0, 0])
    mc.parent(adjBankFront, MasterGroup)
    mc.select(cl=True)
    mc.parent(MasterGroup, MastElem)
    links.PointConst(ElemFront, MasterGroup, skip=connect, weight=True)
    mc.setAttr("%s.translate%s" % (adjBankFront, lock1), lock=True);
    mc.setAttr("%s.translate%s" % (adjBankFront, lock2), lock=True)

    # create Master Bank Back
    NameAdjBack = RenameRig.NewNameStringOnly(ElemFront, NameElem, "%szback" % name, 0)
    NameMasterBack2 = RenameRig.NewNameStringOnly(ElemBack, NameElem, "MasterBack%s" % name, 0)
    NameMasterBack = RenameRig.NewNameRig(NameMasterBack2, naming.prefixName[0],
                                          naming.prefixName[31])

    positions = mc.xform(ElemBack, q=True, ws=True, translation=True);
    rotations = mc.xform(ElemBack, q=True, ws=True, ro=True)
    mc.select(cl=True)
    MasterGroup = custom_shape_joint.GrpEmpty(ElemBack, NameMasterBack)
    mc.select(cl=True)
    adjBankBack = mc.joint(n=NameAdjBack, p=positions, o=rotations, rad=1)
    custom_shape_joint.FusionJointShape(ElemBack, adjBankBack, 0.2, ShapeType, Color, [0, 0, 0])
    mc.parent(adjBankBack, MasterGroup)
    mc.select(cl=True)
    mc.parent(MasterGroup, MastElem, )
    links.PointConst( ElemBack, MasterGroup, skip=connect, weight=True)
    mc.setAttr("%s.translate%s" % (adjBankBack, lock1), lock=True);
    mc.setAttr("%s.translate%s" % (adjBankBack, lock2), lock=True)

    # connect translation ElemFront with ElemBack
    mc.connectAttr("%s.translate%s" % (ElemBack, lock1), "%s.translate%s" % (ElemFront, lock1), force=True)
    mc.connectAttr("%s.translate%s" % (ElemBack, lock2), "%s.translate%s" % (ElemFront, lock2), force=True)
    mc.setAttr(ElemFront + '.translate' + lock1, lock=True)
    mc.setAttr(ElemFront + '.translate' + lock2, lock=True)

    for each in Elem.values()[0][0][1:-1]:
        mc.setAttr("%s.translate%s" % (each, lock1), lock=True)

######################################################################################################################
"""
def AdjEyes(Elem, NameElem, ShapeType, ColorL, ColorR, *args):
    NameEyeLeft = RenameRig.NewNameRig(Elem, "poleVector", "poleVector_L");
    NameRootEyeLeft = RenameRig.NewNameRig(Elem, "poleVector", "RootpoleVector_L")
    NameEyeRight = RenameRig.NewNameRig(Elem, "poleVector", "poleVector_R");
    NameRootEyeRight = RenameRig.NewNameRig(Elem, "poleVector", "RootpoleVector_R")
    positions = mc.xform(Elem, q=True, ws=True, translation=True);
    rotations = mc.xform(Elem, q=True, ws=True, ro=True)
    mc.select(cl=True)
    ## Create Eyes
    adjEye = mc.joint(n=NameEyeLeft, p=positions, o=rotations, rad=1)
    custom_shape_joint.FusionJointShape(Elem, adjEye, 0.2, ShapeType, ColorL, [0, 0, 0])
    CreateGroup = custom_shape_joint.GrpP(adjEye, NameRootEyeLeft)
    mc.parent(CreateGroup, Elem);
    mc.move(0.2, 0, 0, CreateGroup, r=True)
    mc.select(cl=True)
    adjEye = mc.joint(n=NameEyeRight, p=positions, o=rotations, rad=1)
    custom_shape_joint.FusionJointShape(Elem, adjEye, 0.2, ShapeType, ColorR, [0, 0, 0])
    CreateGroup = custom_shape_joint.GrpP(adjEye, NameRootEyeRight)
    mc.parent(CreateGroup, Elem);
    mc.move(-0.2, 0, 0, CreateGroup, r=True)
    mc.select(cl=True)
"""

def AdjEyes(Elem, NameElem, ShapeType, Color, ElemTpl, side, *args):
    node = namespace.getNodeName(Elem)
    nspace = namespace.getNspaceFromObj(Elem)


    newName = RenameRig.NewNameRig(Elem, naming.prefixName[0], naming.prefixName[47])

    newElem = mc.rename(Elem, newName)

    ## Create connection Eyes
    mc.move(0, 0, 3.5, ElemTpl[4][0], r=True)
    recupadjEye = []
    NameEye = RenameRig.NewNameStringOnly(Elem, NameElem, NameElem + "Ctr", 0)
    NameRootEye = RenameRig.NewNameRig(Elem, naming.prefixName[0], naming.prefixName[31])
    NameConnectEye = Elem

    NameConnectRootEye = RenameRig.NewNameRig(Elem, naming.prefixName[0], naming.prefixName[43])
    NameConnectBufEye = RenameRig.NewNameRig(Elem, naming.prefixName[0], naming.prefixName[28])

    NamePolVEye = RenameRig.NewNameRig(Elem, naming.prefixName[0], naming.prefixName[4])
    NameUpVEye = RenameRig.NewNameRig(Elem, naming.prefixName[0], naming.prefixName[18])
    for i in [NameEye, NameRootEye,NameConnectEye, NameConnectRootEye, NameConnectBufEye, NamePolVEye, NameUpVEye]:
        print i

    positions = mc.xform(newElem, q=True, ws=True, translation=True);
    rotations = mc.xform(newElem, q=True, ws=True, ro=True)
    mc.select(cl=True)
    ## Create Eyes Ctr
    adjEyeConnect = mc.joint(n=NameConnectEye, p=positions, o=rotations, rad=1)
    custom_shape_joint.FusionJointShape(newElem, adjEyeConnect, 0.4, ShapeType, Color, [0, 0, 0])
    adjEye = mc.joint(n=NameEye, p=positions, o=rotations, rad=1)
    custom_shape_joint.FusionJointShape(newElem, adjEye, 0.2, ShapeType, Color, [0, 0, 0])

    # create Attributs
    attribLookAt = mc.addAttr(adjEye, ln="lookAtMv", nn="LookAt Move", at="double", min=0.1, dv=1)
    mc.setAttr(adjEye + ".lookAtMv", e=True, k=True)
    mc.select(cl=True)
    # Create Eyes Jts

    CreateGroup = custom_shape_joint.GrpP(adjEyeConnect, NameConnectRootEye)

    mc.parent(CreateGroup, ElemTpl[1][0])
    mc.move(0, 0, -3.5, CreateGroup, r=True)
    mc.select(cl=True)
    positions2 = mc.xform(adjEyeConnect, q=True, ws=True, translation=True)
    count = 0


    RenameRig.NewNameStringOnly(Elem, NameElem, NameElem + "Ctr", 0)
    adjEyeJts = mc.joint(n=RenameRig.NewNameStringOnly(NameUpVEye, NameElem, NameElem + "%s" % (count), 0),p=[positions2[0], positions2[1], positions2[2] + count], o=rotations, rad=0.1)

    mc.parent(adjEyeJts, adjEyeConnect)
    mc.connectAttr("%s.lookAtMv" % (adjEye), "%s.scaleZ" % (adjEyeJts), force=True)
    mc.parent(adjEye, adjEyeJts)

    mc.setAttr(adjEyeJts + ".overrideEnabled", 1)
    mc.setAttr(adjEyeJts + ".overrideDisplayType", 2)
    mc.setAttr(adjEye+'.translateZ', 2)
    for attr in ['.translateX', '.translateY', '.rotateX', '.rotateY', '.rotateZ', '.scaleX','.scaleY', '.scaleZ']:
        mc.setAttr(adjEye+attr, lock=True, k=False)


    if side == "Left":
        mc.move(0.4, 0, 0, CreateGroup, r=True)
    else:
        mc.move(-0.4, 0, 0, CreateGroup, r=True)


    mc.delete(ElemTpl[2][0])

    mc.select(cl=True)
    
    
######################################################################################################################
def createSystemGuideIk(Elem, masterAdj, worldAdj, bfCvWorld, createMiddle, numbMiddle, uvPosition, lockRotTransAxis, valDirectionLoft, poleVector, valRadius, valScaleJoints, aimJoints, rotOrder, *args):
    concatenation = []
    concatenation.append(Elem[0])
    concatenation.append(Elem[-1])  ## recup position des elements
    positions = [mc.xform(each, q=True, ws=True, translation=True) for each in concatenation]
    rotations = [mc.xform(each, q=True, ws=True, rotation=True) for each in concatenation]

    node = namespace.getNodeName(Elem[0])
    nspace = namespace.getNspaceFromObj(Elem[0])

    recupJoints = []
    recupLocator1 = []
    recupLocatorUpV = []
    recupGroup = []
    recupGroup2 = []
    for i, each in enumerate(concatenation):
        node=namespace.getNodeName(Elem[i])
        nspace=namespace.getNspaceFromObj(Elem[i])

        NameLocRg = RenameRig.NewNameRig(node, naming.prefixName[0], "%s" % (naming.prefixName[1]))
        NameLocRgupV = RenameRig.NewNameRig(node, naming.prefixName[0], "%s" % (naming.prefixName[15]))


        ## Part UpVector

        createLocatorRg = mc.spaceLocator(each, n=NameLocRg)[0]
        createLocatorUpV = mc.spaceLocator(each, n=NameLocRgupV)[0]
        mc.parent(createLocatorUpV, createLocatorRg)
        mc.move(positions[i][0], positions[i][1], positions[i][2], createLocatorRg)
        mc.rotate(rotations[i][0], rotations[i][1], rotations[i][2], createLocatorRg)
        createGroup2 = mc.group(createLocatorRg, n="%s" % (
        RenameRig.NewNameRig(node, naming.prefixName[0], "%s" % (naming.prefixName[16]))), p=masterAdj)
        mc.pointConstraint(each, createLocatorRg)
        mc.orientConstraint(createGroup2, createLocatorRg)
        createGroup2 = mc.group(createLocatorUpV, n="%s" % (
        RenameRig.NewNameRig(node, naming.prefixName[0], "%s" % (naming.prefixName[17]))), p=createLocatorRg)
        mc.move(-valDirectionLoft[0], -valDirectionLoft[1], -valDirectionLoft[2], createLocatorUpV, ls=True)
        ## Part Joints
        if each == concatenation[0]:
            createJoints = mc.joint(createLocatorRg, n=RenameRig.NewNameRig(node, naming.prefixName[0], "%s" % (naming.prefixName[18])))
            mc.aimConstraint(concatenation[-1], createJoints, aim=(0, -1, 0), u=(0, 0, -1), wut="object",
                             wuo=createLocatorUpV)
        elif each == concatenation[-1]:
            createJoints = mc.joint(createLocatorRg, n=RenameRig.NewNameRig(node, naming.prefixName[0], "%s" % (naming.prefixName[18])))
            mc.aimConstraint(concatenation[0], createJoints, aim=(0, 1, 0), u=(0, 0, -1), wut="object",
                             wuo=createLocatorUpV)
        else:
            createJoints = mc.joint(createLocatorRg, n=RenameRig.NewNameRig(node, naming.prefixName[0], "%s" % (naming.prefixName[18])))
        ## Hidde Elements

        mc.hide(createJoints)
        mc.hide(nspace+":"+NameLocRg)
        mc.hide(nspace+":"+NameLocRgupV)
        ## Create temp element to create Loft
        createLocator1 = mc.spaceLocator(each)[0]
        createGroup = mc.group(createLocator1)
        mc.move(positions[i][0], positions[i][1], positions[i][2], createGroup)
        mc.rotate(rotations[i][0], rotations[i][1], rotations[i][2], createGroup)
        mc.parent(createGroup, masterAdj)
        mc.move(valDirectionLoft[0], valDirectionLoft[1], valDirectionLoft[2], createLocator1, ls=True)
        ## recup Lists Elements      
        recupJoints.append(createJoints)
        recupLocator1.append(createLocator1)
        recupLocatorUpV.append(createLocatorUpV)
        recupGroup.append(createGroup)
        recupGroup2.append(createGroup2)

    ## Positions Locator1 et locator2
    positionsLocator1 = [mc.xform(each, q=True, ws=True, translation=True) for each in recupLocator1]
    positionsLocatorUpV = [mc.xform(each, q=True, ws=True, translation=True) for each in recupLocatorUpV]
    ## Creer curve1 et curve2    
    curveSpline1 = mc.curve(
        n=RenameRig.NewNameRig(node, naming.prefixName[0], "%s" % (naming.prefixName[20])), p=positionsLocator1, d=1)
    curveSpline2 = mc.curve(
        n=RenameRig.NewNameRig(node, naming.prefixName[0], "%s" % (naming.prefixName[20])), p=positionsLocatorUpV, d=1)
    ## creer loft
    ObjLoft = mc.loft(curveSpline1, curveSpline2, n=RenameRig.NewNameRig(node, naming.prefixName[0], "%s" % (naming.prefixName[19])), ch=True,
                      rn=True, ar=True)[0]
    mc.hide(ObjLoft)
    ## purger les curves et locator2
    mc.delete(curveSpline1)
    mc.delete(curveSpline2)
    [mc.delete(each) for each in recupLocator1]
    [mc.delete(each) for each in recupGroup]
    ## Skinner le loft
    skinCurveJoints = mc.skinCluster(recupJoints, ObjLoft, mi=1)
    ## creation shape pour Attribut



    shapeAttrib = mc.createNode("nurbsCurve", n=RenameRig.NewNameRig(node, naming.prefixName[0], "%s" % (naming.prefixName[21])))
    transformShape = mc.listRelatives(shapeAttrib, p=True)
    renameAttrib = mc.rename(transformShape, RenameRig.NewNameRig(node, naming.prefixName[0], "%s" % (naming.prefixName[22])))
    ## ajouter un attribut au dernier element de la selection
    mc.addAttr(shapeAttrib, ln="RollPlane", at="double", min=-360, max=360, dv=0)
    mc.setAttr(shapeAttrib + ".RollPlane", e=True, k=True)
    ## Ajouter shapeAttribut avec autres elements  
    for each2 in concatenation:
        mc.parent(shapeAttrib, each2, s=True, add=True)
    ## links avec expression
    for each2 in recupGroup2:
        ExpressionSyst = ("%s.rotateY" % (each2) + " = %s.RollPlane" % (shapeAttrib))
        mc.expression(s=ExpressionSyst, n=("%s_%s" % (naming.oExpression, each2)))
    ## parenter elements
    mc.parent(ObjLoft, bfCvWorld)
    mc.parent(renameAttrib, bfCvWorld)
    ## ajuster Liste
    bfAdjShortList = createMiddle[1:-1]
    AdjShortList = Elem[1:-1]
    numbAdjMiddle = len(bfAdjShortList)
    ## Connecter point on surface
    lSurfAttach=[]
    for obj in bfAdjShortList:
        sa = node_on_surface.ConnectSurface(ObjLoft, obj, numbAdjMiddle, numbMiddle)
        mc.parent(sa, masterAdj)
        lSurfAttach.append(sa)
    ## Parentage et lock Axis
    for i, each in enumerate(bfAdjShortList):
        #mc.parent(each, ConnectPtOnSurf[i])
        if poleVector == "":
            pass
        else:
            poleVShortListe = poleVector[1:-1]
            mc.setAttr("%s.tx" % (poleVShortListe[i]), lock=True)
            mc.setAttr("%s.ty" % (poleVShortListe[i]), lock=True)

        mc.setAttr('%s.rotate' % (AdjShortList[i]), lock=lockRotTransAxis[0])
        mc.setAttr("%s.t%s" % (AdjShortList[i], lockRotTransAxis[2]), lock=lockRotTransAxis[1])

    ###boucle pour creer des joints sur les elements select
    stockJoints = []
    stockLocator = []
    count = 0
    for each in range(0, len(Elem)):
        node = namespace.getNodeName(Elem[count])
        nspace = namespace.getNspaceFromObj(Elem[count]) + ':'
        TransVal = mc.xform(Elem[count], query=True, t=True, worldSpace=True)

        stockJoints.append(mc.joint(Elem[each], n=RenameRig.NewNameRig(node, naming.prefixName[0], "%s" % (naming.prefixName[28])), r=True, rad=valRadius))
        stockLocator.append(mc.spaceLocator(n=RenameRig.NewNameRig(node, naming.prefixName[0], "%s" % (naming.prefixName[29]))))

        mc.move(TransVal[0], TransVal[1], TransVal[2], nspace + RenameRig.NewNameRig(Elem[count], naming.prefixName[0], "%s" % (naming.prefixName[29])))
        mc.move(valDirectionLoft[0], valDirectionLoft[1], valDirectionLoft[2], nspace + RenameRig.NewNameRig(Elem[count], naming.prefixName[0], "%s" % (naming.prefixName[29])), r=True, os=True)
        mc.parent(nspace + RenameRig.NewNameRig(Elem[count], naming.prefixName[0], "%s" % (naming.prefixName[29])), Elem[count])
        mc.hide(nspace + RenameRig.NewNameRig(Elem[count], naming.prefixName[0], "%s" % (naming.prefixName[29])))
        count += 1

    for i, each2 in enumerate(stockJoints[:-1]):
        mc.aimConstraint(stockJoints[1 + i], each2)
    for AllJnts in stockJoints:
        if mc.objExists(AllJnts + "_aimConstraint*"):
            mc.delete(AllJnts + "_aimConstraint*")
    for i, each6 in enumerate(stockJoints[:-1]):
        ## aim constraint joints
        mc.aimConstraint(Elem[i + 1], each6, aim=aimJoints["aimOrient"], u=aimJoints["aimUpV"], wut="object", wuo=stockLocator[i][0])

    mc.aimConstraint(Elem[-2], stockJoints[-1], aim=aimJoints["aimOrientEnd"], u=aimJoints["aimUpVEnd"], wut="object", wuo=stockLocator[-1][0])

    for j, AllJnts in enumerate(stockJoints):
        ##creer variable pour recuperer valeurs des rotations locales
        ori_x = mc.getAttr(AllJnts + ".rx")
        ori_y = mc.getAttr(AllJnts + ".ry")
        ori_z = mc.getAttr(AllJnts + ".rz")
        ##appliquer la recup des valeurs dans les orientJoints
        mc.setAttr(AllJnts + ".jointOrientX", ori_x)
        mc.setAttr(AllJnts + ".jointOrientY", ori_y)
        mc.setAttr(AllJnts + ".jointOrientZ", ori_z)
        ##remettre maintenant les valeurs de rotation locales
        mc.setAttr(AllJnts + ".rx", 0)
        mc.setAttr(AllJnts + ".ry", 0)
        mc.setAttr(AllJnts + ".rz", 0)
        ##rendre non selectionnable les joints
        mc.setAttr(AllJnts + ".overrideEnabled", 1)
        mc.setAttr(AllJnts + ".overrideDisplayType", 2)
        ## connect radius joints avec les Adjs 
        mc.setAttr("%s.radius" % (AllJnts), valRadius * mc.getAttr("%s.scaleX" % (Elem[j])))

    for i, each4 in enumerate(stockJoints):
        mc.pointConstraint(Elem[i], each4)
    for i, each3 in enumerate(stockJoints[1:]):
        mc.parent(each3, stockJoints[0 + i])
    return lSurfAttach, stockJoints
