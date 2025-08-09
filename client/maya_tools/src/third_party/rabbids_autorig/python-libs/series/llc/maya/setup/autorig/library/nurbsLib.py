# coding: utf-8

__refactor_date__ = 20180608
__refactor_author__ = "Juline"

import maya.cmds as mc

from maya import OpenMaya
# from uas.maya.common import utils as maya_utils
import maya.api.OpenMaya as OpenMayaP
from series.llc.maya.setup.autorig.library import functionsLib



###CURVES
""" OLD
def moveCurveAlongAxis(crv, obj, axis, offset):
    # DKatz
    dicAxis = {}
    dicAxis['X'] = 0;
    dicAxis['Y'] = 1;
    dicAxis['Z'] = 2
    axis = dicAxis[axis]
    piv = mc.xform(obj, query=True, matrix=True)
    for i in range(len(mc.getAttr(crv + ".cv[*]"))):
        mc.move(offset * piv[axis * 4 + 0], offset * piv[axis * 4 + 1], offset * piv[axis * 4 + 2],
                crv + ".cv[" + str(i) + "]", relative=True)
#moveCurveAlongAxis("WORLD:LEG_7:curve1", 'WORLD:LEG_7:locator13', 'Z', 0.015)
"""
def moveCurveAlongAxis(crv, obj, axis, offset):
    # DKatz
    '''

    :param crv: curve
    :param obj: name or list (if listSize = nbr of cvs on the curve the matrix direction will be reevaluate from each obj for each cv)
    :param axis: ax on wich one we want to move the cvs
    :param offset: offset to apply to each cvs
    :return: nothings
    '''
    dicAxis = {}
    dicAxis['X'] = 0
    dicAxis['Y'] = 1
    dicAxis['Z'] = 2
    axis = dicAxis[axis]
    if len(obj) == len(mc.getAttr(crv + ".cv[*]")):
        for i in range(len(mc.getAttr(crv + ".cv[*]"))):
            piv = mc.xform(obj[i], query=True, matrix=True)
            mc.move(offset * piv[axis * 4 + 0], offset * piv[axis * 4 + 1], offset * piv[axis * 4 + 2],
                    crv + ".cv[" + str(i) + "]", relative=True)
    else:
        piv = mc.xform(obj, query=True, matrix=True)
        for i in range(len(mc.getAttr(crv + ".cv[*]"))):
            mc.move(offset * piv[axis * 4 + 0], offset * piv[axis * 4 + 1], offset * piv[axis * 4 + 2],
                    crv + ".cv[" + str(i) + "]", relative=True)

# moveCurveAlongAxis("curve4",'locator1', 'X', 1)
# moveCurveAlongAxis("curve4", mc.ls(sl=True), 'X', 1)


def moveCurveAlongNormal(crv, vec, offset):
    # DKatz
    for i in range(len(mc.getAttr(crv + ".cv[*]"))):
        mc.move(offset * vec[0], offset * vec[1], offset * vec[2], crv + ".cv[" + str(i) + "]", relative=True)
# moveCurveAlong("WORLD:LEG_7:curve1", 'WORLD:LEG_7:locator13', 'Z', 0.015)


def getIndiceFromCv(cv):
    # DKatz
    trunk = cv.split('[')[-1]
    indice = trunk.replace(']', '')
    return int(indice)
#getIndiceFromCv('curve1?cv[7]')


def getLength(crvShp, cvEnd, nPOC):
    # DKatz
    ## return lenght of the curve betweene his cv[0] and the declared cv (cv[end])
    if nPOC == None:
        nPOC = mc.createNode('nearsetPointOnCurve')
    mc.setAttr(nPOC + '.inPosition', *cvEnd)
    paramU = mc.getAttr(nPOC + '.parameter')
    # curve_obj = maya_utils.name_to_node(crvShp)
    curve_obj = mc.listRelatives(crvShp, p=True)[0]
    curve = OpenMaya.MFnNurbsCurve(curve_obj)
    lengthToU = curve.findLengthFromParam(paramU)
    return lengthToU

def crvLinear(crv=None, name=None, numbSubdiv=None, smooth=None, *args, **kwargs):
    # get cv on curve
    selShape = mc.listRelatives(crv, s=True)[0]
    recCv = mc.ls(selShape + '.cv[*]', fl=True)
    # numbers cvs between curve adjust because maya it's a big dung
    if numbSubdiv <= 2:
        numbersAdjust = numbSubdiv
    else:
        numbersAdjust = numbSubdiv + 1
    # create tmp curve linear two points
    getPosCvsTmp = []
    getCvTmp = []
    for i, each in enumerate(recCv[:-1]):
        nameCrvTmp = "tmpCv_%s_%s" % (name, i)
        nameCrv = name
        # create curve linear and adjust points numbers
        listCv = [recCv[i], recCv[i + 1]]
        positions = [mc.xform(each, q=True, ws=True, translation=True) for each in listCv]
        createCrvTmp = mc.curve(n=nameCrvTmp, p=positions, d=1)
        mc.rebuildCurve(s=numbersAdjust, d=1, n=nameCrvTmp)
        # get position of curve tmp
        selShapeTmp = mc.listRelatives(nameCrvTmp, s=True)[0]
        recCvTmp = mc.ls(selShapeTmp + '.cv[*]', fl=True)
        getPosTmp = [mc.pointPosition(each) for each in recCvTmp]

        if numbSubdiv == 2:
            if i == len(recCv[:-2]):
                getPos = recCvTmp[0], recCvTmp[2], recCvTmp[4]
                getPosCvsTmp.extend(getPos)
            else:
                getPos = recCvTmp[0], recCvTmp[2]
                getPosCvsTmp.extend(getPos)
        else:
            if i == len(recCv[:-2]):
                getPos = recCvTmp
                getPosCvsTmp.extend(getPos)
            else:
                getPos = recCvTmp[:-1]
                getPosCvsTmp.extend(getPos)
        getCvTmp.append(createCrvTmp)
        # create new curve ###
    positions = [mc.xform(each, q=True, ws=True, translation=True) for each in getPosCvsTmp]
    mc.curve(n=nameCrv, p=positions, d=1)
    mc.select(cl=True)
    # purge curve tmp ###
    deleteCrvTmp = [mc.delete(each) for each in getCvTmp]

    # adjust Smooth curve ###
    selShape = mc.listRelatives(nameCrv, s=True)[0]
    recCv = mc.ls(selShape + '.cv[*]', fl=True)
    getPosition = [mc.pointPosition(each) for each in recCv]
    mc.curve(n="tmp", p=getPosition, d=2)
    # delete old curve ###
    mc.delete(nameCrv)
    # rename new curve
    mc.rename("tmp", nameCrv)




########################################################################################################################
########################################################################################################################
########################################################################################################################

##SURFACES

def getParamUVFromVec(shp, vec):
    # DKatz
    dicParam = {}
    nbsPath_obj = functionsLib.name_to_node_api2(shp)
    pos = OpenMayaP.MPoint(*vec)
    nbs = OpenMayaP.MFnNurbsSurface(nbsPath_obj)
    (p, u, v) = nbs.closestPoint(pos, None, None, OpenMayaP.MSpace.kObject)
    dicParam['U'] = u
    dicParam['V'] = v
    return dicParam