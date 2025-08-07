'''
Created on 4 sept. 2014

@author: ogeorges
'''

from uas.common.ui.qt_abstraction import QProgressBar

import maya.OpenMaya as OpenMaya
import maya.api.OpenMaya as api
import maya.cmds as cmds
from series.llc.maya.setup.rig_S3.rigFacial import genericTools
import openMayaUtils, dagLib, attributeLib, dgLib, mathLib, nameLib
from decorators import time_usage

__refactor_date__ = 20180616
__refactor_author__ = "Juline"

def getFacesCenter(*faces):
    """
    Return the center of a face
    """

    facesCenter = {}

    if not genericTools.isIterable(faces):
        if isinstance(faces, basestring):
            if not cmds.objExists(faces):
                OpenMaya.MGlobal.displayError('[getFacesCenter] Face {0} does not exist'.format(faces))
            else:
                faces = [faces]
        else:
            OpenMaya.MGlobal.displayError('[getFacesCenter] Invalid faces supplied')
    else:
        temp = [face for face in faces if isinstance(face, basestring) and cmds.objExists(face)]
        if temp:
            faces = temp

    selection = OpenMaya.MSelectionList()
    faces = cmds.filterExpand(faces, ex=True, sm=34) or []
    if faces:
        for face in faces:
            selection.add(face)
    else:
        OpenMaya.MGlobal.getActiveSelectionList(selection)

    if selection.length():
        it = OpenMaya.MItSelectionList(selection, OpenMaya.MFn.kMeshPolygonComponent)

        while not it.isDone():
            dagPath = OpenMaya.MDagPath()
            component = OpenMaya.MObject()

            it.getDagPath(dagPath, component)

            polyIter = OpenMaya.MItMeshPolygon(dagPath, component)

            while not polyIter.isDone():

                i = 0
                i = polyIter.index()

                center = OpenMaya.MPoint
                center = polyIter.center(OpenMaya.MSpace.kWorld)
                point = [0.0, 0.0, 0.0]
                point[0] = center.x
                point[1] = center.y
                point[2] = center.z

                facesCenter[i] = point

                polyIter.next()

            it.next()
    else:
        OpenMaya.MGlobal.displayWarning('[getFacesCenter] No faces supplied')

    return facesCenter


def getSoftSelection(opacityMult=1.0):
    '''
    Retreive the weights from a richSelection
    Inspiration:
                Tyler Thornock
                http://www.charactersetup.com/home.html
    '''
    allDags, allComps, allOpacities = [], [], []

    # if soft select isn't on, return
    #
    if not cmds.softSelect(q=True, sse=True):
        return None

    richSel = OpenMaya.MRichSelection()
    try:
        # get currently active soft selection
        #
        OpenMaya.MGlobal.getRichSelection(richSel)
    except:
        raise Exception('Error getting soft selection.')

    richSelList = OpenMaya.MSelectionList()
    richSel.getSelection(richSelList)
    selCount = richSelList.length()

    for x in xrange(selCount):
        shapeDag = OpenMaya.MDagPath()
        shapeComp = OpenMaya.MObject()
        try:
            richSelList.getDagPath(x, shapeDag, shapeComp)
        except RuntimeError:
            # nodes like multiplyDivides will error
            #
            continue

        if shapeComp.isNull():
            continue

        compOpacities = {}
        compFn = OpenMaya.MFnSingleIndexedComponent(shapeComp)
        try:
            # get the secret hidden opacity value for each component (vert, cv, etc)
            #
            for i in xrange(compFn.elementCount()):
                weight = compFn.weight(i)
                compOpacities[compFn.element(i)] = weight.influence() * opacityMult
        except Exception, e:
            print e.__str__()
            print('[getSoftSelection] Soft selection appears invalid, skipping for shape "{0}"'.format(shapeDag.partialPathName()))

        allDags.append(shapeDag.fullPathName())
        allComps.append(shapeComp)
        allOpacities.append(compOpacities)

    if not allDags or not allComps or not allOpacities:
        return None

    return allDags, allComps, allOpacities


def getBarycentricCoordinate(obj, pos):
    """
    For a point with coordinate pos, project it on mesh obj, find the triangle Id and calculate the barycentric coordinate
    :param mesh obj: The input mesh
    :param list/MPoint pos: The coordinate of the point to project
    """
    if cmds.objExists(obj):
        mesh = dagLib.getFirstShape(obj)
        if not dagLib.isAMesh(mesh):
            cmds.error('[getBarycentricCoordinate] The supplied object {0} is not a mesh'.format(obj))
            return

    if isinstance(pos, (list, tuple)) and len(pos) == 3 and all(isinstance(x, float) for x in pos):
        point = OpenMaya.MPoint(pos[0], pos[1], pos[2])
    elif isinstance(pos, OpenMaya.MPoint):
        point = pos
    elif isinstance(pos, api.MPoint):
        point = OpenMaya.MPoint(pos[0], pos[1], pos[2])
    else:
        OpenMaya.MGlobal.displayError('[getBarycentricCoordinate] The supplied pos is nor a list neither a MPoint')

    dagPathMesh = openMayaUtils.getMDagPath(mesh)
    mfnMesh = OpenMaya.MFnMesh(dagPathMesh)
    # Returned int ptr to closest face
    #
    closestPoint = OpenMaya.MPoint()
    space = OpenMaya.MSpace.kWorld
    utilId = OpenMaya.MScriptUtil()
    utilId.createFromInt(0)
    idPointer = utilId.asIntPtr()
    mfnMesh.getClosestPoint(point, closestPoint, space, idPointer)
    closestPolygonId = OpenMaya.MScriptUtil(idPointer).asInt()

    meshPolygonIt = OpenMaya.MItMeshPolygon(dagPathMesh)
    # Setup int pointer for setIndex()
    #
    indexUtil = OpenMaya.MScriptUtil()
    indexUtil.createFromInt(0)
    indexUtilPtr = indexUtil.asIntPtr()
    meshPolygonIt.setIndex(closestPolygonId, indexUtilPtr)
    numTrianglesUtil = OpenMaya.MScriptUtil()
    numTrianglesUtil.createFromInt(0)
    numTrianglesPtr = numTrianglesUtil.asIntPtr()
    meshPolygonIt.numTriangles(numTrianglesPtr)
    numTriangles = OpenMaya.MScriptUtil(numTrianglesPtr).asInt()
    for localTriIndex in xrange(numTriangles):
        points = OpenMaya.MPointArray()
        vertexList = OpenMaya.MIntArray()
        meshPolygonIt.getTriangle(localTriIndex, points, vertexList, space)
        if mathLib.pointInTriangle(closestPoint, points[0], points[1], points[2]):
            barycentricCoordinates = mathLib.barycentricCoord(points[0], points[1], points[2], closestPoint)
            distances = []
            for i in xrange(3):
                distances.append((points[i] - closestPoint).length())

            return (closestPolygonId, localTriIndex, ((vertexList[0], barycentricCoordinates[0], distances[0]), (vertexList[1], barycentricCoordinates[1], distances[1]), (vertexList[2], barycentricCoordinates[2], distances[2])))


def getClosestVertexOnMesh(obj, pos, space=OpenMaya.MSpace.kWorld):
    '''
    Get the closest vertex on a specified mesh
    '''
    closestVertex = ''
    if cmds.objExists(obj):
        mesh = dagLib.getFirstShape(obj)
        if not dagLib.isAMesh(mesh):
            OpenMaya.MGlobal.displayError('[getClosestVertexOnMesh] The supplied object {0} is not a mesh'.format(obj))
            return closestVertex

    if isinstance(pos, (list, tuple)) and len(pos) == 3 and all(isinstance(x, float) for x in pos):
        point = OpenMaya.MPoint(pos[0], pos[1], pos[2])
    elif isinstance(pos, OpenMaya.MPoint):
        point = pos
    elif isinstance(pos, api.MPoint):
        point = OpenMaya.MPoint(pos[0], pos[1], pos[2])
    else:
        OpenMaya.MGlobal.displayError('[getClosestVertexOnMesh] The supplied pos is nor a list neither a MPoint')

    nodeDagPath = openMayaUtils.getMDagPath(mesh)
    mfnMesh = OpenMaya.MFnMesh(nodeDagPath)

    # Returned int ptr to closest face
    #
    util = OpenMaya.MScriptUtil()
    util.createFromInt(0)
    idPointer = util.asIntPtr()
    closestPoint = OpenMaya.MPoint()
    mfnMesh.getClosestPoint(point, closestPoint, space, idPointer)
    closestPolygonId = OpenMaya.MScriptUtil(idPointer).asInt()
    # Init an Iterator on the poly object and set the current index to the closestPolygonId
    #
    polyIter = OpenMaya.MItMeshPolygon(nodeDagPath)
    # SetIndex requires a ptr to previous index
    #
    dummyPtr = util.asIntPtr()
    polyIter.setIndex(closestPolygonId, dummyPtr)
    # Get vertices from this face
    #
    pArray = OpenMaya.MPointArray()
    vArray = OpenMaya.MIntArray()
    polyIter.getPoints(pArray, space)
    polyIter.getVertices(vArray)
    # DEBUG
    #
    # print('pArray size {0}'.format(pArray.length()))
    # print('vArray size {0}'.format(vArray.length()))
    closestVertIdx = None
    minLength = None
    for idx in xrange(pArray.length()):
        vtxPoint = pArray[idx]
        thisLength = (point - vtxPoint).length()
        if minLength is None or thisLength < minLength:
            minLength = thisLength
            closestVertIdx = vArray[idx]
        # print('idx {0} dist: {1}'.format(idx, minLength))

    if closestVertIdx:
        closestVertex = '{0}.vtx[{1}]'.format(mesh, closestVertIdx)
        # print('closestVertex: {0}'.format(closestVertex))

    return closestVertex, closestPolygonId, closestVertIdx, minLength


def buildMirrorMap(obj, axe='-x', tolerance=0.001, verbose=False, progressBar=None):
    '''
    Return a dictionnay that represent the mirror map of a mesh
    '''
    validAxes = {'-x': [-1, 1, 1], '+x': [-1, 1, 1], '-y': [1, -1, 1], '+y': [1, -1, 1], '-z': [1, 1, -1], '+z': [1, 1, -1]}
    mirrorMap = {}
    if not cmds.objExists(obj):
        return mirrorMap

    if axe not in validAxes:
        return mirrorMap

    if not (cmds.filterExpand(obj, ex=True, sm=12) or []):
        return mirrorMap

    MWorldMatrix = api.MMatrix(cmds.getAttr('{0}.worldMatrix'.format(obj)))
    objShape = dagLib.getFirstShape(obj)
    if not dagLib.isAMesh(objShape):
        raise TypeError('[buildMirrorMap] Supplied object is not a mesh')
    vertices = cmds.ls('{0}.vtx[*]'.format(objShape), fl=True)
    sizeVtx = len(vertices)

    # ensure that no deformer influence the geometry
    #
    dgLib.setDeformersChainEnvelop(objShape, .0, excludeList=None)

    if isinstance(progressBar, QProgressBar):
        progressBar.setMinimum(0)
        progressBar.setFormat('Build Mirror Map %p%')
        progressBar.setMaximum(sizeVtx)
        progressBar.setVisible(True)

    for i, vertice in enumerate(vertices):
        index = attributeLib.attributeIndexFromPlug(vertice, 'vtx')
        localPosition = cmds.pointPosition(vertice, local=True)
        direction = validAxes[axe]
        if verbose:
            print('Index: {0}, local: {1}'.format(i, localPosition))
        if axe == '-x':
            if localPosition[0] >= (-1 * tolerance):
                if verbose:
                    print('\tIndex {0}, Ok for side {1}'.format(i, axe))

                mirrorPosition = [(localPosition[0] * direction[0]), (localPosition[1] * direction[1]), (localPosition[2] * direction[2])]
                MMirrorPoint = api.MPoint(mirrorPosition)
                MWorldMirrorPoint = MMirrorPoint * MWorldMatrix

                if verbose:
                    print('\tMWorldMirrorPoint: {0}'.format(MWorldMirrorPoint))

                result = getClosestVertexOnMesh(obj, [MWorldMirrorPoint[0], MWorldMirrorPoint[1], MWorldMirrorPoint[2]])
                dist = result[3]
                if verbose:
                    print('\tDistance: {0}'.format(dist))
                if dist <= tolerance:
                    mirrorMap[index] = result[2]
        elif axe == '+x':
            if localPosition[0] <= tolerance:
                if verbose:
                    print('\tIndex {0}, Ok for side {1}'.format(i, axe))

                mirrorPosition = [(localPosition[0] * direction[0]), (localPosition[1] * direction[1]), (localPosition[2] * direction[2])]
                MMirrorPoint = api.MPoint(mirrorPosition)
                MWorldMirrorPoint = MMirrorPoint * MWorldMatrix

                if verbose:
                    print('\tMWorldMirrorPoint: {0}'.format(MWorldMirrorPoint))

                result = getClosestVertexOnMesh(obj, [MWorldMirrorPoint[0], MWorldMirrorPoint[1], MWorldMirrorPoint[2]])
                dist = result[3]
                if verbose:
                    print('\tDistance: {0}'.format(dist))
                if dist <= tolerance:
                    mirrorMap[index] = result[2]
        elif axe == '-y':
            if localPosition[1] >= (-1 * tolerance):
                if verbose:
                    print('\tIndex {0}, Ok for side {1}'.format(i, axe))

                mirrorPosition = [(localPosition[0] * direction[0]), (localPosition[1] * direction[1]), (localPosition[2] * direction[2])]
                MMirrorPoint = api.MPoint(mirrorPosition)
                MWorldMirrorPoint = MMirrorPoint * MWorldMatrix

                if verbose:
                    print('\tMWorldMirrorPoint: {0}'.format(MWorldMirrorPoint))

                result = getClosestVertexOnMesh(obj, [MWorldMirrorPoint[0], MWorldMirrorPoint[1], MWorldMirrorPoint[2]])
                dist = result[3]
                if verbose:
                    print('\tDistance: {0}'.format(dist))
                if dist <= tolerance:
                    mirrorMap[index] = result[2]
        elif axe == '+y':
            if localPosition[1] <= tolerance:
                if verbose:
                    print('\tIndex {0}, Ok for side {1}'.format(i, axe))

                mirrorPosition = [(localPosition[0] * direction[0]), (localPosition[1] * direction[1]), (localPosition[2] * direction[2])]
                MMirrorPoint = api.MPoint(mirrorPosition)
                MWorldMirrorPoint = MMirrorPoint * MWorldMatrix

                if verbose:
                    print('\tMWorldMirrorPoint: {0}'.format(MWorldMirrorPoint))

                result = getClosestVertexOnMesh(obj, [MWorldMirrorPoint[0], MWorldMirrorPoint[1], MWorldMirrorPoint[2]])
                dist = result[3]
                if verbose:
                    print('\tDistance: {0}'.format(dist))
                if dist <= tolerance:
                    mirrorMap[index] = result[2]
        elif axe == '-z':
            if localPosition[2] >= (-1 * tolerance):
                if verbose:
                    print('\tIndex {0}, Ok for side {1}'.format(i, axe))

                mirrorPosition = [(localPosition[0] * direction[0]), (localPosition[1] * direction[1]), (localPosition[2] * direction[2])]
                MMirrorPoint = api.MPoint(mirrorPosition)
                MWorldMirrorPoint = MMirrorPoint * MWorldMatrix

                if verbose:
                    print('\tMWorldMirrorPoint: {0}'.format(MWorldMirrorPoint))

                result = getClosestVertexOnMesh(obj, [MWorldMirrorPoint[0], MWorldMirrorPoint[1], MWorldMirrorPoint[2]])
                dist = result[3]
                if verbose:
                    print('\tDistance: {0}'.format(dist))
                if dist <= tolerance:
                    mirrorMap[index] = result[2]
        elif axe == '+z':
            if localPosition[2] <= tolerance:
                if verbose:
                    print('\tIndex {0}, Ok for side {1}'.format(i, axe))

                mirrorPosition = [(localPosition[0] * direction[0]), (localPosition[1] * direction[1]), (localPosition[2] * direction[2])]
                MMirrorPoint = api.MPoint(mirrorPosition)
                MWorldMirrorPoint = MMirrorPoint * MWorldMatrix

                if verbose:
                    print('\tMWorldMirrorPoint: {0}'.format(MWorldMirrorPoint))

                result = getClosestVertexOnMesh(obj, [MWorldMirrorPoint[0], MWorldMirrorPoint[1], MWorldMirrorPoint[2]])
                dist = result[3]
                if verbose:
                    print('\tDistance: {0}'.format(dist))
                if dist <= tolerance:
                    mirrorMap[index] = result[2]
        if isinstance(progressBar, QProgressBar):
            progressBar.setValue(i)

    # restore the deformers env
    #
    dgLib.setDeformersChainEnvelop(objShape, 1.0, excludeList=None)

    if isinstance(progressBar, QProgressBar):
        progressBar.reset()
        progressBar.setVisible(False)

    return mirrorMap


def getVerticesBaryCenter(pointList, space='world'):
    '''
    Retreive the baryCenter of a point list
    supported point types are:
    28 : Control Vertices
    30 : Edit Points
    31 : Polygon Vertices
    36 : Subdivision Mesh Points
    46 : Lattice point
    47 : Particles
    '''
    baryCenter = [.0, .0, .0]
    posSum = [.0, .0, .0]
    numVertices = 0
    if isinstance(pointList, list) and pointList:
        pointList = cmds.filterExpand(pointList, ex=True, sm=[30, 31, 28, 36, 47, 46])
        for point in pointList:
            if space == 'local':
                pos = cmds.xform(point, query=True, os=True, t=True)
            elif space == 'world':
                pos = cmds.xform(point, query=True, ws=True, t=True)
            else:
                raise ValueError('[getVerticesBaryCenter] Invalid space {0} supplied'.format(space))

            posSum[0] += pos[0]
            posSum[1] += pos[1]
            posSum[2] += pos[2]
            numVertices += 1

        baryCenter[0] = posSum[0] / numVertices
        baryCenter[1] = posSum[1] / numVertices
        baryCenter[2] = posSum[2] / numVertices
    else:
        cmds.warning('[getVerticesBaryCenter] The point list supplied is empty')

    return baryCenter


def doSnapTransformToBarycenter(space='world'):
    '''
    '''
    selection = cmds.ls(sl=True, fl=True)
    if selection:
        vertexList = cmds.polyListComponentConversion(selection, fromEdge=True, fromFace=True, toVertex=True) or []
        otherPointList = cmds.filterExpand(selection, ex=True, sm=[30, 28, 36, 47, 46]) or []
        pointList = vertexList + otherPointList
        transforms = cmds.ls(sl=True, type='transform') or []
        if pointList:
            result = snapTransformToBarycenter(pointList, transforms, space)
            return result
        else:
            return False
    else:
            return False


def snapTransformToBarycenter(pointList, transforms, space='world'):  # @UnusedVariable
    '''
    '''
    result = []
    success = True
    pointList = cmds.filterExpand(pointList, ex=True, sm=[30, 31, 28, 36, 47, 46]) or []
    if pointList:
        baryCenter = getVerticesBaryCenter(pointList, space='world')
        transforms = cmds.ls(transforms, type='transform') or []
        if not len(transforms):
            locatorShape = cmds.createNode('locator')
            transforms = cmds.listRelatives(locatorShape, p=True, pa=True)

        for transform in transforms:
            try:
                cmds.xform(transform, a=True, ws=True, t=baryCenter)
                result.append(transform)
            except:
                cmds.warning('[snapTransformToBarycenter] Unable to snap transform {0}'.format(transform))
                success *= False
                continue
    else:
        raise ValueError('[snapTransformToBarycenter] Point list is empty')

    return result


@time_usage
def buildBarycentricInterpolationMap(sourceMesh, destinationMesh, method='Generalized barycentric coords', noMirror=True, mirrorMode='YZ', space=OpenMaya.MSpace.kWorld, debugIdx=-1, progressBar=None):
    """
    Build the datas necessary to interpolate data between to points sets
    :param sourceMesh: The mesh the data will be interpolated from
    :param destinationMesh: The mesh the data will be copyied
    :param method: The way the barycenter coords are computed 'Barycentric coords' or 'Generalized barycentric coords'
    """
    mirrorVector = OpenMaya.MVector.one
    if not noMirror:
        mirrorAxis = {'XY': OpenMaya.MVector.zNegAxis, 'YZ': OpenMaya.MVector.xNegAxis, 'XZ': OpenMaya.MVector.yNegAxis}
        if mirrorMode not in mirrorAxis:
            raise ValueError('[buildBarycentricInterpolationDatas] Invalid mirror mode {0}'.format(mirrorMode))

        if mirrorMode == 'XY':
            mirrorVector = OpenMaya.MVector(mirrorVector.x, mirrorVector.y, mirrorAxis[mirrorMode].z)
        elif mirrorMode == 'YZ':
            mirrorVector = OpenMaya.MVector(mirrorAxis[mirrorMode].x, mirrorVector.y, mirrorVector.z)
        elif mirrorMode == 'XZ':
            mirrorVector = OpenMaya.MVector(mirrorVector.x, mirrorAxis[mirrorMode].y, mirrorVector.z)

    interpolData = {}
    sourceShape = dagLib.getFirstShape(sourceMesh)
    if not dagLib.isAMesh(sourceShape):
        raise ValueError('[buildBarycentricInterpolationDatas] Source object is not a mesh')

    destinationShape = dagLib.getFirstShape(destinationMesh)
    if not dagLib.isAMesh(destinationShape):
        raise ValueError('[buildBarycentricInterpolationDatas] Destination object is not a mesh')

    # space = OpenMaya.MSpace.kWorld
    dagPathSrcMesh = openMayaUtils.getMDagPath(sourceShape)
    dagPathDestMesh = openMayaUtils.getMDagPath(destinationShape)
    meshFn = OpenMaya.MFnMesh(dagPathSrcMesh)

    meshPolygonIt = OpenMaya.MItMeshPolygon(dagPathSrcMesh)
    meshVertexIt = OpenMaya.MItMeshVertex(dagPathDestMesh)
    if isinstance(progressBar, QProgressBar):
        progressBar.setMinimum(0)
        progressBar.setMaximum(meshVertexIt.count())
        progressBar.setVisible(True)
        progressBar.setFormat('Creating barycentric interpolation map %p%')
    count = 0
    if method == 'Barycentric coords':
        # interpolation data construction using 'Barycentric coords'
        #
        while not meshVertexIt.isDone():
            vertexId = meshVertexIt.index()
            point = meshVertexIt.position(space)
            if not noMirror:
                point = OpenMaya.MPoint((mirrorVector.x * point.x), (mirrorVector.y * point.y), (mirrorVector.z * point.z))

            closestPoint = OpenMaya.MPoint()
            utilId = OpenMaya.MScriptUtil()
            utilId.createFromInt(0)
            idPointer = utilId.asIntPtr()
            meshFn.getClosestPoint(point, closestPoint, space, idPointer)
            closestPolygonId = OpenMaya.MScriptUtil(idPointer).asInt()
            # Setup int pointer for setIndex()
            #
            indexUtil = OpenMaya.MScriptUtil()
            indexUtil.createFromInt(0)
            indexUtilPtr = indexUtil.asIntPtr()
            meshPolygonIt.setIndex(closestPolygonId, indexUtilPtr)
            numTrianglesUtil = OpenMaya.MScriptUtil()
            numTrianglesUtil.createFromInt(0)
            numTrianglesPtr = numTrianglesUtil.asIntPtr()
            meshPolygonIt.numTriangles(numTrianglesPtr)
            numTriangles = OpenMaya.MScriptUtil(numTrianglesPtr).asInt()
            barycenterData = None
            for localTriIndex in xrange(numTriangles):
                points = OpenMaya.MPointArray()
                vertexList = OpenMaya.MIntArray()
                meshPolygonIt.getTriangle(localTriIndex, points, vertexList, space)
                if mathLib.pointInTriangle(closestPoint, points[0], points[1], points[2]):
                    barycentricCoordinates = mathLib.barycentricCoord(points[0], points[1], points[2], closestPoint)
                    barycenterData = [closestPolygonId, localTriIndex]
                    tmp = []
                    for i in xrange(vertexList.length()):
                        distance = (points[i] - closestPoint).length()
                        tmp.append([vertexList[i], barycentricCoordinates[i], distance])

                    barycenterData.append(tmp)
                    break

            if barycenterData:
                barycenter = barycenterData[2]
                for idx, w, d in barycenter:
                    if w > mathLib.kFloatEpsilon:
                        if vertexId not in interpolData.keys():
                            interpolData[vertexId] = [[idx, w, d]]
                            if vertexId == debugIdx:
                                print vertexId, 'index not stored, set', w, 'for sourceId', idx
                        else:
                            for sourceId, sourceW, sourceD in interpolData[vertexId]:  # @UnusedVariable
                                if sourceW > (1.0 - mathLib.kFloatEpsilon):
                                    if vertexId == debugIdx:
                                        print vertexId, 'index has already a barycenter weight at almost 1.0 +/- ', mathLib.kFloatEpsilon, ':', sourceW, 'for sourceId', sourceId
                                    break
                            else:
                                if w <= (1.0 - mathLib.kFloatEpsilon):
                                    interpolData[vertexId].append([idx, w, d])
                                    if vertexId == debugIdx:
                                        print vertexId, 'index stored, set', w, 'for sourceId', idx
                                else:
                                    interpolData[vertexId] = [[idx, 1.0, d]]
                                    if vertexId == debugIdx:
                                        print vertexId, 'index stored, clear data and set', w, 'at almost 1.0 +/- ', mathLib.kFloatEpsilon, 'for sourceId', idx

            count += 1
            if isinstance(progressBar, QProgressBar):
                progressBar.setValue(count)
            meshVertexIt.next()
    if method == 'Generalized barycentric coords':
        # interpolation data construction using 'Generalized barycentric coords'
        #
        while not meshVertexIt.isDone():
            vertexId = meshVertexIt.index()
            point = meshVertexIt.position(space)
            if not noMirror:
                point = OpenMaya.MPoint((mirrorVector.x * point.x), (mirrorVector.y * point.y), (mirrorVector.z * point.z))
            closestPoint = OpenMaya.MPoint()
            utilId = OpenMaya.MScriptUtil()
            utilId.createFromInt(0)
            idPointer = utilId.asIntPtr()
            meshFn.getClosestPoint(point, closestPoint, space, idPointer)
            closestPolygonId = OpenMaya.MScriptUtil(idPointer).asInt()
            # SetIndex requires a ptr to previous index
            #
            indexUtil = OpenMaya.MScriptUtil()
            indexUtil.createFromInt(0)
            indexUtilPtr = indexUtil.asIntPtr()
            meshPolygonIt.setIndex(closestPolygonId, indexUtilPtr)
            # Get vertices from this face
            #
            points = OpenMaya.MPointArray()
            vertexList = OpenMaya.MIntArray()
            meshPolygonIt.getPoints(points, space)
            meshPolygonIt.getVertices(vertexList)
            barycentricCoordinates = mathLib.generalizedBarycentricCoord(closestPoint, points)
            barycenterData = [closestPolygonId]
            tmp = []
            for i in xrange(points.length()):
                distance = (points[i] - closestPoint).length()
                tmp.append([vertexList[i], barycentricCoordinates[i], distance])

            barycenterData.append(tmp)

            if barycenterData:
                barycenter = barycenterData[1]
                for idx, w, d in barycenter:
                    if w > mathLib.kFloatEpsilon:
                        if vertexId not in interpolData.keys():
                            interpolData[vertexId] = [[idx, w, d]]
                            if vertexId == debugIdx:
                                print vertexId, 'index not stored, set', w, 'for sourceId', idx
                        else:
                            for sourceId, sourceW, sourceD in interpolData[vertexId]:  # @UnusedVariable
                                if sourceW > (1.0 - mathLib.kFloatEpsilon):
                                    if vertexId == debugIdx:
                                        print vertexId, 'index has already a barycenter weight at almost 1.0 +/- ', mathLib.kFloatEpsilon, ':', sourceW, 'for sourceId', sourceId
                                    break
                            else:
                                if w <= (1.0 - mathLib.kFloatEpsilon):
                                    interpolData[vertexId].append([idx, w, d])
                                    if vertexId == debugIdx:
                                        print vertexId, 'index stored, set', w, 'for sourceId', idx
                                else:
                                    interpolData[vertexId] = [[idx, 1.0, d]]
                                    if vertexId == debugIdx:
                                        print vertexId, 'index stored, clear data and set', w, 'at almost 1.0 +/- ', mathLib.kFloatEpsilon, 'for sourceId', idx

            count += 1
            if isinstance(progressBar, QProgressBar):
                progressBar.setValue(count)
            meshVertexIt.next()

    if isinstance(progressBar, QProgressBar):
        progressBar.reset()
        progressBar.setVisible(False)
    if debugIdx in interpolData:
        print 'interpolData[', debugIdx, ']:', interpolData[debugIdx]

    return interpolData


@time_usage
def buildBarycentricInterpolationMap_v2(sourceMesh,
                                        destinationMesh,
                                        method='Generalized barycentric coords',
                                        searchMethod='closestToPoint',
                                        noMirror=True,
                                        mirrorMode='YZ',
                                        space=OpenMaya.MSpace.kWorld,
                                        verbose=False,  # @UnusedVariable
                                        progressBar=None):
    """
    Build the datas necessary to interpolate data between to points sets. This version use both API 1.0 and API 2.0 because
    there is some crashes whith method closestIntersection of the API 1.0
    :param sourceMesh: The mesh the data will be interpolated from
    :param destinationMesh: The mesh the data will be copyied
    :param method: The way the barycenter coords are computed 'Barycentric coords' or 'Generalized barycentric coords'
    :param searchMethod: closestToPoint or closestAlongNormal
    :param noMirror: if the barycenterMap is mirrored
    :param mirrorMode: The plane of mirror
    :param space: The space to compute the datas
    """
    mirrorVector = OpenMaya.MVector.one
    if not noMirror:
        mirrorAxis = {'XY': OpenMaya.MVector.zNegAxis, 'YZ': OpenMaya.MVector.xNegAxis, 'XZ': OpenMaya.MVector.yNegAxis}
        if mirrorMode not in mirrorAxis:
            raise ValueError('[buildBarycentricInterpolationDatas] Invalid mirror mode {0}'.format(mirrorMode))

        if mirrorMode == 'XY':
            mirrorVector = OpenMaya.MVector(mirrorVector.x, mirrorVector.y, mirrorAxis[mirrorMode].z)
        elif mirrorMode == 'YZ':
            mirrorVector = OpenMaya.MVector(mirrorAxis[mirrorMode].x, mirrorVector.y, mirrorVector.z)
        elif mirrorMode == 'XZ':
            mirrorVector = OpenMaya.MVector(mirrorVector.x, mirrorAxis[mirrorMode].y, mirrorVector.z)

    interpolData = {}
    sourceShape = dagLib.getFirstShape(sourceMesh)
    if not dagLib.isAMesh(sourceShape):
        raise ValueError('[buildBarycentricInterpolationDatas] Source object is not a mesh')

    destinationShape = dagLib.getFirstShape(destinationMesh)
    if not dagLib.isAMesh(destinationShape):
        raise ValueError('[buildBarycentricInterpolationDatas] Destination object is not a mesh')

    selectionList = api.MGlobal.getSelectionListByName(sourceShape)
    meshFn = api.MFnMesh(selectionList.getDagPath(0))  # to search the intersection or the closestPoint, i will use Python API 2.0 because there issome crach with API 1.0
    accelParams = None
    if searchMethod == 'closestAlongNormal':
        accelParams = meshFn.autoUniformGridParams()  # build an acceleration structure

    # dagPath for the API 1.0
    #
    dagPathSrcMesh = openMayaUtils.getMDagPath(sourceShape)
    dagPathDestMesh = openMayaUtils.getMDagPath(destinationShape)

    meshPolygonIt = OpenMaya.MItMeshPolygon(dagPathSrcMesh)
    meshVertexIt = OpenMaya.MItMeshVertex(dagPathDestMesh)
    if isinstance(progressBar, QProgressBar):
        progressBar.setMinimum(0)
        progressBar.setMaximum(meshVertexIt.count())
        progressBar.setVisible(True)
        progressBar.setFormat('Creating barycentric interpolation map %p%')
    count = 0

    while not meshVertexIt.isDone():
        vertexId = meshVertexIt.index()
        point = meshVertexIt.position(space)
        if not noMirror:
            point = OpenMaya.MPoint((mirrorVector.x * point.x), (mirrorVector.y * point.y), (mirrorVector.z * point.z))

        if searchMethod == 'closestToPoint':
            if space == OpenMaya.MSpace.kObject:
                closestPointResult = meshFn.getClosestPoint(api.MPoint(point.x, point.y, point.z), api.MSpace.kObject)
            elif space == OpenMaya.MSpace.kWorld:
                closestPointResult = meshFn.getClosestPoint(api.MPoint(point.x, point.y, point.z), api.MSpace.kWorld)

            closestPoint = OpenMaya.MPoint(closestPointResult[0].x, closestPointResult[0].y, closestPointResult[0].z)
            closestPolygonId = closestPointResult[1]
        elif searchMethod == 'closestAlongNormal':
            raySource = api.MFloatPoint(point.x, point.y, point.z)
            hitPoint = raySource
            direction = OpenMaya.MVector()
            meshVertexIt.getNormal(direction, space)
            rayDirection = api.MFloatVector(direction.x, direction.y, direction.z).normal()
            maxParam = 99.0
            testBothDirections = True
            if space == OpenMaya.MSpace.kObject:
                closestIntersectionResult = meshFn.closestIntersection(raySource, rayDirection, api.MSpace.kObject, maxParam, testBothDirections, accelParams=accelParams, tolerance=api.MFnMesh.kIntersectTolerance)
            elif space == OpenMaya.MSpace.kWorld:
                closestIntersectionResult = meshFn.closestIntersection(raySource, rayDirection, api.MSpace.kWorld, maxParam, testBothDirections, accelParams=accelParams, tolerance=api.MFnMesh.kIntersectTolerance)

            closestPolygonId = closestIntersectionResult[2]
            if closestPolygonId != -1:
                hitPoint = closestIntersectionResult[0]
                closestPoint = OpenMaya.MPoint(hitPoint.x, hitPoint.y, hitPoint.z)
            else:
                meshVertexIt.next()
                continue

        if method == 'Barycentric coords':
            # Setup int pointer for setIndex()
            #
            indexUtil = OpenMaya.MScriptUtil()
            indexUtil.createFromInt(0)
            indexUtilPtr = indexUtil.asIntPtr()

            meshPolygonIt.setIndex(closestPolygonId, indexUtilPtr)
            numTrianglesUtil = OpenMaya.MScriptUtil()
            numTrianglesUtil.createFromInt(0)
            numTrianglesPtr = numTrianglesUtil.asIntPtr()
            meshPolygonIt.numTriangles(numTrianglesPtr)
            numTriangles = OpenMaya.MScriptUtil(numTrianglesPtr).asInt()
            barycenterData = None
            for localTriIndex in xrange(numTriangles):
                points = OpenMaya.MPointArray()
                vertexList = OpenMaya.MIntArray()
                meshPolygonIt.getTriangle(localTriIndex, points, vertexList, space)
                if mathLib.pointInTriangle(closestPoint, points[0], points[1], points[2]):
                    barycentricCoordinates = mathLib.barycentricCoord(points[0], points[1], points[2], closestPoint)
                    # barycenterData = [closestPolygonId, localTriIndex]
                    barycenterData = [closestPolygonId]
                    tmp = []
                    for i in xrange(vertexList.length()):
                        distance = (points[i] - closestPoint).length()
                        tmp.append([vertexList[i], barycentricCoordinates[i], distance])

                    barycenterData.append(tmp)
                    break
        elif method == 'Generalized barycentric coords':
            # Setup int pointer for setIndex()
            #
            indexUtil = OpenMaya.MScriptUtil()
            indexUtil.createFromInt(0)
            indexUtilPtr = indexUtil.asIntPtr()

            meshPolygonIt.setIndex(closestPolygonId, indexUtilPtr)
            # Get vertices from this face
            #
            points = OpenMaya.MPointArray()
            vertexList = OpenMaya.MIntArray()
            meshPolygonIt.getPoints(points, space)
            meshPolygonIt.getVertices(vertexList)
            barycentricCoordinates = mathLib.generalizedBarycentricCoord(closestPoint, points)
            barycenterData = [closestPolygonId]
            tmp = []
            for i in xrange(points.length()):
                distance = (points[i] - closestPoint).length()
                tmp.append([vertexList[i], barycentricCoordinates[i], distance])

            barycenterData.append(tmp)

        if barycenterData:
            barycenter = barycenterData[1]
            for idx, w, d in barycenter:
                if w > mathLib.kFloatEpsilon:
                    if vertexId not in interpolData.keys():
                        interpolData[vertexId] = [[idx, w, d]]
                    else:
                        for sourceId, sourceW, sourceD in interpolData[vertexId]:  # @UnusedVariable
                            if sourceW > (1.0 - mathLib.kFloatEpsilon):
                                break
                        else:
                            if w <= (1.0 - mathLib.kFloatEpsilon):
                                interpolData[vertexId].append([idx, w, d])
                            else:
                                interpolData[vertexId] = [[idx, 1.0, d]]

        count += 1

        if isinstance(progressBar, QProgressBar):
            progressBar.setValue(count)
        meshVertexIt.next()

    return interpolData


def polyCompare(*args, **kwargs):
    """
    Compare two polyMesh
    """
    masks = {'Vertices': 1,
             'Edges': 2,
             'Face Descriptions': 4,
             'UV Sets': 8,
             'UV Indices': 16,
             'Color Sets': 32,
             'Color Indices': 64,
             'User Normals': 128}

    if args and len(args) == 2:
        output = kwargs.pop('output', False)
        result = cmds.polyCompare(*args, **kwargs)
        if output:  # print a formatted output
            print('=== PolyCompare of {0} and {1} ==='.format(args[0], args[1]))
            for mask in masks:
                if result & masks[mask]:
                    print('{0} of {1} and {2} don\'t matches'.format(mask, args[0], args[1]))
                else:
                    print('{0} of {1} and {2} matches'.format(mask, args[0], args[1]))

        return result


def doSnapPoints(space='Object', method='components', searchMethod='closestToPoint'):
    """
    Snap points from one polymesh to another
    :param method: Three method components if the meshes are rigorously identical or closest, or barycentric
    :param searchMethod: closestToPoint or closestAlongNormal used only with the barycentri method
    """
    """
    Snap points from source to dest
    """
    selection = cmds.ls(sl=True, fl=True) or []
    componentList = []
    weightsList = []
    if len(selection) >= 2:
        source = attributeLib.nodeFromPlug(selection[0])
        dest = None
        softSelection = getSoftSelection()
        if softSelection:
            dest = dagLib.getFirstTransform(softSelection[0][-1])
            for idx in softSelection[2][-1]:
                componentList.append('{0}.vtx[{1}]'.format(dest, idx))
                weightsList.append(softSelection[2][-1][idx])
        else:
            for i in xrange(1, len(selection)):
                node = attributeLib.nodeFromPlug(selection[i])
                attribute = attributeLib.attributeFromPlug(selection[i])
                if not dest:
                    dest = node
                elif dest != node:
                    continue

                if attribute:
                    componentList.append(selection[i])

        if not componentList:
            componentList = None

        if not weightsList:
            weightsList = None

        if method == 'components':
            snapPoints(source, dest, componentList, weightsList, space=space, verbose=False, progressBar=None)
        elif method == 'barycentric':
            snapPointsBarycentric(source, dest, componentList, weightsList, space=space, searchMethod=searchMethod, verbose=False, progressBar=None)
        elif method == 'closest':
            snapPointsClosest(source, dest, componentList, weightsList, space=space, verbose=False, progressBar=None)
        else:
            raise ValueError('[doSnapPoints] Invalid method {0} supplied'.format(method))


def snapPoints(source, dest, componentList=None, weightsList=None, space='Object', verbose=False, progressBar=None):
    """
    Snap points from source to dest components method
    :param source: The source deformable object
    :param dest: The dest deformable object
    :param componentList: if the snap is done only on some vertices
    :param weightsList: The weights from a soft selection
    :param space: the space Object or World
    :param verbose:
    :param progressBar:
    """
    if cmds.objExists(source) and cmds.objExists(dest):
        shapeSource = dagLib.getFirstShape(source)
        shapeDest = dagLib.getFirstShape(dest)
        if (
                dagLib.isDeformable(shapeSource) and dagLib.isDeformable(shapeDest)) and (cmds.nodeType(shapeSource) == cmds.nodeType(shapeDest)):
            controlPointsSource = cmds.ls(shapeSource + '.controlPoints[*]', fl=True) or []
            controlPointsDest = cmds.ls(shapeDest + '.controlPoints[*]', fl=True) or []

            if len(controlPointsSource) == len(controlPointsDest):
                positionsSource = []
                if space == 'Object':
                    positionsSource = cmds.xform('{0}.controlPoints[*]'.format(shapeSource), q=True, os=True, t=True) or []
                elif space == 'World':
                    positionsSource = cmds.xform('{0}.controlPoints[*]'.format(shapeSource), q=True, ws=True, t=True) or []
                else:
                    raise RuntimeError('[snapPoints] Invalid space {0} supplied'.format(space))

                positionsSource = zip(positionsSource[::3], positionsSource[1::3], positionsSource[2::3])

                positionsDestination = []
                if space == 'Object':
                    positionsDestination = cmds.xform('{0}.controlPoints[*]'.format(shapeDest), q=True, os=True, t=True) or []
                elif space == 'World':
                    positionsDestination = cmds.xform('{0}.controlPoints[*]'.format(shapeDest), q=True, ws=True, t=True) or []
                else:
                    raise RuntimeError('[snapPoints] Invalid space {0} supplied'.format(space))

                positionsDestination = zip(positionsDestination[::3], positionsDestination[1::3], positionsDestination[2::3])

                if isinstance(componentList, (tuple, list)):
                    componentList = cmds.ls(componentList, fl=True)

                progressBarCreated = False
                if not isinstance(progressBar, QProgressBar):
                    progressBarCreated = True
                    progressBar = QProgressBar()
                    progressBar.setWindowTitle('Snapping points')
                    progressBar.show()

                if isinstance(progressBar, QProgressBar):
                    progressBar.setMinimum(0)
                    progressBar.setFormat('Snapping points %p%')
                    progressBar.setMaximum(len(positionsSource))
                    progressBar.setVisible(True)
                for i, positionSource in enumerate(positionsSource):
                    destCp = cmds.ls(('{0}.controlPoints[{1}]'.format(dest, i)))[0]  # transform the controlPoints attribute into the corresponding component based on the type
                    if isinstance(componentList, (tuple, list)) and destCp not in componentList:
                        if isinstance(progressBar, QProgressBar):
                            progressBar.setValue(progressBar.value() + 1)
                        continue

                    # get the vector from source to destination
                    #
                    pointSource = api.MPoint(positionSource)
                    pointDest = api.MPoint(positionsDestination[i])
                    direction = (pointSource - pointDest).normal()

                    if verbose:
                        print('index source: {0}'.format(i))
                        print('\tPoint: {0}'.format(destCp))
                        print('\t\tDirection: {0}'.format(direction))

                    weight = 1.0
                    if weightsList:
                        weight = weightsList[componentList.index(destCp)]

                    displacement = direction * ((pointSource - pointDest).length() * weight)
                    pointDest += displacement

                    cmds.xform('{0}.controlPoints[{1}]'.format(shapeDest, i), a=True, os=True, t=(pointDest.x, pointDest.y, pointDest.z))

                    if isinstance(progressBar, QProgressBar):
                        progressBar.setValue(i)

                if isinstance(progressBar, QProgressBar):
                    progressBar.reset()
                    progressBar.setVisible(False)

                if progressBarCreated:
                    progressBar.deleteLater()


def snapPointsBarycentric(source, dest, componentList=None, weightsList=None, space='Object', searchMethod='closestToPoint', verbose=False, progressBar=None):
    """
    Snap points from source to dest barycentric method
    :param source: The source mesh
    :param dest: The dest mesh
    :param componentList: if the snap is done only on some vertices
    :param weightsList: The weights from a soft selection
    :param space: the space Object or World
    :param searchMethod: closestToPoint or closestAlongNormal
    :param verbose:
    :param progressBar:
    """
    if cmds.objExists(source) and cmds.objExists(dest):
        shapeSource = dagLib.getFirstShape(source)
        shapeDest = dagLib.getFirstShape(dest)
        if (
                dagLib.isDeformable(shapeSource) and dagLib.isDeformable(shapeDest)) and (cmds.nodeType(shapeSource) == 'mesh') and (cmds.nodeType(shapeSource) == cmds.nodeType(shapeDest)):
            if not componentList:
                controlPointsDest = cmds.ls(shapeDest + '.controlPoints[*]', fl=True) or []
            elif isinstance(componentList, (tuple, list)):
                controlPointsDest = cmds.ls(componentList, fl=True) or []
            else:
                raise ValueError('[snapPointsBarycentric] invalid component list supplied')

            progressBarCreated = False
            if not isinstance(progressBar, QProgressBar):
                progressBarCreated = True
                progressBar = QProgressBar()

            positionsSource, positionsDestination = [], []

            if space == 'Object':
                positionsSource = cmds.xform('{0}.controlPoints[*]'.format(shapeSource), q=True, os=True, t=True) or []
                positionsDestination = cmds.xform('{0}.controlPoints[*]'.format(shapeDest), q=True, os=True, t=True) or []
                interpolationMap = buildBarycentricInterpolationMap_v2(source, dest, method='Generalized barycentric coords', space=OpenMaya.MSpace.kObject, searchMethod=searchMethod, progressBar=progressBar)
            elif space == 'World':
                positionsSource = cmds.xform('{0}.controlPoints[*]'.format(shapeSource), q=True, ws=True, t=True) or []
                positionsDestination = cmds.xform('{0}.controlPoints[*]'.format(shapeDest), q=True, ws=True, t=True) or []
                interpolationMap = buildBarycentricInterpolationMap_v2(source, dest, method='Generalized barycentric coords', space=OpenMaya.MSpace.kWorld, searchMethod=searchMethod, progressBar=progressBar)
            else:
                raise RuntimeError('[snapPoints] Invalid space {0} supplied'.format(space))

            positionsSource = zip(positionsSource[::3], positionsSource[1::3], positionsSource[2::3])
            positionsDestination = zip(positionsDestination[::3], positionsDestination[1::3], positionsDestination[2::3])

            progressBar.setWindowTitle('Snapping points')
            progressBar.show()

            if isinstance(progressBar, QProgressBar):
                progressBar.setMinimum(0)
                progressBar.setFormat('Snapping points %p%')
                progressBar.setMaximum(len(controlPointsDest))
                progressBar.setVisible(True)
            for i in xrange(len(controlPointsDest)):
                destCp = cmds.ls(controlPointsDest[i])[0]  # transform the controlPoints attribute into the corresponding component based on the type
                attribute = attributeLib.baseAttributeName(destCp)
                idx = attributeLib.attributeIndexFromPlug(destCp, attribute)
                pointDest = OpenMaya.MPoint(positionsDestination[idx][0], positionsDestination[idx][1], positionsDestination[idx][2])
                if idx not in interpolationMap:
                    continue

                barycentricDatas = interpolationMap[idx]  # retreive for this point the bc weights on the source mesh

                displacement = OpenMaya.MVector()
                for barycentricData in barycentricDatas:
                    idxSrc = barycentricData[0]
                    bcWeight = barycentricData[1]
                    pointSrc = OpenMaya.MPoint(positionsSource[idxSrc][0], positionsSource[idxSrc][1], positionsSource[idxSrc][2])
                    # get the vector from source idxSrc to destination
                    #

                    vector = (pointSrc - pointDest)
                    length = vector.length()
                    direction = vector.normal()

                    weight = 1.0
                    if weightsList:
                        weight = weightsList[i]

                    displacement += (direction * (length * weight * bcWeight))

                    if verbose:
                        print('index source: {0}'.format(idx))
                        print('\tPoint: {0}'.format(destCp))
                        print('\t\tWeight: {0}'.format(weight))
                        print('\t\tBarycenter weight: {0}'.format(bcWeight))
                        print('\t\tDirection: <<{0}, {1}, {2}>>'.format(direction.x, direction.y, direction.z))
                        print('\t\tdisplacement: <<{0}, {1}, {2}>>'.format(displacement.x, displacement.y, displacement.z))
                        print('\t\tNew pos: [{0}, {1}, {2}, {3}]'.format(pointDest.x, pointDest.y, pointDest.z, pointDest.w))

                pointDest += displacement

                if space == 'Object':
                    cmds.xform(controlPointsDest[i], a=True, os=True, t=(pointDest.x, pointDest.y, pointDest.z))
                elif space == 'World':
                    cmds.xform(controlPointsDest[i], a=True, ws=True, t=(pointDest.x, pointDest.y, pointDest.z))

                if isinstance(progressBar, QProgressBar):
                    progressBar.setValue(progressBar.value() + 1)

            if isinstance(progressBar, QProgressBar):
                progressBar.reset()
                progressBar.setVisible(False)

            if progressBarCreated:
                progressBar.deleteLater()


def snapPointsClosest(source, dest, componentList=None, weightsList=None, space='Object', verbose=False, progressBar=None):
    """
    Snap points from source to dest closest point method
    :param source: The source mesh
    :param dest: The dest mesh
    :param componentList: if the snap is done only on some vertices
    :param weightsList: The weights from a soft selection
    :param space: the space Object or World
    :param verbose:
    :param progressBar:
    """
    if cmds.objExists(source) and cmds.objExists(dest):
        shapeSource = dagLib.getFirstShape(source)
        shapeDest = dagLib.getFirstShape(dest)
        if (
                dagLib.isDeformable(shapeSource) and dagLib.isDeformable(shapeDest)) and (cmds.nodeType(shapeSource) == 'mesh') and (cmds.nodeType(shapeSource) == cmds.nodeType(shapeDest)):
            if not componentList:
                controlPointsDest = cmds.ls(shapeDest + '.controlPoints[*]', fl=True) or []
            elif isinstance(componentList, (tuple, list)):
                controlPointsDest = cmds.ls(componentList, fl=True) or []
            else:
                raise ValueError('[snapPointsBarycentric] invalid component list supplied')

            positionsSource, positionsDestination = [], []

            if space == 'Object':
                positionsSource = cmds.xform('{0}.controlPoints[*]'.format(shapeSource), q=True, os=True, t=True) or []
                positionsDestination = cmds.xform('{0}.controlPoints[*]'.format(shapeDest), q=True, os=True, t=True) or []
            elif space == 'World':
                positionsSource = cmds.xform('{0}.controlPoints[*]'.format(shapeSource), q=True, ws=True, t=True) or []
                positionsDestination = cmds.xform('{0}.controlPoints[*]'.format(shapeDest), q=True, ws=True, t=True) or []
            else:
                raise RuntimeError('[snapPoints] Invalid space {0} supplied'.format(space))

            positionsSource = zip(positionsSource[::3], positionsSource[1::3], positionsSource[2::3])
            positionsDestination = zip(positionsDestination[::3], positionsDestination[1::3], positionsDestination[2::3])

            nodeDagPathSrc = openMayaUtils.getMDagPath(shapeSource)
            mfnMeshSrc = OpenMaya.MFnMesh(nodeDagPathSrc)

            progressBarCreated = False
            if not isinstance(progressBar, QProgressBar):
                progressBarCreated = True
                progressBar = QProgressBar()
                progressBar.setWindowTitle('Snapping points')
                progressBar.show()

            if isinstance(progressBar, QProgressBar):
                progressBar.setMinimum(0)
                progressBar.setFormat('Snapping points %p%')
                progressBar.setMaximum(len(controlPointsDest))
                progressBar.setVisible(True)
            for i in xrange(len(controlPointsDest)):
                destCp = cmds.ls(controlPointsDest[i])[0]  # transform the controlPoints attribute into the corresponding component based on the type
                attribute = attributeLib.baseAttributeName(destCp)
                idx = attributeLib.attributeIndexFromPlug(destCp, attribute)
                point = OpenMaya.MPoint(positionsDestination[idx][0], positionsDestination[idx][1], positionsDestination[idx][2])
                # get the vector from source idxSrc to destination
                #
                # Returned int ptr to closest face
                #
                util = OpenMaya.MScriptUtil()
                util.createFromInt(0)
                idPointer = util.asIntPtr()
                closestPoint = OpenMaya.MPoint()

                if space == 'Object':
                    mfnMeshSrc.getClosestPoint(point, closestPoint, OpenMaya.MSpace.kObject, idPointer)
                elif space == 'World':
                    mfnMeshSrc.getClosestPoint(point, closestPoint, OpenMaya.MSpace.kWorld, idPointer)

                vector = (closestPoint - point)
                length = vector.length()
                direction = vector.normal()

                weight = 1.0
                if weightsList:
                    weight = weightsList[i]

                displacement = direction * (length * weight)
                point += displacement

                if verbose:
                    print('index source: {0}'.format(idx))
                    print('\tPoint: {0}'.format(destCp))
                    print('\t\tDirection: <<{0}, {1}, {2}>>'.format(direction.x, direction.y, direction.z))
                    print('\t\tdisplacement: <<{0}, {1}, {2}>>'.format(displacement.x, displacement.y, displacement.z))
                    print('\t\tNew pos: [{0}, {1}, {2}, {3}]'.format(point.x, point.y, point.z, point.w))

                if space == 'Object':
                    cmds.xform(destCp, a=True, os=True, t=(point.x, point.y, point.z))
                elif space == 'World':
                    cmds.xform(destCp, a=True, ws=True, t=(point.x, point.y, point.z))

                if isinstance(progressBar, QProgressBar):
                    progressBar.setValue(progressBar.value() + 1)

            if isinstance(progressBar, QProgressBar):
                progressBar.reset()
                progressBar.setVisible(False)

            if progressBarCreated:
                progressBar.deleteLater()


class MeshData(object):
    """
    class use to store the maya mesh description in a python object
    """
    def __init__(self, node=None, space=OpenMaya.MSpace.kObject):
        # Variables
        #
        self.meshShape = None
        self.space = space
        self.numVertices = 0
        self.numPolygons = 0
        self.vertexArray = OpenMaya.MFloatPointArray()
        self.polygonCounts = OpenMaya.MIntArray()
        self.polygonConnects = OpenMaya.MIntArray()

        # initialisation
        #
        self.initMeshData(meshNode=node, space=self.space, verbose=False)

    def initMeshData(self, meshNode=None, space=OpenMaya.MSpace.kObject, verbose=False):
        """
        Init the meshData object
        :param meshShape: The shape node
        :param space: space of the vertexArray
        :param verbose: True, print debug infos
        """
        if meshNode and cmds.objExists(meshNode):
            shape = dagLib.getFirstShape(meshNode)
            if dagLib.isAMesh(shape):
                self.meshShape = shape
                self.updateMeshData(space, verbose)

    def clearMeshData(self):
        """
        Reset the meshData
        """
        self.numVertices = 0
        self.numPolygons = 0
        self.vertexArray.clear()
        self.polygonCounts.clear()
        self.polygonConnects.clear()

    def updateMeshData(self, space=OpenMaya.MSpace.kObject, verbose=False):
        """
        Fill the meshData dictionnary
        :param verbose: True, print debug infos
        """
        self.clearMeshData()
        if self.meshShape and not cmds.objExists(self.meshShape):
            return
        dagPath = openMayaUtils.getMDagPath(self.meshShape)
        meshFn = OpenMaya.MFnMesh(dagPath)
        self.numVertices = meshFn.numVertices()
        if verbose:
            print('numVertices: {0}'.format(self.getNumVertices()))

        self.numPolygons = meshFn.numPolygons()
        if verbose:
            print('numPolygons: {0}'.format(self.getNumPolygons()))

        meshFn.getPoints(self.vertexArray, space)
        vertexList = OpenMaya.MIntArray()
        for polygonId in xrange(self.numPolygons):
            if verbose:
                print('polygonId: {0}'.format(polygonId))
            meshFn.getPolygonVertices(polygonId, vertexList)
            self.polygonCounts.append(vertexList.length())
            if verbose:
                print('\tVertexList ({0}): {1}'.format(len(vertexList), [vertexList[i] for i in xrange(vertexList.length())]))
            for i in xrange(vertexList.length()):
                self.polygonConnects.append(vertexList[i])

        if verbose:
            print('PolygonCounts ({0}): {1}'.format(self.polygonCounts.length(), [self.polygonCounts[i] for i in xrange(self.polygonCounts.length())]))
            print('PolygonConnects ({0}): {1}'.format(self.polygonConnects.length(), [self.polygonConnects[i] for i in xrange(self.polygonConnects.length())]))

    def getMeshShape(self):
        """
        Retreive the name of the mesh shape
        """
        return self.meshShape

    def getSpace(self):
        """
        Retreive the space of this meshData
        """
        return self.space

    def getNumVertices(self):
        """
        Retreive the number of vertices in the meshData
        """
        return self.numVertices

    def getNumPolygons(self):
        """
        Retreive the number of polygons in the meshData
        """
        return self.numPolygons

    def getVertex(self):
        """
        Retreive the vertex list
        """
        vertices = []
        for i in xrange(self.vertexArray.length()):
            vertices.append([self.vertexArray[i].x, self.vertexArray[i].y, self.vertexArray[i].z])

        return vertices

    def getPolygonCounts(self):
        """
        Retreive the vertex list
        """
        polygonCounts = []
        for i in xrange(self.polygonCounts.length()):
            polygonCounts.append(self.polygonCounts[i])

        return polygonCounts

    def getPolygonConnects(self):
        """
        Retreive the polygons connection list
        """
        polygonConnects = []
        for i in xrange(self.polygonConnects.length()):
            polygonConnects.append(self.polygonConnects[i])

        return polygonConnects

    def getMeshData(self):
        """
        Return a dictionnary representing the mesh data in order to save it in a json file
        """
        meshData = {}
        meshData['numVertices'] = self.numVertices
        meshData['numPolygons'] = self.numPolygons
        meshData['vertexArray'] = [[self.vertexArray[i].x, self.vertexArray[i].y, self.vertexArray[i].z] for i in xrange(self.vertexArray.length())]
        meshData['polygonCounts'] = [self.polygonCounts[i] for i in xrange(self.polygonCounts.length())]
        meshData['polygonConnects'] = [self.polygonConnects[i] for i in xrange(self.polygonConnects.length())]

        return meshData

    def setMeshData(self, meshData=None):
        """
        Fill the class with the meshData supplied
        """
        if meshData and isinstance(meshData, dict):
            for key, value in meshData.iteritems():
                if hasattr(self, key):
                    attribute = getattr(self, key)  # retreive the attribute named key of the class
                    if type(value) in [int, float]:  # atomic data types
                        setattr(self, key, value)
                    elif type(value) == list and hasattr(attribute, 'clear') and hasattr(attribute, 'append'):  # a list in the meshData dict and a Maya container (MFloatPointArray, MPointArray, etc in the class)
                        attribute.clear()  # clear the Maya container
                        if type(value[0]) == int:
                            for i in xrange(len(value)):
                                if type(value[i]) == int:
                                    attribute.append(value[i])
                                else:
                                    self.clearMeshData()
                                    raise RuntimeError('[setMeshData] Invalid or mix data types for key "{0}" at indexes [{1}]'.format(key, i))
                        elif type(value[0]) == list:
                            if len(value[0]) == 3 and all(isinstance(value[0][j], float) for j in xrange(len(value[0]))):  # test if the first item of the value is a list of floats, if True, we consider that it's a list of points
                                attributes = ('x', 'y', 'z')
                                for i in xrange(len(value)):
                                    floatPoint = OpenMaya.MFloatPoint()
                                    for j in xrange(len(value[i])):
                                        if type(value[i][j]) == float:
                                            if hasattr(floatPoint, attributes[j]):
                                                setattr(floatPoint, attributes[j], value[i][j])
                                        else:
                                            self.clearMeshData()
                                            raise RuntimeError('[setMeshData] Invalid or mix data types for key "{0}" at indexes [{1}][{2}]'.format(key, i, j))
                                    attribute.append(floatPoint)

    def createMesh(self, name=None):
        """
        Create a mesh with the meshData
        :param name: the name of the mesh
        :return unicode: the name of the new shape
        """
        if self.vertexArray.length():
            if not name or not isinstance(name, basestring) or not nameLib.isValidObjectName(name):
                name = 'polySurface#'

            meshTransform = cmds.createNode('transform', name=name)
            oParentOrOwner = openMayaUtils.getMObject(meshTransform)
            meshFn = OpenMaya.MFnMesh()
            meshFn.create(self.numVertices, self.numPolygons, self.vertexArray, self.polygonCounts, self.polygonConnects, oParentOrOwner)
            dagPath = openMayaUtils.getMDagPath(meshTransform)
            dagPath.extendToShape()
            self.meshShape = dagPath.fullPathName()
            return self.meshShape

        return None


# ===============================================================================
# import maya.cmds as cmds
# import maya.api.OpenMaya as OpenMaya
# nodeName = 'pSphere1'
# selectionList = OpenMaya.MGlobal.getSelectionListByName(nodeName)
# dagPath = selectionList.getDagPath(0)
# dagPath.extendToShape(0)
# meshFn = OpenMaya.MFnMesh(dagPath)
# MMeshIsectAccelParams = meshFn.autoUniformGridParams()
# meshFn.globalIntersectionAcceleratorsInfo()
# raySource = OpenMaya.MFloatPoint(cmds.xform('raySource', q=True, ws=True, a=True, rp=True))
# hitPoint = raySource
# rayDirectionPoint = OpenMaya.MFloatPoint(cmds.xform('rayDirection', q=True, ws=True, a=True, rp=True))
# direction = rayDirectionPoint - raySource
# rayDirection = OpenMaya.MFloatVector(direction.x, direction.y, direction.z).normal()
# space = OpenMaya.MSpace.kWorld
# maxParam = 99.0
# testBothDirections = False
# result = meshFn.closestIntersection(raySource, rayDirection, space, maxParam, testBothDirections, accelParams=MMeshIsectAccelParams, tolerance=OpenMaya.MFnMesh.kIntersectTolerance)
# faceId = result[2]
# if faceId != -1:
#     hitPoint = OpenMaya.MFloatPoint(result[0])
#
# cmds.xform('hitPoint', ws=True, a=True, t=(hitPoint.x, hitPoint.y, hitPoint.z))
# ===============================================================================



