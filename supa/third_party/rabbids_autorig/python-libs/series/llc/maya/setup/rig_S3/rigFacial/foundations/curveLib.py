# -*- coding: utf-8 -*-
'''
Created on 28 nov. 2014

@author: ogeorges
'''
import maya.cmds as cmds
import maya.OpenMaya as api

import dagLib, openMayaUtils, meshLib, nameLib
from decorators import time_usage

__author__ = 'Olivier Georges'
__copyright__ = 'Copyright (C) 2014 - UBISOFT MOTION PICTURES'
__maintainer__ = 'Olivier Georges'
__email__ = 'olivier.georges@ubisoft.com'
__status__ = 'Alpha 0.1'
__refactor_date__ = 20180616
__refactor_author__ = "Juline"


def findParamFromPercent(nurbsCurveShape, percent):
    if cmds.objExists(nurbsCurveShape):
        length = cmds.arclen(nurbsCurveShape, constructionHistory=False)
        partLength = length * (percent / 100.0)
        return findParamFromLength(nurbsCurveShape, partLength)


def findParamFromLength(nurbsCurveShape, partLength):
    if cmds.objExists(nurbsCurveShape):
        selList = api.MSelectionList()
        selList.add(nurbsCurveShape)
        dagPath = api.MDagPath()
        selList.getDagPath(0, dagPath, api.MObject())
        curveFn = api.MFnNurbsCurve(dagPath)
        return curveFn.findParamFromLength(partLength)


def getClosestPointOnCurve(obj, pos, space=api.MSpace.kWorld):
    '''
    Get the closest point on curve
    '''
    closestPoint = api.MPoint().origin
    if cmds.objExists(obj):
        nurbsCurve = dagLib.getFirstShape(obj)
        if not dagLib.isANurbsCurve(nurbsCurve) and not dagLib.isABezierCurve(nurbsCurve):
            cmds.error('[getClosestPointOnCurve] The supplied object {0} is neither a nurbsCurve nor a bezier curve'.format(obj))
            return closestPoint

    if isinstance(pos, (list, tuple)) and len(pos) == 3 and all(isinstance(x, float) for x in pos):
        nodeDagPath = openMayaUtils.getMDagPath(nurbsCurve)
        nurbsCurveFn = api.MFnNurbsCurve(nodeDagPath)

        toThisPoint = api.MPoint(pos[0], pos[1], pos[2])

        util = api.MScriptUtil()
        param = util.createFromDouble(0)
        paramPtr = util.asDoublePtr()

        tolerance = api.kMFnNurbsEpsilon

        closestPoint = api.MPoint()

        try:
            closestPoint = nurbsCurveFn.closestPoint(toThisPoint, paramPtr, tolerance, space)
            param = util.getDouble(paramPtr)
            return (closestPoint[0], closestPoint[1], closestPoint[2]), param
        except:
            raise
    else:
        cmds.error('[getClosestPointOnCurve] invalid point supplied')


def getNurbsCurveValues(curve):
    """
    Get the nurbsCurve min value
    :param curve: The curve
    :return: the min and max value
    :rtyp: tuple
    """
    minUValue = .0
    maxUValue = 1.0
    if cmds.objExists(curve):
        nurbsCurve = dagLib.getFirstShape(curve)
        if not dagLib.isANurbsCurve(nurbsCurve):
            cmds.error('[getNurbsCurveMinValue] The supplied object {0} is not a nurbsCurve'.format(curve))

        minUValue = cmds.getAttr('{0}.minValue'.format(nurbsCurve))
        maxUValue = cmds.getAttr('{0}.maxValue'.format(nurbsCurve))

    return (minUValue, maxUValue)


def getParamUOnCurve(transform, curve, normalized=False):
    """
    Get the parameter u on the curve for the closest point on curve from transform
    :param transform: The transform
    :param curve: The curve
    :param normalized: if the returned value is normalized
    :return: the parameter u
    """
    paramU = .0
    if cmds.objExists(transform) and cmds.objectType(transform, isAType='transform'):
        if cmds.objExists(curve):
            nurbsCurve = dagLib.getFirstShape(curve)
            if not dagLib.isANurbsCurve(nurbsCurve):
                cmds.error('[getParamUOnCurve] The supplied object {0} is not a nurbsCurve'.format(curve))

            pos = cmds.xform(transform, query=True, ws=True, rp=True)
            result = getClosestPointOnCurve(curve, pos, space=api.MSpace.kWorld)
            paramU = result[1]

            if normalized:
                minMax = getNurbsCurveValues(nurbsCurve)
                paramU = (paramU - minMax[0]) / (minMax[1] - minMax[0])

    return paramU


@time_usage
def createCurveInVolume(meshVtxBorder, name='nurbsCurve#', degree=3, rebuild=False, spans=4, parameterRange=0, keepHistory=False):
    """
    Create a curve inside a volume, the start of the curve is given with the vertices borders supplied
    :param meshVtxBorder: The vertices borders
    :param name: The name of the created curve
    :param degree: The degree of the curve
    :param rebuilt: If the created curve is rebuilt
    :return: Maya nurbs curve
    """
    def rebuildCurve(nurbsCurve, parameterRange=0, spans=4, degree=3, keepHistory=False):
        """
        Rebuild the supplied curve
        :param nurbsCurve: The nurbsCurve
        :param parameterRange: how the parameter range is applied, 0 to 1, keep, or 0 to #Spans
        :param spans: the number of spans
        :param degree: the degree of the curve
        """
        if keepHistory:  # build an history for the curve
            shape = dagLib.getFirstShape(nurbsCurve)
            transform = dagLib.getFirstTransform(shape)
            shapeOrigName = nameLib.buildNewName(shape, nameVariant='orig', newPrefix=None)
            shapeOrig = cmds.createNode('nurbsCurve', name=shapeOrigName, p=transform)
            cmds.connectAttr('{0}.local'.format(shape), '{0}.create'.format(shapeOrig), force=True)
            cmds.getAttr('{0}.local'.format(shapeOrig), type=True)  # propagate
            cmds.disconnectAttr('{0}.local'.format(shape), '{0}.create'.format(shapeOrig))
            cmds.connectAttr('{0}.local'.format(shapeOrig), '{0}.create'.format(shape), force=True)
            cmds.setAttr('{0}.intermediateObject'.format(shapeOrig), True)
            cmds.rebuildCurve(nurbsCurve, constructionHistory=keepHistory, keepRange=parameterRange, spans=spans, degree=degree, replaceOriginal=True)
        else:
            cmds.rebuildCurve(nurbsCurve, constructionHistory=False, keepRange=parameterRange, spans=spans, degree=degree, replaceOriginal=True)

    createdCurve = None
    if not isinstance(meshVtxBorder, (tuple, list)) or not meshVtxBorder:
        raise ValueError('[createCurveInVolume] Invalid vertices border supplied')

    meshVtxBorder = cmds.filterExpand(meshVtxBorder, ex=True, sm=31) or None

    if not meshVtxBorder:
        raise ValueError('[createCurveInVolume] Invalid vertices border supplied')

    if degree != 1 and degree != 2 and degree != 3 and degree != 5 and degree != 7:
        raise ValueError('[createCurveInVolume] Invalid degree supplied')

    baryCentersArray = []
    currentSelectedVtx = meshVtxBorder
    previousSelectedVtx = []
    exitLoop = False
    while not exitLoop:
        # store barycenter
        #
        baryCenter = meshLib.getVerticesBaryCenter(currentSelectedVtx, space='world')
        baryCentersArray.append(baryCenter)

        # store current selection
        #
        # previousSelectedVtx.extend(currentSelectedVtx)
        # previousSelectedVtx.sort()
        for i in xrange(0, len(currentSelectedVtx)):
            addStringToSortedArray(currentSelectedVtx[i], previousSelectedVtx, False)

        cmds.polySelectConstraint(propagate=True, type=0x0001)
        newSel = cmds.filterExpand(ex=True, sm=31)
        if len(newSel) == len(previousSelectedVtx):
            exitLoop = True
        else:
            del currentSelectedVtx[:]
            for i in xrange(0, len(newSel)):
                # if newSel[i] not in previousSelectedVtx:
                if not isStringInSortedArray(newSel[i], previousSelectedVtx):
                    currentSelectedVtx.append(newSel[i])

    if baryCentersArray:
        if not nameLib.isValidObjectName(name):
            name = 'nurbsCurve#'
        createdCurve = cmds.curve(name=name, d=degree, p=baryCentersArray)
        shape = dagLib.getFirstShape(createdCurve)
        newShapeName = nameLib.buildNewName(createdCurve, nameVariant='shape', newPrefix=None)
        cmds.rename(shape, newShapeName)
        if rebuild:
            rebuildCurve(createdCurve, parameterRange=parameterRange, spans=spans, degree=degree, keepHistory=keepHistory)

    return createdCurve


def positionInSortedArray(theString, theArray, multi=False):
    result = [False]  # result[0] True if found
    index = 0
    size = len(theArray)

    low = 0
    high = size - 1

    while low <= high:
        index = (low + high) / 2
        c = cmp(theString, theArray[index])

        if c == 0:
            result[0] = True
            break
        elif c < 0:
            high = index - 1
        elif c > 0:
            low = index + 1

    if result[0] == True:  # Found
        if multi:  # Next occurence are contiguous because the list is sorte, but can be before or after
            before = []
            # Before
            for i in xrange((index - 1), -1, -1):
                if theString == theArray[i]:
                    before.append(i)
                else:
                    break
            # copy in reverse
            ###################################################################
            # for i in xrange((len(before) - 1), -1, -1):
            #     result.append(before[i])
            # result.append(index)
            #
            ###################################################################
            result.extend(before.reverse())
            # After
            for i in xrange((index + 1), size, 1):
                if theString == theArray[i]:
                    result.append(i)
                else:
                    break
        else:
            result.append(index)  # We take the first hit, but we are not sure that it is the first one if there is more than one occurence
    else:
        if low > index:  # Not found, we take the insertion position
            result.append(low)
        else:
            result.append(index)

    return result


def isStringInSortedArray(theString, theArray):
    pos = positionInSortedArray(theString, theArray, False)
    return pos[0]


def addStringToSortedArray(theString, theArray, multi=False):
    pos = positionInSortedArray(theString, theArray, multi)
    if not multi and pos[0]:  # already present
        index = -1
    else:
        index = pos[1]
        theArray.insert(index, theString)

    return index


def edgeLoopCurve(mesh, meshEdgeIndexes, createCurve=True, rebuild=False, rebuildSpans=0, form=2, keepHistory=True):
    '''
    generate a curve from a mesh edge loop.
    @param mesh: Maya mesh object
    @type mesh: Transform or shape of a Maya mesh object
    @param meshEdgeIndexes: List of mesh edges indexes to generate curve from
    @type meshEdgeList: list
    @param rebuild: Rebuild curve to degree 3
    @type rebuild: bool
    @param rebuildSpans: Number of spans to rebuild the resulting curve to
    @type rebuildSpans: int
    @param form: Form of the resulting curve. 0 = Open, 1 = Periodic, 2 = Best Guess.
    @type form: int
    @param keepHistory: Maintain construction history
    @type keepHistory: bool
    '''
    if not mesh or not cmds.objExists(mesh):
        raise ValueError('[edgeLoopCurve] Invalid mesh {0} supplied'.format(mesh))

    if not dagLib.isAMesh(dagLib.getFirstShape(mesh)):
        raise ValueError('[edgeLoopCurve] Node {0} supplied is not a mesh'.format(mesh))

    # Check edge list
    if not meshEdgeIndexes:
        raise ValueError('[edgeLoopCurve] Invalid mesh edge indexes list supplied')

    meshEdgeList = ['{0}.e[{1}]'.format(mesh, idx) for idx in meshEdgeIndexes ]
    cmds.select(meshEdgeList)
    # Convert edge selection to nurbs curve
    crvDegree = 1
    if rebuild:
        crvDegree = 3
    cmds.select(cl=True)
    cmds.select(meshEdgeList)
    curve, polyEdgeToCurve = cmds.polyToCurve(ch=keepHistory, form=form, degree=crvDegree)
    # Rebuild as degree 3
    if createCurve and (rebuild and rebuildSpans):
        curve = cmds.rebuildCurve(curve, ch=keepHistory, rpo=1, rt=0, end=1, kr=0, kcp=1, kep=1, kt=1, s=rebuildSpans, d=3, tol=0.01)[0]

    result = (curve, polyEdgeToCurve)
    # If only the node is needed, we delete the curve
    #
    if not createCurve:
        cmds.disconnectAttr('{0}.outputcurve'.format(polyEdgeToCurve), '{0}.create'.format(curve))
        cmds.delete(curve)
        result = polyEdgeToCurve

    return result
































