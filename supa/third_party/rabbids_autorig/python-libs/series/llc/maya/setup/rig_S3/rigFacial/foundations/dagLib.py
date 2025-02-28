# -*- coding: utf-8 -*-
'''
Created on 4 août 2014

@author: ogeorges
'''
import fnmatch
import math
import re

from uas.common.ui.qt_abstraction import QProgressBar

import maya.OpenMaya as api
import maya.api.OpenMaya as om
import maya.cmds as cmds
import mathLib, attributeLib, openMayaUtils, sortLib


__author__ = "Olivier Georges"
__copyright__ = "Copyright (C) 2014 - UBISOFT MOTION PICTURES"
__maintainer__ = "Olivier Georges"
__email__ = "olivier.georges@ubisoft.com"
__status__ = "Alpha 0.1"
__refactor_date__ = 20180616
__refactor_author__ = "Juline"

import smks_core.src.python.maths.scalars.utils


def rotateOrderInt(rotateOrderString):
    """
    string to int rotateOrder
    :param rotateOrderString:
    """
    rotateOrders = {'xyz': 0, 'yzx': 1, 'zxy': 2, 'xzy': 3, 'yxz': 4, 'zyx': 5}

    return rotateOrders.get(rotateOrderString, -1)


def rotateOrderString(rotateOrderInt):
    """
    string to int rotateOrder
    :param rotateOrderString:
    """
    rotateOrders = {0: 'xyz', 1: 'yzx', 2: 'zxy', 3: 'xzy', 4: 'yxz', 5: 'zyx'}

    return rotateOrders.get(rotateOrderInt, '')


def cleanShapeOrig(transform, fix=False):
    '''
    Delete all the shapeOrig under a maya transform
    '''
    shapeBuffer = []
    shapeBufferNi = []

    inShapesCx = []
    outShapesCx = []

    badShapes = []

    shapeBuffer.extend(cmds.listRelatives(transform, f=True, shapes=True) or [])
    shapeBufferNi.extend(cmds.listRelatives(transform, ni=True, f=True, shapes=True) or [])

    shapeBuffer = [x for x in shapeBuffer if x not in shapeBufferNi]

    for shape in shapeBuffer:
        # What is a shapeOrig
        # Rules: 1 - no input no output and flag intermediateObject
        #        2 - one input no output and flag intermediateObject
        #        3 - no input one output to another shapeOrig (intermediateObject)
        #        4 - one shapeOrig input one shapeOrig output
        # all case are not yet supported here
        #
        incx = cmds.listConnections(shape, sh=True, s=True, d=False, scn=True)
        outcx = cmds.listConnections(shape, sh=True, s=False, d=True, scn=True)

        szin = 0
        szout = 0

        if incx:
            szin = len(incx)
        if outcx:
            szout = len(outcx)

        if szin + szout:
            if szin:
                continue

            del inShapesCx[:]
            del outShapesCx[:]

            if szout:
                outShapesCx = cmds.ls(outcx, s=True)
                if len(outShapesCx) == szout:
                    badShapes.append(shape)
                    if fix:
                        cmds.delete(shape)
        else:
            badShapes.append(shape)
            if fix:
                cmds.delete(shape)

    return badShapes


def findShapeOrig(dagNode):
    '''
    Find the shapeOrig of the dagNode
    '''
    result = ''
    if cmds.objExists(dagNode):
        transform = getFirstTransform(dagNode)
        shape = getFirstShape(dagNode)
        if isDeformable(shape):
            geoType = cmds.nodeType(shape)
            historyShapes = cmds.listHistory(shape) or []
            filteredShapes = []
            for s in historyShapes:
                if cmds.nodeType(s) == geoType and getFirstTransform(s) == transform:
                    filteredShapes.append(s)
            nbShapes = len(filteredShapes)
            # How mutch candidates?
            #
            if nbShapes > 1:
                # We keep the shapeOrig with the shortest history
                #
                result = filteredShapes[0]
                minHistory = len(cmds.listHistory(filteredShapes[0]))
                for i in xrange(nbShapes):
                    curHistory = len(cmds.listHistory(filteredShapes[i]))
                    if curHistory < minHistory:
                        minHistory = curHistory
                        result = filteredShapes[i]
            elif nbShapes == 1:
                # Only one candidate
                #
                result = filteredShapes[0]
            else:
                # No history
                #
                result = shape
        else:
            cmds.error('[findShapeOrig] {0} is not a deformable geometry'.format(shape))
    else:
        cmds.error('[findShapeOrig] {0} does not exist'.format(dagNode))

    return result


def findObjectPath(node, root, full):
    """
    """
    result = ''
    fullPath = cmds.ls(node, l=True)
    uniquePath = cmds.ls(node)

    fullRootPath = cmds.ls(root, l=True)

    if len(fullRootPath) and cmds.objExists(node):
        fullRoot = fullRootPath[0]
        if len(fullRootPath) > 1:
            cmds.warning('[findObjectPath] More than one object named {0}, using {1}'.format(root, fullRoot))
        for i in xrange(len(fullPath)):
            matchObj = re.search('^\\' + fullRoot, fullPath[i])
            if matchObj:
                if matchObj.group(0) == fullRoot:
                    if full:
                        result = fullPath[i]
                    else:
                        result = uniquePath[i]

                    break
    return result


def getHierarchyPath(ancestor, descendant, typ):
    """Cette procédure renvoie le chemin dans une hierarchie qui mène du paramètre ancètre au paramètre descendant.
    Elle renvoie donc la sous-branche de ancètre jusqu'à descendant
    Sur une shape instanciée ne renverra que le premier path trouvé.
    Par défaut, traverse les nodes qui ne sont pas du bon type (sans les renvoyer)
    :param ancestor unicode: l'ancètre où commence le chemin.
    :param descendant unicode: le descendant où termine le chemin.
    :param descendant unicode: le type.
    :return unicode[]: La liste de nodes (le chemin trouvé).
    """
    path = []
    success = False
    if cmds.objExists(ancestor) and cmds.objExists(descendant):
        ancestorName = findObjectPath(ancestor, ancestor, 0)
        if cmds.objExists(ancestorName):
            descendantName = findObjectPath(descendant, ancestorName, 0)
            if cmds.objExists(descendantName):
                nodeName = descendantName
                node = nodeName
                path[0] = node
                if node != ancestor:
                    default = cmds.nodeType(node)
                    nodeType = typ
                    if typ == '':
                        nodeType = default
                    elif typ == 'all':
                        nodeType = 'dagNode'
                    # pour plus de rapidité
                    #
                    noTest = (nodeType == 'dagNode')
                    parents = cmds.listRelatives(node, p=True, pa=True) or []
                    while len(parents):
                        node = parents[0]
                        if noTest or cmds.objectType(node, isType=nodeType):
                            path.append(node)
                            nodeName = findObjectPath(node, ancestorName, 0)
                            if nodeName == ancestorName:
                                success = True
                                break

                        parents = cmds.listRelatives(node, p=True, pa=True) or []

                    if success is True:
                        path.reverse()
                    else:
                        del path[:]
            else:
                cmds.warning('[getHierarchyPath] Found no descendant {0} under {1}'.format(descendant, ancestorName))
        else:
            cmds.warning('[getHierarchyPath] Problem finding ancestor {0} unique name {1}'.format(ancestor, ancestorName))
    else:
        cmds.warning('[getHierarchyPath] Both ancestor {0} and descendant {1} should exist for getHierarchyPath'.format(ancestor, descendant))

    return path


def getFirstTransformMatch(fromObject, pattern, nodeType='transform', relatives='parent'):
    '''
    '''
    matched = None
    if cmds.objExists(fromObject):
        nodes = []
        if relatives == 'children':
            nodes = cmds.listRelatives(fromObject, pa=True, children=True)
        elif relatives == 'parent':
            nodes = cmds.listRelatives(fromObject, pa=True, parent=True)

        if not nodes:
            # print('No children under %s' %root)
            return matched
        else:
            for node in nodes:
                shortName = node.split('|')[-1].split(':')[-1]
                if fnmatch.fnmatch(shortName, pattern) and cmds.nodeType(node) == nodeType:
                    matched = node
                    break
                else:
                    result = getFirstTransformMatch(node, pattern, nodeType, relatives)
                    if result:
                        matched = result
                        break
    return matched


def sortIntWeightedArray(array=[], weights=[]):
    sortedArray = []
    if len(array) and len(weights) and (len(array) == len(weights)):
        pairs = zip(array, weights)
        sortedPairs = sorted(pairs, key=lambda p: p[1])
        sortedArray = [p[0] for p in sortedPairs]

    return sortedArray


def getHierarchyNodeDepth(node, typ, traverse=True):
    '''
    '''
    depth = 0
    nodeType = typ
    default = cmds.nodeType(node)

    if typ == '':
        nodeType = default
    elif typ == 'all':
        nodeType = 'dagNode'

    parents = cmds.listRelatives(node, p=True, pa=True)
    while parents and len(parents):
        parent = parents[0]
        if cmds.objectType(parent, isAType=nodeType):
            depth += 1
        elif traverse is False:
            break

        parents = cmds.listRelatives(parent, p=True, pa=True)

    return depth


def sortByHierarchyDepth(nodeList, typ, traverse=True):
    '''
    '''
    sortedNodes = []
    if isinstance(nodeList, list) and len(nodeList) > 0:
        rootList = []
        depthList = []
        for node in nodeList:
            root = getHierarchyRoot(node, typ, traverse)
            if root not in rootList:
                rootList.append(root)

        if len(rootList) > 1:
            raise RuntimeError('All nodes should be in the same hierarchy to be depth sorted')
        for i in range(len(nodeList)):
            depthList.append(getHierarchyNodeDepth(nodeList[i], typ, traverse))

        sortedNodes = sortLib.sortIntWeightedArray(nodeList, depthList)

    return sortedNodes


def getHierarchyRoot(node, nodeType, traverse):
    '''
    '''
    objType = nodeType
    default = cmds.nodeType(node)

    if nodeType == '':
        objType = default
    elif nodeType == "all":
        objType = 'dagNode'

    root = node
    parents = cmds.listRelatives(node, parent=True, pa=True) or []
    while len(parents):
        parent = parents[0]

        if cmds.objectType(parent, isAType=objType):
            root = parent
        elif traverse is False:
            break

        parents = cmds.listRelatives(parent, parent=True, pa=True) or []

    return root


def getHierarchyBranchLoop(node, nodeType, traverse, noTest):
    """renvoie la "branche" dont le node passé en paramètre
    est la base, c'est à dire tous ses descendants, lui même y compris
    Mêmes paramètres que pour la recherche du root
    """
    children = []

    levelChildren = cmds.listRelatives(node, c=True, pa=True) or []
    for child in levelChildren:
        if traverse or noTest or cmds.objectType(child, isType=nodeType):
            newChildren = getHierarchyBranchLoop(child, nodeType, traverse, noTest)
            children.extend(newChildren)
    if noTest or cmds.objectType(node, isType=nodeType):
        children.append(node)

    return children


def getHierarchyBranch(node, typ, traverse):
    """Cette procédure renvoie la "branche" dont le node passé en paramètre est la base.
    Elle renvoie tous ses descendants, lui-même compris.
    @param node string: le node à rechercher.
    @param type unicode: le type.
    @param traverse int: Si traverse=0 l'exploration s'arrete à la première occurence.
    @return unicode[] - la branche dont le node est la racine (node compris).
    """
    children = []

    nodeType = cmds.nodeType(node)
    default = nodeType  # @UnusedVariable
    noTest = (nodeType == 'dagNode')
    if nodeType != '':
        children = getHierarchyBranchLoop(node, nodeType, traverse, noTest)

    return children


def getBranchRoot(node, nodeType, traverse):
    '''
    '''
    objType = nodeType
    default = cmds.nodeType(node)

    if nodeType == '':
        objType = default
    elif nodeType == "all":
        objType = 'dagNode'

    branchRoot = node
    parents = cmds.listRelatives(node, parent=True, pa=True) or []
    if parents:
        if cmds.objectType(parents[0], isAType=objType):
            children = cmds.listRelatives(parents[0], c=True, pa=True) or []
            if len(children) > 1:  # root branch Y
                branchRoot = parents[0]
            else:
                branchRoot = getBranchRoot(parents[0], nodeType, traverse)
        elif traverse is True:
            branchRoot = getBranchRoot(parents[0], nodeType, traverse)

    return branchRoot


def sortBranchesByHierarchyDepth(dags):
    '''
    Sort a list of dags with multi roots by hierarchy depth
    '''
    branches = {}
    for dag in dags:
        if cmds.objExists(dag):
            root = getHierarchyRoot(dag, cmds.nodeType(dag), traverse=False)
            # print('{0} root: {1}'.format(dag, root))
            branches.setdefault(root, []).append(dag)

    for root in branches:
        branches[root] = sortByHierarchyDepth(branches[root], cmds.nodeType(dag), traverse=False)

    return branches


def getFirstParentOfTypeLoop(dagNode, nodeType, traverse, noTest):
    '''
    Main loop recurcive function of getFirstParentOfType
    '''
    result = []

    parents = cmds.listRelatives(dagNode, p=True, pa=True) or []

    for i in xrange(len(parents)):
        father = parents[i]
        if noTest or cmds.objectType(father, isType=nodeType):
            result.append(father)
        elif traverse:
            result.append(getFirstParentOfTypeLoop(father, nodeType, traverse, noTest))

    if len(result):
        return result[0]
    else:
        return ''


def getFirstParentOfType(dagNode, typ='', traverse=True):
    '''
    Get the first parent of the supplied type, the search can traverse dag of different type if traverse is True
    '''
    if cmds.objExists(dagNode):
        default = cmds.nodeType(dagNode)
        nodeType = typ
        if typ == '':
            nodeType = default
        elif typ == 'all':
            nodeType = 'dagNode'
        noTest = (nodeType == 'dagNode')
        result = getFirstParentOfTypeLoop(dagNode, nodeType, traverse, noTest)
    else:
        raise RuntimeError('[getFirstParentOfType] {0} does not exist or is not a dag node'.format(dagNode))

    return result


def getFirstChildrenOfTypeLoop(dagNode, nodeType, traverse, noTest):
    '''
    '''
    result = list()

    children = cmds.listRelatives(dagNode, c=True, pa=True)
    if children:
        for child in children:
            if noTest or cmds.objectType(child, isAType=nodeType):
                result.append(child)
            elif traverse:
                nextIt = getFirstChildrenOfTypeLoop(child, nodeType, traverse, noTest)
                for n in nextIt:
                    result.append(n)

    return result


def getFirstChildrenOfType(dagNode, typ, traverse=True):
    '''
    '''
    result = list()
    if cmds.objExists(dagNode):
        default = cmds.nodeType(dagNode)
        nodeType = typ
        if typ == '':
            nodeType = default
        elif typ == 'all':
            nodeType = 'dagNode'

        noTest = nodeType == 'dagNode'
        result = getFirstChildrenOfTypeLoop(dagNode, nodeType, traverse, noTest)
    else:
        raise RuntimeError('[getFirstChildrenOfType] %s does not exist or is not a dag node' % dagNode)
    return result


def getFirstTransform(node):
    '''
    '''
    transform = ''
    if not cmds.objExists(node):
        raise ValueError('[getFirstTransform] Supplied node {0} does not exist'.format(node))

    shape = getFirstShape(node)
    if cmds.objExists(shape):
        parents = cmds.listRelatives(shape, p=True, pa=True) or []
        if len(parents):
            transform = parents[0]

    return transform


def getFirstShape(node):
    '''
    '''
    shape = ''

    if not cmds.objExists(node):
        raise ValueError('[getFirstShape] Supplied node {0} does not exist'.format(node))

    shapes = cmds.listRelatives(node, ni=True, s=True, pa=True)
    if shapes:
        shape = shapes[0]
    else:
        shape = node

    return shape


def isAParentOf(dagNode, otherDagNode):
    '''
    Check if a node is the hierachy of a dagNode
    '''
    isAParentOf = False
    if cmds.objExists(dagNode) and isDagNode(dagNode) and cmds.objExists(otherDagNode) and isDagNode(otherDagNode):
        allParents = cmds.listRelatives(otherDagNode, ap=True, f=True) or []
        if allParents:
            for parent in allParents:
                if dagNode in parent:
                    isAParentOf = True

    return isAParentOf


def isParentOf(dagNode, otherDagNode):
    '''
    Check if a node is the parent of a dagNode
    '''
    isParentOf = False
    if cmds.objExists(dagNode) and isDagNode(dagNode) and cmds.objExists(otherDagNode) and isDagNode(otherDagNode):
        parents = cmds.listRelatives(otherDagNode, p=True, pa=True) or []
        if parents:
            for parent in parents:
                if dagNode in parent:
                    isParentOf = True

    return isParentOf


def isDagNode(node):
    '''
    '''
    isDagNode = False
    if not cmds.objExists(node):
        return isDagNode

    isDagNode = cmds.objectType(node, isAType='dagNode')
    return isDagNode


def isAShape(dagNode):
    '''
    Test if the supplied dagNode is a shape
    '''
    if cmds.objExists(dagNode) and cmds.objectType(dagNode, isAType='shape'):
        return True
    else:
        return False


def isIntermediate(dagNode):
    '''
    Test if a dagNode is an intermediate objetc
    '''
    isIntermediate = False
    if isDagNode(dagNode):
        isIntermediate = cmds.getAttr('{0}.intermediateObject'.format(dagNode))

    return isIntermediate


def setIntermediate(dagNode, state):
    '''
    Set the object intermediate state
    '''
    success = True
    if isDagNode(dagNode):
        try:
            cmds.setAttr('{0}.intermediateObject'.format(dagNode), state)
        except:
            success = False
    else:
        success = False

    return success


def isALocator(dagNode):
    '''
    Test if the supplied dagNode is a locator
    '''
    if isAShape(dagNode) and cmds.objectType(dagNode, isAType='locator'):
        return True
    else:
        return False


def isDeformable(nodeOrType):
    '''
    '''
    node = ''
    typ = ''
    if cmds.objExists(nodeOrType):
        node = nodeOrType
        typ = cmds.nodeType(node)
    else:
        typ = nodeOrType

    result = ((typ == "mesh") or (typ == "lattice") or (typ == "subdiv") or (typ == "nurbsCurve") or (typ == "nurbsSurface") or (typ == "particle") or (typ == 'bezierCurve'))
    return result


def isATransform(node):
    '''
    Test if a node is a transform or a derivated type
    '''
    isATransform = False
    if cmds.objExists(node) and cmds.objectType(node, isAType='transform'):
        isATransform = True

    return isATransform


def isAMesh(nodeOrType):
    '''
    '''
    node = ''
    typ = ''
    if cmds.objExists(nodeOrType):
        node = nodeOrType
        typ = cmds.nodeType(node)
    else:
        typ = nodeOrType

    result = (typ == "mesh")
    return result


def isANurbsSurface(nodeOrType):
    '''
    '''
    node = ''
    typ = ''
    if cmds.objExists(nodeOrType):
        node = nodeOrType
        typ = cmds.nodeType(node)
    else:
        typ = nodeOrType

    result = (typ == "nurbsSurface")
    return result


def isANurbsCurve(nodeOrType):
    '''
    '''
    node = ''
    typ = ''
    if cmds.objExists(nodeOrType):
        node = nodeOrType
        typ = cmds.nodeType(node)
    else:
        typ = nodeOrType

    result = (typ == "nurbsCurve")
    return result


def isABezierCurve(nodeOrType):
    '''
    '''
    node = ''
    typ = ''
    if cmds.objExists(nodeOrType):
        node = nodeOrType
        typ = cmds.nodeType(node)
    else:
        typ = nodeOrType

    result = (typ == "bezierCurve")
    return result


def isALattice(nodeOrType):
    '''
    '''
    node = ''
    typ = ''
    if cmds.objExists(nodeOrType):
        node = nodeOrType
        typ = cmds.nodeType(node)
    else:
        typ = nodeOrType

    result = (typ == "lattice")
    return result


def sortObjectSetByHierarchy(objectSet, reverse=False):
    '''
    Sort a set based on the hierarchy depth of its elements
    '''
    if cmds.objExists(objectSet) and cmds.objectType(objectSet, isAType='objectSet'):
        members = cmds.sets(objectSet, query=True)
        membersSorted = sortByHierarchyDepth(members, typ='', traverse=True)
        cmds.sets(clear=objectSet)
        for member in membersSorted:
            cmds.sets(member, addElement=objectSet)


def compareBoundingBox(boundingBoxSize, otherBoundingBoxSize, tolerance=0.001):
    '''
    Conpare the size of two boundingBox
    return True if the two boundingBox are equal in the tolerance supplied
    '''
    equal = False

    if (otherBoundingBoxSize[0] <= (boundingBoxSize[0] + tolerance)) and (otherBoundingBoxSize[0] >= (boundingBoxSize[0] - tolerance)):
        if (otherBoundingBoxSize[1] <= (boundingBoxSize[1] + tolerance)) and (otherBoundingBoxSize[1] >= (boundingBoxSize[1] - tolerance)):
            if (otherBoundingBoxSize[2] <= (boundingBoxSize[2] + tolerance)) and (otherBoundingBoxSize[2] >= (boundingBoxSize[2] - tolerance)):
                equal = True

    return equal


def getClosestTransformToPoint(point=[.0, .0, .0], otherTransforms=None):
    closestTransform = ()
    if isinstance(otherTransforms, (list, tuple)):
        distance = 0.0
        i = 0
        for otherTransform in otherTransforms:
            if cmds.objExists(otherTransform):
                currentPos = cmds.xform(otherTransform, q=True, ws=True, rp=True)
                squaredDistance = (math.pow((currentPos[0] - point[0]), 2) + math.pow((currentPos[1] - point[1]), 2) + math.pow((currentPos[2] - point[2]), 2))
                if i == 0:
                    closestTransform = otherTransform
                    distance = squaredDistance
                else:
                    if squaredDistance < distance:
                        closestTransform = otherTransform
                        distance = squaredDistance

                i += 1

    return (closestTransform, math.sqrt(distance))


def getTransformations(transform, space='local', verbose=False):
    """Retreive the transformations from transform to otherTransform
    :param Maya transform: source transform
    :param str space: space to compute the transformation, can be local, object
    :return: xform matrix
    """
    translate = []
    rotate = []
    scale = []
    shear = []
    validSpaces = ['local', 'world']
    if space not in validSpaces:
        raise ValueError('[getTransformations] Invalid space "{0}" supplied'.format(space))
    selection = cmds.ls(sl=True) or []
    if cmds.objExists(transform) and cmds.objectType(transform, isAType='transform'):
        dummy = cmds.createNode('transform', ss=True)
        rotateOrder = cmds.getAttr('{0}.rotateOrder'.format(transform))
        cmds.setAttr('{0}.rotateOrder'.format(dummy), rotateOrder)
        dummy = cmds.parent(dummy, transform, relative=True)[0]
        if space == 'local':
            parent = getFirstParentOfType(transform, typ='all', traverse=True)
            if cmds.objExists(parent):
                dummy = cmds.parent(dummy, parent, absolute=True)[0]
            else:
                dummy = cmds.parent(world=True, absolute=True)[0]
        elif space == 'world':
            dummy = cmds.parent(world=True, absolute=True)[0]
        else:
            cmds.delete(dummy)
            raise ValueError('[getTransformations] Invalid space supplied {0}'.format(space))

        translate = cmds.getAttr('{0}.translate'.format(dummy))[0]
        rotate = cmds.getAttr('{0}.rotate'.format(dummy))[0]
        scale = cmds.getAttr('{0}.scale'.format(dummy))[0]
        shear = cmds.getAttr('{0}.shear'.format(dummy))[0]
        if verbose:
            print 'node:', transform
            print 'Translate in World space:', translate
            print 'rotate in World space:', rotate
            print 'scale in World space:', scale
            print 'shear in World space:', shear

        if not verbose:
            cmds.delete(dummy)
    else:
        return None

    if selection:
        cmds.select(selection)
    return (translate, rotate, scale, shear)


def setTransformations(transform, transformations, space='local', verbose=False):
    """
    Set the transformations to the transform
    :param transform: the Maya transform
    :param transformations: a list of tuple (translate, rotate, scale, shear)
    :rtyp: boolean
    """
    MTransformationRotateOrders = {0: om.MTransformationMatrix.kXYZ, 1: om.MTransformationMatrix.kXZY, 2: om.MTransformationMatrix.kYXZ, 3: om.MTransformationMatrix.kYZX, 4: om.MTransformationMatrix.kZXY, 5: om.MTransformationMatrix.kZYX}
    success = True
    if cmds.objExists(transform) and cmds.objectType(transform, isAType='transform'):
        if len(transformations):
            rotateOrder = cmds.getAttr('{0}.rotateOrder'.format(transform))
            try:
                if space == 'local':
                    cmds.setAttr('{0}.translate'.format(transform), transformations[0][0], transformations[0][1], transformations[0][2], type='double3')
                    cmds.setAttr('{0}.rotate'.format(transform), transformations[1][0], transformations[1][1], transformations[1][2], type='double3')
                    cmds.setAttr('{0}.scale'.format(transform), transformations[2][0], transformations[2][1], transformations[2][2], type='double3')
                    cmds.setAttr('{0}.shear'.format(transform), transformations[3][0], transformations[3][1], transformations[3][2], type='double3')
                elif space == 'world':
                    parentInverseMatrix = om.MMatrix(cmds.getAttr('{0}.parentInverseMatrix'.format(transform)))

                    transformationMatrix = om.MTransformationMatrix()
                    transformationMatrix.setTranslation(om.MVector(transformations[0][0], transformations[0][1], transformations[0][2]), om.MSpace.kTransform)
                    rotation = om.MEulerRotation(math.radians(transformations[1][0]), math.radians(transformations[1][1]), math.radians(transformations[1][2]), rotateOrder)
                    transformationMatrix.setRotation(rotation)
                    transformationMatrix.setScale([transformations[2][0], transformations[2][1], transformations[2][2]], om.MSpace.kTransform)
                    transformationMatrix.setShear([transformations[3][0], transformations[3][1], transformations[3][2]], om.MSpace.kTransform)
                    matrix = transformationMatrix.asMatrix()

                    worldMatrix = matrix * parentInverseMatrix
                    transformationMatrix = om.MTransformationMatrix(worldMatrix)

                    translate = [transformationMatrix.translation(om.MSpace.kTransform).x, transformationMatrix.translation(om.MSpace.kTransform).y, transformationMatrix.translation(om.MSpace.kTransform).z]
                    transformationMatrix.reorderRotation(MTransformationRotateOrders[cmds.getAttr('{0}.rotateOrder'.format(transform))])
                    eulerRotate = transformationMatrix.rotation()
                    eulerRotate.reorderIt(rotateOrder)
                    rotate = [math.degrees(eulerRotate.x), math.degrees(eulerRotate.y), math.degrees(eulerRotate.z)]
                    scale = transformationMatrix.scale(om.MSpace.kTransform)
                    shear = transformationMatrix.shear(om.MSpace.kTransform)

                    if verbose:
                        print 'node:', transform
                        print 'Translate in World space:', translate
                        print 'rotate in World space:', rotate
                        print 'scale in World space:', scale
                        print 'shear in World space:', shear

                    if cmds.getAttr('{0}.translate'.format(transform), se=True):
                        cmds.setAttr('{0}.translate'.format(transform), translate[0], translate[1], translate[2], type='double3')
                    else:
                        success *= False
                    if cmds.getAttr('{0}.rotate'.format(transform), se=True):
                        cmds.setAttr('{0}.rotate'.format(transform), rotate[0], rotate[1], rotate[2], type='double3')
                    else:
                        success *= False
                    if cmds.getAttr('{0}.scale'.format(transform), se=True):
                        cmds.setAttr('{0}.scale'.format(transform), scale[0], scale[1], scale[2], type='double3')
                    else:
                        success *= False
                    if cmds.getAttr('{0}.shear'.format(transform), se=True):
                        cmds.setAttr('{0}.shear'.format(transform), shear[0], shear[1], shear[2], type='double3')
                    else:
                        success *= False

            except:
                raise
                success = False

    return success


def getTransformationsInSpace(transform, otherTransform, space='local'):
    """Retreive the transformations from transform to otherTransform
    :param Maya transform transform: source transform
    :param Maya transform otherTransform: destination transform
    :return: xform matrix
    """
    position = []
    rotation = []
    scale = []
    shear = []
    validSpaces = ['local', 'object', 'world']
    if space not in validSpaces:
        raise ValueError('[getTransformationsInSpace] Invalid space "{0}" supplied'.format(space))

    selection = cmds.ls(sl=True) or []
    if cmds.objExists(transform) and cmds.objectType(transform, isAType='transform'):
        dummy = cmds.createNode('transform', ss=True)
        rotateOrder = cmds.getAttr('{0}.rotateOrder'.format(transform))  # modification 18/09/2015, dummy must have the same rotateOrder as the source transform
        cmds.setAttr('{0}.rotateOrder'.format(dummy), rotateOrder)
        dummy = cmds.parent(dummy, transform, relative=True)[0]

        if space == 'local':
            parent = getFirstParentOfType(otherTransform, typ='all', traverse=True)
            if cmds.objExists(parent):
                dummy = cmds.parent(dummy, parent, absolute=True)[0]
            else:
                dummy = cmds.parent(world=True, absolute=True)[0]
        elif space == 'object':
            dummy = cmds.parent(dummy, otherTransform, absolute=True)[0]
        elif space == 'world':
            dummy = cmds.parent(world=True, absolute=True)[0]

        position = cmds.getAttr('{0}.translate'.format(dummy))[0]
        rotation = cmds.getAttr('{0}.rotate'.format(dummy))[0]
        scale = cmds.getAttr('{0}.scale'.format(dummy))[0]
        shear = cmds.getAttr('{0}.shear'.format(dummy))[0]

        cmds.delete(dummy)
    else:
        return None

    if selection:
        cmds.select(selection)
    return (position, rotation, scale, shear)


def childrenBarycenter(joint, mixed, space=0):
    """Get the barycenter of the chilren of joint
    :param joint unicode: the joint
    :param mixed boolean: if mixed joints/transforms hierarchy are traversed
    :param space int: the space in which the result is returned, o world, 1 joint space
    :rtyp float list: the barycenter
    """
    baryCenter = [.0, .0, .0]
    axisTolerance = cmds.tolerance(q=True, linear=True)

    if cmds.objExists(joint) and (cmds.objectType(joint, isAType='joint') or mixed):
        if mixed:
            jointChildren = cmds.listRelatives(joint, c=True, pa=True, typ=('joint', 'transform')) or []
        else:
            jointChildren = cmds.listRelatives(joint, c=True, pa=True, typ='joint') or []

        jointPos = cmds.xform(joint, q=True, ws=True, t=True)
        if len(jointChildren):
            direction = [.0, .0, .0]
            count = 0
            for child in jointChildren:
                if cmds.objectType(child, isAType='joint') or mixed:
                    childPos = cmds.xform(child, q=True, ws=True, t=True)

                    direction[0] = childPos[0] - jointPos[0]
                    direction[1] = childPos[1] - jointPos[1]
                    direction[2] = childPos[2] - jointPos[2]

                    direction = om.MVector(direction[0], direction[1], direction[2])
                    if mathLib.equivalentTol(direction.length(), 0.0, axisTolerance):
                        childPos = childrenBarycenter(child, mixed, 0)

                        direction[0] = childPos[0] - jointPos[0]
                        direction[1] = childPos[1] - jointPos[1]
                        direction[2] = childPos[2] - jointPos[2]
                        if not mathLib.equivalentTol(direction.length(), 0.0, axisTolerance):
                            count += 1
                            baryCenter[0] += childPos[0]
                            baryCenter[1] += childPos[1]
                            baryCenter[2] += childPos[2]
                    else:
                        count += 1
                        baryCenter[0] += childPos[0]
                        baryCenter[1] += childPos[1]
                        baryCenter[2] += childPos[2]

            if count:
                baryCenter[0] /= count
                baryCenter[1] /= count
                baryCenter[2] /= count

        else:
            baryCenter = jointPos

    if space == 0:
        pass
    elif space == 1:
        jointWorldInverseMatrix = om.MMatrix(cmds.getAttr(joint + '.worldInverseMatrix'))
        point = om.MPoint(baryCenter[0], baryCenter[1], baryCenter[2]) * jointWorldInverseMatrix
        return [point.x, point.y, point.z]

    return baryCenter


def determineNodeAxis(node, axisType='up', verbose=False):
    """Determine which axis of a joint is the most aligned with the sceneUp axis
    :param node: the node
    :param axisType: the type of axis to determine up, front or right
    :param verbose: debug infos
    """
    alignedAxis = None
    validAxis = ['up', 'front', 'right']
    if axisType not in validAxis:
        raise ValueError('[determineNodeAxis] Invalid axis type {0} supplied'.format(axisType))

    if cmds.objExists(node):
        if axisType == 'front':
            rightAxis = determineNodeAxis(node, axisType='right', verbose=False)
            upAxis = determineNodeAxis(node, axisType='up', verbose=False)
            frontAxis = smks_core.src.python.maths.scalars.utils.normalize()
            return frontAxis

        sceneUp = cmds.upAxis(query=True, ax=True)
        up = om.MVector.kZeroVector
        front = om.MVector.kZeroVector
        right = om.MVector.kZeroVector
        if sceneUp == 'y':
            up = om.MVector.kYaxisVector
            front = om.MVector.kZaxisVector
            right = om.MVector.kXaxisVector
        elif sceneUp == 'z':
            up = om.MVector.kZaxisVector
            front = om.MVector.kYnegAxisVector
            right = om.MVector.kXaxisVector
        else:
            raise RuntimeError('[determineNodeUpAxis] Unexpected upAxis value: {0}'.format(sceneUp))

        axisToCheck = om.MVector.kZeroVector
        if axisType == 'up':
            axisToCheck = up
        elif axisType == 'front':
            axisToCheck = front
        elif axisType == 'right':
            axisToCheck = right
        else:
            raise ValueError('[determineNodeAxis] Invalid axis type {0} supplied'.format(axisType))

        jointWorldMatrix = om.MMatrix(cmds.getAttr(node + '.worldMatrix'))
        jointRotateMatrix = om.MTransformationMatrix(jointWorldMatrix).asRotateMatrix()

        xAxis = om.MVector.kXaxisVector
        yAxis = om.MVector.kYaxisVector
        zAxis = om.MVector.kZaxisVector

        xAxis = smks_core.src.python.maths.scalars.utils.normalize()
        yAxis = smks_core.src.python.maths.scalars.utils.normalize()
        zAxis = smks_core.src.python.maths.scalars.utils.normalize()

        allAxis = [om.MVector.kXaxisVector, om.MVector.kYaxisVector, om.MVector.kZaxisVector]
        allNegAxis = [om.MVector.kXnegAxisVector, om.MVector.kYnegAxisVector, om.MVector.kZnegAxisVector]
        allTransformedAxis = [xAxis, yAxis, zAxis]
        transformAxis = None
        dot = .0
        for axis in allTransformedAxis:
            curDot = round(axis * axisToCheck, 6)
            if math.fabs(curDot) > dot:
                alignedAxis = allAxis[allTransformedAxis.index(axis)]
                transformAxis = axis
                dot = math.fabs(curDot)

        if (transformAxis * axisToCheck) < .0:
            alignedAxis = allNegAxis[allAxis.index(alignedAxis)]

    return alignedAxis


def writeNodeAxis(node, verbose=False):
    """
    :param node: the to write the axis on
    :param verbose: debug info
    """
    axis = []
    if cmds.objExists(node) and cmds.objectType(node, isAType='transform'):

        rightAxis = determineNodeAxis(node, axisType='right', verbose=verbose)
        upAxis = determineNodeAxis(node, axisType='up', verbose=verbose)
        frontAxis = smks_core.src.python.maths.scalars.utils.normalize()

        try:
            if not cmds.attributeQuery('upAxis', node=node, exists=True):
                cmds.addAttr(node, ln='upAxis', at='double3')
                cmds.addAttr(node, ln='upAxisX', at='double', p='upAxis')
                cmds.addAttr(node, ln='upAxisY', at='double', p='upAxis')
                cmds.addAttr(node, ln='upAxisZ', at='double', p='upAxis')
            cmds.setAttr(('%s.upAxis' % node), upAxis.x, upAxis.y, upAxis.z, type='double3')
        except:
            return None
        else:
            axis.append(upAxis)

        try:
            if not cmds.attributeQuery('frontAxis', node=node, exists=True):
                cmds.addAttr(node, ln='frontAxis', at='double3')
                cmds.addAttr(node, ln='frontAxisX', at='double', p='frontAxis')
                cmds.addAttr(node, ln='frontAxisY', at='double', p='frontAxis')
                cmds.addAttr(node, ln='frontAxisZ', at='double', p='frontAxis')
            cmds.setAttr(('%s.frontAxis' % node), frontAxis.x, frontAxis.y, frontAxis.z, type='double3')
        except:
            return None
        else:
            axis.append(frontAxis)

        try:
            if not cmds.attributeQuery('rightAxis', node=node, exists=True):
                cmds.addAttr(node, ln='rightAxis', at='double3')
                cmds.addAttr(node, ln='rightAxisX', at='double', p='rightAxis')
                cmds.addAttr(node, ln='rightAxisY', at='double', p='rightAxis')
                cmds.addAttr(node, ln='rightAxisZ', at='double', p='rightAxis')
            cmds.setAttr(('%s.rightAxis' % node), rightAxis.x, rightAxis.y, rightAxis.z, type='double3')
        except:
            return None
        else:
            axis.append(rightAxis)

    return axis


def readNodeAxis(node):
    """Cette procédure lit et retourne les vecteurs upAxis et frontAxis et rightAxis d'un node
    :param node unicode: le node à interroger
    :rtyp MVector: the axis
    """
    axis = []

    if not cmds.objExists(node):
        return None

    upAxis = om.MVector.kZeroVector
    frontAxis = om.MVector.kZeroVector
    rightAxis = om.MVector.kZeroVector

    if cmds.attributeQuery('upAxis', n=node, exists=True):
        upAxis = om.MVector(cmds.getAttr(node + '.upAxis')[0])
    else:
        writeNodeAxis(node, verbose=False)
        upAxis = om.MVector(cmds.getAttr(node + '.upAxis')[0])

    if cmds.attributeQuery('frontAxis', n=node, exists=True):
        frontAxis = om.MVector(cmds.getAttr(node + '.frontAxis')[0])
    else:
        writeNodeAxis(node, verbose=False)
        frontAxis = om.MVector(cmds.getAttr(node + '.frontAxis')[0])

    if cmds.attributeQuery('rightAxis', n=node, exists=True):
        rightAxis = om.MVector(cmds.getAttr(node + '.rightAxis')[0])
    else:
        writeNodeAxis(node, verbose=False)
        rightAxis = om.MVector(cmds.getAttr(node + '.rightAxis')[0])

    axis.extend([upAxis, frontAxis, rightAxis])

    return axis


def copyNodeAxis(source, dest):
    """
    Copy the up, right and front axis vectors from source toward destination
    :param source: The source node
    :param dest: the destination node
    """
    if cmds.objExists(dest):
        destAxis = writeNodeAxis(dest, verbose=False)
        sourceAxis = None
        if cmds.attributeQuery('upAxis', n=source, exists=True) and cmds.attributeQuery('frontAxis', n=source, exists=True) and cmds.attributeQuery('rightAxis', n=source, exists=True):
            upAxis = om.MVector(cmds.getAttr(source + '.upAxis')[0])
            frontAxis = om.MVector(cmds.getAttr(source + '.frontAxis')[0])
            rightAxis = om.MVector(cmds.getAttr(source + '.rightAxis')[0])
            sourceAxis = [upAxis, frontAxis, rightAxis]

        if sourceAxis:
            cmds.setAttr(dest + '.upAxis', sourceAxis[0].x, sourceAxis[0].y, sourceAxis[0].z, type='double3')
            cmds.setAttr(dest + '.frontAxis', sourceAxis[1].x, sourceAxis[1].y, sourceAxis[1].z, type='double3')
            cmds.setAttr(dest + '.rightAxis', sourceAxis[2].x, sourceAxis[2].y, sourceAxis[2].z, type='double3')
            return sourceAxis

        return destAxis

    return None


def rotateMatrixFromNodeAxis(node, symetryAxis=None, verbose=False):
    """Create a rotation Matrix from the node's axis
    :param node: The maya dagNode node
    :param symetryAxis: the MVector symetry axis
    :param verbose: boolean debug infos
    """
    currentSel = cmds.ls(sl=True) or []
    validAxis = ['x', 'y', 'z']
    scale = [(-1, 1, 1), (1, -1, 1), (1, 1, -1)]
    upInverse = [1, -1, 1]
    frontInverse = [1, 1, -1]
    rotateMatrix = om.MMatrix.kIdentity
    if cmds.objExists(node) and cmds.objectType(node, isAType='transform'):
        dummy = cmds.createNode('transform', name='dummy', parent=node)
        # cancel the scale and shear
        #
        cmds.setAttr(dummy + '.translate', 0, 0, 0, type='double3')
        cmds.setAttr(dummy + '.rotate', 0, 0, 0, type='double3')
        cmds.setAttr(dummy + '.scale', 1, 1, 1, type='double3')
        cmds.setAttr(dummy + '.shear', 0, 0, 0, type='double3')
        dummy = cmds.parent(dummy, world=True)[0]
        cmds.setAttr(dummy + '.scale', 1, 1, 1, type='double3')
        cmds.setAttr(dummy + '.shear', 0, 0, 0, type='double3')

        axis = readNodeAxis(node)
        aimVector = axis[1]
        upVector = axis[0]
        if verbose:
            print 'aim vector:', aimVector
            print 'up vector:', upVector

        upGroup = cmds.createNode('transform', name='upGroup', parent=dummy)
        cmds.setAttr(upGroup + '.translate', upVector.x, upVector.y, upVector.z, type='double3')
        upGroup = cmds.parent(upGroup, world=True)[0]
        frontGroup = cmds.createNode('transform', name='frontGroup', parent=dummy)
        cmds.setAttr(frontGroup + '.translate', aimVector.x, aimVector.y, aimVector.z, type='double3')
        frontGroup = cmds.parent(frontGroup, world=True)[0]
        rotateGroup = cmds.createNode('transform', name='rotateGroup')
        cmds.setAttr(rotateGroup + '.rotateOrder', cmds.getAttr(node + '.rotateOrder'))
        pntCnst = cmds.pointConstraint(dummy, rotateGroup)[0]
        cmds.delete(pntCnst)
        cmds.delete(dummy)

        if isinstance(symetryAxis, basestring) and (symetryAxis in validAxis):

            ###################################################################
            # if abs(om.MVector.kYaxisVector * upVector) == 1:  # Up is Y
            #     aimVector *= frontInverse[validAxis.index(symetryAxis)] * 1
            # if abs(om.MVector.kZaxisVector * upVector) == 1:  # Up is Z
            #     aimVector *= frontInverse[validAxis.index(symetryAxis)] * -1
            ###################################################################

            aimVector *= frontInverse[validAxis.index(symetryAxis)]
            upVector *= upInverse[validAxis.index(symetryAxis)]
            if verbose:
                print 'aim vector (transformed):', aimVector
                print 'up vector (transformed):', upVector

            mainGroup = cmds.createNode('transform', name='mainGroup')
            cmds.parent([upGroup, frontGroup, rotateGroup], mainGroup)
            cmds.setAttr(mainGroup + '.scale', scale[validAxis.index(symetryAxis)][0], scale[validAxis.index(symetryAxis)][1], scale[validAxis.index(symetryAxis)][2])
            cmds.parent([upGroup, frontGroup, rotateGroup], world=True)
            cmds.setAttr(upGroup + '.scale', 1, 1, 1, type='double3')
            cmds.setAttr(frontGroup + '.scale', 1, 1, 1, type='double3')
            cmds.setAttr(rotateGroup + '.scale', 1, 1, 1, type='double3')
            cmds.delete(mainGroup)

        aimCnst = cmds.aimConstraint(frontGroup, rotateGroup, aimVector=(aimVector.x, aimVector.y, aimVector.z), upVector=(upVector.x, upVector.y, upVector.z), worldUpType='object', worldUpObject=upGroup)[0]

        rotateMatrix = om.MTransformationMatrix(om.MMatrix(cmds.getAttr(rotateGroup + '.worldMatrix'))).asRotateMatrix()
        if not verbose:
            cmds.delete(aimCnst)
            cmds.delete(upGroup, frontGroup, rotateGroup)

    if len(currentSel):
        cmds.select(currentSel)

    return rotateMatrix


def shearMatrixFromNodeAxis(node, symetryAxis=None, verbose=False):
    """Mirror the shearing along axis
    :param node:
    :param symetryAxis:
    :param verbose:
    """
    validAxis = ['x', 'y', 'z']
    axisTolerance = cmds.tolerance(q=True, linear=True)
    shearMatrix = om.MMatrix.kIdentity
    if cmds.objExists(node) and cmds.objectType(node, isAType='transform'):
        shear = list(cmds.getAttr(node + '.shear')[0])
        if isinstance(symetryAxis, basestring) and (symetryAxis in validAxis):
            axis = readNodeAxis(node)
            upAxis = om.MVector(axis[0])
            frontAxis = om.MVector(axis[1])
            rightAxis = om.MVector(axis[2])
            if symetryAxis == 'x':
                if rightAxis.isEquivalent(om.MVector.kXaxisVector, axisTolerance) or rightAxis.isEquivalent(om.MVector.kXnegAxisVector, axisTolerance):
                    shear[0] *= -1.0
                    shear[1] *= -1.0
                elif rightAxis.isEquivalent(om.MVector.kYaxisVector, axisTolerance) or rightAxis.isEquivalent(om.MVector.kYnegAxisVector, axisTolerance):
                    shear[0] *= -1.0
                    shear[2] *= -1.0
                elif rightAxis.isEquivalent(om.MVector.kZaxisVector, axisTolerance) or rightAxis.isEquivalent(om.MVector.kZnegAxisVector, axisTolerance):
                    shear[1] *= -1.0
                    shear[2] *= -1.0
            elif symetryAxis == 'y':
                if upAxis.isEquivalent(om.MVector.kXaxisVector, axisTolerance) or upAxis.isEquivalent(om.MVector.kXnegAxisVector, axisTolerance):
                    shear[0] *= -1.0
                    shear[1] *= -1.0
                elif upAxis.isEquivalent(om.MVector.kYaxisVector, axisTolerance) or upAxis.isEquivalent(om.MVector.kYnegAxisVector, axisTolerance):
                    shear[0] *= -1.0
                    shear[2] *= -1.0
                elif upAxis.isEquivalent(om.MVector.kZaxisVector, axisTolerance) or upAxis.isEquivalent(om.MVector.kZnegAxisVector, axisTolerance):
                    shear[1] *= -1.0
                    shear[2] *= -1.0
            elif symetryAxis == 'z':
                if frontAxis.isEquivalent(om.MVector.kXaxisVector, axisTolerance) or frontAxis.isEquivalent(om.MVector.kXnegAxisVector, axisTolerance):
                    shear[0] *= -1.0
                    shear[1] *= -1.0
                elif frontAxis.isEquivalent(om.MVector.kYaxisVector, axisTolerance) or frontAxis.isEquivalent(om.MVector.kYnegAxisVector, axisTolerance):
                    shear[0] *= -1.0
                    shear[2] *= -1.0
                elif frontAxis.isEquivalent(om.MVector.kZaxisVector, axisTolerance) or frontAxis.isEquivalent(om.MVector.kZnegAxisVector, axisTolerance):
                    shear[1] *= -1.0
                    shear[2] *= -1.0

        shearMatrix = om.MTransformationMatrix().setShear(shear, om.MSpace.kTransform).asMatrix()

    return shearMatrix


def deformableToParticleShape(deformableDag, space='world'):
    """
    Create a particle shape based on the controlPoints from deformableDag
    :param deformableDag: The deformable object
    :param space: world or object
    """
    shape = getFirstShape(deformableDag)
    if not isDeformable(shape):
        raise RuntimeError('[deformableToParticleShape] The supplied object {0} is not a deformable dag'.format(deformableDag))

    if space == 'world':
        points = cmds.xform('{0}.controlPoints[*]'.format(shape), query=True, ws=True, t=True) or []
    elif space == 'object':
        points = cmds.xform('{0}.controlPoints[*]'.format(shape), query=True, os=True, t=True) or []

    return cmds.particle(position=zip(points[::3], points[1::3], points[2::3]), cache=False)


def cvToCpIndex(cv=None):
    """
    Convert a nurbsSurface cv to a 1-D index array
    :param cv: nurbsSurface cv
    :return int index or -1
    """
    index = -1
    if not cv:
        cvs = cmds.filterExpand(ex=True, sm=28) or []  # Control Vertices (CVs)
    else:
        cvs = cmds.filterExpand(cv, ex=True, sm=28) or []  # Control Vertices (CVs)

    if cvs:
        cv = cvs[-1]

        node = attributeLib.nodeFromPlug(cv)
        cp = attributeLib.attributeFromPlug(cv)
        shape = getFirstShape(node)

        cv = '{0}.{1}'.format(shape, cp)

        numSpansU = cmds.getAttr(shape + '.spansU')
        degreeU = cmds.getAttr(shape + '.degreeU')
        numCVsU = numSpansU + degreeU

        numSpansV = cmds.getAttr(shape + '.spansV')
        degreeV = cmds.getAttr(shape + '.degreeV')
        numCVsV = numSpansV + degreeV

        # The array must be built in place of the ls command in order to retreive the hidden cv in the case of a periodic curve
        # and to test on the shape name too
        controlPoints = []
        for i in xrange(numCVsU):
            for j in xrange(numCVsV):
                controlPoints.append('{0}.cv[{1}][{2}]'.format(shape, i, j))

        if cv in controlPoints:
            index = controlPoints.index(cv)

    return index


def ptToIndex(pt=None):
    """
    Convert a lattice point to a 1-D index array
    :param pt: lattice point
    :return int index or -1
    """
    index = -1
    if not pt:
        pts = cmds.filterExpand(ex=True, sm=46) or []  # Control Vertices (CVs)
    else:
        pts = cmds.filterExpand(pt, ex=True, sm=46) or []  # Control Vertices (CVs)

    if pts:
        pt = pts[-1]

        node = attributeLib.nodeFromPlug(pt)
        component = attributeLib.attributeFromPlug(pt)
        shape = getFirstShape(node)
        indexS = int(re.findall('[0-9]+', component, flags=0)[0])
        indexT = int(re.findall('[0-9]+', component, flags=0)[1])
        indexU = int(re.findall('[0-9]+', component, flags=0)[2])

        sDivisions = cmds.getAttr('{0}.sDivisions'.format(shape))
        tDivisions = cmds.getAttr('{0}.tDivisions'.format(shape))

        # index = indexS + sDivisions * (indexT + tDivisions * indexU)
        #
        index = indexS + sDivisions * (indexT + tDivisions * indexU)

    return index


def getConnectedControlPoints(deformableDag, index, verbose=False):
    """
    Get the control points connected to point index
    :param deformableDag: The deformable object
    :param index: the index of the controlPoint
    :param verbose: debug infos
    """
    shape = getFirstShape(deformableDag)
    if not isDeformable(shape):
        raise RuntimeError('[getConnectedControlPoints] The supplied object {0} is not a deformable dag'.format(deformableDag))

    controlPoints = cmds.ls((shape + '.cp[*]'), fl=True) or []
    cpCount = len(controlPoints)
    if index < 0 or index >= cpCount:
        raise RuntimeError('[getConnectedControlPoints] The index {0} is invalid'.format(index))

    if cmds.objectType(shape, isAType='nurbsCurve'):
        if index == 0:
            return [1]
        elif index == cpCount - 1:
            return [cpCount - 2]
        else:
            return [index - 1, index + 1]
    elif cmds.objectType(shape, isAType='nurbsSurface'):
        cv = controlPoints[index]
        component = attributeLib.attributeFromPlug(cv)
        indexU = int(re.findall('[0-9]+', component, flags=0)[0])
        indexV = int(re.findall('[0-9]+', component, flags=0)[1])

        numSpansU = cmds.getAttr(shape + '.spansU')
        degreeU = cmds.getAttr(shape + '.degreeU')

        numSpansV = cmds.getAttr(shape + '.spansV')
        degreeV = cmds.getAttr(shape + '.degreeV')

        formU = cmds.getAttr(shape + '.formU')
        formV = cmds.getAttr(shape + '.formV')

        numCVsU = numSpansU + degreeU
        # Adjust for periodic hull:
        #
        if formU == 2:
            numCVsU -= degreeU

        numCVsV = numSpansV + degreeV
        # Adjust for periodic hull:
        #
        if formV == 2:
            numCVsV -= degreeV

        # Total CVs is U count times V count.
        #
        numCVs = numCVsU * numCVsV
        if verbose:
            print 'num of CVs:', numCVs
        # index = numCVsInV()*indexU + indexV
        #
        indexes = []
        if indexU - 1 >= 0:
            indexes.append(numCVsV * (indexU - 1) + indexV)
        elif formU == 2:
            indexes.append(numCVsV * (numCVsU - 1) + indexV)

        if indexU + 1 < numCVsU:
            indexes.append(numCVsV * (indexU + 1) + indexV)
        elif formU == 2:
            indexes.append(numCVsV * (0 + 1) + indexV)

        if indexV - 1 >= 0:
            indexes.append(numCVsV * indexU + (indexV - 1))
        elif formU == 2:
            indexes.append(numCVsV * indexU + (numCVsU - 1))

        if indexV + 1 < numCVsV:
            indexes.append(numCVsV * indexU + (indexV + 1))
        elif formU == 2:
            indexes.append(numCVsV * indexU + (0 + 1))

        return indexes
    elif cmds.objectType(shape, isAType='lattice'):
        pt = controlPoints[index]
        component = attributeLib.attributeFromPlug(pt)
        indexS = int(re.findall('[0-9]+', component, flags=0)[0])
        indexT = int(re.findall('[0-9]+', component, flags=0)[1])
        indexU = int(re.findall('[0-9]+', component, flags=0)[2])

        sDivisions = cmds.getAttr('{0}.sDivisions'.format(shape))
        tDivisions = cmds.getAttr('{0}.tDivisions'.format(shape))
        uDivisions = cmds.getAttr('{0}.uDivisions'.format(shape))

        # index = indexS + sDivisions * (indexT + tDivisions * indexU)
        #
        indexes = []
        if indexS + 1 < sDivisions:
            index = (indexS + 1) + sDivisions * (indexT + tDivisions * indexU)
            indexes.append(index)
        if indexS - 1 >= 0:
            index = (indexS - 1) + sDivisions * (indexT + tDivisions * indexU)
            indexes.append(index)

        if indexT + 1 < tDivisions:
            index = indexS + sDivisions * ((indexT + 1) + tDivisions * indexU)
            indexes.append(index)
        if indexT - 1 >= 0:
            index = indexS + sDivisions * ((indexT - 1) + tDivisions * indexU)
            indexes.append(index)

        if indexU + 1 < uDivisions:
            index = indexS + sDivisions * (indexT + tDivisions * (indexU + 1))
            indexes.append(index)
        if indexU - 1 >= 0:
            index = indexS + sDivisions * (indexT + tDivisions * (indexU - 1))
            indexes.append(index)

        return indexes

    elif cmds.objectType(shape, isAType='mesh'):
        oShape = openMayaUtils.getMObject(shape)
        vertexIt = api.MItMeshVertex(oShape)
        # Setup int pointer for setIndex()
        #
        indexUtil = api.MScriptUtil()
        indexUtil.createFromInt(0)
        indexUtilPtr = indexUtil.asIntPtr()
        vertexIt.setIndex(index, indexUtilPtr)

        connectedVerticesIndexes = api.MIntArray()
        vertexIt.getConnectedVertices(connectedVerticesIndexes)
        return [connectedVerticesIndexes[i] for i in xrange(connectedVerticesIndexes.length())]

    else:
        raise RuntimeError('[getConnectedControlPoints] Unsupported type')


def getNeighborhoodConnectivity(deformableDag, verbose=False, progressBar=None):
    """
    Create the data structure to store the connectivity of a vertex with its neighbor based on the edges for a mesh, the u and v directions for nurbs, and s t u directions for a lattice
    :param deformableDag: The deformable dag, can be a nurbsCurve/bezierCurve, a nurbsSurface, a lattice, a mesh
    :param verbose: debug infos
    :rtyp: list
    """
    neighborhoodConnectivity = []
    shape = getFirstShape(deformableDag)
    if not isDeformable(shape):
        raise RuntimeError('[getNeighborhoodConnectivity] The supplied object {0} is not a deformable dag'.format(deformableDag))

    controlPoints = cmds.ls((shape + '.cp[*]'), fl=True) or []
    cpCount = len(controlPoints)
    if isinstance(progressBar, QProgressBar):
        progressBar.setMinimum(0)
        progressBar.setMaximum(cpCount)
        progressBar.setVisible(True)
        progressBar.setFormat('Storing component connectivity %p%')
    if cmds.objectType(shape, isAType='nurbsCurve') or cmds.objectType(shape, isAType='nurbsSurface') or cmds.objectType(shape, isAType='lattice'):
        for index, _, in enumerate(controlPoints):
            neighborhoodConnectivity.append(getConnectedControlPoints(deformableDag, index, verbose=False))
            if isinstance(progressBar, QProgressBar):
                progressBar.setValue(index)
    elif cmds.objectType(shape, isAType='mesh'):
        shapeDagPath = openMayaUtils.getMDagPath(shape)
        vertexIt = api.MItMeshVertex(shapeDagPath)
        connectedVerticesIndexes = api.MIntArray()
        count = 0
        while not vertexIt.isDone():
            vertexIt.getConnectedVertices(connectedVerticesIndexes)
            neighborhoodConnectivity.append([connectedVerticesIndexes[i] for i in xrange(connectedVerticesIndexes.length())])
            count += 1
            if isinstance(progressBar, QProgressBar):
                progressBar.setValue(count)
            vertexIt.next()

    if isinstance(progressBar, QProgressBar):
        progressBar.reset()
        progressBar.setVisible(False)

    return neighborhoodConnectivity


def nodeIsVisible(dagNode):
    """
    Determine if a node is visible or not
    :param dagNode: The dagNode
    """
    if not cmds.objExists(dagNode):
        return False
    if not isDagNode(dagNode):
        return False

    visible = cmds.getAttr('{0}.visibility'.format(dagNode))

    visible = visible and not cmds.getAttr('{0}.intermediateObject'.format(dagNode))

    if cmds.getAttr('{0}.overrideEnabled'.format(dagNode)):
        visible = visible and cmds.getAttr('{0}.overrideVisibility'.format(dagNode))

    # Ascend the hierarchy and check all of the parent nodes.
    #
    if visible:
        parents = cmds.listRelatives(dagNode, p=True, pa=True) or []
        if parents:
            visible = visible and nodeIsVisible(parents[0])

    return visible






















