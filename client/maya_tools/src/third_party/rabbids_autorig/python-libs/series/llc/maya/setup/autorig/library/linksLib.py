# coding: utf-8
__author__ = "David"
__refactor_date__ = 20180608
__refactor_author__ = "Juline"

import maya.cmds as mc
from series.llc.maya.setup.autorig.core import namespace, naming, links

def crtHook(parent):
    nameParent = parent
    if ':' in  parent:
        nameParent = namespace.getNodeName(parent)
        lChkHook = mc.ls('*'+'hook'+nameParent[len(nameParent.split('_')[0]):]) or []
    for hookChk in lChkHook:
        if hookChk.endswith('hook'+nameParent[len(nameParent.split('_')[0]):]):
            return hookChk
            #need to check if hook already exists : name and matrix


    hook = mc.createNode('transform', n='hook'+nameParent[len(nameParent.split('_')[0]):])
    dMat = mc.createNode('decomposeMatrix', n='dM'+nameParent[len(nameParent.split('_')[0]):])
    mMat = mc.createNode('multMatrix', n='mltM'+nameParent[len(nameParent.split('_')[0]):])
    mc.connectAttr(parent + '.worldMatrix[0]', mMat + '.matrixIn[0]')
    mc.connectAttr(hook + '.parentInverseMatrix[0]', mMat + '.matrixIn[1]')
    mc.connectAttr(mMat + '.matrixSum', dMat + '.inputMatrix')
    lAttr = ['translate', 'rotate', 'scale', 'shear']
    for i, attr in enumerate(['outputTranslate', 'outputRotate', 'outputScale', 'outputShear']):
        mc.connectAttr(dMat + '.' + attr, hook + '.' + lAttr[i])

    return hook

# crtHook('WORLD:SPINE_1:null3', 'WORLD:SPINE_1:null4')



def relinkModule(father, obj, keepOff, *args):
    links.ScaleConst(father, obj, mo=keepOff, w=True)
    parCnst=links.ParentConst(father, obj, mo=keepOff, w=True)
    #add plug on parentConstraint for easy get driver and driven in HI connection
    mc.addAttr(parCnst, ln='driver', dt="string")
    mc.addAttr(parCnst, ln='driven', dt="string")
    mc.connectAttr(father + '.message', parCnst + '.driver', f=True)
    mc.connectAttr(obj + '.message', parCnst + '.driven', f=True)



def ConnectCurve(curvLen, tread, numb, count, name, Key, curveSpline, side, *args):
    # names ###
    nameFourMat = naming.nameFormat(naming.prefixName["matrixFour"],
                                          name + naming.prefixName["cv"] + str(count + 1), side, Key,
                                          order=[0, 1, 2, 3], option=None)
    nameMultMat = naming.nameFormat(naming.prefixName["matrixMult"],
                                          name + naming.prefixName["cv"] + str(count + 1), side, Key,
                                          order=[0, 1, 2, 3], option=None)
    nameDecomptMat = naming.nameFormat(naming.prefixName["matrixDecomp"],
                                             name + naming.prefixName["cv"] + str(count + 1), side, Key,
                                             order=[0, 1, 2, 3], option=None)
    nameTransfom = naming.nameFormat(naming.prefixName["transfNode"],
                                           name + naming.prefixName["cv"] + str(count + 1), side, Key,
                                           order=[0, 1, 2, 3], option=None)
    # recup Shape Surface
    shapeCurve = mc.listRelatives(curveSpline, c=True)[0]
    # create ###
    trd_spacing = (tread * count) / curvLen
    # create node poinOnsurfaceInfo ###
    pointOnCurveI = mc.createNode("pointOnCurveInfo", n="posOnCvInf_%s_%s" % (name, Key))
    # connect shapeSurf and Node poinOnsurfaceInfo ###
    mc.connectAttr((shapeCurve + ".worldSpace[0]"), (pointOnCurveI + ".inputCurve"))
    fourMatrix = mc.createNode("fourByFourMatrix", n=nameFourMat)
    # connect Node poinOnsurfaceInfo and Node fourByFourMatrix ###
    mc.connectAttr((pointOnCurveI + ".normalizedTangentX"), (fourMatrix + ".in00"))
    mc.connectAttr((pointOnCurveI + ".normalizedTangentY"), (fourMatrix + ".in01"))
    mc.connectAttr((pointOnCurveI + ".normalizedTangentZ"), (fourMatrix + ".in02"))
    mc.connectAttr((pointOnCurveI + ".normalizedNormalX"), (fourMatrix + ".in10"))
    mc.connectAttr((pointOnCurveI + ".normalizedNormalY"), (fourMatrix + ".in11"))
    mc.connectAttr((pointOnCurveI + ".normalizedNormalZ"), (fourMatrix + ".in12"))
    mc.connectAttr((pointOnCurveI + ".positionX"), (fourMatrix + ".in30"))
    mc.connectAttr((pointOnCurveI + ".positionY"), (fourMatrix + ".in31"))
    mc.connectAttr((pointOnCurveI + ".positionZ"), (fourMatrix + ".in32"))
    multMatrix = mc.createNode("multMatrix", n=nameMultMat)
    # connect Node fourByFourMatrix and Node fourByFourMatrix(multMatrix) ###
    mc.connectAttr((fourMatrix + ".output"), (multMatrix + ".matrixIn[0]"))
    decompMatrix = mc.shadingNode("decomposeMatrix", n=nameDecomptMat, asUtility=True)
    # connect Node fourByFourMatrix and Node decomposeMatrix ###
    mc.connectAttr((multMatrix + ".matrixSum"), (decompMatrix + ".inputMatrix"))
    # connect Node decomposeMatrix and Node Transform Locator ###
    transformNode = mc.createNode("transform", n=nameTransfom)
    # create Attributs
    createAttribU = mc.addAttr(transformNode, ln="ParameterAlongCurve", at="double", dv=((trd_spacing)))
    mc.setAttr(transformNode + ".ParameterAlongCurve", e=True, k=True)
    # connect Node decomposeMatrix and Node Transform Locator ###
    mc.connectAttr((decompMatrix + ".outputRotate"), (transformNode + ".rotate"))
    mc.connectAttr((decompMatrix + ".outputTranslate"), (transformNode + ".translate"))
    mc.setAttr(pointOnCurveI + ".turnOnPercentage", 1)
    mc.connectAttr((transformNode + ".ParameterAlongCurve"), (pointOnCurveI + ".parameter"))
    # connect expression ###
    valAlongCurve = mc.getAttr(transformNode + ".ParameterAlongCurve")
    # connect Node Transform Locator and Node multMatrix ###
    mc.connectAttr((transformNode + ".parentInverseMatrix[0]"), (multMatrix + ".matrixIn[1]"))
    return transformNode, pointOnCurveI, valAlongCurve

def ConnectSurface(numb, count, name, Key, surfSpline, side, spacing=None, childTranf=None, nameCustom=None,
                   *args, **kwargs):
    # names ###
    nameFourMat = naming.nameFormat(naming.prefixName["matrixFour"],
                                          name + naming.prefixName["surf"] + "Base" + nameCustom + str(
                                              count + 1), side, Key, order=[0, 1, 2, 3], option=None)
    nameMultMat = naming.nameFormat(naming.prefixName["matrixMult"],
                                          name + naming.prefixName["surf"] + "Base" + nameCustom + str(
                                              count + 1), side, Key, order=[0, 1, 2, 3], option=None)
    nameDecomptMat = naming.nameFormat(naming.prefixName["matrixDecomp"],
                                             name + naming.prefixName["surf"] + "Base" + nameCustom + str(
                                                 count + 1), side, Key, order=[0, 1, 2, 3], option=None)
    nameTransfom = naming.nameFormat(naming.prefixName["transfNode"],
                                           name + naming.prefixName["surf"] + "Base" + nameCustom + str(
                                               count + 1), side, Key, order=[0, 1, 2, 3], option=None)
    # recup Shape Surface
    shapeSurf = mc.listRelatives(surfSpline, c=True)[0]
    # get max RangeU in loft ###
    valmax = (mc.getAttr(shapeSurf + ".minMaxRangeU"))[0][1]
    # trd_spacing = (tread*count)/curvLen
    if spacing == "MiddleCrv":
        trd_spacing = (float(count + 0.5) / float(numb)) * (valmax)
    elif spacing == "alongCrv":
        trd_spacing = (float(count) / float(numb - 1)) * valmax
    # create node poinOnsurfaceInfo
    pointOnsurf = mc.createNode("pointOnSurfaceInfo", n="posOnSurfInf_%s_%s" % (name, Key))
    # connect shapeSurf and Node poinOnsurfaceInfo
    mc.connectAttr((shapeSurf + ".worldSpace[0]"), (pointOnsurf + ".inputSurface"))
    fourMatrix = mc.createNode("fourByFourMatrix", n=nameFourMat)
    # connect Node poinOnsurfaceInfo and Node fourByFourMatrix
    mc.connectAttr((pointOnsurf + ".normalizedTangentUX"), (fourMatrix + ".in00"))
    mc.connectAttr((pointOnsurf + ".normalizedTangentUY"), (fourMatrix + ".in01"))
    mc.connectAttr((pointOnsurf + ".normalizedTangentUZ"), (fourMatrix + ".in02"))

    mc.connectAttr((pointOnsurf + ".normalizedNormalX"), (fourMatrix + ".in10"))
    mc.connectAttr((pointOnsurf + ".normalizedNormalY"), (fourMatrix + ".in11"))
    mc.connectAttr((pointOnsurf + ".normalizedNormalZ"), (fourMatrix + ".in12"))

    mc.connectAttr((pointOnsurf + ".normalizedTangentVX"), (fourMatrix + ".in20"))
    mc.connectAttr((pointOnsurf + ".normalizedTangentVY"), (fourMatrix + ".in21"))
    mc.connectAttr((pointOnsurf + ".normalizedTangentVZ"), (fourMatrix + ".in22"))

    mc.connectAttr((pointOnsurf + ".positionX"), (fourMatrix + ".in30"))
    mc.connectAttr((pointOnsurf + ".positionY"), (fourMatrix + ".in31"))
    mc.connectAttr((pointOnsurf + ".positionZ"), (fourMatrix + ".in32"))

    multMatrix = mc.createNode("multMatrix", n=nameMultMat)
    # connect Node fourByFourMatrix and Node fourByFourMatrix(multMatrix)
    mc.connectAttr((fourMatrix + ".output"), (multMatrix + ".matrixIn[0]"))
    decompMatrix = mc.shadingNode("decomposeMatrix", n=nameDecomptMat, asUtility=True)
    # connect Node fourByFourMatrix and Node decomposeMatrix
    mc.connectAttr((multMatrix + ".matrixSum"), (decompMatrix + ".inputMatrix"))
    # connect Node decomposeMatrix and Node Transform Locator
    transformNode = mc.createNode("transform", n=nameTransfom)
    # create Attributs
    createAttribU = mc.addAttr(transformNode, ln="Parameter_U", at="double", dv=trd_spacing)
    mc.setAttr(transformNode + ".Parameter_U", e=True, k=True)
    createAttribV = mc.addAttr(transformNode, ln="Parameter_V", at="double", dv=0.5)
    mc.setAttr(transformNode + ".Parameter_V", e=True, k=True)
    # connect Node decomposeMatrix and Node Transform Locator
    mc.connectAttr((decompMatrix + ".outputRotate"), (transformNode + ".rotate"))
    mc.connectAttr((decompMatrix + ".outputTranslate"), (transformNode + ".translate"))
    mc.connectAttr((transformNode + ".Parameter_U"), (pointOnsurf + ".parameterU"))
    mc.connectAttr((transformNode + ".Parameter_V"), (pointOnsurf + ".parameterV"))
    # connect Node Transform Locator and Node multMatrix
    mc.connectAttr((transformNode + ".parentInverseMatrix[0]"), (multMatrix + ".matrixIn[1]"))
    return transformNode

def ConnectSurface2(ObjLoft, obj, numbElem, numbElemPart, count, name, Key, side, nameCustom=None,
                    fixPosU=None, fixPosV=None, *args, **kwargs):

    valMove = round(((2 - 1) / float(numbElemPart - 1)), 4)
    if numbElem >= 1:
        dicConnect = {}
        # names ###
        namePtOnSurf = naming.nameFormat(naming.prefixName["pointOnSurf"],
                                               name + naming.prefixName["surf"] + nameCustom + str(count + 1),
                                               side, Key, order=[0, 1, 2, 3], option=None)
        nameFourMat = naming.nameFormat(naming.prefixName["matrixFour"],
                                              name + naming.prefixName["surf"] + nameCustom + str(count + 1),
                                              side, Key, order=[0, 1, 2, 3], option=None)
        nameMultMat = naming.nameFormat(naming.prefixName["matrixMult"],
                                              name + naming.prefixName["surf"] + nameCustom + str(count + 1),
                                              side, Key, order=[0, 1, 2, 3], option=None)
        nameDecomptMat = naming.nameFormat(naming.prefixName["matrixDecomp"],
                                                 name + naming.prefixName["surf"] + nameCustom + str(
                                                     count + 1), side, Key, order=[0, 1, 2, 3], option=None)
        nameTransfom = naming.nameFormat(naming.prefixName["transfNode"],
                                               name + naming.prefixName["surf"] + nameCustom + str(count + 1),
                                               side, Key, order=[0, 1, 2, 3], option=None)
        nameCloPtSrf = naming.nameFormat(naming.prefixName["closPtSurf"],
                                               name + naming.prefixName["surf"] + nameCustom + str(count + 1),
                                               side, Key, order=[0, 1, 2, 3], option=None)
        # create nodes
        pointOnsurf = mc.createNode("pointOnSurfaceInfo", n=namePtOnSurf)
        fourMatrix = mc.createNode("fourByFourMatrix", n=nameFourMat)
        multMatrix = mc.createNode("multMatrix", n=nameMultMat)
        decompMatrix = mc.createNode("decomposeMatrix", n=nameDecomptMat)
        transformNode = mc.createNode("transform", n=nameTransfom)
        cPOS = mc.createNode('closestPointOnSurface', n=nameCloPtSrf)
        # recup Shape Surface
        shapeSurf = ObjLoft
        if not mc.objectType(ObjLoft, i='nurbsSurface'):
            shapeSurf = mc.listRelatives(ObjLoft, c=True)[0]
        # connect shapeSurf and Node poinOnsurfaceInfo
        mc.connectAttr((shapeSurf + ".worldSpace[0]"), (pointOnsurf + ".inputSurface"))
        # connect Node poinOnsurfaceInfo and Node fourByFourMatrix
        mc.connectAttr((pointOnsurf + ".normalizedTangentUX"), (fourMatrix + ".in00"))
        mc.connectAttr((pointOnsurf + ".normalizedTangentUY"), (fourMatrix + ".in01"))
        mc.connectAttr((pointOnsurf + ".normalizedTangentUZ"), (fourMatrix + ".in02"))
        mc.connectAttr((pointOnsurf + ".normalizedNormalX"), (fourMatrix + ".in10"))
        mc.connectAttr((pointOnsurf + ".normalizedNormalY"), (fourMatrix + ".in11"))
        mc.connectAttr((pointOnsurf + ".normalizedNormalZ"), (fourMatrix + ".in12"))
        mc.connectAttr((pointOnsurf + ".normalizedTangentVX"), (fourMatrix + ".in20"))
        mc.connectAttr((pointOnsurf + ".normalizedTangentVY"), (fourMatrix + ".in21"))
        mc.connectAttr((pointOnsurf + ".normalizedTangentVZ"), (fourMatrix + ".in22"))
        mc.connectAttr((pointOnsurf + ".positionX"), (fourMatrix + ".in30"))
        mc.connectAttr((pointOnsurf + ".positionY"), (fourMatrix + ".in31"))
        mc.connectAttr((pointOnsurf + ".positionZ"), (fourMatrix + ".in32"))
        # connect Node fourByFourMatrix and Node fourByFourMatrix(multMatrix)
        mc.connectAttr((fourMatrix + ".output"), (multMatrix + ".matrixIn[0]"))
        # connect Node fourByFourMatrix and Node decomposeMatrix
        mc.connectAttr((multMatrix + ".matrixSum"), (decompMatrix + ".inputMatrix"))
        # create Attributs
        mc.addAttr(transformNode, ln="U", at="double")
        mc.setAttr(transformNode + ".U", e=True, k=True)
        mc.addAttr(transformNode, ln="V", at="double")
        mc.setAttr(transformNode + ".V", e=True, k=True)
        # connect Node decomposeMatrix and Node Transform Locator
        mc.connectAttr((decompMatrix + ".outputRotate"), (transformNode + ".rotate"))
        mc.connectAttr((decompMatrix + ".outputTranslate"), (transformNode + ".translate"))
        mc.connectAttr((transformNode + ".U"), (pointOnsurf + ".parameterU"))
        mc.connectAttr((transformNode + ".V"), (pointOnsurf + ".parameterV"))
        # connect Node Transform Locator and Node multMatrix
        mc.connectAttr((transformNode + ".parentInverseMatrix[0]"), (multMatrix + ".matrixIn[1]"))

        # CLOSETS POINT ON SURFACE
        shp = shapeSurf
        nLoc = transformNode
        piv = mc.xform(obj, q=True, ws=True, t=True)
        mc.connectAttr(shp + '.worldSpace[0]', cPOS + '.inputSurface', f=True)
        mc.setAttr(cPOS + '.inPosition', *piv)
        if fixPosU == None:
            mc.setAttr(nLoc + '.U', mc.getAttr(cPOS + '.parameterU'))
            getParamU = mc.getAttr(cPOS + '.parameterU')
        else:
            mc.setAttr(nLoc + '.U', fixPosU)
            getParamU = fixPosU
        if fixPosV == None:
            mc.setAttr(nLoc + '.V', mc.getAttr(cPOS + '.parameterV'))
            getParamV = mc.getAttr(cPOS + '.parameterV')
        else:
            mc.setAttr(nLoc + '.V', fixPosV)
            getParamV = fixPosV
            # mc.setAttr(nLoc + '.V', mc.getAttr(cPOS + '.parameterV'))            
        mc.delete(cPOS)
        # create link between surface and sa
        mc.addAttr(transformNode, ln='nurbsPath', at='message')
        mc.connectAttr(shapeSurf + '.message', transformNode + '.nurbsPath', f=True)
        dicConnect["transf"] = transformNode
        dicConnect["paramU"] = getParamU
        return dicConnect

def switchConstraints(typeCons1, typeCons2, attrib="", attribType="", nameObj="", name="", side="", inc="",
                      *args, **kwargs):
    # names ###
    nameMultMat = naming.nameFormat(naming.prefixName["matrixMult"], name, side, inc,
                                          order=[0, 1, 2, 3], option=None)
    nameDblLin = naming.nameFormat(naming.prefixName["dblLin"], name, side, inc,
                                         order=[0, 1, 2, 3], option=None)
    nameAddDblLin = naming.nameFormat(naming.prefixName["addDblLin"], name, side, inc,
                                            order=[0, 1, 2, 3], option=None)
    # get Connection ### 
    createCons1 = typeCons1()
    firstOrientCons = mc.listConnections(mc.listRelatives(nameObj, type="constraint")[0] + ".target", p=True)[-1]
    createCons2 = typeCons2()
    secondOrientCons = mc.listConnections(mc.listRelatives(nameObj, type="constraint")[0] + ".target", p=True)[-1]
    # create nodes for switch constraint orient ###      
    NodeMultDiv = mc.createNode("multiplyDivide", n=nameMultMat)
    mc.setAttr(NodeMultDiv + ".operation", 2);
    mc.setAttr(NodeMultDiv + ".input2X", 10)
    NodeMultDblLinear = mc.createNode("multDoubleLinear", n=nameDblLin)
    mc.setAttr(NodeMultDblLinear + ".input2", -1)
    NodeAddDblLinear = mc.createNode("addDoubleLinear", n=nameAddDblLin)
    mc.setAttr(NodeAddDblLinear + ".input2", 1)
    # connect ### 
    mc.connectAttr("%s.%s" % (attrib, attribType), "%s.input1X" % (NodeMultDiv), force=True)
    mc.connectAttr("%s.outputX" % (NodeMultDiv), "%s" % (firstOrientCons), force=True)
    mc.connectAttr("%s" % (firstOrientCons), "%s.input1" % (NodeMultDblLinear), force=True)
    mc.connectAttr("%s.output" % (NodeMultDblLinear), "%s.input1" % (NodeAddDblLinear), force=True)
    mc.connectAttr("%s.output" % (NodeAddDblLinear), "%s" % (secondOrientCons), force=True)


#####SAPCE_SWITCHS#####_________________________________________________________________________________________________


def getSwitchNode(ctrl):
    '''
    get networkNode for spaceSwitch options or create it
    '''
    node = ctrl
    nspace = ''
    if ':' in ctrl:
        node = namespace.getNodeName(ctrl)
        nspace = namespace.getNspaceFromObj(ctrl) + ':'
    switchNode = ''
    nSwitchNode = 'menu_spaceSwitch' + node[len(node.split('_')[0]):][1].capitalize() + node[len(
        node.split('_')[0]) + 2:].replace('_', '')
    if not mc.attributeQuery('menuSpaceSwitch', node=ctrl, ex=True):
        mc.addAttr(ctrl, ln='menuSpaceSwitch', at='message')
    if mc.connectionInfo(ctrl + '.menuSpaceSwitch', id=True):
        switchNode = mc.listConnections(ctrl + '.menuSpaceSwitch')[0]
    if not switchNode:
        switchNode = mc.createNode('network', n=nSwitchNode)
        mc.connectAttr(switchNode + '.message', ctrl + '.menuSpaceSwitch', f=True)
        if not mc.attributeQuery('targets', node=switchNode, ex=True):
            mc.addAttr(switchNode, ln='targets', dt='string', multi=True)
            mc.setAttr(switchNode + '.targets[0]', 'Root', type='string')
        if not mc.attributeQuery('attrs', node=switchNode, ex=True):
            mc.addAttr(switchNode, ln='attrs', dt='string', multi=True)
            mc.setAttr(switchNode + '.attrs[0]', '', type='string')
        if not mc.attributeQuery('constraint', node=switchNode, ex=True):
            mc.addAttr(switchNode, ln='constraint', at='message')

    return switchNode


# getSwitchNode('c_hand')


def crtSpaceSwitch(lTargets, ctrl, cnstType):
    '''
    create constraint,  add and connect followsAttr ofrom ctrl to constraint attr weight
    '''
    if len(lTargets) > 4:
        print 'you can not give more than 4 targets'
    else:
        node = ctrl
        nspace = ''
        if ':' in ctrl:
            node = namespace.getNodeName(ctrl)
            nspace = namespace.getNspaceFromObj(ctrl) + ':'
        root = nspace + 'root' + node[len(node.split('_')[0]):]
        # root = mc.listRelatives(ctrl, p=True)[0]
        switchNode = getSwitchNode(ctrl)
        for target in lTargets:
            if cnstType == 'parent':
                cnst = mc.parentConstraint(target, root, mo=True)[0]
            elif cnstType == 'orient':
                cnst = mc.orientConstraint(target, root, mo=True)[0]
            elif cnstType == 'point':
                cnst = mc.pointConstraint(target, root, mo=True)[0]
            if not mc.isConnected(cnst + '.message', switchNode + '.constraint'):
                mc.connectAttr(cnst + '.message', switchNode + '.constraint')
            nAttr = target
            if ':' in target:
                nAttr = namespace.getNodeName(target)
            if '_' in nAttr:
                nAttr = nAttr[len(nAttr.split('_')[0]):][1].capitalize() + nAttr[len(nAttr.split('_')[0]) + 2:].replace(
                    '_', '')
            if not mc.attributeQuery('follow' + nAttr, node=ctrl, ex=True):
                mc.addAttr(ctrl, ln='follow' + nAttr, at='float', min=0, max=10)
            mc.setAttr(ctrl + '.follow' + nAttr, k=True, cb=True)
            mDL = mc.createNode('multDoubleLinear', n='mDL_follow' + nAttr)
            mc.connectAttr(ctrl + '.follow' + nAttr, mDL + '.input1', f=True)
            mc.setAttr(mDL + '.input2', 0.1)
            cnstGraph = links.getCnstGraph(root)
            weghtAtttr = cnstGraph[cnst]['driverAttr'][target]
            if not mc.isConnected(mDL + '.output', cnst + '.' + weghtAtttr):
                mc.connectAttr(mDL + '.output', cnst + '.' + weghtAtttr, f=True)
            id = mc.getAttr(switchNode + '.targets', size=True)
            mc.setAttr(switchNode + '.targets[' + str(id) + ']', nAttr, type='string')
            mc.setAttr(switchNode + '.attrs[' + str(id) + ']', 'follow' + nAttr, type='string')


#crtSpaceSwitch(mc.ls(sl=True), 'RIG:WORLD:SPINE_1:CLAV_R_2:CLAV_R_1:ARM_R_1:c_handIK_R', 'parent')


#_______________________________________________________________________________________________________________________


#####MATCH_IK/FK#####___________________________________________________________________________________________________
def autoHideIKFk(menuMatch):
    lFk = mc.listConnections(menuMatch + '.fk', s=True, d=False, plugs=False)
    ik = mc.listConnections(menuMatch + '.ik', s=True, d=False, plugs=False)[0]
    switch = mc.listConnections(menuMatch + '.switch', s=True, d=False, plugs=False, shapes=True)[0]

    cndVis = mc.createNode('condition', n='cnd_ctrlVis')
    mc.setAttr(cndVis + '.secondTerm', 0)
    mc.setAttr(cndVis + '.operation', 0)
    mc.setAttr(cndVis + '.colorIfTrueG', 1)
    mc.setAttr(cndVis + '.colorIfFalseG', 0)
    mc.connectAttr(switch + '.ikBlend', cndVis + '.firstTerm', f=True)

    cndAuto = mc.createNode('condition', n='cnd_autoHide')
    mc.setAttr(cndAuto + '.secondTerm', 1)
    mc.setAttr(cndAuto + '.operation', 0)
    mc.setAttr(cndAuto + '.colorIfFalseR', 1)
    mc.setAttr(cndAuto + '.colorIfFalseG', 1)
    mc.connectAttr(switch + '.autoHideIKFK', cndAuto + '.firstTerm', f=True)
    mc.connectAttr(cndVis + '.outColorR', cndAuto + '.colorIfTrueR')
    mc.connectAttr(cndVis + '.outColorG', cndAuto + '.colorIfTrueG')

    mc.connectAttr(cndAuto + '.outColorR', mc.listRelatives(ik, p=True)[0] + '.visibility', f=True)
    for fk in lFk:
        mc.connectAttr(cndAuto + '.outColorG', fk + '.visibility', f=True)
    mc.setAttr(switch + '.autoHideIKFK', 1)

# autoHideIKFk('RIG:WORLD:SPINE_1:CLAV_L_2:CLAV_L_1:ARM_L_1:')



def getMatchMenu(ctrlIK):
    matchNode = ''
    node = ctrlIK
    if ':' in ctrlIK:
        node = namespace.getNodeName(ctrlIK)
    nMatchNode = 'menu_matchIKFK' + node[len(node.split('_')[0]):][1].capitalize() + node[len(node.split('_')[0]) + 2:].replace('_', '')
    if not mc.attributeQuery('menuMatchIKFK', node=ctrlIK, ex=True):
        mc.addAttr(ctrlIK, ln='menuMatchIKFK', at='message')
    if not mc.attributeQuery('orientOffset', node=ctrlIK, ex=True):
        mc.addAttr(ctrlIK, ln='orientOffset', at='double3')
        mc.addAttr(ctrlIK, ln='orientOffsetX', at='double', p='orientOffset')
        mc.addAttr(ctrlIK, ln='orientOffsetY', at='double', p='orientOffset')
        mc.addAttr(ctrlIK, ln='orientOffsetZ', at='double', p='orientOffset')
    if mc.connectionInfo(ctrlIK + '.menuMatchIKFK', id=True):
        matchNode = mc.listConnections(ctrlIK + '.menuMatchIKFK')[0]
    if not matchNode:
        matchNode = mc.createNode('network', n=nMatchNode)
        mc.connectAttr(matchNode + '.message', ctrlIK + '.menuMatchIKFK', f=True)
        if not mc.attributeQuery('ik', node=matchNode, ex=True):
            mc.addAttr(matchNode, ln='ik', at='message')
            mc.connectAttr(ctrlIK + '.message', matchNode + '.ik', f=True)
        if not mc.attributeQuery('fk', node=matchNode, ex=True):
            mc.addAttr(matchNode, ln='fk', at='message', multi=True)
        if not mc.attributeQuery('switch', node=matchNode, ex=True):
            mc.addAttr(matchNode, ln='switch', at='message')
        if not mc.attributeQuery('reverseTwist', node=matchNode, ex=True):
            mc.addAttr(matchNode, ln='reverseTwist', at='bool')
    return matchNode


# getMatchMenu('c_hand')


def crtMatchIKFK(ctrlIK, lCtrlFK, ctrlSwitch):
    matchNode = getMatchMenu(ctrlIK)
    mc.connectAttr(ctrlSwitch + '.message', matchNode + '.switch', f=True)
    i = 0
    for ctrl in lCtrlFK:
        mc.addAttr(ctrl, ln='menuMatchIKFK', at='message')
        mc.connectAttr(ctrl + '.message', matchNode + '.fk[' + str(i) + ']', f=True)
        mc.connectAttr(matchNode + '.message', ctrl + '.menuMatchIKFK', f=True)
        i += 1
    dummy = mc.createNode('transform')
    mc.setAttr(dummy + '.rotateOrder', mc.getAttr(ctrlIK + '.rotateOrder'))
    mc.delete(mc.parentConstraint(ctrlIK, dummy, mo=False))
    mc.parent(dummy, lCtrlFK[-1])
    for val in ['X', 'Y', 'Z']:
        mc.setAttr(ctrlIK + '.orientOffset' + val, mc.getAttr(dummy + '.rotate' + val))
    mc.delete(dummy)
    autoHideIKFk(matchNode)


#crtMatchIKFK('WORLD:ARM_L_1:c_handIK_L', [], 'WORLD:ARM_L_1:c_armSwitch_L')

#

#####MIRROR_LINK#####___________________________________________________________________________________________________
def crtMirrorLinks(lNodes, mirrorTyp):
    for node in lNodes:
        if not mc.attributeQuerry('control', n=node, ex=True):
            mc.addAttr(node, ln='control', dt='string')

        if not mc.attributeQuerry('mirrorSide', n=node, ex=True):
            mc.addAttr(node, ln='mirrorSide', dt='enum')
        if not mc.attributeQuerry('mirrorType', n=node, ex=True):
            mc.addAttr(node, ln='mirrorSide', dt='enum')




#####MENU_HIDE_CTRL#####________________________________________________________________________________________________
def linkMenuHideGrp(dicMenuHideGrp):
    #need a dctionary with cg to hide as key and ctrl(s) will show the menu for hide the cg in a array as the value of the dic key
    #ex : dicMenuHideGrp['cg_armShape_L'] = ['c_shoulder_L', 'c_elbow_L', 'c_hand_L', 'c_handIK_L']
    for cg in dicMenuHideGrp.keys():
        if mc.objExists(cg):
            for driver in dicMenuHideGrp[cg]:
                if not mc.attributeQuery('menuHideGroups', n=driver, ex=True):
                    mc.addAttr(driver, ln='menuHideGroups', at='message', multi=True)
                doConn = True
                for id in range(0, mc.getAttr(driver+'.menuHideGroups', s=True)):
                    if mc.isConnected(cg+'.message', driver+'.menuHideGroups['+str(id)+']'):
                        doConn = False
                if doConn == True:
                    try :
                        mc.connectAttr(cg+'.message', driver+'.menuHideGroups', na=True, f=True)
                    except:
                        mc.connectAttr(cg+'.message', driver+'.menuHideGroups['+str(mc.getAttr(driver+'.menuHideGroups', s=True))+']', f=True)

#linkMenuHideGrp(dicMenuHideGrp)
"""
list for chase
dicMenuHideGrp={}
dicMenuHideGrp['cg_facial'] = ['RIG:WORLD:SPINE_1:NECK_1:HEAD_1:c_head']

dicMenuHideGrp['cg_legShape_L'] = ['RIG:WORLD:SPINE_1:LEG_L_1:c_footIK_L', 'RIG:WORLD:SPINE_1:LEG_L_1:c_foot_L', 'RIG:WORLD:SPINE_1:LEG_L_1:c_knee_L', 'RIG:WORLD:SPINE_1:LEG_L_1:c_hip_L']
dicMenuHideGrp['cg_legShape_R'] = ['RIG:WORLD:SPINE_1:LEG_R_1:c_footIK_R', 'RIG:WORLD:SPINE_1:LEG_R_1:c_foot_R', 'RIG:WORLD:SPINE_1:LEG_R_1:c_knee_R', 'RIG:WORLD:SPINE_1:LEG_R_1:c_hip_R']

dicMenuHideGrp['cg_armShape_L'] = ['RIG:WORLD:SPINE_1:CLAV_L_1:ARM_L_1:c_handIK_L', 'RIG:WORLD:SPINE_1:CLAV_L_1:ARM_L_1:c_hand_L', 'RIG:WORLD:SPINE_1:CLAV_L_1:ARM_L_1:c_elbow_L', 'RIG:WORLD:SPINE_1:CLAV_L_1:ARM_L_1:c_shoulder_L']
dicMenuHideGrp['cg_armShape_R'] = ['RIG:WORLD:SPINE_1:CLAV_R_1:ARM_R_1:c_handIK_R', 'RIG:WORLD:SPINE_1:CLAV_R_1:ARM_R_1:c_hand_R', 'RIG:WORLD:SPINE_1:CLAV_R_1:ARM_R_1:c_elbow_R', 'RIG:WORLD:SPINE_1:CLAV_R_1:ARM_R_1:c_shoulder_R']




FROM SELECTION IN THE SCENE
def menuHiddeCtrls(lCtrlDriver, lCg):
    for ctrl in lCtrlDriver:
        if not mc.attributeQuery('menuHideGroups', n=ctrl, ex=True):
            mc.addAttr(ctrl, ln='menuHideGroups', dt='message', multi=True)
        for cg in lCg:
            mc.connectAttr(cg+'.message', ctrl+'.menuHideGroups['+str(mc.getAttr(ctrl+'.menuHideGroups', s=True))+']', f=True)
#menuHiddeCtrls(mc.ls(sl=True), ['cg_legShape_R'])
"""
############################      WIP      ############################
