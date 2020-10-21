# -*- coding: utf-8 -*-
'''
Created on 9 sept. 2014

@author: ogeorges
'''
from collections import OrderedDict
import json
from maya.api.OpenMaya import MGlobal, MPoint
import os.path

from uas.common.ui.qt_abstraction import QProgressBar

import maya.cmds as cmds
import dagLib, dgLib, meshLib, attributeLib, nameLib, mathLib
from decorators import time_usage
from series.llc.maya.setup.rig_S3.rigFacial import genericTools


__author__ = "Olivier Georges"
__copyright__ = "Copyright (C) 2014 - UBISOFT MOTION PICTURES"
__maintainer__ = "Olivier Georges"
__email__ = "olivier.georges@ubisoft.com"
__status__ = "Alpha 0.1"
__refactor_date__ = 20180616
__refactor_author__ = "Juline"


@time_usage
def getInfluencedPoints(joint, skinCluster, useWeightThreshold=False, weightThreshold=0.01):
    """
    get the index of the points on the skinCluster influenced by joint under weight threshold
    :param joint: The influence joint
    :param skinCluster: the skinCluster
    :param weightThreshold: The threshold
    """
    points = []
    deformedGeometries = cmds.skinCluster(skinCluster, query=True, geometry=True) or []
    if not deformedGeometries:
        cmds.error('[getInfluencedPoints] No deformed geometries found for the supplied skinCluster {0}'.format(skinCluster))

    currentSelection = cmds.ls(sl=True) or []  # The following command modify the current selection, thank you Autodesk
    cmds.select(cl=True)
    cmds.skinCluster(skinCluster, edit=True, selectInfluenceVerts=joint) or []
    if cmds.filterExpand(ex=True, sm=[28, 31, 36, 46, 47]):
        selectInfluenceVerts = cmds.ls(sl=True, fl=True)
        if useWeightThreshold:
            for point in selectInfluenceVerts:
                weight = cmds.skinPercent(skinCluster, point, transform=joint, query=True)
                if weight > weightThreshold:
                    points.append(point)
        else:
            points = selectInfluenceVerts

    if currentSelection:
        cmds.select(currentSelection)

    return points


def removeUnusedForSkin(skinCluster, verbose=False):
    '''
    Remove the unused influences from a skinCluster
    '''
    removeCount = 0
    infls = cmds.skinCluster(skinCluster, q=True, inf=True)
    wtinfs = cmds.skinCluster(skinCluster, q=True, wi=True)
    # Set skinCluster to HasNoEffect so it won't process after each removal
    #
    nodeState = cmds.getAttr('{0}.nodeState'.format(skinCluster))
    cmds.setAttr('{0}.nodeState'.format(skinCluster), 1)
    for infl in infls:
        if infl not in wtinfs:
            try:
                cmds.skinCluster(skinCluster, edit=True, ri=infl)
                removeCount += 1
                if verbose:
                    print('// Remove influence {0} from skinCluster {1} //'.format(infl, skinCluster))
            except:
                pass

    # restore the old node state
    #
    cmds.setAttr('{0}.nodeState'.format(skinCluster), nodeState)

    return removeCount


def doFastCopySkinOneToMany():
    """
    Interactive version of fastCopySkinOneToMany
    """
    newSknClusters = []
    sel = cmds.ls(sl=True) or []
    if len(sel) > 1:
        sourceShape = dagLib.getFirstShape(sel[0])
        if dagLib.isDeformable(sourceShape):
            destinations = []
            for i in xrange(1, len(sel)):
                destinationShape = dagLib.getFirstShape(sel[i])
                if dagLib.isDeformable(destinationShape):
                    destinations.append(destinationShape)

            newSknClusters = fastCopySkinOneToMany(sourceShape, destinations, srfAssociation='closestPoint', infAssociation=['label', 'closestJoint', 'oneToOne', 'name', 'closestBone'])

    return newSknClusters


def fastCopySkinOneToMany(source, destinations, srfAssociation='closestPoint', infAssociation=['label', 'closestJoint', 'oneToOne', 'name', 'closestBone']):
    """
    Copy skinCluster weights from one source to multi destination
    :param source: source skinned object
    :param destinations: destinations objects to copy the source skinCluster to
    :param srfAssociation: How the source and dest surface are associated "closestPoint", "rayCast", or "closestComponent"
    :param infAssociation: how the joints are associated "closestJoint", "closestBone", "label", "name", "oneToOne"
    """
    validSurfaceAssociation = ['closestPoint', 'rayCast', 'closestComponent']
    validInfluenceAssociation = ['closestJoint', 'closestBone', 'label', 'name', 'oneToOne']

    sourceShape, skinClusterSource = None, None
    if cmds.objExists(source):
        sourceShape = dagLib.getFirstShape(source)
        if dagLib.isDeformable(sourceShape):
            skinClusterSource = dgLib.getPrunedFirstTypedConnected('skinCluster', sourceShape, returnPlug=False, source=True, destination=False, pruneType='dagNode', depth=-1, verbose=False)
        else:
            raise ValueError('[fastCopySkinOneToMany] The source shape is not deformable')
    else:
        raise ValueError('[fastCopySkinOneToMany] The source object does not exist')

    if not genericTools.isIterable(destinations):
        if isinstance(destinations, basestring):
            if not cmds.objExists(destinations):
                raise ValueError('[fastCopySkinOneToMany] Invalid parameter for destinations supplied')
            else:
                destinations = [destinations]
        else:
            raise ValueError('[fastCopySkinOneToMany] Invalid parameter for destinations supplied')
    else:
        temp = [dest for dest in destinations if isinstance(dest, basestring) and cmds.objExists(dest)]
        if temp:
            destinations = temp

    if srfAssociation not in validSurfaceAssociation:
        raise ValueError('[fastCopySkinOneToMany] Invalid parameter for surface association supplied')

    if not genericTools.isIterable(infAssociation):
        if isinstance(infAssociation, basestring):
            if infAssociation not in validInfluenceAssociation:
                raise ValueError('[fastCopySkinOneToMany] Invalid parameter for influence association supplied')
        else:
            raise ValueError('[fastCopySkinOneToMany] Invalid parameter for influence association supplied')
    else:
        temp = [infAss for infAss in infAssociation if isinstance(infAss, basestring) and infAss in validInfluenceAssociation]
        if temp:
            infAssociation = temp

    newSknClusters = []
    if destinations:
        sourceInfls = cmds.skinCluster(skinClusterSource, query=True, inf=True) or []
        for destination in destinations:
            destinationShape = dagLib.getFirstShape(destination)
            if dagLib.isDeformable(destinationShape):
                skinClusterDestination = dgLib.getPrunedFirstTypedConnected('skinCluster', destinationShape, returnPlug=False, source=True, destination=False, pruneType='dagNode', depth=-1, verbose=False)
                if not cmds.objExists(skinClusterDestination):
                    skinClusterDestination = cmds.skinCluster(sourceInfls, destinationShape, tsb=True)[0]
                    newSknClusters.append(skinClusterDestination)
                # ===============================================================
                # I prefer to avoid the automatic add of influence for this version. If a skinCluster already exists, I suppose the user knows how to transfert the weights, and will set the desired options
                # else:
                #     destInfls = cmds.skinCluster(skinClusterDestination, query=True, inf=True) or []
                #     inflsToAdd = list(set(sourceInfls) - set(destInfls))
                #     cmds.skinCluster(skinClusterDestination, edit=True, addInfluence=inflsToAdd)
                # ===============================================================

                cmds.copySkinWeights(sourceSkin=skinClusterSource, destinationSkin=skinClusterDestination,
                                     smooth=True, noMirror=True,
                                     surfaceAssociation=srfAssociation, influenceAssociation=infAssociation)

    return newSknClusters


def mirrorWeights(skinObject, axe='-x', verbose=False):
    '''
    NOT WORKING!
    '''
    validAxes = ['-x', '+x']
    if axe not in validAxes:
        raise ValueError('[mirrorjointWeights] Invalid axe supplied {0}'.format(axe))

    if not cmds.objExists(skinObject):
        raise ValueError('[mirrorjointWeights] Supplied object {0} does not exist'.format(skinObject))

    skinObjectShape = dagLib.getFirstShape(skinObject)
    if not dagLib.isDeformable(skinObjectShape):
        raise ValueError('[mirrorjointWeights] The shape of object {0} is not deformable'.format(skinObjectShape))

    if not dagLib.isAMesh(skinObjectShape):
        raise ValueError('[mirrorjointWeights] The shape of object {0} is not a polygonal mesh'.format(skinObjectShape))

    skinCluster = dgLib.getPrunedFirstTypedConnected('skinCluster', skinObjectShape)
    if not cmds.objExists(skinCluster):
        raise ValueError('[mirrorjointWeights] Unable to find a skinCluster upstream the shape {0}'.format(skinObjectShape))

    # unLock the influence weights
    #
    influences = cmds.skinCluster(skinCluster, query=True, influence=True) or []
    for influence in influences:
        cmds.setAttr('{0}.lockInfluenceWeights'.format(influence), False)

    normalizeWeightsMode = cmds.getAttr('{0}.normalizeWeights'.format(skinCluster))
    cmds.setAttr('{0}.normalizeWeights'.format(skinCluster), 0)  # Set normalization to None
    mirrorMap = meshLib.buildMirrorMap(skinObjectShape, axe=axe)
    reverseMirrorMap = {}
    for index in mirrorMap:
        mirrorIndex = mirrorMap[index]
        reverseMirrorMap[mirrorIndex] = index

    for influence in influences:
        if verbose:
            print('Source Influence: {0}:'.format(influence))
        cmds.skinCluster(skinCluster, e=True, selectInfluenceVerts=influence)
        influencedVerts = cmds.filterExpand(ex=True, sm=31) or []
        if not influencedVerts:
            continue
        locationSuffix = nameLib.NameParser(influence).getNameSuffix()
        if axe == '-x' and (locationSuffix != 'L' and locationSuffix != 'L'):
            continue
        elif axe == '+x' and (locationSuffix != 'R' and locationSuffix != 'R'):
            continue
        # Search for a mirror influence
        #
        separator = nameLib.NameParser.getTokensSeparator()
        inverseLocationSuffix = nameLib.inverseLocationSuffix(locationSuffix)
        mirrorInfluence = influence.replace((separator + locationSuffix), (separator + inverseLocationSuffix))
        if not cmds.objExists(mirrorInfluence):
            mirrorInfluence = influence

        if verbose:
            print('Destination Influence: {0}:'.format(mirrorInfluence))

        for influencedVert in influencedVerts:
            obj = attributeLib.nodeFromPlug(influencedVert)
            idx = attributeLib.attributeIndexFromPlug(influencedVert, 'vtx')
            if verbose:
                print('Source index: {0}:'.format(idx))
            if idx in mirrorMap:
                mirrorIdx = mirrorMap[idx]
            elif idx in reverseMirrorMap:
                mirrorIdx = reverseMirrorMap[idx]
            else:
                raise RuntimeError('[mirrorJointWeights] Unable to find the mirror component')

            if verbose:
                print('Dest index: {0}:'.format(mirrorIdx))

            mirrorInfluencedVert = '{0}.vtx[{1}]'.format(obj, mirrorIdx)
            cmds.skinPercent(skinCluster, mirrorInfluencedVert, pruneWeights=100, normalize=False)
            # transforms = cmds.skinPercent(skinCluster, influencedVert, query=True, ignoreBelow=1e-6, transform=None)  # Use None and not True, so the command does not try to find a joint named True
            # values = cmds.skinPercent(skinCluster, influencedVert, query=True, ignoreBelow=1e-6, value=True)
            # if verbose:
            #     print('Pair transform/values: {0}'.format(zip(transforms, values)))
            value = cmds.skinPercent(skinCluster, influencedVert, query=True, ignoreBelow=1e-6, transform=influence)
            cmds.skinPercent(skinCluster, mirrorInfluencedVert, transformValue=[mirrorInfluence, value])

    # Now normalization
    #
    skinVertices = cmds.ls('{0}.vtx[*]'.format(skinObject), fl=True)
    for skinVertice in skinVertices:
        transforms = cmds.skinPercent(skinCluster, skinVertice, query=True, ignoreBelow=1e-6, transform=None)  # Use None and not True, so the command does not try to find a joint named True
        values = cmds.skinPercent(skinCluster, skinVertice, query=True, ignoreBelow=1e-6, value=True)
        if verbose:
            print('Pair transform/values before Norm: {0}'.format(zip(transforms, values)))
        valuesSum = .0
        for value in values:
            valuesSum += value

        norm = 1.0
        if valuesSum != .0:
            for i, value in enumerate(values):
                value *= (norm / valuesSum)
                sum += value
                cmds.skinPercent(skinCluster, skinVertice, transformValue=[transforms[i], value])

        if verbose:
            transforms = cmds.skinPercent(skinCluster, skinVertice, query=True, ignoreBelow=1e-6, transform=None)  # Use None and not True, so the command does not try to find a joint named True
            values = cmds.skinPercent(skinCluster, skinVertice, query=True, ignoreBelow=1e-6, value=True)
            print('Pair transform/values after Norm: {0}'.format(zip(transforms, values)))

    cmds.setAttr('{0}.normalizeWeights'.format(skinCluster), normalizeWeightsMode)  # reset the normalizeWeights to its original value


def mirrorJointWeights(skinObject, skinCluster, influenceSource, axe='-x', tolerance=0.001, normalize=True, verbose=False):
    '''
    Mirror the weights from one joint to its mirror
    '''
    validAxes = ['-x', '+x', '-y', '+y', '-z', '+z']
    if axe not in validAxes:
        raise ValueError('[mirrorjointWeights] Invalid axe supplied {0}'.format(axe))

    if not cmds.objExists(skinObject):
        raise ValueError('[mirrorjointWeights] Supplied object {0} does not exist'.format(skinObject))

    if not cmds.objExists(influenceSource):
        raise ValueError('[mirrorjointWeights] Supplied source influence {0} does not exist'.format(influenceSource))

    skinObjectShape = dagLib.getFirstShape(skinObject)
    if not dagLib.isDeformable(skinObjectShape):
        raise ValueError('[mirrorjointWeights] The shape of object {0} is not deformable'.format(skinObjectShape))

    if not dagLib.isAMesh(skinObjectShape):
        raise ValueError('[mirrorjointWeights] The shape of object {0} is not a polygonal mesh'.format(skinObjectShape))

    if not cmds.objExists(skinCluster):
        raise ValueError('[mirrorjointWeights] Unable to find a skinCluster upstream the shape {0}'.format(skinObjectShape))

    if not cmds.objectType(skinCluster, isType='skinCluster'):
        raise ValueError('[mirrorjointWeights] The node {0} is not a skinCluster'.format(skinCluster))

    deformedGeometries = cmds.skinCluster(skinCluster, q=True, g=True) or []
    if skinObjectShape not in deformedGeometries:
        raise ValueError('[mirrorjointWeights] The node {0} is not deformed by skinCluster {1}'.format(skinObjectShape, skinCluster))

    weightedInfluences = cmds.skinCluster(skinCluster, query=True, weightedInfluence=True) or []
    if influenceSource not in weightedInfluences:
        raise RuntimeError('[mirrorjointWeights] The supplied influence {0} is not a weighted influence of skinCluster {1}'.format(influenceSource, skinCluster))

    # Lock the influence weights
    #
    influences = cmds.skinCluster(skinCluster, query=True, influence=True) or []
    for influence in influences:
        cmds.setAttr('{0}.lockInfluenceWeights'.format(influence), True)

    normalizeWeightsMode = cmds.skinCluster(skinCluster, query=True, normalizeWeights=True)
    cmds.skinCluster(skinCluster, edit=True, normalizeWeights=0)  # Set normalization to None

    cmds.skinCluster(skinCluster, e=True, selectInfluenceVerts=influenceSource)
    influencedVerts = cmds.filterExpand(ex=True, sm=31)

    mirrorMap = meshLib.buildMirrorMap(skinObjectShape, axe=axe, tolerance=tolerance)
    reverseMirrorMap = {}
    for index in mirrorMap:
        mirrorIndex = mirrorMap[index]
        reverseMirrorMap[mirrorIndex] = index

    for influencedVert in influencedVerts:
        obj = attributeLib.nodeFromPlug(influencedVert)
        idx = attributeLib.attributeIndexFromPlug(influencedVert, 'vtx')
        if idx in mirrorMap:
            mirrorIdx = mirrorMap[idx]
        elif idx in reverseMirrorMap:
            mirrorIdx = reverseMirrorMap[idx]
        else:
            raise RuntimeError('[mirrorJointWeights] Unable to find the mirror component')

        mirrorInfluencedVert = '{0}.vtx[{1}]'.format(obj, mirrorIdx)
        transforms = cmds.skinPercent(skinCluster, influencedVert, query=True, ignoreBelow=1e-6, transform=None)  # Use below and not True, so the command does not try to find a joint named True
        values = cmds.skinPercent(skinCluster, influencedVert, query=True, ignoreBelow=1e-6, value=True)
        # cmds.skinPercent(skinCluster, mirrorInfluencedVert, pruneWeights=100, normalize=False)
        if verbose:
            print('Mirror index {0} to {1}:'.format(idx, mirrorIdx))
        for i, transform in enumerate(transforms):
            locationSuffix = nameLib.NameParser(transform).getNameSuffix()
            if axe == '-x' and (locationSuffix != '' and locationSuffix != 'L'):
                continue
            elif axe == '+x' and (locationSuffix != '' and locationSuffix != 'R'):
                continue
            # Search for a mirror influence
            #
            separator = nameLib.NameParser.getTokensSeparator()
            inverseLocationSuffix = nameLib.inverseLocationSuffix(locationSuffix)
            mirrorTransform = transform.replace((separator + locationSuffix), (separator + inverseLocationSuffix))
            if not cmds.objExists(mirrorTransform):
                mirrorTransform = transform
            if transform != influenceSource:
                cmds.setAttr('{0}.lockInfluenceWeights'.format(transform), False)
                cmds.setAttr('{0}.lockInfluenceWeights'.format(mirrorTransform), False)
            if verbose:
                print('\tInfluence {0} ({1} to {2}'.format(transform, values[i], mirrorTransform))
            cmds.skinPercent(skinCluster, mirrorInfluencedVert, transformValue=[mirrorTransform, values[i]])

    cmds.select(skinObject)
    if normalize:
        cmds.skinCluster(skinCluster, edit=True, normalizeWeights=normalizeWeightsMode)  # reset the normalizeWeights to its original value
        cmds.skinPercent(skinCluster, normalize=True)


# TODO: addRelativeSkinCluster and functions to reparent derivated shape

def getFirstRelativeSkinCluster(dagNode):
    '''
    Search a skinCluster rig as a relative skinCluster (bindPreMatrix tweaked)
    '''
    relativeSkinCluster = None
    if cmds.objExists(dagNode):
        if dagLib.isDeformable(dagNode):
            shape = dagNode
        else:
            shape = dagLib.getFirstShape(dagNode)

        if dagLib.isDeformable(shape):
            skinClusters = dgLib.getPrunedTypedConnected('skinCluster', shape, False, True, False, 'dagNode', -1, False)
            if skinClusters:
                for skinCluster in skinClusters:
                    influences = cmds.skinCluster(skinCluster, q=True, inf=True)
                    for inf in influences:
                        outCx = cmds.connectionInfo((inf + '.worldMatrix'), dfs=True)
                        if outCx:
                            for plug in outCx:
                                node = plug.split('.')[0]
                                nodeType = cmds.nodeType(node)
                                if 'skinCluster' == nodeType and node == skinCluster:
                                    idx = attributeLib.attributeIndexFromPlug(plug, 'matrix')
                                    # print('SkinCluster %s, attribute %s, index %d' %(node, attr, idx))
                                    inCx = cmds.connectionInfo((skinCluster + '.bindPreMatrix[%s]' % idx), sfd=True)
                                    if cmds.objExists(inCx):
                                        relativeSkinCluster = skinCluster
                                        break
                            if cmds.objExists(relativeSkinCluster):
                                break
                    if cmds.objExists(relativeSkinCluster):
                        break

    return relativeSkinCluster


def doAddRelativeInfluence():
    '''
    Interactive versoin of addRelativeInfluence
    '''
    success = True
    selection = cmds.ls(sl=True, type='dagNode')
    if len(selection) >= 2:
        dagNode = selection[0]
        influence = selection[1]
        preMatrixTransform = ''
        if len(selection) >= 3:
            preMatrixTransform = selection[2]

        success = addRelativeInfluence(dagNode, influence, preMatrixTransform)
        cmds.select(dagNode, influence)
    else:
        success = False

    return success


def addRelativeInfluence(skinCluster, influence, preMatrixTransform=None):
    '''
    Add influence to a relative skinCluster (bindPreMatrix tweaked)
    '''
    success = True
    if (cmds.objExists(skinCluster) and cmds.objectType(skinCluster, isType='skinCluster')) and cmds.objExists(influence) and cmds.objectType(influence, isType='joint'):
        try:
            plugs = cmds.connectionInfo((influence + '.worldMatrix'), dfs=True)
            alreadyInfluenced = False
            for plug in plugs:
                node = attributeLib.nodeFromPlug(plug)
                if cmds.objectType(node, isType='skinCluster'):
                    if node == skinCluster:
                        alreadyInfluenced = True
                        break
            if not alreadyInfluenced:
                idx = attributeLib.getMultiFirstAvailableIndex(skinCluster, 'matrix')
                lockInfluenceWeights = 'lockInfluenceWeights'
                if not cmds.attributeQuery(lockInfluenceWeights, n=influence, exists=True):
                    cmds.addAttr(influence, ln=lockInfluenceWeights, sn='liw', at='bool')

                if cmds.getAttr('{0}.{1}'.format(influence, lockInfluenceWeights), se=True):
                    cmds.setAttr('{0}.{1}'.format(influence, lockInfluenceWeights), True)

                cmds.connectAttr('{0}.{1}'.format(influence, lockInfluenceWeights), '{0}.lockWeights[{1}]'.format(skinCluster, idx))
                cmds.connectAttr('{0}.objectColorRGB'.format(influence), '{0}.influenceColor[{1}]'.format(skinCluster, idx))
                cmds.connectAttr('{0}.worldMatrix'.format(influence), '{0}.matrix[{1}]'.format(skinCluster, idx))

                if preMatrixTransform and cmds.objExists(preMatrixTransform) and cmds.objectType(preMatrixTransform, isAType='transform'):
                    cmds.connectAttr('{0}.worldInverseMatrix'.format(preMatrixTransform), '{0}.bindPreMatrix[{1}]'.format(skinCluster, idx), force=True)
                else:
                    cmds.connectAttr('{0}.parentInverseMatrix'.format(influence), '{0}.bindPreMatrix[{1}]'.format(skinCluster, idx), force=True)

        except:
            success = False
    else:
        cmds.warning('[addRelativeInfluence] Invalid skinCluster %s or influence %s supplied' % (skinCluster, influence))
        success = False

    return success


def getBindPreMatrixGroup(deformed):
    """
    Get the bindPreMatrix group where the bindPreMatrix nodes have bee stored for a dag deformed by a skinCluster
    :param deformed: DagNode deformed by a skinCluster
    :return: the bindPreMatrix group or None if no group found
    """
    bindPreMatrixGroup = None
    if cmds.objExists(deformed):
        shape = dagLib.getFirstShape(deformed)
        if dagLib.isDeformable(shape):
            skinCluster = dgLib.getFirstTypedConnected('skinCluster', shape, returnPlug=False, source=True, destination=False, depth=-1, verbose=False)
            if cmds.objExists(skinCluster):
                bindPreMatrixIndices = cmds.getAttr('{0}.bindPreMatrix'.format(skinCluster), multiIndices=True) or []
                for bindPreMatrixIndex in bindPreMatrixIndices:
                    plug = '{0}.bindPreMatrix[{1}]'.format(skinCluster, bindPreMatrixIndex)
                    inCx = cmds.listConnections(plug, s=True, d=False, type='dagNode') or []
                    if inCx:
                        bindPreMatrixNode = attributeLib.nodeFromPlug(inCx[0])
                        bindPreMatrixGroup = dagLib.getFirstParentOfType(bindPreMatrixNode, typ='dagNode', traverse=True)
                        if cmds.objExists(bindPreMatrixGroup):
                            break

    return bindPreMatrixGroup


def createRelativeSkinCluster(dagNode, influences, name='skinCluster#', preMatrixInfluences=None, forceCreatePreMatrix=False):
    """
    Create a skinCluster above the current deformation chain in relative mode
    :param dagNode: The object to be deformed
    :param influences: The list of influences
    :param preMatrixInfluences: The optionnal preMatrix influences
    :return The newly created skinCluster
    """
    if not cmds.objExists(dagNode):
        cmds.error('[createRelativeSkinCluster] The supplied dagNode {0} does not exist'.format(dagNode))

    shape = dagLib.getFirstShape(dagNode)
    if not dagLib.isDeformable(shape):
        cmds.error('[createRelativeSkinCluster] The supplied dagNode {0} is not a deformable object'.format(dagNode))

    controlPoints = cmds.ls(shape + '.controlPoints[*]', fl=True) or []

    if not isinstance(influences, (list, tuple)):
        cmds.error('[createRelativeSkinCluster] The supplied influences list is invalid')

    if not all([cmds.objectType(item, isType='joint') for item in influences]):
        cmds.error('[createRelativeSkinCluster] All the supplied influences must be of type joint')

    if isinstance(preMatrixInfluences, (list, tuple)):
        if (not all([cmds.objectType(item, isAType='transform') for item in preMatrixInfluences])) or (len(influences) != len(preMatrixInfluences)):
            cmds.error('[createRelativeSkinCluster] All the supplied preMatrixInfluences must be of type transform or a derivated type, and the len of influences list and preMatrixInfluences must be identical')

    if not nameLib.isValidObjectName(name):
        name = 'skinCluster#'

    skinCluster = cmds.deformer(shape, type='skinCluster', name=name)[0]
    cmds.connectAttr('{0}.worldMatrix'.format(shape), '{0}.geomMatrix'.format(skinCluster))
    bindPreMatrixGroup = ''
    for i, influence in enumerate(influences):
        preMatrixInfluence = None
        if preMatrixInfluences:
            preMatrixInfluence = preMatrixInfluences[i]
        elif forceCreatePreMatrix:
            bindPreMatrixGroupName = nameLib.NameParser(skinCluster).setNamePrefix('bpm')
            if not cmds.objExists(bindPreMatrixGroupName):
                bindPreMatrixGroup = cmds.createNode('transform', name=bindPreMatrixGroupName)
            bpmInfluenceName = nameLib.NameParser(influence).setNamePrefix('bpm')
            attributeLib.lockAttributes(bindPreMatrixGroup, ['tx', 'ty', 'tz', 'rx', 'ry', 'rz', 'sx', 'sy', 'sz'])
            preMatrixInfluence = cmds.createNode('joint', name=bpmInfluenceName, parent=influence)
            preMatrixInfluence = cmds.parent(preMatrixInfluence, bindPreMatrixGroup)[0]
            attributeLib.lockAttributes(preMatrixInfluence, ['tx', 'ty', 'tz', 'rx', 'ry', 'rz', 'sx', 'sy', 'sz'])

        addRelativeInfluence(skinCluster, influence, preMatrixTransform=preMatrixInfluence)
        if i == 0:  # initialize the skinCluster on the first influence
            cmds.skinPercent(skinCluster, controlPoints, transformValue=[influence, 1.0])


@time_usage
def saveSkinClusterWeights(deformer, shape, filename, componentList=None, pruneSmallWeights=False, pruneBelow=0.01, production='LLC3', version='0.1b', progressBar=None):
    """
    Save the painted weigth of a skinCluster deformer
    :param deformer: the deformer from where the weights are saved
    :param shape: The deformed shape
    :param filename: the weight file
    :param componentList: A selection of controlPoints
    :param pruneSmallWeights: If True, prune the weight
    :param pruneBelow: Value below which a weight is considered nul
    :param progressBar: QT progressBar
    :rtyp boolean
    """
    if '' == filename:
        MGlobal.displayError('[saveSkinClusterWeights] The filename {0} is invalid'.format(filename))
        return

    result = 'Yes'
    if os.path.exists(filename):
        result = cmds.confirmDialog(title='Save skinCluster weights', icon='critical', messageAlign='center', message=('The file {0} already exist,\noverwrite Yes/No'.format(filename)), button=('Yes', 'No'), defaultButton='No', cancelButton='No', dismissString='No')

    if result != 'Yes':
        return False

    if not cmds.objExists(deformer) or not cmds.objectType(deformer, isAType='skinCluster'):
        MGlobal.displayError('[saveSkinClusterWeights] The supplied source deformer {0} is not a skinCluster deformer'.format(deformer))
        return False

    if not cmds.objExists(shape):
        MGlobal.displayError('[saveSkinClusterWeights] The supplied shape {0} does not exist'.format(shape))
        return False

    shape = dagLib.getFirstShape(shape)
    if not dagLib.isDeformable(shape):
        MGlobal.displayError('[saveSkinClusterWeights] The supplied shape {0} is not a deformable shape'.format(shape))
        return False

    deformedBy = cmds.deformer(deformer, query=True, geometry=True) or []
    if shape not in deformedBy:
        MGlobal.displayError('[saveSkinClusterWeights] The supplied shape {0} is not deformed by deformer {1}'.format(shape, deformer))
        return False

    deformerSets = cmds.listConnections(deformer, s=False, d=True, type='objectSet')
    objectSet = ''
    if deformerSets:
        objectSet = deformerSets[0]
    else:
        MGlobal.displayError('[saveSkinClusterWeights] Unable to find the objectSet for deformer {0}'.format(deformer))
        return False

    members = cmds.sets(objectSet, query=True) or []
    if not members:
        MGlobal.displayWarning('[saveSkinClusterWeights] The objectSet {0} is empty'.format(objectSet))
        return False

    # ensure that no deformer influence the geometry
    #
    dgLib.setDeformersChainEnvelop(shape, .0, excludeList=None)

    controlPoints = cmds.ls(shape + '.controlPoints[*]', fl=True) or []
    positions = cmds.xform('{0}.controlPoints[*]'.format(shape), q=True, ws=True, t=True) or []
    positions = zip(positions[::3], positions[1::3], positions[2::3])

    if isinstance(progressBar, QProgressBar):
        progressBar.setMinimum(0)
        progressBar.setMaximum(len(controlPoints))
        progressBar.setVisible(True)
    count = 0

    weights = OrderedDict()
    weights['__class__'] = 'skinCluster'
    weights['__production__'] = production
    weights['__version__'] = version
    weights['deformerType'] = cmds.nodeType(deformer)
    weights['shapeType'] = cmds.nodeType(shape)
    influences = cmds.skinCluster(deformer, query=True, influence=True)
    weights['influences'] = influences
    components = {}
    for idx, controlPoint in enumerate(controlPoints):
        if isinstance(componentList, (tuple, list)) and controlPoint not in componentList:
            count += 1
            if isinstance(progressBar, QProgressBar):
                progressBar.setValue(count)
            continue

        if not cmds.sets(controlPoint, isMember=objectSet):  # Nor the shape neither the transform is in the set
            count += 1
            if isinstance(progressBar, QProgressBar):
                progressBar.setValue(count)
            continue
        cp = attributeLib.attributeFromPlug(controlPoint)
        component = OrderedDict()
        component['cpId'] = cp
        component['worldPos'] = positions[idx]

        values = cmds.skinPercent(deformer, controlPoint, query=True, value=True) or []
        transforms = cmds.skinPercent(deformer, controlPoint, query=True, transform=None) or []

        if pruneSmallWeights:
            pruneValues = []
            pruneTransforms = []
            for i, value in enumerate(values):
                if value >= pruneBelow:
                    pruneValues.append(value)
                    pruneTransforms.append(transforms[i])

            valuesSum = sum(pruneValues)
            for i, v in enumerate(pruneValues):
                pruneValues[i] = v / valuesSum

            values = pruneValues
            transforms = pruneTransforms

        component['weights'] = values
        component['transforms'] = transforms

        components[idx] = component

        count += 1
        if isinstance(progressBar, QProgressBar):
            progressBar.setValue(count)

    weights['components'] = components

    if cmds.objectType(shape, isType='mesh'):
        weights['meshData'] = meshLib.MeshData(shape).getMeshData()

    if isinstance(progressBar, QProgressBar):
        progressBar.reset()
        progressBar.setVisible(False)

    if cmds.objectType(shape, isType='mesh'):
        weights['meshData'] = meshLib.MeshData(shape).getMeshData()

    with open(filename, 'w') as jsonFile:
        json.dump(weights, jsonFile, indent=4)

    # restore the deformers env
    #
    dgLib.setDeformersChainEnvelop(shape, 1.0, excludeList=None)

    return True


@time_usage
def loadSkinClusterWeights(deformer, shape, filename, componentList=None, search='', replace='', matching=None, autoAddInfluences=True, roundTo=5, method='Point order', tolerance=.001, verbose=False, progressBar=None):
    """
    Reload the weights from a skinCluster previously saved, actions can be apply on influences, like a search and replace, or a matching
    between file's influences and current skinCluster's influences can be passed as a dictionnary.
    :param deformer: The skinCluster
    :param shape: The deformed shape
    :param filename: The filename where the weights were saved
    :param componentList, A selection of controlPoints
    :param search: The string to search in the source influence name
    :param replace: The string to replace in the source influence name
    :param matching: A dictionnary that describe a matching between file's influences and the skinCluster's influences
    :param roundTo: Round the weight to roundTo decimals
    :param method: 'Point order', 'Closest component', 'Barycentric coords', 'Generalized barycentric coords'. The 'Barycentric coords' and 'Generalized barycentric coords' methods works only on mesh shape
    :param tolerance: The tolerance to estimate in 'Closest component' that a point match the source point
    :param verbose: Debug variable
    :param progressBar: A QProgressBar
    """
    if not cmds.objExists(deformer) or not cmds.objectType(deformer, isAType='skinCluster'):
        MGlobal.displayError('[loadSkinClusterWeights] The supplied source loadDeformerWeights {0} is not a blendShape deformer'.format(deformer))
        return False

    if not cmds.objExists(shape):
        MGlobal.displayError('[loadSkinClusterWeights] The supplied shape {0} does not exist'.format(shape))
        return False

    shape = dagLib.getFirstShape(shape)
    if not dagLib.isDeformable(shape):
        MGlobal.displayError('[loadSkinClusterWeights] The supplied shape {0} is not a deformable shape'.format(shape))
        return False

    shapeType = cmds.nodeType(shape)

    deformedBy = cmds.deformer(deformer, query=True, geometry=True) or []
    if shape not in deformedBy:
        MGlobal.displayError('[saveBlendShapeWeights] The supplied shape {0} is not deformed by deformer {1}'.format(shape, deformer))
        return False

    if not os.path.exists(filename):
        MGlobal.displayError('[loadSkinClusterWeights] The filename {0} does not exist'.format(filename))
        return False

    currentInfluences = cmds.skinCluster(deformer, query=True, influence=True) or []

    with open(filename, 'r') as jsonFile:
        deformerWeights = json.load(jsonFile)
        if '__class__' not in deformerWeights or deformerWeights['__class__'] != 'skinCluster':
            MGlobal.displayError('[loadSkinClusterWeights] Unable to determine the file type')
            return False

        if 'deformerType' in deformerWeights:
            fileDeformerType = deformerWeights['deformerType']
            deformerType = cmds.nodeType(deformer)
            if fileDeformerType != deformerType:
                MGlobal.displayError('[loadSkinClusterWeights] A "{0}" deformer is going to be loaded on a "{1}" deformer, the types are not compatible, loading operation aborted'.format(deformerType, fileDeformerType))
                return False

        if 'shapeType' not in deformerWeights:
            MGlobal.displayError('[loadSkinClusterWeights] Unable to determine the shape type registered in the weight file')
            return
        else:
            if shapeType != deformerWeights['shapeType']:
                MGlobal.displayError('[loadSkinClusterWeights] The shape type registered in the weight file and the supplied shape {0} are not compatible'.format(shape))
                return False

        if 'components' not in deformerWeights:
            MGlobal.displayError('[loadSkinClusterWeights] Unable to load components')
            return False

        components = deformerWeights['components']

        deformerSets = cmds.listConnections(deformer, s=False, d=True, type='objectSet')
        objectSet = None
        if deformerSets:
            objectSet = deformerSets[0]
        else:
            MGlobal.displayError('[loadSkinClusterWeights] Unable to find the object set')
            return False

        if method == 'Barycentric coords' or method == 'Generalized barycentric coords':
            if 'meshData' in deformerWeights:
                meshData = meshLib.MeshData()
                meshData.setMeshData(deformerWeights['meshData'])
                sourceShape = meshData.createMesh()
                interpolationMap = meshLib.buildBarycentricInterpolationMap(sourceShape, shape, method=method, progressBar=progressBar)
                cmds.delete(dagLib.getFirstTransform(sourceShape))
            else:
                MGlobal.displayError('[loadDeformerWeights] MeshData have not been recorded in the file, unable to build the interpolation map')
                return False

        # ensure that no deformer influence the geometry
        #
        dgLib.setDeformersChainEnvelop(shape, .0, excludeList=None)
        cmds.setAttr('{0}.normalizeWeights'.format(deformer), 0)  # De-activate the normalization

        controlPoints = cmds.ls(shape + '.controlPoints[*]', fl=True) or []
        positions = []
        if method == 'Closest component':
            positions = cmds.xform('{0}.controlPoints[*]'.format(shape), q=True, ws=True, t=True) or []
            positions = zip(positions[::3], positions[1::3], positions[2::3])

        if isinstance(progressBar, QProgressBar):
            progressBar.setMinimum(0)
            progressBar.setMaximum(len(controlPoints))
            progressBar.setVisible(True)
            progressBar.setFormat('Loading weights %p%')
        count = 0
        toHammer = []
        for index, cp in enumerate(controlPoints):
            if isinstance(componentList, (tuple, list)) and cp not in componentList:
                count += 1
                if isinstance(progressBar, QProgressBar):
                    progressBar.setValue(count)
                continue
            sIndex = str(index)
            if method == 'Point order':
                if sIndex not in components:
                    count += 1
                    if isinstance(progressBar, QProgressBar):
                        progressBar.setValue(count)
                    continue
                weights = components[sIndex]['weights']
                influences = components[sIndex]['transforms']
            elif method == 'Closest component':
                pos = MPoint(positions[index])

                sIdxClosest = None
                closestDist = -1.0

                for sIdx in components:
                    position = components[sIdx]['worldPos']
                    length = (MPoint(position) - pos).length()

                    # Now if we are closer, or if first round, store...
                    if length < closestDist or not sIdxClosest:
                        sIdxClosest = sIdx
                        closestDist = length

                #  Now we have a closest point..but make sure it is within threshold
                #
                if closestDist > tolerance and tolerance >= 0.0:  # The closest match was not close enough....neg tol means ignore tolerance
                    if verbose:
                        MGlobal.displayWarning('[loadSkinClusterWeights] ControlPoint {0} distance {1} is out of tolerance {2} for closest component INDEX {3} in the file'.format(cp, closestDist, tolerance, sIdxClosest))

                    count += 1
                    if isinstance(progressBar, QProgressBar):
                        progressBar.setValue(count)
                    continue

                if verbose:
                    MGlobal.displayWarning('[loadSkinClusterWeights] ControlPoint {0} matches {1} (Internal Index {2})'.format(cp, components[sIdxClosest]['cpId'], sIdxClosest))

                weights = components[sIdxClosest]['weights']
                influences = components[sIdxClosest]['transforms']
            elif method == 'Barycentric coords' or method == 'Generalized barycentric coords':
                # Search the transforms and weights for index through the interpolationMap
                transforms, values, bcWeights = [], [], []
                for sourceId, w, d in interpolationMap[index]:  # @UnusedVariable
                    # search the weight for index sourceId
                    #
                    sSourceId = str(sourceId)
                    if sSourceId in components:
                        sourceTransforms = components[sSourceId]['transforms']
                        sourceWeights = components[sSourceId]['weights']
                        for i, sourceTransform in enumerate(sourceTransforms):
                            if sourceTransform not in transforms:
                                transforms.append(sourceTransform)
                                values.append([sourceWeights[i]])
                                bcWeights.append([w])
                            else:
                                sourceTransformIndex = transforms.index(sourceTransform)
                                values[sourceTransformIndex].append(sourceWeights[i])
                                bcWeights[sourceTransformIndex].append(w)

                # Average the weights by transform
                #
                weights = []
                influences = []
                for i, vals in enumerate(values):
                    valForTransform = .0
                    for j in xrange(len(vals)):
                        valForTransform += vals[j] * bcWeights[i][j]

                    average = valForTransform / sum(bcWeights[i])
                    weights.append(average)
                    influences.append(transforms[i])

            # Weights normalization
            #
            weightSum = sum(weights)
            for i, w in enumerate(weights):
                weights[i] = w / weightSum

            # Influence name processing
            #
            if not matching:  # Not matching dictionnary supplied
                if search != '' and isinstance(replace, basestring):
                    for i, inf in enumerate(influences):
                        influences[i] = inf.replace(search, replace)
            else:
                for i, inf in enumerate(influences):
                    influences[i] = matching.get(inf, None)

            if autoAddInfluences is True:
                toAdd = []
                for i, inf in enumerate(influences):
                    if inf is not None:
                        if inf not in currentInfluences and (cmds.objExists(inf) and cmds.objectType(inf, isType='joint')):
                            toAdd.append(inf)
                if toAdd:
                    cmds.skinCluster(deformer, edit=True, dropoffRate=4.0, addInfluence=toAdd, lockWeights=True, weight=.0)
                    currentInfluences = cmds.skinCluster(deformer, query=True, influence=True) or []

            # Creation of the real pair transforms/values and remove unmatch influence or influence not in the current skinCluster influence list
            values = []
            transforms = []
            transformValue = []
            sumWeights = .0
            for i, inf in enumerate(influences):
                if inf is not None and inf in currentInfluences and cmds.objExists(inf):
                    transforms.append(inf)
                    values.append(round(weights[i], roundTo))
                    sumWeights += values[-1]
                    transformValue.append((transforms[-1], values[-1]))

            if not cmds.sets(cp, isMember=objectSet):
                cmds.sets(cp, edit=True, forceElement=objectSet)

            if mathLib.equivalentTol(sumWeights, .0, mathLib.kDoubleEpsilon):  # weight almost equal to zero, so they will be hammered at the end of the process
                toHammer.append(cp)

            # Zero out the residual weights
            #
            # cmds.skinPercent(deformer, member, transformValue=[floodTransform, 1.0])
            currentInfForCv = cmds.skinPercent(deformer, cp, query=True, transform=None)
            currentValForCv = [.0 for i in xrange(len(currentInfForCv))]
            cmds.skinPercent(deformer, cp, transformValue=zip(currentInfForCv, currentValForCv))

            cmds.skinPercent(deformer, cp, transformValue=transformValue)

            count += 1
            if isinstance(progressBar, QProgressBar):
                progressBar.setValue(count)

        if isinstance(progressBar, QProgressBar):
            progressBar.reset()
            progressBar.setVisible(False)

        cmds.setAttr('{0}.normalizeWeights'.format(deformer), 1)  # Interactive normalisation
        cmds.skinCluster(deformer, edit=True, forceNormalizeWeights=True)

        if toHammer:
            curSel = cmds.ls(sl=True) or []
            cmds.select(toHammer)
            cmds.skinCluster(deformer, edit=True, sw=.0, swi=5, omi=False)  # Shitty Autodesk, work on a selection!!!!
            if curSel:
                cmds.select(curSel)

        cmds.skinPercent(deformer, shape, normalize=True)
        # restore the deformers env
        #
        dgLib.setDeformersChainEnvelop(shape, 1.0, excludeList=None)

        return True


@time_usage
def smoothSkinClusterWeights(skinCluster, deformableDag, componentList=None, distanceWeighted=False, iterations=1, threshold=0.01, verbose=False, progressBar=None):
    """
    Smooth the weight of the controlPoints of a skin deformed shape
    :param skinCluster: The skinCluster
    :param deformableDag: The skinned dag
    :param componentList, A selection of controlPoints
    :param distanceWeighted: weight the values based on the distance between connected points
    :param iterations: How many times the algo is applied
    :param threshold: Value below which the weight is set to .0 for an influence for a controlPoint
    :param verbose: Debug info
    :TODO: Check if the connected index is in the membership of the skinCLuster
    """
    iterations = max(1, iterations)  # ensure that there is at least one iteration
    success = True
    shape = dagLib.getFirstShape(deformableDag)
    if not dagLib.isDeformable(shape):
        raise RuntimeError('[smoothSkinClusterWeights] The supplied object {0} is not a deformable dag'.format(deformableDag))

    if not cmds.objExists(skinCluster) or not cmds.objectType(skinCluster, isType='skinCluster'):
        MGlobal.displayError('[smoothSkinClusterWeights] The supplied source deformer {0} is not a skinCluster deformer'.format(skinCluster))
        return False

    influences = cmds.skinCluster(skinCluster, query=True, influence=True)

    if len(influences) < 2:
        raise RuntimeError('[smoothSkinClusterWeights] SkinCluster must have at least 2 influences')

    deformerSets = cmds.listConnections(skinCluster, s=False, d=True, type='objectSet')
    objectSet = ''
    if deformerSets:
        objectSet = deformerSets[0]
    else:
        MGlobal.displayError('[smoothSkinClusterWeights] Unable to find the objectSet for deformer {0}'.format(skinCluster))
        return False

    members = cmds.sets(objectSet, query=True) or []
    if not members:
        MGlobal.displayWarning('[smoothSkinClusterWeights] The objectSet {0} is empty'.format(objectSet))
        return False

    members = cmds.ls(members, fl=True) or []
    controlPoints = cmds.ls(shape + '.controlPoints[*]', fl=True) or []
    cpCount = len(controlPoints)
    if not cpCount:
        raise RuntimeError('[smoothSkinClusterWeights] Unable to retreive the controlPoints')
    positions = cmds.xform(shape + '.controlPoints[*]', query=True, ws=True, t=True) or []
    positions = zip(positions[::3], positions[1::3], positions[2::3])
    cpCount = len(controlPoints)
    # Store the connectivity
    #
    neighborhoodConnectivity = dagLib.getNeighborhoodConnectivity(shape, verbose=False, progressBar=progressBar)

    # Store the initial weighting
    #
    if isinstance(progressBar, QProgressBar):
        progressBar.setMinimum(0)
        progressBar.setMaximum(cpCount)
        progressBar.setVisible(True)
        progressBar.setFormat('Storing initial weighting and distances %p%')
    weighting = []
    neighborhoodDistances = []
    for i in xrange(cpCount):
        currentCp = '{0}.controlPoints[{1}]'.format(shape, i)
        currentInfForCp = set(cmds.skinPercent(skinCluster, currentCp, query=True, transform=None) or [])
        transforms, values = [], []
        for inf in currentInfForCp:
            weight = cmds.skinPercent(skinCluster, currentCp, transform=inf, query=True)
            if weight > .0:
                transforms.append(inf)
                values.append(weight)

        weighting.append([transforms, values])
        if distanceWeighted:
            connectedCpIndexes = neighborhoodConnectivity[i]
            connectedCpIndexes.append(i)  # Add the current index
            distances = []
            currentPos = MPoint(positions[i])
            for connectedCpIndex in connectedCpIndexes:
                connectedPos = MPoint(positions[connectedCpIndex])
                distances.append((connectedPos - currentPos).length())
            minDistance = .0
            maxDistance = max(distances)
            if verbose:
                print 'ControlPoint index:', i
                print '\tConnectedCpIndexes:', connectedCpIndexes, 'distances:', distances
                print '\t\tMin distance:', minDistance
                print '\t\tMax distance:', maxDistance

            for i, d in enumerate(distances):
                if maxDistance - minDistance > 0:
                    distances[i] = 1 - mathLib.reRange(d, minimum=0, maximum=1, oldMinimum=minDistance, oldMaximum=maxDistance)
                else:
                    distances[i] = 1

            if verbose:
                print 'Re-ranged distances:', distances

            neighborhoodDistances.append(distances)

        if isinstance(progressBar, QProgressBar):
            progressBar.setValue(i)

    if isinstance(progressBar, QProgressBar):
        progressBar.reset()

    # Copy the list
    #
    weightingCopy = weighting[:]

    it = 0
    while it < iterations:
        if isinstance(progressBar, QProgressBar):
            progressBar.setMaximum(cpCount)
            progressBar.setFormat('Smoothing weights iteration {0} %p%'.format(it + 1))
        for index in xrange(cpCount):  # first and last cv won't be smoothed
            if isinstance(componentList, (tuple, list)) and controlPoints[index] not in componentList:
                if isinstance(progressBar, QProgressBar):
                    progressBar.setValue(index)
                continue

            if not cmds.sets(controlPoints[index], isMember=objectSet):
                if isinstance(progressBar, QProgressBar):
                    progressBar.setValue(index)
                continue

            if verbose:
                print 'Index: ', index, 'Transforms/values:', weighting[index]
            connectedCpIndexes = neighborhoodConnectivity[index]
            connectedCpIndexes.append(index)  # Add the current index
            distances = []
            if distanceWeighted:
                distances = neighborhoodDistances[index]

            # Collect the weights and influences of the neightborhood
            #
            # Retreive all the influences of the connected
            #

            transforms, values = [], []
            for _, connectedCpIndex in enumerate(connectedCpIndexes):
                connectedTransforms = weighting[connectedCpIndex][0]
                transforms.extend(connectedTransforms)

            transforms = list(set(transforms))  # Remove duplicates
            # Compute the average weight for each cp for each influence
            #
            for transform in transforms:
                weights = []
                for k, connectedCpIndex in enumerate(connectedCpIndexes):
                    connectedTransforms = weighting[connectedCpIndex][0]
                    w = .0
                    if transform in connectedTransforms:
                        i = connectedTransforms.index(transform)
                        if not distanceWeighted:
                            w = weighting[connectedCpIndex][1][i]
                        else:
                            w = weighting[connectedCpIndex][1][i] * distances[k]

                    weights.append(w)

                # Set the average weight for all the connected cp for this transform
                #
                average = sum(weights) / len(weights)
                if average <= threshold:
                    average = .0
                values.append(average)

            # Weights normalization
            #
            weightSum = sum(values)
            for i, w in enumerate(values):
                values[i] = w / weightSum

            weightingCopy[index] = [transforms, values]

            if verbose:
                print 'Smoothed Transforms/values:', weightingCopy[index]

            if isinstance(progressBar, QProgressBar):
                progressBar.setValue(index)

        if isinstance(progressBar, QProgressBar):
            progressBar.reset()

        weighting = weightingCopy[:]

        it += 1

    del weightingCopy[:]

    if isinstance(progressBar, QProgressBar):
        progressBar.reset()

    # Now re-applying the weights
    #
    cmds.setAttr('{0}.normalizeWeights'.format(skinCluster), 0)  # De-activate the normalization
    if isinstance(progressBar, QProgressBar):
        progressBar.setMaximum(len(weighting))
        progressBar.setFormat('Re-applying weights %p%')
    count = 0
    for i in xrange(len(weighting)):
        currentCp = '{0}.controlPoints[{1}]'.format(shape, i)
        # Zero out the residual weights
        #

        currentInfForCp = cmds.skinPercent(skinCluster, currentCp, query=True, transform=None)
        currentValForCp = [.0 for j in xrange(len(currentInfForCp))]
        cmds.skinPercent(skinCluster, currentCp, transformValue=zip(currentInfForCp, currentValForCp))

        # Set the smoothed weights
        #
        transforms, values = weighting[i]
        for j in xrange(len(transforms)):
            cmds.skinPercent(skinCluster, currentCp, transformValue=(transforms[j], values[j]))

        count += 1
        if isinstance(progressBar, QProgressBar):
            progressBar.setValue(count)

    if isinstance(progressBar, QProgressBar):
        progressBar.reset()
        progressBar.setVisible(False)

    cmds.setAttr('{0}.normalizeWeights'.format(skinCluster), 1)  # Interactive normalisation
    cmds.skinCluster(skinCluster, edit=True, forceNormalizeWeights=True)

    return success


def copySkinClusterWeights(sourceSkinCluster, destinationSkinCluster,
                           surfaceAssociation='Closest point on surface', smooth=False, normalize=False, noMirror=True, mirrorInverse=False, mirrorMode='YZ',
                           influenceAssociations=('Closest joint',)):
    """
    Copy the skinCluster weights from object source to dest object's skinCluster
    :param sourceSkinCluster: The source Maya skinCluster
    :param destinationSkinCluster: The destination skinCluster
    :param surfaceAssociation: How the two deformable surface are matched "closestPoint", "rayCast", or "closestComponent"
    :param smooth: When the smooth parameter is True, the weights are smoothly interpolated between the closest vertices, instead of assigned from the single closest
    :param normalize: Normalize the skin weights
    :param noMirror: When the no mirror parameter is True, the weights are copied instead of mirrored
    :param mirrorInverse: Values are mirrored from the positive side to the negative. If this parameter is True then the direction is inverted
    :param mirrorMode: The mirrorMode parameter defines the plane of mirroring (XY, YZ, or XZ) when the mirror flag is True. The default plane is XY
    :param influenceAssociations: The influenceAssociations parameter controls how the influences on the source and target skins are matched up.
                                  Supported values are "closestJoint", "closestBone", "label", "name", "oneToOne". The default is closestJoint
    """
    surfaceAssociations = {'Closest point on surface': 'closestPoint', 'Ray cast': 'rayCast', 'Closest component': 'closestComponent'}
    influenceAssociations = {'Closest joint': 'closestJoint', 'Closest bone': 'closestBone', 'Label': 'label', 'Name': 'name', 'One to one': 'oneToOne'}

    infAssos = []
    for influenceAssociation in influenceAssociations:
        if influenceAssociation in influenceAssociations and influenceAssociation != 'None':
            infAssos.append(influenceAssociations[influenceAssociation])

    try:
        if noMirror:
            cmds.copySkinWeights(sourceSkin=sourceSkinCluster, destinationSkin=destinationSkinCluster,
                                 surfaceAssociation=surfaceAssociations.get(surfaceAssociation, 'closestPoint'), influenceAssociation=infAssos,
                                 noMirror=noMirror, normalize=normalize, smooth=smooth)
        else:
            cmds.copySkinWeights(sourceSkin=sourceSkinCluster, destinationSkin=destinationSkinCluster,
                                 surfaceAssociation=surfaceAssociations.get(surfaceAssociation, 'closestPoint'), influenceAssociation=infAssos,
                                 mirrorInverse=mirrorInverse, mirrorMode=mirrorMode, normalize=normalize, smooth=smooth)
    except:
        raise













