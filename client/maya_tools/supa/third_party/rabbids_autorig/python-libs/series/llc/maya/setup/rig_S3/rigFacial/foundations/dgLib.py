# -*- coding: utf-8 -*-
'''
Created on 8 sept. 2014

@author: ogeorges
'''
import maya.cmds as cmds
import maya.mel as mel
import maya.OpenMaya as openMaya
import dagLib, attributeLib, openMayaUtils, nameLib


__author__ = "Olivier Georges"
__copyright__ = "Copyright (C) 2014 - UBISOFT MOTION PICTURES"
__maintainer__ = "Olivier Georges"
__email__ = "olivier.georges@ubisoft.com"
__status__ = "Alpha 0.1"
__refactor_date__ = 20180616
__refactor_author__ = "Juline"


def isDeformer(node):
    '''
    Test if the supplied node is a deformer
    '''
    isDeformer = False
    if cmds.objExists(node):
        if len(cmds.ls(node, type='geometryFilter')):
            isDeformer = True

    return isDeformer


def isWeightedDeformer(node):
    '''
    Test if the supplied node is a weightable deformer
    '''
    isWeightedDeformer = False
    if cmds.objExists(node):
        if len(cmds.ls(node, type='geometryFilter')):
            isWeightedDeformer = True

    return isWeightedDeformer


def isDeformedBy(shape, deformer):
    '''
    Check if a shape is deformed by a deformer
    '''
    isDeformedBy = False
    if cmds.objExists(shape) and dagLib.isDeformable(shape) and isDeformer(deformer):
        deformedGeometries = cmds.deformer(deformer, query=True, geometry=True) or []
        if shape in deformedGeometries:
            isDeformedBy = True

    return isDeformedBy


def getHistoryDeformers(shape):
    '''
    Retreive all the deformers upstream the shape
    '''
    deformers = []
    if cmds.objExists(shape) and dagLib.isDeformable(shape):
        history = cmds.listHistory(shape)
        allDeformers = filter(isDeformer, history)
        for deformer in allDeformers:
            if isDeformedBy(shape, deformer):
                deformers.append(deformer)

    return deformers


def setDeformersChainEnvelop(shape, envelope, excludeList=None):
    '''
    Mute all the deformers in a deformation chain
    '''
    success = True
    if cmds.objExists(shape) and dagLib.isDeformable(shape):
        deformers = getHistoryDeformers(shape)
        for deformer in deformers:
            try:
                if isinstance(excludeList, (list, tuple)):
                    if deformer in excludeList:
                        continue
                if cmds.getAttr('{0}.envelope'.format(deformer), se=True):
                    cmds.setAttr('{0}.envelope'.format(deformer), envelope)
                else:
                    success *= False
            except:
                success *= False

    return success


def getTypedConnectedLoop(nodeType, nodeOrPlug, returnPlug, source, destination, depth, stopFirst, pruneType, visitedPlugs, plugLevel, verbose):
    '''
    The main graph search loop
    '''
    result = []
    conPlugs = []
    tempPlugs = cmds.listConnections(nodeOrPlug, connections=True, plugs=True, source=source, destination=destination, shapes=True) or []

    size = len(tempPlugs)
    curNode = attributeLib.nodeFromPlug(nodeOrPlug)

    if verbose:
        print('- For {0} -'.format(nodeOrPlug))
        print('------------------------------')
        for i in xrange(0, size, 2):
            sourcePlug = ''
            destPlug = ''
            knowSide = False
            if source and destination:
                # Impossible to know order
                #
                sourcePlug = tempPlugs[i]
                destPlug = tempPlugs[i + 1]
                knowSide = False
            elif source:
                sourcePlug = tempPlugs[i + 1]
                destPlug = tempPlugs[i]
                knowSide = True
            elif destination:
                sourcePlug = tempPlugs[i]
                destPlug = tempPlugs[i + 1]
                knowSide = True

            if sourcePlug != '' and destPlug != '':
                if knowSide:
                    print('{0} --> {1}'.format(sourcePlug, destPlug))
                else:
                    print('{0} <-> {1}'.format(sourcePlug, destPlug))
        print('------------------------------')

    # Immediatly cut the visited plugs
    #
    for i in xrange(0, size, 2):
        curNodeOrPlug = tempPlugs[i]
        if not plugLevel:
            curNodeOrPlug = attributeLib.nodeFromPlug(curNodeOrPlug)
        if curNodeOrPlug not in visitedPlugs:
            conPlugs.append(tempPlugs[i + 1])

    for i in xrange(0, size, 2):
        curNodeOrPlug = tempPlugs[i]
        if not plugLevel:
            curNodeOrPlug = attributeLib.nodeFromPlug(curNodeOrPlug)
        if curNodeOrPlug not in visitedPlugs:
            visitedPlugs.append(curNodeOrPlug)

    plugsSize = len(conPlugs)
    if verbose:
        print('- Filtered connections -')
        for conPlug in conPlugs:
            print(conPlug)
        print('------------------------')

    for i in range(plugsSize):
        found = False
        keepSearching = False
        alreadyVisited = False
        doPrune = False

        curPlug = conPlugs[i]
        curNode = attributeLib.nodeFromPlug(curPlug)

        if plugLevel:
            alreadyVisited = (curPlug in visitedPlugs)
        else:
            alreadyVisited = (curNode in visitedPlugs)

        if not alreadyVisited:
            if cmds.objectType(curNode, isAType=nodeType):
                if returnPlug:
                    if curPlug not in result:
                        result.append(curPlug)
                else:
                    if curNode not in result:
                        result.append(curNode)

                found = True

        if pruneType != '':
            pruneList = pruneType.split()
            if len(pruneList):
                for pType in pruneList:
                    if cmds.objectType(curNode, isAType=pType):
                        doPrune = True
                        break
        if verbose:
            print('\tConnected Node: {0}, already visited: {1}, prune: {2}, found: {3}'.format(curNode, alreadyVisited, doPrune, found))

        keepSearching = (not(stopFirst and found) and not doPrune and not alreadyVisited)

        if depth != 0 and keepSearching:
            depth -= 1
            nextResult = getTypedConnectedLoop(nodeType, curNode, returnPlug, source, destination, depth, stopFirst, pruneType, visitedPlugs, plugLevel, verbose)
            result.extend(nextResult)
        else:
            if verbose:
                message = ('Search stop on {0}, at depth {1}'.format(curPlug, depth))
                if alreadyVisited:
                    message += (': already visited')
                elif found:
                    message += (': found')
                elif doPrune:
                    message += (': prune type {0}'.format(pruneType))

                print(message)

    return result


def getFirstTypedConnected(nodeType, nodeOrPlug, returnPlug=False, source=True, destination=False, depth=-1, verbose=False):
    '''
    Search the first node of type nodeType connected upstream or downstrean the node or the plug nodeOrPlug
    '''
    found = ''
    visitedPlugs = []
    stopFirst = True
    pruneType = ''
    plugLevel = returnPlug

    gMainProgressBar = mel.eval('$tmp = $gMainProgressBar')

    cmds.progressBar(gMainProgressBar,
                     edit=True,
                     beginProgress=True,
                     isInterruptable=True,
                     status='Exploring DG network...',
                     maxValue=100)

    result = getTypedConnectedLoop(nodeType, nodeOrPlug, returnPlug, source, destination, depth, stopFirst, pruneType, visitedPlugs, plugLevel, verbose)

    cmds.progressBar(gMainProgressBar, edit=True, endProgress=True)

    if len(result):
        found = result[0]

    return found


def getPrunedTypedConnected(nodeType, nodeOrPlug, returnPlug=False, source=True, destination=False, pruneType='dagNode', depth=-1, verbose=False):
    '''
    Return the first node of type nodeType and prune the search on nodes of type pruneType
    '''
    found = []
    visitedPlugs = []
    stopFirst = False

    # print ("Search start on "+nodeOrPlug+"\n");
    # Pour l'instant, si aucun plug en retour n'est demandé on considère qu'on peut travailler au "node level"

    plugLevel = returnPlug

    result = getTypedConnectedLoop(nodeType, nodeOrPlug, returnPlug, source, destination, depth, stopFirst, pruneType, visitedPlugs, plugLevel, verbose=verbose)
    if len(result):
        found = list(set(result))

    return found


def getPrunedFirstTypedConnected(nodeType, nodeOrPlug, returnPlug=False, source=True, destination=False, pruneType='dagNode', depth=-1, verbose=False):
    '''
    Return the list of nodes of type nodeType and prune the search on nodes of type pruneType
    '''
    found = ''
    visitedPlugs = []
    stopFirst = True
    plugLevel = returnPlug

    gMainProgressBar = mel.eval('$tmp = $gMainProgressBar')

    cmds.progressBar(gMainProgressBar,
                     edit=True,
                     beginProgress=True,
                     isInterruptable=True,
                     status='Exploring DG network...',
                     maxValue=100)

    result = getTypedConnectedLoop(nodeType, nodeOrPlug, returnPlug, source, destination, depth, stopFirst, pruneType, visitedPlugs, plugLevel, verbose=verbose)

    cmds.progressBar(gMainProgressBar, edit=True, endProgress=True)

    if len(result):
        found = result[0]

    return found


def cleanUpDeformersGeomMatrix(deformers=[], keepConnection=False):
    '''
    '''
    cleanUpDeformers = []
    if not deformers:
        deformers = cmds.ls(type='geometryFilter')  # Take all the deformers in the scene
    if deformers and isinstance(deformers, list):
        amount = len(deformers)
        cmds.progressWindow(title='Cleaning deformers geomMatrix',
                            progress=amount,
                            minValue=0,
                            maxValue=100,
                            status='Cleaning: 0%',
                            isInterruptable=True)
        count = 0
        for deformer in deformers:
            if cmds.progressWindow(query=True, isCancelled=True):
                break
            deformedGeos = cmds.deformer(deformer, query=True, geometry=True) or []
            deformedIndex = cmds.deformer(deformer, query=True, geometryIndices=True)
            packedData = zip(deformedGeos, deformedIndex)
            if cmds.attributeQuery('geomMatrix', node=deformer, exists=True):
                if cmds.attributeQuery('geomMatrix', node=deformer, multi=True):  # Case of multiple outputGeometry
                    for shape, index in packedData:
                        srcMatrixPlug = (shape + '.worldMatrix')
                        destMatrixPlug = (deformer + '.geomMatrix[' + str(index) + ']')
                        # check if there is already a connection upstream, and delete it
                        #
                        if attributeLib.isPlugConnected(destMatrixPlug, 0):  # Connected as destination
                            inCx = cmds.connectionInfo(destMatrixPlug, sfd=True)
                            if inCx:
                                cmds.disconnectAttr(inCx, destMatrixPlug)

                        if not cmds.isConnected(srcMatrixPlug, destMatrixPlug):  # Test obsolete
                            try:
                                cmds.connectAttr(srcMatrixPlug, destMatrixPlug, force=True)
                                if not keepConnection:
                                    geomMatrix = cmds.getAttr(destMatrixPlug)
                                    cmds.disconnectAttr(srcMatrixPlug, destMatrixPlug)
                                    cmds.setAttr(destMatrixPlug, geomMatrix, type='matrix')
                            except:
                                raise
                        else:
                            print(srcMatrixPlug + ' is connected to ' + destMatrixPlug)
                else:  # Case of skinCluster
                    srcMatrixPlug = (deformedGeos[0] + '.worldMatrix')
                    destMatrixPlug = (deformer + '.geomMatrix')
                    # Check if there is already a connection upstream, and delete it
                    #
                    if attributeLib.isPlugConnected(destMatrixPlug, 0):  # Connected as destination
                        inCx = cmds.connectionInfo(destMatrixPlug, sfd=True)
                        if inCx:
                            cmds.disconnectAttr(inCx, destMatrixPlug)
                    if not cmds.isConnected(srcMatrixPlug, destMatrixPlug):  # Test obsolete
                        try:
                            cmds.connectAttr(srcMatrixPlug, destMatrixPlug, force=True)
                            if not keepConnection:
                                geomMatrix = cmds.getAttr(destMatrixPlug)
                                cmds.disconnectAttr(srcMatrixPlug, destMatrixPlug)
                                cmds.setAttr(destMatrixPlug, geomMatrix, type='matrix')
                            cleanUpDeformers.append(deformer)
                        except:
                            raise
                    else:
                        print(srcMatrixPlug + ' is connected to ' + destMatrixPlug)
                count += 1
                percentage = (float(count) / float(amount)) * 100.0
                cmds.progressWindow(edit=True, title=('Cleaning deformers geomMatrix|%s' % deformer), progress=percentage, status=('Cleaning: %f' % percentage))
            cmds.progressWindow(endProgress=True)
    return cleanUpDeformers


def removeFromSets(theNode, objectSets=None):
    '''
    Remove a sets from all the sets it belong to
    '''
    if cmds.objExists(theNode):
        if not objectSets or not isinstance(objectSets, (list, tuple)):
            objectSets = cmds.listSets(o=theNode) or []

        for objectSet in objectSets:
            if cmds.objExists(objectSet):
                if cmds.sets(theNode, isMember=objectSet):
                    cmds.sets(theNode, remove=objectSet)


def addToSets(theNode, theSets, exclusive=True):
    '''
    Add a node to an objectSet
    '''
    if cmds.objExists(theNode) and (cmds.objExists(theSets) and cmds.objectType(theSets, isAType='objectSet')):
        if exclusive:
            removeFromSets(theNode)

        cmds.sets(theNode, addElement=theSets)


def isMemberOfASet(theNode):
    """Check if an object is member of a set
    :param theNode Maya object
    :rtype: boolean
    """
    isMemberOfASet = False
    objectSets = cmds.listSets(o=theNode) or []
    if objectSets:
        isMemberOfASet = True

    return isMemberOfASet


def isMemberOfSets(theNode, theSets=()):
    """Check if an object is member of a given set
    :param str theNode: Maya object
    :param tuple theSets: Maya objectSets
    :rtype: boolean
    """
    isMemberOf = True
    for objectSet in theSets:
        isMemberOf *= cmds.sets(theNode, isMember=objectSet)

    return isMemberOf


def listSets(theNode):
    """List all the sets which theNode is member
    :param str theNode: Maya object
    :return: [objectSet...]
    :rtype: list
    """
    objectSets = []
    if cmds.objExists(theNode):
        objectSets = cmds.listSets(o=theNode) or []

    return objectSets


def listRelativeSets(rootObjectSet):
    """
    List recurcively the object sets under rootObjectSet
    :param rootObjectSet: The root object set
    """
    result = []
    if cmds.objExists(rootObjectSet) and cmds.objectType(rootObjectSet, isType='objectSet'):
        members = cmds.sets(rootObjectSet, query=True) or []
        if members:
            objectSets = cmds.ls(members, type='objectSet') or []
            if objectSets:
                objectSets.reverse()
                for objectSet in objectSets:
                    result.append(objectSet)
                    childrenObjectSets = listRelativeSets(objectSet)
                    if childrenObjectSets:
                        result.extend(childrenObjectSets)

    return result


def getAllNodeTypes(includeAbstract=False):
    """
    Return all the existing node types
    :param includeAbstract: does the abstract class are return too
    :rtyp: list of unicode
    """
    if not includeAbstract:
        return cmds.allNodeTypes(includeAbstract=False)
    else:
        allNodeTypes = cmds.allNodeTypes(includeAbstract=True)
        return [t.split()[0] for t in allNodeTypes]


def listMembersOfSet(theSet, typ=None):
    """List the members of a Maya objectSet theSet
    :param str theSet: Maya objectSet
    :param str or None typ: the type of the members to filter on
    :return: [objectSet...]
    :rtype: list
    :raises: ValueError if invalid maya type supplied
    :raises: ValueError if invalid type has been supplied for node theSet
    :raises: ValueError if the supplied node theSet does not exist
    """
    members = []
    if cmds.objExists(theSet):
        if cmds.objectType(theSet, isAType='objectSet'):
            members = cmds.sets(theSet, query=True) or []
            if typ is not None and typ in getAllNodeTypes(includeAbstract=True):
                members = cmds.ls(members, type=typ) or []
            else:
                raise ValueError('[listMembersOfSet] Invalid type {0} supplied'.format(typ))
        else:
            raise ValueError('[listMembersOfSet] Invalid type "{0}" supplied for node {1}'.format((cmds.nodeType(theSet)), theSet))
    else:
        raise ValueError('[listMembersOfSet] The node "{0}" supplied does not exist'.format(theSet))

    return members


def listAffectedNodes(node, affected=True, verbose=False):
    """List the node downStream affected by the connections from node
    :param Maya Node: the upstreamNode
    :param boolean affected: by default return the affected nodes, if false, the non affected connected nodes will be returned
    :param boolean verbose: Print debub informations
    :return: the affected/unaffected nodes based on flag affected
    :rtype: list
    """
    affectedNodes = []
    unaffectedNodes = []
    if cmds.objExists(node):
        plugs = cmds.listConnections(node, source=False, destination=True, plugs=True) or []
        if plugs:
            for plug in plugs:
                node = attributeLib.nodeFromPlug(plug)
                nodeType = cmds.nodeType(node)
                attribute = attributeLib.attributeLeaf(attributeLib.baseAttributePath(
                    attributeLib.attributeFromPlug(plug)))
                if not attributeLib.isDynamicAttribute(node, attribute):
                    if verbose:
                        print 'Node: ', node, '(', nodeType, '), attribute ->', attribute
                    affectedAttributes = cmds.affects(attribute, type=nodeType, by=True) or []
                    if verbose:
                        print '\tAffected: ', affectedAttributes
                    if len(affectedAttributes):
                        affectedNodes.append(node)
                    else:
                        unaffectedNodes.append(node)
    if affected:
        return affectedNodes
    else:
        return unaffectedNodes


def getUpStreamNodes(fromNodeOrPlug, doNotTraverseNodes, exactType=False, plugLevel=False, traverseIntermediate=True, verbose=False):
    """Method to retreive all the nodes that affect a downStream node
    :param: Maya node fromNode
    :param: list of Maya type where the search stops
    :param: boolean exactType if the test on doNotTraverseNodes is base on the exact type or on the derivated types too
    :param: boolean verbose, print debug informations
    :rtyp: list of nodes
    """
    oRoot = openMaya.MObject.kNullObj
    level = openMaya.MItDependencyGraph.kNodeLevel
    node = ''
    if plugLevel:
        if not attributeLib.checkPlug(fromNodeOrPlug):
            raise RuntimeError('[getUpStreamNodes] Invalid plug supplied {0}'.format(fromNodeOrPlug))
        else:
            node = attributeLib.nodeFromPlug(fromNodeOrPlug)
            attr = attributeLib.attributeFromPlug(fromNodeOrPlug)
            oRoot = openMayaUtils.getMPlug(node, attr)
            level = openMaya.MItDependencyGraph.kPlugLevel
    else:
        if cmds.objExists(fromNodeOrPlug):
            node = attributeLib.nodeFromPlug(fromNodeOrPlug)
            oRoot = openMayaUtils.getMObject(node)

    dgIt = openMaya.MItDependencyGraph(oRoot, openMaya.MFn.kInvalid, openMaya.MItDependencyGraph.kUpstream, openMaya.MItDependencyGraph.kDepthFirst, level)
    nodesVisited = []
    toDelete = [node]
    toKeep = []
    toSkip = []
    count = 0
    depFn = openMaya.MFnDependencyNode()
    while not dgIt.isDone():
        oNode = openMaya.MObject.kNullObj
        if not plugLevel:
            thisPlug = dgIt.thisPlug()
            oNode = thisPlug.node()
            depFn.setObject(oNode)
        else:
            oNode = dgIt.currentItem()
            depFn.setObject(oNode)
        nodeName = depFn.name()

        if verbose:
            print 'Iterating on:', nodeName
        if nodeName == node:
            toSkip.append(nodeName)
        if nodeName in toSkip:
            if verbose:
                print '\tNode is skipped:', nodeName
            dgIt.next()
            continue
        stopHere = False
        if isinstance(doNotTraverseNodes, (tuple, list)):
            for doNotTraverseNode in doNotTraverseNodes:
                if not exactType:
                    if cmds.objectType(nodeName, isAType=doNotTraverseNode):  # One of the type to preserve in the graph
                        stopHere = True
                        break
                else:
                    if cmds.objectType(nodeName, isType=doNotTraverseNode):  # One of the type to preserve in the graph
                        stopHere = True
                        break

        if cmds.objectType(nodeName, isAType='shape'):
            io = cmds.getAttr('{0}.intermediateObject'.format(nodeName))
            if io and traverseIntermediate:
                stopHere = False
            elif io and not traverseIntermediate:
                stopHere = True

        if not stopHere:
            if verbose:
                print '\tNode: ', nodeName, ' visited'
            nodesVisited.append(nodeName)
        else:
            if verbose:
                print '\tNode: ', nodeName, ' is not traversed, upstream nodes will be skipped'
            upstreamDgIt = openMaya.MItDependencyGraph(oNode, openMaya.MFn.kInvalid, openMaya.MItDependencyGraph.kUpstream, openMaya.MItDependencyGraph.kDepthFirst, openMaya.MItDependencyGraph.kNodeLevel)
            while not upstreamDgIt.isDone():
                item = upstreamDgIt.currentItem()
                if not item.isNull():
                    depFn.setObject(item)
                    itemName = depFn.name()
                    toSkip.append(itemName)
                upstreamDgIt.next()
        count += 1
        dgIt.next()

    for i, nodeVisited in enumerate(nodesVisited):  # @UnusedVariable
        if verbose:
            print 'Node visited: ', nodeVisited, ' -> ', cmds.nodeType(nodeVisited)
        outCx = cmds.listConnections(nodeVisited, source=False, destination=True, plugs=True) or []
        if not len(outCx):
            if verbose:
                print '\tTo Delete: ', nodeVisited
            toDelete.append(nodeVisited)
        elif len(outCx) == 1 and (
                attributeLib.nodeFromPlug(outCx[0]) in toDelete):
            if verbose:
                print '\tTo Delete: ', nodeVisited
            toDelete.append(nodeVisited)
        else:
            unknownOut = ''
            for cx in outCx:
                downStreamNode = attributeLib.nodeFromPlug(cx)
                attribute = attributeLib.attributeFromPlug(cx)  # @UnusedVariable
                nodeType = cmds.nodeType(downStreamNode)
                if downStreamNode in listAffectedNodes(nodeVisited, affected=False, verbose=False):
                    if verbose:
                        print '\tIgnoring: ', cx, ' -> unaffected...'
                    continue
                if verbose:
                    print '\tTesting: ', cx, ' -> ', nodeType,
                if (downStreamNode not in toDelete and downStreamNode not in nodesVisited) or (downStreamNode in toKeep):
                    unknownOut = downStreamNode
                    if verbose:
                        print ' Invalid'
                    break
                else:
                    if verbose:
                        print ' Valid'

            if unknownOut:
                if verbose:
                    print '\tConnected to a node outside the graph or to a node that must be kept: ', unknownOut, ' -> ', cmds.nodeType(unknownOut)
                toKeep.append(nodeVisited)
            else:
                if verbose:
                    print '\tTo Delete: ', nodeVisited
                toDelete.append(nodeVisited)

    if len(toDelete):
        toDelete = toDelete[1:]  # Remove the root node

    return toDelete


def getGraphBetween(upStreamNode, upStreamAttr, downStreamNode, downStreamAttr, verbose=False):
    """Get the dependency graph between two plugs
    :param unicode upStreamNode: The node up stream
    :param unicode upStreamAttr: The attr up stream
    :param unicode upStreamNode: The node down stream
    :param unicode upStreamAttr: The attr down stream
    """
    downStreamPlug = downStreamNode + '.' + downStreamAttr
    upStreamNodesVisited = getUpStreamNodes(downStreamPlug, doNotTraverseNodes=('dagNode',), exactType=False, plugLevel=True, traverseIntermediate=True, verbose=verbose)

    # following code to replace when getDownStreamNodes will be implemented
    #
    upStreamPlug = openMayaUtils.getMPlug(upStreamNode, upStreamAttr)
    dgIt = openMaya.MItDependencyGraph(upStreamPlug, openMaya.MFn.kInvalid, openMaya.MItDependencyGraph.kDownstream, openMaya.MItDependencyGraph.kDepthFirst, openMaya.MItDependencyGraph.kPlugLevel)
    depFn = openMaya.MFnDependencyNode()
    nodesVisited = []
    while not dgIt.isDone():
        thisPlug = dgIt.thisPlug()
        if not thisPlug.isNull():
            if verbose:
                print 'Iterating on:', thisPlug.info()
            oNode = thisPlug.node()
            depFn.setObject(oNode)
            nodeName = depFn.name()
            if nodeName in upStreamNodesVisited:
                nodesVisited.append(nodeName)
        dgIt.next()

    return nodesVisited


def insertMultDoubleLinear(inPlugOrValue1, inPlugOrValue2, outPlug, side=None, name='multDoubleLinear#'):
    """Insert a multDoubleLinear nor in the dependencygraph
    :param unicode inPlugOrValue1: the connection or the float value to input1
    :param unicode inPlugOrValue2: the connection or the float value to input2
    :param unicode outPlug: where the output is connected
    :param side: int 0 or 1 where the connection to outPlug is redirect
    :param unicode name: the name of the new node
    :return: the new node
    :rtyp: unicode
    :raises: ValueError Invalid output plug
    :raises: RuntimeError Destination plug is locked in a referenced file
    :raises: ValueError Invalid parameter side
    """
    multDoubleLinear = ''

    if not nameLib.isValidObjectName(name):
        name = 'multDoubleLinear#'

    if outPlug != '':
        if not attributeLib.checkPlug(outPlug):
            raise ValueError('[insertMultDoubleLinear] Invalid output plug '.format(outPlug))

        node = attributeLib.nodeFromPlug(outPlug)
        locked = False
        if cmds.getAttr(outPlug, lock=True):
            if not cmds.referenceQuery(node, isNodeReferenced=True) and not cmds.lockNode(node, query=True)[0]:
                cmds.setAttr(outPlug, lock=False)
                locked = True
            else:
                raise RuntimeError('[insertMultDoubleLinear] Destination plug {0} is locked in a referenced file'.format(outPlug))

        inCx = cmds.connectionInfo(outPlug, sfd=True)
        if cmds.objExists(inCx):
            try:
                if cmds.nodeType(inCx) == 'unitConversion':
                    unitConversion = attributeLib.nodeFromPlug(inCx)
                    inCx = cmds.connectionInfo('{0}.input'.format(unitConversion), sfd=True)
                    cmds.disconnectAttr(inCx, '{0}.input'.format(unitConversion))
                    cmds.disconnectAttr('{0}.output'.format(unitConversion), outPlug)
                    if not cmds.referenceQuery(unitConversion, isNodeReferenced=True) and not cmds.lockNode(unitConversion, query=True)[0]:
                        cmds.delete(unitConversion)
                    else:
                        cmds.warning('[insertMultDoubleLinear] Unable to delete node {0} from a referenced file'.format(unitConversion))
                else:
                    cmds.disconnectAttr(inCx, outPlug)
            except:
                raise

            if side is not None:
                if side == 0:
                    inPlugOrValue1 = inCx
                elif side == 1:
                    inPlugOrValue2 = inCx
                else:
                    raise ValueError('[insertMultDoubleLinear] Invalid parameter side '.format(side))

        multDoubleLinear = cmds.createNode('multDoubleLinear', ss=True, name=name)
        if isinstance(inPlugOrValue1, float):
            cmds.setAttr('{0}.input1'.format(multDoubleLinear), inPlugOrValue1)
        else:
            if attributeLib.checkPlug(inPlugOrValue1):
                cmds.connectAttr(inPlugOrValue1, '{0}.input1'.format(multDoubleLinear))

        if isinstance(inPlugOrValue2, float):
            cmds.setAttr('{0}.input2'.format(multDoubleLinear), inPlugOrValue2)
        else:
            if attributeLib.checkPlug(inPlugOrValue2):
                cmds.connectAttr(inPlugOrValue2, '{0}.input2'.format(multDoubleLinear))

        try:
            cmds.connectAttr('{0}.output'.format(multDoubleLinear), outPlug)
            cmds.setAttr(outPlug, lock=locked)
        except:
            raise

    return multDoubleLinear


def insertLinearCurve(plug, otherPlug, mult=1.0, reuseInput=True):
    """This method is mainly used to simulate passive connection to a node
    :param unicode plug: input plug
    :param unicode otherPlug: output plug
    :param float mult: the slop of the curve, if 1.0, the slop is 1
    :return: the new animCurve
    :rtyp: unicode
    :raises: ValueError Invalid upstream plug
    :raises: ValueError Invalid downstream plug
    :raises: RuntimeError Downstream otherPlug is locked in a referenced file
    """
    if not attributeLib.checkPlug(plug):
        raise ValueError('[insertLinearCurve] Invalid upstream plug '.format(plug))

    if not attributeLib.checkPlug(otherPlug):
        raise ValueError('[insertLinearCurve] Invalid downstream plug '.format(otherPlug))

    node = attributeLib.nodeFromPlug(otherPlug)
    locked = False
    if cmds.getAttr(otherPlug, lock=True):
        if not cmds.referenceQuery(node, isNodeReferenced=True) and not cmds.lockNode(node, query=True)[0]:
            cmds.setAttr(otherPlug, lock=False)
            locked = True
        else:
            raise RuntimeError('[insertLinearCurve] Downstream plug {0} is locked in a referenced file'.format(otherPlug))

    inCx = cmds.connectionInfo(otherPlug, sfd=True)
    if cmds.objExists(inCx):
        try:
            if cmds.nodeType(inCx) == 'unitConversion':
                unitConversion = attributeLib.nodeFromPlug(inCx)
                inCx = cmds.connectionInfo('{0}.input'.format(unitConversion), sfd=True)
                cmds.disconnectAttr(inCx, '{0}.input'.format(unitConversion))
                cmds.disconnectAttr('{0}.output'.format(unitConversion), otherPlug)
                if not cmds.referenceQuery(unitConversion, isNodeReferenced=True) and not cmds.lockNode(unitConversion, query=True)[0]:
                    cmds.delete(unitConversion)
                else:
                    cmds.warning('[insertLinearCurve] Unable to delete node {0} from a referenced file'.format(unitConversion))
            else:
                cmds.disconnectAttr(inCx, otherPlug)
        except:
            raise

        if reuseInput is True:
            plug = inCx

    cmds.setDrivenKeyframe(otherPlug, cd=plug, driverValue=.0, value=.0, inTangentType='spline', outTangentType='spline')
    cmds.setDrivenKeyframe(otherPlug, cd=plug, driverValue=1.0, value=mult, inTangentType='spline', outTangentType='spline')

    cmds.setAttr(otherPlug, lock=locked)
    # Tune the pre and post infinity
    #
    animCurve = getFirstTypedConnected('animCurve', otherPlug, False, True, False, -1, False)
    if animCurve:
        cmds.setAttr('{0}.preInfinity'.format(animCurve), 1)
        cmds.setAttr('{0}.postInfinity'.format(animCurve), 1)

    return animCurve


def insertClamp(minPlugOrValue, maxPlugOrValue, inputPlugOrValue, outputPlug, side, name='clamp#'):
    """Insert a clamp node upstream or downstream a node
    :param minPlugOrValue: The min value or the plug for the min value
    :param maxPlugOrValue: The max value or the plug for the max value
    :param inputPlugOrValue: The input value or the plug for the input value
    :param outputPlug: The plug to connect the clamp
    :param side: reconnection of an eventual connection to outputPlug 0, min, 1, max, 2, value
    :param name: The name of the created node
    :rtype: Maya clamp node
    """
    typeName = 'clamp'

    if not nameLib.isValidObjectName(name):
        name = typeName + '#'

    plugsOrValuesValidPlugsType = ['double', 'float', 'long', 'short', 'doubleLinear', 'doubleAngle', 'long2', 'long3', 'float2', 'float3', 'double2', 'double3']
    compatiblePlugsType = [('double', 'float', 'long', 'short', 'doubleLinear', 'doubleAngle'), ('double2', 'float2', 'long2'), ('double3', 'float3', 'long3')]
    # check inputs
    #
    baseCompatibiltyType = None
    plugsOrValues = [minPlugOrValue, maxPlugOrValue, inputPlugOrValue, outputPlug]
    plugsOrValuesTypes = []
    attrsOrValuesOnClamp = ['min', 'max', 'input', 'output']

    for i, plugOrValue in enumerate(plugsOrValues):
        typ = ''
        if isinstance(plugOrValue, basestring) and attributeLib.checkPlug(plugOrValue):  # reel plug passed
            typ = cmds.getAttr(plugOrValue, type=True)
            if typ in plugsOrValuesValidPlugsType:
                if not baseCompatibiltyType:
                    baseCompatibiltyType = typ
                else:  # testCompatibilty
                    for compatibiltyList in compatiblePlugsType:
                        if baseCompatibiltyType not in compatibiltyList:
                            continue
                        else:
                            if typ not in compatibiltyList:
                                cmds.error('[insertClamp] Plug ' + plugOrValue + ' is not compatible with type ' + baseCompatibiltyType)
            else:
                cmds.error('[insertClamp] Plug ' + plugOrValue + ' is an incompatible plug type')
        else:
            if isinstance(plugOrValue, (int, long, float)):
                typ = 'double'
                plugsOrValues[i] = float(plugOrValue)
            elif isinstance(plugOrValue, (list, tuple)):
                if not len(plugOrValue):
                    cmds.error('[insertClamp] Unable to analyse value ' + plugOrValue)

                if len(plugOrValue) == 1:
                    if nameLib.isStringDigit(plugOrValue[0]):
                        typ = 'double'
                        plugsOrValues[i] = float(plugOrValue[0])
                elif len(plugOrValue) == 2:
                    if all([isinstance(x, (int, long, float)) for x in plugOrValue]):
                        typ = 'double2'
                elif len(plugOrValue) == 3:
                    if all([isinstance(x, (int, long, float)) for x in plugOrValue]):
                        typ = 'double3'
                else:
                    cmds.error('[insertClamp] Unable to analyse value ' + plugOrValue)

            if not baseCompatibiltyType:
                baseCompatibiltyType = typ
            else:  # testCompatibilty
                for compatibiltyList in compatiblePlugsType:
                    if baseCompatibiltyType not in compatibiltyList:
                        continue
                    else:
                        if typ not in compatibiltyList:
                            cmds.error('[insertClamp] Plug ' + plugOrValue + ' is not compatible with type ' + baseCompatibiltyType)

        plugsOrValuesTypes.append(typ)

    # inputs connections
    #
    plugToLock = []
    if attributeLib.checkPlug(outputPlug):
        inCx = cmds.connectionInfo(outputPlug, sfd=True)
        if cmds.objExists(inCx):
            if side == 0 or side == 1 or side == 2:
                plugsOrValues[side] = inCx
            else:
                cmds.error('[insertClamp] Invalid parameter side ' + side)

            if cmds.getAttr(outputPlug, l=True):
                try:
                    cmds.setAttr(outputPlug, lock=False)
                    plugToLock.append(outputPlug)
                except:
                    cmds.error('[insertClamp] Unable to unlock plug ' + outputPlug)

            try:
                cmds.disconnectAttr(inCx, outputPlug)
            except:
                cmds.error('[insertClamp] Unable to disconnect plug ' + inCx + ' from plug ' + outputPlug)

    clamp = cmds.createNode(typeName, skipSelect=True, n=name)
    colors = ['R', 'G', 'B']
    channels = []
    for i in xrange((len(plugsOrValues) - 1)):  # exclude outputPlug
        plugOrValue = plugsOrValues[i]
        typ = plugsOrValuesTypes[i]
        attrOnClamp = attrsOrValuesOnClamp[i]
        plugOnClamp = clamp + '.' + attrOnClamp
        for j in xrange(len(compatiblePlugsType)):
            compatibiltyList = compatiblePlugsType[j]
            if typ in compatibiltyList:
                success = True
                if j == 1 or j == 2:  # double2 or double3
                    node = attributeLib.nodeFromPlug(plugOrValue)
                    attr = attributeLib.attributeFromPlug(plugOrValue)
                    if attributeLib.checkPlug(plugOrValue):
                        channels = attributeLib.expandAttribute(node, attr, True)[1:]
                    for k in xrange(j + 1):
                        color = colors[k]
                        channel = channels[k]
                        inPlug = node + '.' + channel
                        if attributeLib.checkPlug(plugOrValue):
                            try:
                                cmds.connectAttr(inPlug, (plugOnClamp + color), force=True)
                            except:
                                success *= False
                        else:
                            try:
                                cmds.setAttr((plugOnClamp + color), plugOrValue[k], lock=True)
                            except:
                                success *= False
                else:  # scalar
                    if isinstance(plugOrValue, basestring) and attributeLib.checkPlug(plugOrValue):
                        try:
                            cmds.connectAttr(plugOrValue, (plugOnClamp + 'R'), force=True)
                        except:
                            success *= False
                    else:
                        try:
                            cmds.setAttr((plugOnClamp + 'R'), plugOrValue, lock=True)
                        except:
                            success *= False

                if not success:
                    cmds.error('[insertClamp] Probleme on plug connection')

                break

    # output connection
    #
    if attributeLib.checkPlug(outputPlug):
        plugOrValue = plugsOrValues[-1]
        typ = plugsOrValuesTypes[-1]
        attrOnClamp = attrsOrValuesOnClamp[-1]
        plugOnClamp = (clamp + '.' + attrOnClamp)
        for j in xrange(len(compatiblePlugsType)):
            compatibiltyList = compatiblePlugsType[j]
            if typ in compatibiltyList:
                success = True
                if j == 1 or j == 2:  # double2 or double3
                    node = attributeLib.nodeFromPlug(plugOrValue)
                    attr = attributeLib.attributeFromPlug(plugOrValue)
                    if attributeLib.checkPlug(plugOrValue):
                        channels = attributeLib.expandAttribute(node, attr, True)[1:]
                    for k in xrange(j + 1):
                        color = colors[k]
                        channel = channels[k]
                        outPlug = node + '.' + channel
                        try:
                            cmds.connectAttr(plugOnClamp + color, outPlug, force=True)
                        except:
                            success *= False
                else:  # scalar
                    try:
                        cmds.connectAttr(plugOnClamp + 'R', outputPlug, force=True)
                    except:
                        success *= False

                if not success:
                    cmds.error('[insertClamp] Probleme on plug connection')

                break

    if len(plugToLock):
        for plug in plugToLock:
            cmds.setAttr(plug, l=True)

    return clamp


def getShadingEngines(shape):
    """
    Return all the shading engines connected to a shape
    :param shape:
    """
    shadingEngines = []
    if dagLib.isAShape(shape):
        shadingEngines = cmds.listConnections(shape, s=False, d=True, type='shadingEngine') or []
    return shadingEngines


def getShadingEngineFromMaterial(material):
    '''
    from a material, retreive the shading engines connected
    '''
    shadingEngines = []
    if cmds.objExists(material):
        outCx = cmds.listConnections(material, destination=True, source=False, plugs=False, type='shadingEngine') or []
        shadingEngines = list(set(outCx))

    return shadingEngines


def setIsHistoricallyInteresting(node, value):
    """
    Set the isHistoricallyInteresting flag on a node
    :param node: The Maya node
    :param value: The int value 0 off, 2 normal
    """
    oldValue = cmds.getAttr(node + ".isHistoricallyInteresting")
    try:
        cmds.setAttr(node + ".isHistoricallyInteresting", value)
    except:
        cmds.warning("[setIsHistoricallyInteresting] Unable to set the \"isHistoricallyInteresting\" attribute on node {0}".format(node))
    return oldValue


def doMuteIsHistoricallyInteresting():
    """
    Mute the isHistoricallyInteresting interactive version
    """
    sel = cmds.ls(sl=True) or []
    for node in sel:
        muteIsHistoricallyInteresting(node)


def doRestoreIsHistoricallyInteresting():
    """
    Restore the isHistoricallyInteresting interactive version
    """
    sel = cmds.ls(sl=True) or []
    for node in sel:
        restoreIsHistoricallyInteresting(node)


def muteIsHistoricallyInteresting(node):
    """
    Mute the isHistoricallyInteresting
    :param node: The Maya node
    """
    setIsHistoricallyInteresting(node, 0)


def restoreIsHistoricallyInteresting(node):
    """
    Restore the isHistoricallyInteresting interactive version
    :param node: The Maya node, the default value is 2
    """
    setIsHistoricallyInteresting(node, 2)








