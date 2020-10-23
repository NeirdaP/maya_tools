# coding: utf-8
__author__ = "David"
__refactor_date__ = 20180608
__refactor_author__ = "Juline"

import maya.cmds as mc
from maya import OpenMaya
import maya.api.OpenMaya as OpenMayaP
# from uas.maya.common import utils as maya_utils
from series.llc.maya.setup.autorig.core import naming, namespace, custom_shape_joint
from series.llc.maya.setup.autorig.library import mathLib, nurbsLib
#from series.llc.maya.setup.autorig.library.mathLib import averageVectors, getNormal, getVectorInObjSpace, getNearestTrans, setRange, compareFloats
#from series.llc.maya.setup.autorig.library.nurbsLib import  moveCurveAlongAxis, moveCurveAlongNormal, getIndiceFromCv, getLenght
import math as math


###########RIBBON##########################################

def getBones(IK):
    lCtrl = []
    startJnt = mc.listConnections(IK + '.startJoint', d=False, s=True)[0]
    father = mc.listRelatives(startJnt, p=True)[0]
    obj = namespace.getNodeName(startJnt)
    nOffStart = 'off'+ obj[len(obj[0].split('_')):]
    offStart = mc.joint(n=nOffStart)
    mc.parent(offStart, father)
    mc.setAttr(offStart + '.jointOrient', 0, 0, 0)
    mc.delete(mc.pointConstraint(startJnt, offStart, mo=False))
    mc.delete(mc.orientConstraint(startJnt, offStart, mo=False))
    mc.connectAttr(startJnt+'.t', offStart+'.t')
    mc.orientConstraint(startJnt, offStart, mo=False, sk="y")
    #mc.connectAttr(startJnt[0] + '.rotateX', offStart + '.rotateX')
    #mc.connectAttr(startJnt[0] + '.rotateZ', offStart + '.rotateZ')
    lJnts = mc.listRelatives(startJnt, ad=True, type='joint') + [startJnt]
    #lJnts.append(startJnt)
    for jnt in reversed(lJnts):
        if mc.listRelatives(jnt, s=True):
            lCtrl.append(jnt)
    offEnd = lJnts[1]
    lCtrl[0] = offStart
    lCtrl[-1] = offEnd
    return lCtrl


# getBones('WORLD:LEG_L_2:ik_leg_L')

def getPoleVec(IK):
    pV = None
    cnst = mc.listConnections(IK + '.poleVectorX', d=False, s=True) or []
    if cnst:
        pV = mc.listConnections(cnst[0] + '.target[0].targetTranslate', d=False, s=True)[0]
    return pV


# getPoleVec('WORLD:LEG_7:ik_leg')

def crtArcCtrl(nRoot):

    nCtrl = 'c' + nRoot[len(nRoot.split('_')[0]):]
    #nJnt = 'sk' + nRoot[len(nRoot.split('_')[0]):]
    root = mc.createNode('transform', n=nRoot)
    ctrl = mc.createNode('transform', n=nCtrl)
    if not mc.attributeQuery(naming.dicMirrorType['trans'], node=ctrl, ex=True):
        mc.addAttr(ctrl, ln=naming.dicMirrorType['trans'], at='bool', dv=1)
    crtClst(ctrl)
    mc.setAttr(ctrl + '.displayHandle', 1)
    #jnt = mc.createNode('joint', n=nJnt)
    mc.parent(ctrl, root)
    #mc.parent(jnt, root)
    #for attr in ['translate', 'rotate', 'scale', 'shear']:
        #mc.connectAttr(ctrl + '.' + attr, jnt + '.' + attr)
    return root


def crtClst(handle):
    nHandle = namespace.getNodeName(handle)
    nClst = nHandle.replace(nHandle.split('_')[0] + '_', 'clst_')
    clst = mc.createNode('cluster', n=nClst)
    mc.connectAttr(handle + '.matrix', clst + '.clusterXforms.weightedMatrix')
    mc.connectAttr(handle + '.parentInverseMatrix[0]', clst + '.bindPreMatrix')
    mc.connectAttr(handle + '.parentMatrix[0]', clst + '.clusterXforms.preMatrix')
    mc.connectAttr(handle + '.worldMatrix[0]', clst + '.matrix')


def saNurbs(nbs, lArcs, lValues, nodeToConnect):
    lSa = []
    shp = mc.listRelatives(nbs, s=True, type='nurbsSurface')[0]


    for i in range(0, len(lArcs)):
        # NAMES
        node = lArcs[i]
        if ':' in lArcs[i]:
            node = namespace.getNodeName(lArcs[i])
        nSa = 'sa' + node[len(node.split('_')[0]):]
        nPOSI = 'pOSI' + node[len(node.split('_')[0]):]
        nFBFMat = 'fBfM' + node[len(node.split('_')[0]):]
        nMltMat = 'mltM' + node[len(node.split('_')[0]):]
        nDMat = 'dM' + node[len(node.split('_')[0]):]
        nLoc =  'loc' + node[len(node.split('_')[0]):]
        """
        nSa = node.replace(node.split('_')[0], 'sa')
        nPOSI = node.replace(node.split('_')[0], 'pOSI')
        nFBFMat = node.replace(node.split('_')[0], 'fBfM')
        nMltMat = node.replace(node.split('_')[0], 'mltM')
        nDMat = node.replace(node.split('_')[0], 'dM')
        nLoc = node.replace(node.split('_')[0], 'loc')
        """
        # CREATE NODE
        sa = mc.createNode('transform', n=nSa)
        pOSI = mc.createNode('pointOnSurfaceInfo', n=nPOSI)
        fBFMat = mc.createNode('fourByFourMatrix', n=nFBFMat)
        mltMat = mc.createNode('multMatrix', n=nMltMat)
        dMat = mc.createNode('decomposeMatrix', n=nDMat)
        mc.parent(lArcs[i], sa)
        # CONNECTIONS
        # connect le nurbs to the pOSI
        if nodeToConnect == None:
            mc.connectAttr(shp + '.worldSpace', pOSI + '.inputSurface', f=True)
        else:
            mc.connectAttr(nodeToConnect, pOSI + '.inputSurface', f=True)
        # connect le pointOnSurfaceInfo au fourByfourMatrix
        mc.connectAttr(pOSI + '.normalizedNormalX', fBFMat + '.in10', f=True)
        mc.connectAttr(pOSI + '.normalizedNormalY', fBFMat + '.in11', f=True)
        mc.connectAttr(pOSI + '.normalizedNormalZ', fBFMat + '.in12', f=True)
        mc.connectAttr(pOSI + '.normalizedTangentUX', fBFMat + '.in00', f=True)
        mc.connectAttr(pOSI + '.normalizedTangentUY', fBFMat + '.in01', f=True)
        mc.connectAttr(pOSI + '.normalizedTangentUZ', fBFMat + '.in02', f=True)
        mc.connectAttr(pOSI + '.normalizedTangentVX', fBFMat + '.in20', f=True)
        mc.connectAttr(pOSI + '.normalizedTangentVY', fBFMat + '.in21', f=True)
        mc.connectAttr(pOSI + '.normalizedTangentVZ', fBFMat + '.in22', f=True)
        mc.connectAttr(pOSI + '.positionX', fBFMat + '.in30', f=True)
        mc.connectAttr(pOSI + '.positionY', fBFMat + '.in31', f=True)
        mc.connectAttr(pOSI + '.positionZ', fBFMat + '.in32', f=True)
        # connect le fourByfourMatrix au multMatrix
        mc.connectAttr(fBFMat + '.output', mltMat + '.matrixIn[0]', f=True)
        # connect le multMatrix au decomposeMatrix
        mc.connectAttr(mltMat + '.matrixSum', dMat + '.inputMatrix', f=True)
        # connect le null au multMatrix
        mc.connectAttr(sa + '.parentInverseMatrix', mltMat + '.matrixIn[1]', f=True)
        # connect le decomposeMatrix au null
        mc.connectAttr(dMat + '.outputRotate', sa + '.r', f=True)
        mc.connectAttr(dMat + '.outputTranslate', sa + '.t', f=True)

        mc.setAttr(pOSI + '.parameterU', lValues[i])
        mc.setAttr(pOSI + '.parameterV', 0.5)

        lSa.append(sa)
    return lSa


# saNurbs('WORLD:LEG_3:LEG_1:loftedSurface1', ['c_shouldArc', 'c_bicepsArc', 'c_elbowArc', 'c_forearmArc', 'c_wristArc'], [0, 0.25, 0.5, 0.75, 1])

def bindClst(clst, nbsShp):
    mc.deformer(clst, e=True, g=nbsShp)


# bindClst('WORLD:LEG_2:clst_elbowArc', 'WORLD:LEG_2:loftedSurface1')


def bindSk(lSk, nbs):
    skin = mc.skinCluster(lSk, nbs)[0]
    return skin


def needCvs(nbs):
    lCvs = mc.ls(nbs + '.cv[*][0]', fl=True)
    return lCvs
# needCvs('WORLD:LEG_3:LEG_1:loftedSurface1')

def weightSk(skin, nbs, jntStart, jntEnd, startComp, endComp):
    allCvs = needCvs(nbs)
    lCvs = (len(allCvs) / 2)
    inc = 1.0 / (lCvs - 1.0)
    baseWght = 1
    for i in range(startComp, endComp):
        mc.skinPercent(skin, nbs + '.cv[' + str(i) + '][0]', tv=[startComp, baseWght])
        mc.skinPercent(skin, nbs + '.cv[' + str(i) + '][1]', tv=[startComp, baseWght])
        mc.skinPercent(skin, nbs + '.cv[' + str(i) + '][0]', tv=[endComp, 1 - baseWght])
        mc.skinPercent(skin, nbs + '.cv[' + str(i) + '][1]', tv=[endComp, 1 - baseWght])
        baseWght -= inc
# weight('skin', 'WORLD:LEG_3:LEG_1:loftedSurface1', 'toto', 'tota', 0, len(needCvs('WORLD:LEG_3:LEG_1:loftedSurface1'))/2)


def crtTmpCrv(nbs, cvStart, cvEnd, nCrv):
    dicInfo = {}
    dicInfo['cvs'] = []
    pivCvs = []
    dicCrv = {}
    dicInfo['nPOC'] = mc.createNode('nearestPointOnCurve')
    cvStart = int(cvStart)
    cvEnd = int(cvEnd)
    for i in range(cvStart, cvEnd + 1):
        posA = nbs + '.cv[' + str(i) + '][0]'
        posB = nbs + '.cv[' + str(i) + '][1]'
        pos = mathLib.averageVectors([posA, posB])
        pivCvs.append(pos)
        dicInfo['cvs'].append(pos)
        i += 1
    crvTmp = mc.curve(d=3, p=pivCvs, n=nCrv)
    dicInfo['lenght'] = mc.arclen(crvTmp)
    dicInfo['shape'] = mc.listRelatives(crvTmp, s=True, ni=True)[0]
    mc.connectAttr(dicInfo['shape'] + '.worldSpace[0]', dicInfo['nPOC'] + '.inputCurve')
    dicCrv[crvTmp] = []
    dicCrv[crvTmp] = dicInfo
    return dicCrv
# crtTmpCrv('loftedSurface1', 3, 12, 'tmp_crv')


def getWeight(oldMax, startLenght, cvLenght):
    val = cvLenght - startLenght
    newVal = mathLib.setRange(0, oldMax, 0, 1, val)
    return newVal


def weightClst(nbs, clstStart, clstEnd, startComp, endComp, cleanStart, cleanEnd, dicCrv):
    usedCvs = []
    allCvs = needCvs(nbs)
    lCvs = (len(allCvs) / 2) + 1
    inc = 0
    baseWght = 1
    rangeCrv = len(dicCrv[dicCrv.keys()[0]]['cvs'])
    cv = 0

    endLenght = nurbsLib.getLength(dicCrv[dicCrv.keys()[0]]['shape'], dicCrv[dicCrv.keys()[0]]['cvs'][endComp],
                          dicCrv[dicCrv.keys()[0]]['nPOC'])
    startLenght = nurbsLib.getLength(dicCrv[dicCrv.keys()[0]]['shape'], dicCrv[dicCrv.keys()[0]]['cvs'][startComp],
                            dicCrv[dicCrv.keys()[0]]['nPOC'])
    oldMax = endLenght - startLenght
    for i in range(startComp, endComp + 1):

        cvLenght = nurbsLib.getLength(dicCrv[dicCrv.keys()[0]]['shape'], dicCrv[dicCrv.keys()[0]]['cvs'][i],
                             dicCrv[dicCrv.keys()[0]]['nPOC'])

        wght = getWeight(oldMax, startLenght, cvLenght)
        if not clstStart == '':
            mc.percent(clstStart, nbs + '.cv[' + str(i) + '][0]', v=1 - wght)
            mc.percent(clstStart, nbs + '.cv[' + str(i) + '][1]', v=1 - wght)
        if not clstEnd == '':
            mc.percent(clstEnd, nbs + '.cv[' + str(i) + '][0]', v=wght)
            mc.percent(clstEnd, nbs + '.cv[' + str(i) + '][1]', v=wght)
        usedCvs.append(nbs + '.cv[' + str(i) + '][0]')
        usedCvs.append(nbs + '.cv[' + str(i) + '][1]')
        inc += 1
    unusedCvs = mc.ls(nbs + '.cv[*][*]', fl=True)
    for cv in usedCvs:
        unusedCvs.remove(cv)
    if cleanStart == 1:
        mc.percent(clstStart, unusedCvs, v=0)
    if cleanEnd == 1:
        mc.percent(clstEnd, unusedCvs, v=0)
# weight('skin', 'WORLD:LEG_3:LEG_1:loftedSurface1', 'toto', 'tota', 0, len(needCvs('WORLD:LEG_3:LEG_1:loftedSurface1'))/2)

def crtSk(nbs, objStart, objEnd, nbrSk, side, inc):
    shp = mc.listRelatives(nbs, s=True, ni=True)[0]

    vec = mc.xform(objStart, q=True, ws=True, t=True)
    spacedVec = mathLib.getVectorInObjSpace(nbs, vec)
    dicParamStart = nurbsLib.getParamUVFromVec(shp, spacedVec)


    vec = mc.xform(objEnd, q=True, ws=True, t=True)
    spacedVec = mathLib.getVectorInObjSpace(nbs, vec)
    dicParamEnd = nurbsLib.getParamUVFromVec(shp, spacedVec)



    incV = (dicParamEnd['V'] - dicParamStart['V']) / (nbrSk + 1)
    incU = (dicParamEnd['U'] - dicParamStart['U']) / (nbrSk + 1)

    paramV = [0.0]
    paramU = [dicParamStart['U']]
    node = objStart
    if ':' in objStart:
        node = namespace.getNodeName(objStart)
    nSkStart = 'sk' + node[len(node.split('_')[0]):]
    #nCtrlStart = 'c' + node[len(node.split('_')[0]) : len(node.split('_')[1])] + 'Shp' + node.split('_')[-1]
    nCtrlStart = 'c_' + node.split('_')[1]+ 'Shp' + '_' + node.split('_')[-1]
    lSa = []
    module = namespace.getModuleFromeNspace(mc.namespaceInfo(cur=True))
    for i in range(0, nbrSk + 1):
        if mathLib.compareFloats(dicParamStart['U'], paramU[0], 0.000000001):
            nSk = nSkStart
            nCtrl = nCtrlStart
        else:
            nSk = naming.prefixName['sk'] + '_' + module.lower() + str(inc) + side
            nCtrl = naming.prefixName['c'] + '_' + module.lower() + 'Shp' + str(inc) + side
            inc += 1
        sk = mc.joint(n=nSk)
        mc.select(cl=True)
        ctrl = mc.joint(n=nCtrl)
        mc.setAttr(ctrl+'.displayHandle', 1)
        for attr in ['.translate', '.rotate', '.scale', '.jointOrient']:
            mc.connectAttr(ctrl+attr, sk+attr)
        sa = saNurbs(nbs, [sk], paramU, None)[0]
        mc.parent(ctrl, sa)
        for attr in ['.translate', '.rotate', '.jointOrient']:
            mc.setAttr(ctrl+attr, 0, 0, 0)
        lSa.append(sa)
        #for attr in['translate', 'rotate', 'jointOrient']:
            #mc.setAttr(sk +'.'+attr,  0, 0, 0)
        paramV[0] = paramV[0] + incV
        paramU[0] = paramU[0] + incU
    return lSa
# crtSk('WORLD:LEG_1:loftedSurface1', 'WORLD:LEG_1:c_hip', 'WORLD:LEG_1:c_knee', 5)
# crtSk('WORLD:LEG_1:loftedSurface1', 'WORLD:LEG_1:c_knee', 'WORLD:LEG_1:c_knee1', 5)
# crtSk('WORLD:LEG_1:loftedSurface1', 'WORLD:LEG_1:c_knee1', 'WORLD:LEG_1:bf_knee2', 5)


def crtRibbon(IK, nbrSk, side, nRoot):
    dicArc = {}
    dicArc['lCtrl'] = []
    if side:
        side = '_'+side
    lCtrl = getBones(IK)
    nbrFk = len(lCtrl)
    nbrArc = len(lCtrl) - 1
    nbrCv = nbrFk + nbrArc + (nbrArc * 2)
    pivCvs = []
    ##report positions of cvs for the FK ctrl
    ##key equal cv index
    for i in range(0, nbrFk):
        pivCvs.append(mc.xform(lCtrl[i], q=True, ws=True, t=True))
        i += 1
    vN = mathLib.getNormal(lCtrl[0], getPoleVec(IK), lCtrl[-1])

    crvInt = mc.curve(n='crv_arcPath1', d=1, p=pivCvs)
    nurbsLib.moveCurveAlongNormal(crvInt, vN, -0.2)
    skin = mc.skinCluster(lCtrl, crvInt)[0]
    for i in range(0, nbrFk):
        mc.skinPercent(skin, crvInt + '.cv[' + str(i) + ']', tv=[lCtrl[i], 1])


    crvExt = mc.curve(n='crv_arcPath2', d=1, p=pivCvs)
    nurbsLib.moveCurveAlongNormal(crvExt, vN, 0.2)
    skin = mc.skinCluster(lCtrl, crvExt)[0]
    for i in range(0, nbrFk):
        mc.skinPercent(skin, crvExt + '.cv[' + str(i) + ']', tv=[lCtrl[i], 1])

    nbsPath = mc.loft(crvInt, crvExt, po=0, ch=True, u=True, d=3, rn=True, rsn=True, n='nbs_arcPath')[0]

    pathCvs = nbrFk * 3
    if nbrFk == 3:
        pathCvs = 8
    elif (nbrFk % 2) == 1:
        pathCvs = pathCvs + 1
    mc.rebuildSurface(nbsPath, ch=True, rpo=True, rt=0, end=1, kr=0, kc=False, dir=2, sv=0, dv=1, su=pathCvs, du=3)
    shp = mc.listRelatives(nbsPath, c=True, s=True, ni=True)[0]
    lHist = mc.listHistory(nbsPath)
    rbld = mc.ls(lHist, type='rebuildSurface')[0]
    grpSa = mc.createNode('transform', n='rig_arc')
    dicArc['grpSa'] = grpSa

    #lArcRoot = ['root_shouldArc', 'root_elbowArc', 'root_wristArc']
    lArcRoot = [nRoot[0]+side, nRoot[2]+side, nRoot[4]+side]
    lRoot = []
    for ctrl in lArcRoot :
        lRoot.append(crtArcCtrl(ctrl))
    lSa = saNurbs(nbsPath, lRoot, [0, 0.5, 1], rbld + '.outputSurface')
    for sa in lSa:
        mc.parent(sa, grpSa)
    if side in naming.chkSideRight :
        for root in lRoot:
            mc.setAttr(root+'.ry', 180)


    #lSk = [mc.listRelatives(lRoot[0], c=True, type='joint')[0], mc.listRelatives(lRoot[1], c=True, type='joint')[0],
     #      mc.listRelatives(lRoot[2], c=True, type='joint')[0]]
    ctrlStart = mc.listRelatives(lRoot[0], c=True, type='transform')[0]
    dicArc['lCtrl'].append(ctrlStart)
    clstStart = mc.listConnections(ctrlStart, type='cluster')[0]
    bindClst(clstStart, shp)

    cvStart = 0
    cvEnd = len(mc.ls(nbsPath + '.cv[*][0]', fl=True)) - 1
    dicCrv = crtTmpCrv(nbsPath, cvStart, cvEnd, 'smabCrv')
    lCvsRef = mc.ls(dicCrv.keys()[0] + '.cv[*]', fl=True)

    ctrlMid = mc.listRelatives(lRoot[1], c=True, type='transform')[0]
    dicArc['lCtrl'].append(ctrlMid)
    clstMid = mc.listConnections(ctrlMid, type='cluster')[0]
    nearestCv = mathLib.getNearestTrans(ctrlMid, lCvsRef)
    cvMid = nurbsLib.getIndiceFromCv(nearestCv)

    bindClst(clstMid, shp)
    weightClst(nbsPath, clstStart, clstMid, cvStart, cvMid, 1, 0, dicCrv)

    ctrlEnd = mc.listRelatives(lRoot[2], c=True, type='transform')[0]
    dicArc['lCtrl'].append(ctrlEnd)
    clstEnd = mc.listConnections(ctrlEnd, type='cluster')[0]
    nearestCv = mathLib.getNearestTrans(ctrlEnd, lCvsRef)
    cvEnd = nurbsLib.getIndiceFromCv(nearestCv)

    bindClst(clstEnd, shp)
    weightClst(nbsPath, clstMid, clstEnd, cvMid, cvEnd, 0, 1, dicCrv)

    nspace = mc.namespaceInfo(cur=True)
    moduleType = namespace.getModuleFromeNspace(nspace)
    #lArcRoot = ['root_bicepsArc', 'root_forearmArc']
    lArcRoot = [nRoot[1]+side, nRoot[3]+side]
    lRoot = []
    for root in lArcRoot:
        lRoot.append(crtArcCtrl(root))
    lSa = saNurbs(nbsPath, lRoot, [0.25, 0.75], clstEnd + '.outputGeometry[0]')
    for sa in lSa:
        mc.parent(sa, grpSa)
    if side in naming.chkSideRight :
        for root in lRoot:
            mc.setAttr(root+'.ry', 180)

    ctrlInterUp = mc.listRelatives(lRoot[0], c=True, type='transform')[0]
    dicArc['lCtrl'].append(ctrlInterUp)
    clstInterUp = mc.listConnections(ctrlInterUp, type='cluster')[0]
    nearestCv = mathLib.getNearestTrans(ctrlInterUp, lCvsRef)
    cvMidUp = nurbsLib.getIndiceFromCv(nearestCv)
    bindClst(clstInterUp, shp)
    weightClst(nbsPath, '', clstInterUp, 0, cvMidUp, 0, 1, dicCrv)
    weightClst(nbsPath, clstInterUp, '', cvMidUp, cvMid, 0, 0, dicCrv)

    ctrlInterDn = mc.listRelatives(lRoot[1], c=True, type='transform')[0]
    dicArc['lCtrl'].append(ctrlInterDn)
    clstInterDn = mc.listConnections(ctrlInterDn, type='cluster')[0]
    cvEnd = len(needCvs(shp)) - 1
    nearestCv = mathLib.getNearestTrans(ctrlInterDn, lCvsRef)
    cvMidDn = nurbsLib.getIndiceFromCv(nearestCv)
    bindClst(clstInterDn, shp)
    weightClst(nbsPath, '', clstInterDn, cvMid, cvMidDn, 0, 1, dicCrv)
    weightClst(nbsPath, clstInterDn, '', cvMidDn, cvEnd, 0, 0, dicCrv)
    #shapes############################################################
    shpColor = 'Smab'
    if side in naming.chkSideLeft:
        shpColor = 'RedDark'
    if side in naming.chkSideRight:
        shpColor = 'BlueDark'
    for ctrl in dicArc['lCtrl']:
        custom_shape_joint.FusionJointShapeRot(ctrl, ctrl, 0.9, "El_Square",
                                            shpColor, [0, 0, 90])
        mc.setAttr(ctrl+'.displayHandle', 0)
    ## generate SK##########################################################
    inc = 1
    dicArc['sqsh'] = []
    for i in range(0, len(lCtrl) - 1):
        lSa=(crtSk(nbsPath, lCtrl[i], lCtrl[i + 1], nbrSk, side, inc))
        inc += nbrSk * (i + 1)
        for sa in lSa:
            dicArc['sqsh'].append(sa)
            mc.parent(sa, grpSa)
            lChild = mc.listRelatives(sa, c=True)
            for child in lChild:
                if 'Shp' in child:
                    dicArc['lCtrl'].append(child)
    lSa=(crtSk(nbsPath, lCtrl[-1], lCtrl[-1], 0, side, inc))
    lChild = mc.listRelatives(sa, c=True)
    for child in lChild:
        if 'Shp' in child:
            dicArc['lCtrl'].append(child)
    mc.parent(lSa[0], grpSa)

    ##CLEAN
    mc.delete(dicCrv.keys()[0])
    for shp in mc.listRelatives(crvInt, s=True):
        mc.parent(shp, nbsPath, r=True, s=True)
    for shp in mc.listRelatives(crvExt, s=True):
        mc.parent(shp, nbsPath, r=True, s=True)
    mc.setAttr(nbsPath+'.inheritsTransform', 0)
    for shp in mc.listRelatives(nbsPath, s=True):
        mc.setAttr(shp+'.intermediateObject', 1)
    mc.parent(nbsPath, grpSa)
    mc.delete(crvInt)
    mc.delete(crvExt)
    return dicArc





#crtRibbon('WORLD:LEG_1:ik_leg', 2)












