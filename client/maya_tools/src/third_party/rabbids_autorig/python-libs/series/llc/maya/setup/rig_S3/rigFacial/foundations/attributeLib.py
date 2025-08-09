# -*- coding: utf-8 -*-
'''
Created on 28 juil. 2014

@author: ogeorges
'''

import maya.cmds as cmds
import maya.mel as mel
from series.llc.maya.setup.rig_S3.rigFacial import genericTools

__author__ = "Olivier Georges"
__copyright__ = "Copyright (C) 2014 - UBISOFT MOTION PICTURES"
__maintainer__ = "Olivier Georges"
__email__ = "olivier.georges@ubisoft.com"
__status__ = "Alpha 0.1"
__refactor_date__ = 20180616
__refactor_author__ = "Juline"


def nodeFromPlug(plug):
    '''
    Procedure nodeFromPlug return the node from a plug
    '''
    return plug.split('.')[0]


def attributeFromPlug(plug):
    '''
    Procedure attributeFromPlug return the attributes from a plug
    '''
    tokens = plug.split(".", 1)
    attribute = ''
    if len(tokens) > 1:
        attribute = tokens[1]
    return attribute


def baseAttributePath(attribute):
    '''
    remove the indexes of an attribute path
    '''
    leaves = attribute.split('.')
    path = []
    for leaf in leaves:
        path.append(leaf.split('[')[0])

    return '.'.join(path)


def getMultiFirstAvailableIndex(node, attribute):
    '''
    '''
    index = -1
    plug = '{0}.{1}'.format(node, attribute)
    if not cmds.objExists(plug):
        return index
    if cmds.attributeQuery(baseAttributeName(attribute), n=node, multi=True):
        validIndexes = cmds.getAttr(plug, multiIndices=True) or []
        size = len(validIndexes)
        index = size  # Initialized to the end of the multi
        for i in xrange(0, size):
            idx = validIndexes[i]
            if i != idx:
                index = i
                break

    return index


def cleanUpMultiAttribute(node, attribute):
    """
    Remove all entry of a multi attribute, work only on none referenced nodes
    :param node: Maya node
    :param attribute: Maya attribute
    :rtyp bool: success
    """
    success = True
    if cmds.objExists(node):
        if not cmds.referenceQuery(node, isNodeReferenced=True):
            if cmds.attributeQuery(attribute, n=node, multi=True):
                plug = node + '.' + attribute
                multiIndices = cmds.getAttr(plug, multiIndices=True) or []
                # clean the existing index
                #
                for index in multiIndices:
                    plug = '{0}[{1}]'.format(plug, index)
                    if cmds.getAttr(plug, lock=True):
                        cmds.setAttr(plug, lock=False)
                    cmds.removeMultiInstance(plug, b=True)
        else:
            success = False
    else:
        success = False

    return success


def attributeIndexFromPlug(plug, attribute):
    result = -1
    tokens = plug.split('.')
    for i in range(len(tokens)):
        if result == -1:
            currentAttr = tokens[i]
            number = currentAttr.split('[')[-1].split(']')[0]
            if len(number):
                currentAttrName = currentAttr.split('[')[0]
                if currentAttrName == attribute:
                    result = int(number)

    return result


def attributeLeaf(attribute):
    leaf = ''
    tokens = attribute.split('.')
    if len(tokens):
        leaf = tokens[-1]

    return leaf


def baseAttributeName(plug):
    baseName = attributeLeaf(plug)
    number = baseName.split('[')[-1].split(']')[0]
    if len(number):
        baseName = baseName.split('[')[0]

    return baseName


def isDynamicAttribute(node, attribute):
    isDynamic = False
    if cmds.objExists(node):
        nodeType = cmds.nodeType(node)
        staticAttributes = cmds.attributeInfo(type=nodeType, allAttributes=True)
        if attribute not in staticAttributes:
            isDynamic = True
    return isDynamic


def getAttributeFlags(plug):
    result = list()
    if cmds.objExists(plug):
        node = plug.split('.')[0]
        attribute = plug.split('.')[-1]

    longName = cmds.addAttr(plug, q=True, ln=True)
    shortName = cmds.addAttr(plug, q=True, sn=True)
    niceName = cmds.addAttr(plug, q=True, nn=True)
    attributeType = cmds.addAttr(plug, q=True, at=True)
    dataType = cmds.addAttr(plug, q=True, dt=True)
    hidden = cmds.addAttr(plug, q=True, h=True)
    readable = cmds.addAttr(plug, q=True, r=True)
    writable = cmds.addAttr(plug, q=True, w=True)
    storable = cmds.addAttr(plug, q=True, s=True)
    keyable = cmds.getAttr(plug, k=True)
    locked = cmds.getAttr(plug, l=True)
    channelBox = cmds.getAttr(plug, cb=True)
    isMulti = cmds.addAttr(plug, q=True, m=True)
    indexMatters = False
    multiSize = 0
    if isMulti:
        indexMatters = cmds.addAttr(plug, q=True, im=True)
        multiSize = cmds.getAttr(plug, s=True)

    defaultValue = 0
    hasHardRange = False
    hasMinValue = False
    hasMaxValue = False
    minValue = 0
    maxValue = 0
    hasSoftMinValue = False
    hasSoftMaxValue = False
    softMinValue = 0
    softMaxValue = 0
    if dataType[0] == 'TdataNumeric':
        floatList = cmds.attributeQuery(attribute, n=node, ld=True)
        defaultValue = floatList[0]
        hasHardRange = cmds.attributeQuery(attribute, n=node, re=True)
        if hasHardRange:
            floatList = cmds.attributeQuery(attribute, n=node, r=True)
            minValue = floatList[0]
            maxValue = floatList[1]

        hasMinValue = hasMaxValue = hasHardRange
        hasSoftMinValue = cmds.addAttr(plug, q=True, hsn=True)
        hasSoftMaxValue = cmds.addAttr(plug, q=True, hsx=True)
        softMinValue = cmds.addAttr(plug, q=True, smn=True)
        softMaxValue = cmds.addAttr(plug, q=True, smx=True)

    enumName = ''
    if attributeType == 'enum':
        enumName = cmds.addAttr(plug, q=True, en=True)
    usedAsColor = cmds.addAttr(plug, q=True, uac=True)
    parentList = cmds.attributeQuery(attribute, n=node, lp=True)
    parentAttribute = ''
    if parentList and len(parentList):
        parentAttribute = parentList[0]
    numberOfChildren = 0
    childrenList = cmds.attributeQuery(attribute, n=node, lc=True) or []
    if childrenList:
        numberOfChildren = len(childrenList)
    else:
        childrenList = []

    result.append(longName)  # result[0]  = longName;
    result.append(shortName)  # result[1]  = shortName;
    result.append(niceName)  # result[2]  = niceName;
    result.append(attributeType)  # result[3]  = attributeType;
    result.append(hidden)  # result[4]  = hidden;
    result.append(readable)  # result[5]  = readable;
    result.append(writable)  # result[6]  = writable;
    result.append(storable)  # result[7]  = storable;
    result.append(keyable)  # result[8]  = keyable;
    result.append(locked)  # result[9]  = locked;
    result.append(channelBox)  # result[10]  = channelBox;

    result.append(isMulti)  # result[11] = isMulti;
    result.append(indexMatters)  # result[12] = indexMatters;
    result.append(multiSize)  # result[13] = multiSize;
    result.append(defaultValue)  # result[14] = defaultValue;
    result.append(hasMinValue)  # result[15] = hasMinValue;
    result.append(hasMaxValue)  # result[16] = hasMaxValue;
    result.append(minValue)  # result[17] = minValue;
    result.append(maxValue)  # result[18] = maxValue;
    result.append(hasSoftMinValue)  # result[19] = hasSoftMinValue;
    result.append(hasSoftMaxValue)  # result[20] = hasSoftMaxValue;
    result.append(softMinValue)  # result[21] = softMinValue;
    result.append(softMaxValue)  # result[22] = softMaxValue;
    result.append(enumName)  # result[23] = enumName;
    result.append(usedAsColor)  # result[24] = usedAsColor;
    result.append(parentAttribute)  # result[25] = parentAttribute;
    result.append(numberOfChildren)  # result[26] = numberOfChildren;

    result = result + childrenList + dataType

    return result


def doDuplicateAttribute():
    created = []
    nodes = cmds.ls(sl=True)
    if nodes:
        attributes = mel.eval('selectedChannelBoxAttributes()')
        if attributes:
            if len(nodes) > 1:
                sourceNode = nodes[-1]
                for i in range(0, (len(nodes) - 1)):
                    destNode = nodes[i]
                    for attribute in attributes:
                        result = duplicateAttribute(sourceNode, destNode, attribute)
                        if result:
                            created.append(result)

    return created


# fonctionne que sur les attributs dynamics pour le moment
#
# sourceNode = 'primaryCoverts_UP_L:feather_rig'
# destNode = 'locator1'
# attribute = 'blendFan'
def duplicateAttribute(sourceNode, destNode, attribute):
    created = ''
    if not isDynamicAttribute(sourceNode, attribute):
        cmds.warning('[duplicateAttribute] The attribute %s is not a dynamic attribute' % attribute)
        return created

    if cmds.attributeQuery(attribute, node=destNode, exists=True):
        cmds.warning('[duplicateAttribute] The attribute %s already exists on node %s' % (attribute, destNode))
        return created

    attFlags = getAttributeFlags((sourceNode + '.' + attribute))

    cmd = 'import maya.cmds as cmds;cmds.addAttr("%s", ln="%s", sn="%s", nn="%s", at="%s", h=%r, r=%r, w=%r, s=%r, k=%r' % (destNode, attFlags[0], attFlags[1], attFlags[2], attFlags[3], attFlags[4], attFlags[5], attFlags[6], attFlags[7], attFlags[8])

    if attFlags[11] is True:
        cmd += (', m=%r, im=%r' % (attFlags[12], attFlags[13]))
    cmd += (', dv=%r' % attFlags[14])
    if attFlags[15] is True:
        cmd += (', min=%f' % attFlags[17])
    if attFlags[16] is True:
        cmd += (', max=%f' % attFlags[18])
    if attFlags[19] is True:
        cmd += (', smn=%f' % attFlags[21])
    if attFlags[20] is True:
        cmd += (', smx=%f' % attFlags[22])
    if attFlags[23] != '':
        cmd += (', en="%s"' % attFlags[23])
    if attFlags[24] is True:
        cmd += (', uac=%r' % attFlags[24])
    if attFlags[25] != '':
        cmd += (', p="%s"' % attFlags[25])
    if attFlags[26] != 0:
        cmd += (', nc=%u' % attFlags[26])

    cmd += ')'
    # print(cmd)
    try:
        exec(cmd)
    except:
        raise
    else:
        created = destNode + '.' + attribute
        keyable = attFlags[8]
        locked = attFlags[9]
        channelBox = attFlags[10]
        try:
            if cmds.getAttr(created, se=True):
                cmds.setAttr(created, cmds.getAttr(sourceNode + '.' + attribute))
            cmds.setAttr(created, l=locked, k=keyable, cb=channelBox)
        except:
            pass

    if attFlags[26] != 0:
        nc = attFlags[26]
        for attrIdx in range(1, nc + 1):
            duplicateAttribute(sourceNode, destNode, attFlags[26 + attrIdx])

    return created


def isPlugConnected(plug, side):
    result = False
    if len(plug):
        node = plug.split('.')[0]
        attr = plug.split('.')[-1]
        if attr == node:  # no attribute supplied
            return result

    if cmds.attributeQuery(attr, node=node, exists=True):
        if side == 2:
            result = cmds.connectionInfo(plug, isSource=True) or cmds.connectionInfo(plug, isDestination=True)
        elif side == 1:
            result = cmds.connectionInfo(plug, isSource=True)
        elif side == 0:
            result = cmds.connectionInfo(plug, isDestination=True)

    return result


def isAttributeAlias(node, attribute):
    '''
    Check if an attribute has an aliasAttr
    '''
    isAttributeAlias = False
    if cmds.objExists(node):
        aliasList = cmds.aliasAttr(node, query=True) or []
        isAttributeAlias = attribute in aliasList
    else:
        cmds.error('{0} does not exist'.format(node))

    return isAttributeAlias


def getAliasAttrs(node):
    '''
    List oall tha aliasAttrs of the node
    '''
    aliasAttrs = []
    if cmds.objExists(node):
        aliasAttrs = cmds.aliasAttr(node, query=True)
    else:
        cmds.error('{0} does not exist'.format(node))

    return aliasAttrs


def unPlug(basePlug, source=False, dest=False, force=False, verbose=False):
    '''
    Unplug a connected plug
    '''
    disconnected = []

    node = basePlug.split('.')[0]
    plugs = cmds.listAttr(basePlug, multi=True) or []
    plugList = []
    for i in xrange(len(plugs)):
        plugList.append('{0}.{1}'.format(node, plugs[i]))
    plugList = list(set(plugList))
    if verbose:
        print('{0} plugs list: {1}'.format(basePlug, plugList))
    for plug in plugList:
        connectedSource = []
        connectedDest = []

        if source:
            connectedSource = cmds.listConnections(plug, scn=True, s=True, d=False, p=True) or []
        if dest:
            connectedDest = cmds.listConnections(plug, scn=True, s=False, d=True, p=True) or []

        for sourcePlug in connectedSource:
            lockState = False
            if force and cmds.getAttr(plug, lock=True) and not cmds.referenceQuery(node, isNodeReferenced=True) and not cmds.lockNode(node, query=True)[0]:
                cmds.setAttr(plug, lock=False)
                lockState = True

            try:
                cmds.disconnectAttr(sourcePlug, plug)
                disconnected.append((sourcePlug, plug, lockState))
            except:
                if verbose:
                    raise RuntimeWarning('[unPlug] Unable to disconnect {0} from {1}'.format(sourcePlug, plug))

        for destPlug in connectedDest:
            lockState = False
            destNode = destPlug.split('.')[0]
            if force and cmds.getAttr(destPlug, lock=True) and not cmds.referenceQuery(destNode, isNodeReferenced=True) and not cmds.lockNode(destNode, query=True)[0]:
                cmds.setAttr(destPlug, lock=False)
                lockState = True

            try:
                cmds.disconnectAttr(plug, destPlug)
                disconnected.append((plug, destPlug, lockState))
            except:
                if verbose:
                    raise RuntimeWarning('[unPlug] Unable to disconnect {0} from {1}'.format(plug, destPlug))

    return disconnected


def savePlugConnections(plug, side=0, force=True, verbose=False):
    '''
    Save the uptream and/or downstream connections of a plug
    '''
    dest = (side == 1 or side == 2)
    source = (side == 0 or side == 2)

    disconnected = unPlug(plug, source, dest, force, verbose)

    return disconnected


def restoreConnections(plugs, verbose=False):
    '''
    Restore the connections previoulsy saved by function savePlugConnections
    '''
    restored = 0
    plugNb = len(plugs)
    for i in xrange(0, plugNb):
        try:
            if safeConnectAttr(plugs[i][0], plugs[i][1], plugs[i][2]):
                if verbose:
                    print('[restoreConnections] Restored connection from {0} to {1}'.format(plugs[i], plugs[i + 1]))
                restored += 1
            elif verbose:
                raise RuntimeWarning('[restoreConnections] Problem restoring connection {0} to {1}'.format(plugs[i], plugs[i + 1]))
        except:
            raise

    if restored != plugNb:
        raise RuntimeWarning('[restoreConnections] All connections could not be restored, you might use Undo to revert to a previous state')

    return restored


def safeDisconnectAttr(source, destination):
    """
    """
    success = False
    if isPlugConnectable(source, 0) and isPlugConnectable(destination, 1) and cmds.isConnected(source, destination, iuc=True):
        nodeDest = nodeFromPlug(destination)
        locked = False
        if cmds.getAttr(destination, lock=True):
            if cmds.referenceQuery(nodeDest, isNodeReferenced=True) or cmds.lockNode(nodeDest, query=True)[0]:
                raise RuntimeError('[safeDisconnectAttr] Destination {0} is locked and is from a reference file or on a locked node'.format(destination))
            else:
                cmds.setAttr(destination, lock=False)
                locked = True

        try:
            cmds.disconnectAttr(source, destination)
            cmds.setAttr(destination, lock=locked)
            success = True
        except:
            raise

    else:
        raise ValueError('[safeDisconnectAttr] source {0} and/or destination {1} are not respectively connectable as destination and source, or are not connected'.format(source, destination))

    return success


def safeConnectAttr(source, destination, lockState=False):
    '''
    safely connect two attributes by doing all the necessary checks before the connection
    '''
    success = False
    if isPlugConnectable(source, 0) and isPlugConnectable(destination, 1):
        if not cmds.isConnected(source, destination, ignoreUnitConversion=True):
            destNode = destination.split('.')[0]
            try:
                unlocked = True
                if cmds.getAttr(destination, lock=True):
                    if not cmds.referenceQuery(destNode, isNodeReferenced=True) and not cmds.lockNode(destNode, query=True)[0]:
                        cmds.setAttr(destination, lock=False)
                    else:
                        unlocked = False
                if unlocked:
                    cmds.connectAttr(source, destination, force=True)
                    if lockState:
                        if not cmds.referenceQuery(destNode, isNodeReferenced=True) and not cmds.lockNode(destNode, query=True)[0]:
                            cmds.setAttr(destination, lock=True)

                    success = True
            except:
                raise RuntimeError('[safeConnectAttr] Problem during the connection of {0} to {1}'.format(source, destination))
    else:
        raise ValueError('[safeConnectAttr] source {0} and/or destination {1} are not respectively connectable as destination and source'.format(source, destination))

    return success


def isPlugConnectable(plug, side):
    '''
    Check if a plug is connectable as source (side = 0) or as destination (side = 1)
    '''
    isPlugConnectable = False
    if cmds.objExists(plug):
        listConnectableReadable = cmds.listAttr(plug, c=True, r=True) or []
        listConnectableWritable = cmds.listAttr(plug, c=True, w=True) or []

        connectableAsSource = len(listConnectableReadable) > 0
        connectableAsDest = len(listConnectableWritable) > 0

        if side:
            isPlugConnectable = connectableAsDest
        else:
            isPlugConnectable = connectableAsSource

    return isPlugConnectable


def isAttributeLocked(node, attribute):
    '''
    '''
    isLocked = False
    if cmds.objExists(node) and cmds.attributeQuery(attribute, n=node, exists=True):
        plug = '{0}.{1}'.format(node, attribute)
        isLocked = cmds.getAttr(plug, lock=True)

    return isLocked


def isAttributeLockable(node, attribute):
    '''
    '''
    isAttributeLockable = True
    if cmds.objExists(node) and cmds.attributeQuery(attribute, n=node, exists=True):
        isAttributeLockable = not (cmds.referenceQuery(node, isNodeReferenced=True) or cmds.lockNode(node, query=True)[0])

    return isAttributeLockable


def isAttributeUnLockable(node, attribute):
    '''
    '''
    isAttributeUnLockable = True
    if cmds.objExists(node) and cmds.attributeQuery(attribute, n=node, exists=True):
        isAttributeUnLockable = not (cmds.referenceQuery(node, isNodeReferenced=True) or cmds.lockNode(node, query=True)[0])

    return isAttributeUnLockable


def isAttributeHidable(node, attribute):
    '''
    '''
    isAttributeHidable = True
    if cmds.objExists(node) and cmds.attributeQuery(attribute, n=node, exists=True):
        isAttributeHidable = not (cmds.referenceQuery(node, isNodeReferenced=True) or cmds.lockNode(node, query=True)[0])

    return isAttributeHidable


def isAttributeUnhidable(node, attribute):
    '''
    '''
    isAttributeUnhidable = True
    if cmds.objExists(node) and cmds.attributeQuery(attribute, n=node, exists=True):
        isAttributeUnhidable = not (cmds.referenceQuery(node, isNodeReferenced=True) or cmds.lockNode(node, query=True)[0])

    return isAttributeUnhidable


def isAttributeChannelBoxable(node, attribute):
    '''
    '''
    isAttributeChannelBoxable = True
    if cmds.objExists(node) and cmds.attributeQuery(attribute, n=node, exists=True):
        isAttributeChannelBoxable = not (cmds.referenceQuery(node, isNodeReferenced=True) or cmds.lockNode(node, query=True)[0])

    return isAttributeChannelBoxable


def lockAttributes(node, *attributes):
    '''
    '''
    attributes = genericTools.convertListArgs(attributes)
    attrs = []
    if cmds.objExists(node):
        for at in attributes:
            if cmds.attributeQuery(at, n=node, exists=True):
                if isAttributeLockable(node, at):
                    plug = ('{0}.{1}'.format(node, at))
                    try:
                        cmds.setAttr(plug, lock=True)
                        attrs.append(at)
                    except:
                        cmds.warning('[lockAttributes] plug {0} can not be locked'.format(plug))
                        pass
    return attrs


def unlockAttributes(node, *attributes):
    '''
    '''
    attributes = genericTools.convertListArgs(attributes)
    attrs = []
    if cmds.objExists(node):
        for at in attributes:
            if cmds.attributeQuery(at, n=node, exists=True):
                if isAttributeUnLockable(node, at):
                    plug = ('{0}.{1}'.format(node, at))
                    try:
                        cmds.setAttr(plug, lock=False)
                        attrs.append(at)
                    except:
                        cmds.warning('[unlockAttributes] plug {0} can not be unlocked'.format(plug))
                        pass
    return attrs


def lockAllAttributes(node):
    '''
    Lock all the visible attributes of the node
    '''
    plugs = []
    toLockAttrs = cmds.listAttr(node, k=True, v=True) or []
    for at in toLockAttrs:
        plug = ('{0}.{1}'.format(node, at))
        try:
            cmds.setAttr(plug, lock=True)
            plugs.append(plug)
        except:
            continue

    return plugs


def unlockAllAttributes(node):
    '''
    unlock all the locked attributes of the node
    '''
    plugs = []
    lockedAttrs = cmds.listAttr(node, locked=True) or []
    for at in lockedAttrs:
        plug = ('{0}.{1}'.format(node, at))
        try:
            cmds.setAttr(plug, lock=False)
            plugs.append(plug)
        except:
            continue

    return plugs


def hideAttributes(node, *attributes):
    '''
    '''
    attributes = genericTools.convertListArgs(attributes)
    attrs = []
    if cmds.objExists(node):
        for at in attributes:
            if cmds.attributeQuery(at, n=node, exists=True):
                if isAttributeHidable(node, at):
                    plug = ('{0}.{1}'.format(node, at))
                    try:
                        cmds.setAttr(plug, keyable=False)
                        attrs.append(at)
                    except:
                        cmds.warning('[hideAttributes] plug {0} can not be hiden'.format(plug))
                        pass
    return attrs


def channelBoxAttributes(node, *attributes):
    '''
    '''
    attributes = genericTools.convertListArgs(attributes)
    attrs = []
    if cmds.objExists(node):
        for at in attributes:
            if cmds.attributeQuery(at, n=node, exists=True):
                if isAttributeChannelBoxable(node, at):
                    plug = ('{0}.{1}'.format(node, at))
                    try:
                        cmds.setAttr(plug, cb=True)
                        attrs.append(at)
                    except:
                        cmds.warning('[channelBoxAttributes] plug {0} can not be channelBoxed'.format(plug))
                        pass
    return attrs


def deleteAllUserDefinedAttributes(node):
    '''
    Delete all the user defined attributes
    '''
    plugs = []
    ud = cmds.listAttr(node, ud=True) or []
    for at in ud:
        try:
            if cmds.attributeQuery(at, n=node, exists=True):
                plug = ('{0}.{1}'.format(node, at))
                cmds.setAttr(plug, lock=False)
                cmds.deleteAttr(plug)
                plugs.append(plug)
        except:
            continue

    return plugs


def attributeRoot(attribute):
    '''Procedure attributeRoot return the root attribute from an attribute.
    @type attribute: string
    @param attribute: The attribute's name
    @rtype: string
    @return: The root attribute name
    '''
    root = ''
    tok = attribute.split('.')
    if len(tok):
        root = tok[0]

    return root


def getAttributePath(nodeOrType, attr, expandMulti):
    '''Procedure getAttributePath return the complete attribute hierarchy.
    @type nodeOrType: string
    @param nodeOrType: The node's name
    @type attr: string
    @param attr: The attribute's name to test
    @type expandMulti: boolean
    @param attr: If True a path is generated for each occurence of a multi
    @rtype: list
    @return: The complete attribute path
    '''
    attributePath = []

    node = ''
    typ = ''

    if(cmds.objExists(nodeOrType)):
        node = nodeOrType
    else:
        typ = nodeOrType

    if not checkNodeAttribute(nodeOrType, attr):
        return attributePath  # The supplied attribute is already a full path attribute e.g: pointConstraint.constraintTranslate.constrainteTranslateX

    if (node != '') and isAttributeAlias(node, attr):
        attributePath = [attr]  # The supplied attribute is an alias and the complete path indeed is the alias name
        return attributePath

    residualAttribute = attr
    attributePassedPath = attr.split('.')
    attributeBasePath = []
    attrBase = ''
    for attributePassed in attributePassedPath:
        curAttrBase = baseAttributeName(attributePassed)
        attributeBasePath.append(curAttrBase)
        if(attrBase == ''):
            attrBase = curAttrBase
        else:
            attrBase += ('.' + curAttrBase)

    attributePassedRoot = attributeRoot(attr)
    attributePassedRootBase = baseAttributeName(attributePassedRoot)
    # attributePassedLeaf = attributeLeaf(attr)
    # attributeLeafBase = baseAttributeName(attributePassedLeaf)

    if(expandMulti and (node == '')):
        print('[getAttributePath] The expand multi attributes option only works on specific object nodes, not generic types')
        return attributePath

    attrParents = [attributePassedRootBase]
    attributePath = [residualAttribute]

    basePathList = []

    # On récupère le path 'non expanded'
    # (base names des attributes, .target pour .target[0]

    while len(attrParents):
        curAttr = attrParents[0]
        if node != '':
            try:
                attrParents = cmds.attributeQuery(curAttr, node=node, listParent=True) or []
            except:
                print('[getAttributePath] Unexpected problem on attributeQuery command')
        elif not expandMulti:
            try:
                attrParents = cmds.attributeQuery(curAttr, type=typ, listParent=True) or []
            except:
                print('[getAttributePath] Unexpected problem on attributeQuery command')

        if len(attrParents):
            basePathList.append(attrParents[0])
            attributePath[0] = attrParents[0] + '.' + attributePath[0]

    del attributePath[:]

    basePathList.reverse()  # Reverse la liste in place

    # basePathList.extend(attributePassedPath)
    attributePassedPath = basePathList + attributePassedPath
    # basePathList.extend(attributeBasePath)
    attributeBasePath = basePathList + attributeBasePath

    if expandMulti:
        # on expande successivement les parents en partant
        # de la racine, ensuite quand on arrive aux attributs
        # passé en paramètre, soit
        # Ils ne comportent pas d'index et on les expand
        # Ils comportent un index et on ne garde que les path précedement trouvés qui
        # présentent une occurrence de l'attribut pour cet index
        # print ('len attributePassedPath: %d' % (len(attributePassedPath)))
        for i in range(len(attributePassedPath)):
            curAttr = attributePassedPath[i]
            curBaseAttr = attributeBasePath[i]
            newPath = []

            # print ('Processing %s' % curAttr)
            # print ('Base : %s' % curBaseAttr)

            del newPath[:]

            if len(attributePath) == 0:
                if curAttr == curBaseAttr and cmds.attributeQuery(curBaseAttr, node=node, multi=True):
                    newPath = cmds.listAttr((node + '.' + curAttr), multi=True, string=curBaseAttr)
                else:
                    newPath.append(curAttr)
            else:
                # print('attributePath: ' + (' '.join(attributePath)))
                for j in range(len(attributePath)):
                    subPath = []
                    del subPath[:]

                    # On n'expand pas le dernier attribut
                    #
                    # print('Processing path %d: %s' % (j, attributePath[j]))

                    curBasePath = attributePath[j] + '.' + curBaseAttr
                    if((curAttr == curBaseAttr) and (i != (len(attributePassedPath) - 1)) and (cmds.attributeQuery(curBaseAttr, node=node, multi=True))):
                        subPath = cmds.listAttr((node + '.' + curBasePath), multi=True, string=curBaseAttr)
                    elif(curAttr != curBaseAttr):
                        indexToMatch = attributeIndexFromPlug(curAttr, curBaseAttr)
                        # print ('Looking to match index: %d' % indexToMatch)
                        allElements = cmds.listAttr((node + '.' + curBasePath), multi=True, string=curBaseAttr)
                        for curElement in allElements:
                            index = attributeIndexFromPlug(curElement, curBaseAttr)
                            if(index == indexToMatch):
                                subPath[0] = curElement
                                break
                    else:
                        # print('len attributePath:%d , j:%d' % (len(attributePath), j))
                        # print('attributePath[j]: %s' % attributePath[j])
                        # print('curAttr: %s' % curAttr)
                        # print('subPath[0]: %s' % subPath[0])
                        subPath.append(attributePath[j] + '.' + curAttr)

                    newPath.extend(subPath)

            attributePath = newPath
    else:
        attributePath.append(attributeBasePath[0])
        for i in range(1, len(attributeBasePath)):
            attributePath[0] = (attributePath[0] + '.' + attributeBasePath[i])

    return attributePath


def expandPlug(plug, below, verbose=False):
    """
    Retreive the complete plug from partial plug
    :param plug: The plug
    :param below: If we expand below the supplied plug
    :param verbose: debug info
    """
    expandedPlug = []

    node = nodeFromPlug(plug)
    attribute = attributeFromPlug(plug)

    expandedAttr = expandAttribute(node, attribute, below, verbose)

    for attr in expandedAttr:
        expandedPlug.append(node + '.' + attr)

    return expandedPlug


def getPlugLeaves(plug, verbose=False):
    """
    Retreive the leaves of a compound plug
    :param plug: The compound plug
    :param verbose: Debug infos
    """
    leaves = []
    if checkPlug(plug):
        branch = expandPlug(plug, True, verbose)
        children = []
        if len(branch):
            for curPlug in branch:
                del children[:]
                children = expandPlug(curPlug, True, verbose)
                if not children or (len(children) == 1 and children[0] == curPlug):
                    leaves.append(curPlug)
        else:
            leaves = plug
    elif verbose:
        cmds.warning('[getPlugLeaves] plug {0} does not exist'.format(plug))

    return leaves


def expandAttribute(node, attribute, below, verbose=False):
    '''Procedure expandAttribute return the attributes for all the occurences where a plug exists.
    @type node: string
    @param node: The node's name
    @type attribute: string
    @param attribute: The attribute's name
    @type below: boolean
    @param below: If True, the occurences are enlarge with the descendant attributes
    @rtype: list
    @return: The found attributes
    '''
    plugElements = []
    attrPath = []
    expandMulti = True

    if cmds.objExists(node):
        attrPath = getAttributePath(node, attribute, expandMulti)

    for path in attrPath:
        pathElements = []
        if below:
            pathElements = cmds.listAttr((node + '.' + path), multi=True)
        else:
            pathElements = cmds.listAttr((node + '.' + path), multi=True, string=baseAttributeName(attribute))
        plugElements.extend(pathElements)  # Concatenate the result

    return plugElements


def checkNodeAttribute(nodeOrType, attr):
    '''Procedure checkNodeAttribute test if an attribute name is valid for the supplied node.
    @type nodeOrType: string
    @param nodeOrType: The node's name
    @type attr: string
    @param attr: The attribute's name to test
    @rtype: boolean
    @return: True if the passed attribute is a valid attribute name for the supplied node
    '''
    checkSuccess = False

    attributePassedPath = attr.split('.')
    attributeBasePath = []
    attrBase = ''

    # Attention il peut y avoir des 'trous' dans le path, ex: constraint.target[0].targetRotateX.
    #
    for attributePassed in attributePassedPath:
        curAttrBase = baseAttributeName(attributePassed)
        attributeBasePath.append(curAttrBase)
        if(attrBase == ''):
            attrBase = curAttrBase
        else:
            attrBase += ('.' + curAttrBase)

    node = ''
    typ = ''

    if(cmds.objExists(nodeOrType)):
        node = nodeOrType
    else:
        typ = nodeOrType

    # vérifie la validité des attributs passé en paramétre
    #
    if(node != ''):
        # Existence des attributs
        # Support des Alias
        #
        checkSuccess = isAttributeAlias(node, attr)
        if(not checkSuccess):
            try:
                checkSuccess = cmds.attributeQuery(attrBase, node=node, exists=True)
            except TypeError:
                print('[checkNodeAttribute] Unexpected problem on attributeQuery command')
            # Voir pour un attribut sur la shape
            #
            if(not checkSuccess):
                shapes = cmds.listRelatives(node, shapes=True) or []  # Renvoie une liste vide plutot que renvoyer NoneType afin de ne pas vautrer le for loop
                for shape in shapes:
                    try:
                        checkSuccess = cmds.attributeQuery(attrBase, node=shape, exists=True)
                        if(checkSuccess):
                            break
                    except TypeError:
                        print('[checkNodeAttribute] Unexpected problem on attributeQuery command')

            if(not checkSuccess):
                childList = [attributeBasePath[0]]
                checkSuccess = True
                for i in range(len(attributeBasePath)):
                    if(not checkSuccess):
                        break
                    attrBase = attributeBasePath[i]
                    nextBase = ''
                    if i < (len(attributeBasePath) - 1):
                        nextBase = attributeBasePath[i + 1]

#                    print ('Checking for %s, nextBase (%s)' % (attrBase, nextBase))
#                    print ('\tChild list');
#                    for child in childList:
#                        print('\t\t%s' % child)

                    checkSuccess = False
                    while(len(childList) and not checkSuccess and not ((nextBase != '') and childList.count(nextBase))):
                        if(childList.count(attrBase)):
                            checkSuccess = True
                        else:
                            grandChildList = []
                            del grandChildList[:]  # Clear the list
                            for child in childList:
                                grandChildList.extend(cmds.attributeQuery(child, node=node, listChildren=True))  # Concatenate the result of attributeQuery in grandChildList
                            childList = grandChildList

                    if checkSuccess:
                        try:
                            checkSuccess = cmds.attributeQuery(attrBase, node=node, exists=True)
                            if(checkSuccess):
                                childList = cmds.attributeQuery(attrBase, node=node, listChildren=True)
                        except TypeError:
                            print('[checkNodeAttribute] Unexpected problem on attributeQuery command')
                # end for loop
        if checkSuccess:
            # Si des attributs sont passé avec une indication
            # d'index, on vérifie qu'il s'agit bien de multi attributs

            for i in range(len(attributePassedPath)):
                if(checkSuccess):
                    # print('checking %s to %s\n' % (attributePassedPath[i], attributeBasePath[i]))
                    if(attributePassedPath[i] != attributeBasePath[i]):
                        # print ('checking wether %s is a multi\n' % attributeBasePath[i])
                        if not cmds.attributeQuery(attributeBasePath[i], node=node, multi=True):
                            checkSuccess = False
            # end for loop
        # end if
    else:  # sinon c'est un type, mais ce type existe-t-il ?
        try:
            cmds.ls(type=typ)
            checkSuccess = True
            childList = [attributeBasePath[0]]
            for i in range(len(attributeBasePath)):
                if(checkSuccess):
                    attrBase = attributeBasePath[i]
                    nextBase = ''
                    if i < (len(attributeBasePath) - 1):
                        nextBase = attributeBasePath[i + 1]
                    checkSuccess = False
                    while len(childList) and not checkSuccess and not ((nextBase != '') and childList.count(nextBase)):
                        if(childList.count(attrBase)):
                            checkSuccess = True
                        else:
                            grandChildList = []
                            del grandChildList[:]
                            for child in childList:
                                grandChildList.expend(cmds.attributeQuery(child, type=typ, listChildren=True))
                            childList = grandChildList
                    # end while
                    if(checkSuccess):
                        try:
                            checkSuccess = cmds.attributeQuery(attrBase, type=typ, exists=True)
                        finally:
                            if checkSuccess:
                                childList = cmds.attributeQuery(attrBase, type=typ, listChildren=True)
                    # end if
            # end for loop
            if checkSuccess:
                for i in range(len(attributePassedPath)):
                    if checkSuccess:
                        if attributePassedPath[i] != attributeBasePath[i]:
                            checkSuccess = False
            # end if
        except:
            checkSuccess = False

    return checkSuccess


def checkPlug(plug):
    """Check the existance and the validity of a plug
    :param unicode plug: the to test
    :rtyp: boolean
    """
    result = False
    if plug:
        attribute = attributeFromPlug(plug)
        node = nodeFromPlug(plug)

        result = (cmds.objExists(plug) and checkNodeAttribute(node, attribute))

    return result


def isMultiIndexExists(plug):
    '''
    Check if the multi indices are valids
    '''
    exists = True
    node = nodeFromPlug(plug)
    if not cmds.objExists(node):
        cmds.error('[isMultiIndexExits] node {0} does not exist'.format(node))

    attribute = attributeFromPlug(plug)
    attributePath = baseAttributePath(attribute)
    if checkNodeAttribute(node, attributePath):
        attributes = attributePath.split('.')
        multiAttributes = cmds.attributeInfo(node, multi=True)
        partialPlug = node
        for attribute in attributes:
            if attribute not in multiAttributes:
                continue
            index = attributeIndexFromPlug(plug, attribute)
            partialPlug += '.{0}'.format(attribute)
            indices = cmds.getAttr(partialPlug, multiIndices=True)
            if index in indices:
                partialPlug += '[{0}]'.format(index)
            else:
                exists = False
                break
    else:
        exists = False

    return exists


def selectedChannelBoxPlugs():
    """Method to retreive the plugs selected in the channelBox
    :return plugs
    :rtyp: list
    """
    return mel.eval('selectedChannelBoxPlugs();')


def selectChannelBoxConnections(side=1):
    """
    Select the input or output connections of the selected channel box plug
    :param side: 0 input 1 ouput
    :TODO solve the problem of a connection to a double3
    """
    cx = []
    plugs = selectedChannelBoxPlugs()
    if plugs:
        for plug in plugs:
            if side == 0:
                # cx.extend(cmds.listConnections(plug, s=True, d=False, sh=True, c=True) or [])
                cx.extend(cmds.listConnections(plug, s=True, d=False, sh=True) or [])
            elif side == 1:
                # cx.extend(cmds.listConnections(plug, s=False, d=True, sh=True, c=True) or [])
                cx.extend(cmds.listConnections(plug, s=False, d=True, sh=True) or [])

        if cx:
            cmds.select(cx)

    if cx:
        cmds.select(cx)


def createDynAttrs(attributesNode, attrsList):
    """
    Create all the necessary attributes
    :param attributesNode: Where the attrs are created
    :param attrsList: The attrs 's list
    :return: success
    """
    success = True
    if cmds.objExists(attributesNode):
        for attr in attrsList:
            if not cmds.attributeQuery(attr['longName'], node=attributesNode, exists=True):
                try:
                    cmds.addAttr(attributesNode, **attr)
                except:
                    raise

    return success


def resetChannelBoxAttributesToDefault():
    """
    Reset the selected Maya attributes to their default value
    """
    success = True
    plugs = selectedChannelBoxPlugs()
    if len(plugs):
        isAutoKeyframe = cmds.autoKeyframe(query=True, state=True)
        if isAutoKeyframe:
            cmds.autoKeyframe(state=(not isAutoKeyframe))  # to avoid auto key setting during pose reset
            cmds.warning('[resetChannelBoxAttributesToDefault] AutoKeyframe as been disable !!!')

        for plug in plugs:
            node = nodeFromPlug(plug)
            attr = attributeFromPlug(plug)
            defaultValues = cmds.attributeQuery(attr, n=node, listDefault=True)
            defaultValue = defaultValues[0]
            if cmds.getAttr(plug, se=True):
                try:
                    cmds.setAttr(plug, defaultValue)
                except:
                    success *= False

        if isAutoKeyframe:
            cmds.autoKeyframe(state=isAutoKeyframe)  # restore the auto key state
            cmds.warning('[resetChannelBoxAttributesToDefault] AutoKeyframe as been enable again !!!')
    else:
        cmds.warning('[resetChannelBoxAttributesToDefault] No attributes selected in the channelBox')
        success = False

    return success


def setChannelBoxAttributesCurrentValueToDefault():
    """
    Set the current value of the selected attributes as their default value
    """
    success = True
    plugs = selectedChannelBoxPlugs()
    if len(plugs):
        for plug in plugs:
            success *= setPlugValueToDefault(plug)
    else:
        success = False

    return success


def setPlugValueToDefault(plug):
    """
    Set the current value of the plug as its default value
    :param plug: The Maya plug
    """
    success = True
    if checkPlug(plug):
        node = nodeFromPlug(plug)
        attribute = cmds.attributeName(plug, long=True)
        scalarAttributes = cmds.listAttr(node, scalar=True) or []
        if isDynamicAttribute(node, attribute) and attribute in scalarAttributes:
            try:
                value = cmds.getAttr(plug, silent=True)
                cmds.addAttr(plug, edit=True, dv=value)
            except:
                success *= False
        else:
            cmds.error('[setPlugValueToDefault] Attribute "{0}" is not a dynamic attribute'.format(attribute))
    else:
        success = False

    return success


